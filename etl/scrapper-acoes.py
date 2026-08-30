# Scrapper Web para gerar uma base de dados em CSV
# NÃO CAI NO MINI PROJETO
import argparse
import csv
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Classe voltada a transporte de dados
# usada para ler o dados da API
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

def criar_session_resiliente() -> requests.Session:
    session = requests.Session()

    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    })

    # retentativas de chamada do HTTP
    retries = Retry(
        total = 4,
         backoff_factor = 2,
         status_forcelist = [429, 500, 502, 503, 504],
         raise_on_status = False  
    )

    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

def mapeamento_numeros_br(texto_numero: str) -> float:
    # return float(texto_numero) pode dar erro
    if not texto_numero:
        return 0.0
    limpo = texto_numero.strip().replace("%", "").replace(".", "").replace(",", ".")
    if limpo in ("", "-"):
        return 0.0
    try:
        return float(limpo)
    except ValueError:
        return 0.0
    
def classificar_valuation(pl: float, pvp: float) -> str:
    if pl <= 0 or pvp <= 0: 
        return "Indicador indisponível/negativo"
    if pl < 10 and pvp < 1.5:
        return "Possível pechincha"
    if pl > 25 or pvp > 4:
        return "Valuation esticado"
    return "Neutro"



class FundamentusScraper:

    # CONSTANTES
    URL = "https://www.fundamentus.com.br/resultado.php"

    # Ordem das colunas exatamente como aparecem na tabela #resultado do site
    COLUNAS = (
        "papel", "cotacao", "pl", "pvp", "psr", "div_yield", "p_ativo",
        "p_cap_giro", "p_ebit", "p_ativ_circ_liq", "ev_ebit", "ev_ebitda",
        "mrg_bruta", "mrg_ebit", "mrg_liq", "liq_corr", "roic", "roe",
        "liq_2meses", "patrim_liq", "div_liq_patrim", "cresc_rec_5a",
    )

    def __init__(self, session: requests.Session):
        self.session = session # Cria um atributo session dentro da classe

    # método de coletar dados
    def coletar(self, tickers: set[str] | None = None) -> list[AcaoFundamentalista]:
        logger.info("Coletando indicadores fundamentalistas em %s", self.URL)
        try:
            resposta = self.session.get(self.URL, timeout=20) # busca dados na URL e espera 20 segundos no maximo para receber retorno
            resposta.raise_for_status() # valida se é um erro ou não
        except requests.exceptions.RequestException as e:
            logger.exception("Falha ao acessar Fundamentus, erro:" + e)
            return []

        resposta.encoding = "iso-8859-1" # o site não declara utf-8 corretamente no cabeçalho

        soup = BeautifulSoup(resposta.text, "html.parser") # faz parse de html para texto
        tabela = soup.find("table", id="resultado")
        if tabela is None or tabela.find("tbody") is None:
            logger.error("Tabela de resultados não encontrada; o layout do site pode ter mudado")
            return []

        agora = datetime.now(timezone.utc).isoformat() # Timestamp, é o momento de uma operação

        acoes: list[AcaoFundamentalista] = []

        for linha in tabela.find("tbody").find_all("tr"):
            celulas = [c.get_text(strip=True) for c in linha.find_all("td")] # busca todo o texto dentro de td
            if len(celulas) != len(self.COLUNAS):
                continue

            bruto = dict(zip(self.COLUNAS, celulas))
            if tickers and bruto["papel"] not in tickers:
                continue

            try:
                pl = mapeamento_numeros_br(bruto["pl"])
                pvp = mapeamento_numeros_br(bruto["pvp"])
                acoes.append(AcaoFundamentalista(
                    papel=bruto["papel"],
                    cotacao=mapeamento_numeros_br(bruto["cotacao"]),
                    pl=pl,
                    pvp=pvp,
                    div_yield=mapeamento_numeros_br(bruto["div_yield"]),
                    roic=mapeamento_numeros_br(bruto["roic"]),
                    roe=mapeamento_numeros_br(bruto["roe"]),
                    liq_2meses=mapeamento_numeros_br(bruto["liq_2meses"]),
                    patrim_liq=mapeamento_numeros_br(bruto["patrim_liq"]),
                    cresc_rec_5a=mapeamento_numeros_br(bruto["cresc_rec_5a"]),
                    classificacao_valuation=classificar_valuation(pl, pvp),
                    coletado_em=agora # Coloca um momento de execução no registro
                ))
            except (ValueError, KeyError) as exc:
                logger.warning("Ação %s ignorada por erro de parsing: %s", bruto.get("papel", "?"), exc)

        logger.info("Coletadas %d ações na Fundamentus", len(acoes))
        return acoes # gerou uma lista de ações


    def salvar_csv(self, acoes: list[AcaoFundamentalista], pasta_saida: str) -> str | None:
        if not acoes:
            logger.warning("Nenhuma ação coletada; CSV não gerado")
            return None
        Path(pasta_saida).mkdir(parents=True, exist_ok=True) # criar pasta

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") # ano/mes/diaTHora:Minuto:Segundo

        # cada raspagem/scrape é salva por data e hora de execução
        caminho = Path(pasta_saida) / f"acoes_fundamentus_{timestamp}.csv"
        with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
            writer = csv.DictWriter(arquivo, fieldnames=list(asdict(acoes[0]).keys()))
            writer.writeheader()
            writer.writerows(asdict(a) for a in acoes)
        logger.info("Arquivo salvo: %s (%d linhas)", caminho, len(acoes))
        return str(caminho)


def main() -> None:
    tickers = "PETR4, VALE3, ITUB4, BBDC4, BBAS3, ABEV3, WEGE3, B3SA3, RENT3, MGLU3"

    session = criar_session_resiliente() # crio a comunicação http
    scraper = FundamentusScraper(session) # crio um objte de raspagem
    acoes = scraper.coletar(tickers) # cria um busca das ações

    diretorio_saida = "dados_acoes"
    scraper.salvar_csv(acoes, diretorio_saida) # salva dados em CSV
    print(f"\nResumo da coleta: {len(acoes)} ações salvas em '{diretorio_saida}'")


if __name__ == "__main__":
    main()
