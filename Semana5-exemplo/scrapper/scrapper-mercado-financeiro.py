"""Coletor de dados do mercado financeiro brasileiro.

Combina três fontes públicas em uma única coleta:
  1. Fundamentus (fundamentus.com.br) - scraping HTML de indicadores
     fundamentalistas (P/L, P/VP, Dividend Yield, ROE...) de ações da B3.
  2. AwesomeAPI (economia.awesomeapi.com.br) - API pública de cotações de
     câmbio e criptoativos em tempo real.
  3. Banco Central do Brasil - API SGS (Sistema Gerenciador de Séries
     Temporais) para indicadores macroeconômicos (Selic, IPCA, Dólar PTAX).

Uso educacional: respeite o uso responsável (rate limiting, User-Agent
identificável, poucas requisições por execução) e os termos de uso de cada
fonte antes de usar isso em produção. Nada aqui é recomendação de investimento.

Exemplo:
    python scrapper-mercado-financeiro.py --tickers PETR4,VALE3,ITUB4 --formato ambos
"""

import argparse
import csv
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configuração de Logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Constants
MOEDAS_PADRAO = ("USD-BRL", "EUR-BRL", "BTC-BRL")
INDICADORES_BCB_PADRAO = {
    "selic_diaria": 11,      # Taxa Selic (% a.d.)
    "ipca_mensal": 433,      # IPCA - variação mensal (%)
    "dolar_ptax_venda": 1,   # Dólar comercial - venda (PTAX)
}


# --- Modelos de dados -------------------------------------------------------

@dataclass
class AcaoFundamentalista:
    papel: str
    cotacao: float
    pl: float
    pvp: float
    div_yield: float
    roic: float
    roe: float
    liq_2meses: float
    patrim_liq: float
    cresc_rec_5a: float
    classificacao_valuation: str
    coletado_em: str


@dataclass
class CotacaoMoeda:
    par: str
    nome: str
    compra: float
    venda: float
    variacao_pct: float
    tendencia: str
    atualizado_em: str
    coletado_em: str


@dataclass
class IndicadorMacroeconomico:
    indicador: str
    codigo_serie: int
    data_referencia: str
    valor: float
    coletado_em: str


# --- Funções auxiliares ------------------------------------------------------

def criar_sessao_resiliente() -> requests.Session:
    """Cria uma sessão com estratégias de retentativa para tratamento de falhas transientes."""
    session = requests.Session()

    # Define cabeçalhos padrão simulando um navegador real
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    })

    # Configura retentativas para erros 429 (Too Many Requests) e 5xx (Server Error)
    retries = Retry(
        total=4,
        backoff_factor=1.5,  # Espera 1.5s, 3s, 6s, 12s...
        status_forcelist=[429, 500, 502, 503, 504],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def parse_numero_br(texto: str) -> float:
    """Converte um número no formato brasileiro ('1.234,56' ou '12,3%') para float."""
    if not texto:
        return 0.0
    limpo = texto.strip().replace("%", "").replace(".", "").replace(",", ".")
    if limpo in ("", "-"):
        return 0.0
    try:
        return float(limpo)
    except ValueError:
        return 0.0


def classificar_valuation(pl: float, pvp: float) -> str:
    """Classificação didática e simplificada de valuation. NÃO é recomendação de investimento."""
    if pl <= 0 or pvp <= 0:
        return "Indicador indisponível/negativo"
    if pl < 10 and pvp < 1.5:
        return "Possível pechincha"
    if pl > 25 or pvp > 4:
        return "Valuation esticado"
    return "Neutro"


def classificar_tendencia(variacao_pct: float) -> str:
    if variacao_pct > 0.1:
        return "Alta"
    if variacao_pct < -0.1:
        return "Queda"
    return "Estável"


# --- Fonte 1: scraping HTML (Fundamentus) ------------------------------------

class FundamentusScraper:
    """Extrai indicadores fundamentalistas de ações negociadas na B3 via fundamentus.com.br."""

    URL = "https://www.fundamentus.com.br/resultado.php"

    # Ordem das colunas exatamente como aparecem na tabela #resultado do site
    COLUNAS = (
        "papel", "cotacao", "pl", "pvp", "psr", "div_yield", "p_ativo",
        "p_cap_giro", "p_ebit", "p_ativ_circ_liq", "ev_ebit", "ev_ebitda",
        "mrg_bruta", "mrg_ebit", "mrg_liq", "liq_corr", "roic", "roe",
        "liq_2meses", "patrim_liq", "div_liq_patrim", "cresc_rec_5a",
    )

    def __init__(self, session: requests.Session):
        self.session = session

    def coletar(self, tickers: set[str] | None = None) -> list[AcaoFundamentalista]:
        """Coleta todas as ações da B3, ou apenas os `tickers` informados (ex: {"PETR4", "VALE3"})."""
        logger.info("Coletando indicadores fundamentalistas em %s", self.URL)
        try:
            resposta = self.session.get(self.URL, timeout=20)
            resposta.raise_for_status()
        except requests.exceptions.RequestException:
            logger.exception("Falha ao acessar Fundamentus")
            return []

        resposta.encoding = "iso-8859-1"  # o site não declara utf-8 corretamente no cabeçalho
        soup = BeautifulSoup(resposta.text, "html.parser")
        tabela = soup.find("table", id="resultado")
        if tabela is None or tabela.find("tbody") is None:
            logger.error("Tabela de resultados não encontrada; o layout do site pode ter mudado")
            return []

        agora = datetime.now(timezone.utc).isoformat()
        acoes: list[AcaoFundamentalista] = []

        for linha in tabela.find("tbody").find_all("tr"):
            celulas = [c.get_text(strip=True) for c in linha.find_all("td")]
            if len(celulas) != len(self.COLUNAS):
                continue

            bruto = dict(zip(self.COLUNAS, celulas))
            if tickers and bruto["papel"] not in tickers:
                continue

            try:
                pl = parse_numero_br(bruto["pl"])
                pvp = parse_numero_br(bruto["pvp"])
                acoes.append(AcaoFundamentalista(
                    papel=bruto["papel"],
                    cotacao=parse_numero_br(bruto["cotacao"]),
                    pl=pl,
                    pvp=pvp,
                    div_yield=parse_numero_br(bruto["div_yield"]),
                    roic=parse_numero_br(bruto["roic"]),
                    roe=parse_numero_br(bruto["roe"]),
                    liq_2meses=parse_numero_br(bruto["liq_2meses"]),
                    patrim_liq=parse_numero_br(bruto["patrim_liq"]),
                    cresc_rec_5a=parse_numero_br(bruto["cresc_rec_5a"]),
                    classificacao_valuation=classificar_valuation(pl, pvp),
                    coletado_em=agora,
                ))
            except (ValueError, KeyError) as exc:
                logger.warning("Ação %s ignorada por erro de parsing: %s", bruto.get("papel", "?"), exc)

        logger.info("Coletadas %d ações na Fundamentus", len(acoes))
        return acoes


# --- Fonte 2: API pública de câmbio/cripto (AwesomeAPI) ----------------------

class AwesomeApiClient:
    """Cliente para a AwesomeAPI de cotações econômicas (moedas e criptoativos em tempo real)."""

    URL_BASE = "https://economia.awesomeapi.com.br/json/last/{pares}"

    def __init__(self, session: requests.Session):
        self.session = session

    def coletar(self, pares: list[str]) -> list[CotacaoMoeda]:
        """`pares` no formato da API, ex: ["USD-BRL", "EUR-BRL", "BTC-BRL"]."""
        if not pares:
            return []

        url = self.URL_BASE.format(pares=",".join(pares))
        logger.info("Consultando cotações na AwesomeAPI: %s", pares)
        try:
            resposta = self.session.get(url, timeout=15)
            resposta.raise_for_status()
            dados = resposta.json()
        except requests.exceptions.RequestException:
            logger.exception("Falha ao consultar AwesomeAPI")
            return []
        except ValueError:
            logger.exception("Resposta inválida (não é JSON) da AwesomeAPI")
            return []

        agora = datetime.now(timezone.utc).isoformat()
        cotacoes: list[CotacaoMoeda] = []
        for chave, item in dados.items():
            try:
                variacao = float(item["pctChange"])
                cotacoes.append(CotacaoMoeda(
                    par=f"{item['code']}/{item['codein']}",
                    nome=item.get("name", chave),
                    compra=float(item["bid"]),
                    venda=float(item["ask"]),
                    variacao_pct=variacao,
                    tendencia=classificar_tendencia(variacao),
                    atualizado_em=item.get("create_date", ""),
                    coletado_em=agora,
                ))
            except (KeyError, ValueError) as exc:
                logger.warning("Cotação %s ignorada por erro de parsing: %s", chave, exc)

        logger.info("Coletadas %d cotações de moeda/cripto", len(cotacoes))
        return cotacoes


# --- Fonte 3: API pública de séries temporais (Banco Central) ---------------

class BancoCentralClient:
    """Cliente para a API SGS (Sistema Gerenciador de Séries Temporais) do Banco Central do Brasil."""

    URL_BASE = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados/ultimos/{n}?formato=json"

    def __init__(self, session: requests.Session):
        self.session = session

    def coletar_indicador(self, nome: str, codigo_serie: int, ultimos_n: int = 1) -> list[IndicadorMacroeconomico]:
        url = self.URL_BASE.format(codigo=codigo_serie, n=ultimos_n)
        logger.info("Consultando série SGS/BCB %d (%s)", codigo_serie, nome)
        try:
            resposta = self.session.get(url, timeout=15)
            resposta.raise_for_status()
            dados = resposta.json()
        except requests.exceptions.RequestException:
            logger.exception("Falha ao consultar série SGS %d", codigo_serie)
            return []
        except ValueError:
            logger.exception("Resposta inválida (não é JSON) para série SGS %d", codigo_serie)
            return []

        agora = datetime.now(timezone.utc).isoformat()
        try:
            return [
                IndicadorMacroeconomico(
                    indicador=nome,
                    codigo_serie=codigo_serie,
                    data_referencia=ponto["data"],
                    valor=float(ponto["valor"]),
                    coletado_em=agora,
                )
                for ponto in dados
            ]
        except (KeyError, ValueError) as exc:
            logger.warning("Série %d ignorada por erro de parsing: %s", codigo_serie, exc)
            return []

    def coletar_todos(self, indicadores: dict[str, int], ultimos_n: int = 1) -> list[IndicadorMacroeconomico]:
        resultados: list[IndicadorMacroeconomico] = []
        for nome, codigo in indicadores.items():
            resultados.extend(self.coletar_indicador(nome, codigo, ultimos_n))
            time.sleep(0.3)  # pequena pausa entre chamadas por educação com a API pública
        return resultados


# --- Orquestrador -------------------------------------------------------------

class ColetorMercadoFinanceiro:
    """Orquestra a coleta concorrente das três fontes e a exportação dos resultados."""

    def __init__(
        self,
        tickers: set[str] | None = None,
        pares_moeda: list[str] | None = None,
        indicadores_bcb: dict[str, int] | None = None,
    ):
        self.session = criar_sessao_resiliente()
        self.tickers = tickers
        self.pares_moeda = pares_moeda or list(MOEDAS_PADRAO)
        self.indicadores_bcb = indicadores_bcb or dict(INDICADORES_BCB_PADRAO)

        self.fundamentus = FundamentusScraper(self.session)
        self.awesome_api = AwesomeApiClient(self.session)
        self.bcb = BancoCentralClient(self.session)

    def coletar_tudo(self) -> dict[str, list[Any]]:
        """Dispara as três coletas em paralelo (são chamadas de rede independentes entre si)."""
        inicio = time.monotonic()
        resultado: dict[str, list[Any]] = {"acoes": [], "moedas": [], "indicadores": []}

        with ThreadPoolExecutor(max_workers=3, thread_name_prefix="coleta") as executor:
            futuros = {
                executor.submit(self.fundamentus.coletar, self.tickers): "acoes",
                executor.submit(self.awesome_api.coletar, self.pares_moeda): "moedas",
                executor.submit(self.bcb.coletar_todos, self.indicadores_bcb): "indicadores",
            }
            for futuro in as_completed(futuros):
                chave = futuros[futuro]
                try:
                    resultado[chave] = futuro.result()
                except Exception:
                    logger.exception("Falha inesperada ao coletar '%s'", chave)

        duracao = time.monotonic() - inicio
        logger.info(
            "Coleta concluída em %.2fs: %d ações, %d cotações, %d indicadores macro",
            duracao, len(resultado["acoes"]), len(resultado["moedas"]), len(resultado["indicadores"]),
        )
        return resultado

    def salvar_csv(self, resultado: dict[str, list[Any]], pasta_saida: str) -> None:
        Path(pasta_saida).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

        arquivos = {
            "acoes": (resultado["acoes"], f"acoes_fundamentus_{timestamp}.csv"),
            "moedas": (resultado["moedas"], f"cotacoes_moedas_{timestamp}.csv"),
            "indicadores": (resultado["indicadores"], f"indicadores_bcb_{timestamp}.csv"),
        }

        for chave, (linhas, nome_arquivo) in arquivos.items():
            if not linhas:
                logger.warning("Nenhum dado em '%s'; CSV não gerado", chave)
                continue
            caminho = Path(pasta_saida) / nome_arquivo
            with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
                writer = csv.DictWriter(arquivo, fieldnames=list(asdict(linhas[0]).keys()))
                writer.writeheader()
                writer.writerows(asdict(item) for item in linhas)
            logger.info("Arquivo salvo: %s (%d linhas)", caminho, len(linhas))

    def salvar_json(self, resultado: dict[str, list[Any]], pasta_saida: str) -> str:
        Path(pasta_saida).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        caminho = Path(pasta_saida) / f"snapshot_mercado_{timestamp}.json"

        payload = {
            "gerado_em": datetime.now(timezone.utc).isoformat(),
            "acoes": [asdict(a) for a in resultado["acoes"]],
            "moedas": [asdict(m) for m in resultado["moedas"]],
            "indicadores": [asdict(i) for i in resultado["indicadores"]],
        }
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(payload, arquivo, ensure_ascii=False, indent=2)

        logger.info("Snapshot JSON salvo: %s", caminho)
        return str(caminho)


# --- CLI / Execução Local -----------------------------------------------------

def parse_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Coleta dados de mercado financeiro: fundamentos de ações da B3 (scraping), "
            "câmbio/cripto e indicadores macroeconômicos do Banco Central (APIs públicas)."
        ),
    )
    parser.add_argument(
        "--tickers", type=str, default="",
        help="Tickers separados por vírgula (ex: PETR4,VALE3,ITUB4). Sem isso, usa as ações mais líquidas.",
    )
    parser.add_argument(
        "--top", type=int, default=25,
        help="Quantas ações mais líquidas manter quando --tickers não é informado (padrão: 25).",
    )
    parser.add_argument(
        "--moedas", type=str, default=",".join(MOEDAS_PADRAO),
        help="Pares de moeda/cripto separados por vírgula, no formato da AwesomeAPI (ex: USD-BRL,BTC-BRL).",
    )
    parser.add_argument(
        "--saida", type=str, default="dados_mercado",
        help="Pasta onde os arquivos de saída serão salvos (padrão: ./dados_mercado).",
    )
    parser.add_argument(
        "--formato", choices=("csv", "json", "ambos"), default="ambos",
        help="Formato de exportação dos dados coletados (padrão: ambos).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_argumentos()
    tickers = {t.strip().upper() for t in args.tickers.split(",") if t.strip()} or None
    pares_moeda = [p.strip().upper() for p in args.moedas.split(",") if p.strip()]

    coletor = ColetorMercadoFinanceiro(tickers=tickers, pares_moeda=pares_moeda)
    resultado = coletor.coletar_tudo()

    # Sem tickers específicos, a tabela inteira da B3 (~1000 papéis) viria no resultado;
    # mantemos só as mais líquidas para uma amostra útil e um arquivo de saída enxuto.
    if not tickers and resultado["acoes"]:
        resultado["acoes"] = sorted(resultado["acoes"], key=lambda a: a.liq_2meses, reverse=True)[: args.top]
        logger.info("Sem filtro de tickers: mantidas as %d ações mais líquidas", len(resultado["acoes"]))

    if args.formato in ("csv", "ambos"):
        coletor.salvar_csv(resultado, args.saida)
    if args.formato in ("json", "ambos"):
        coletor.salvar_json(resultado, args.saida)

    print("\nResumo da coleta:")
    print(f"  Ações fundamentalistas  : {len(resultado['acoes'])}")
    print(f"  Cotações de moeda/cripto: {len(resultado['moedas'])}")
    print(f"  Indicadores do BCB      : {len(resultado['indicadores'])}")


if __name__ == "__main__":
    main()
