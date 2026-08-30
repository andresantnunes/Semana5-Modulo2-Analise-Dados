from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config.configuracao import URL_BANCO

COLUNAS_STG_ACOES = [
    "papel", "cotacao", "pl", "pvp", "div_yield", "roic", "roe",
    "liq_2meses", "patrim_liq", "cresc_rec_5a", "classificacao_valuation",
    "coletado_em",
]

def conectar() -> Engine:
    return create_engine(URL_BANCO)

# sql de criar tabelas
def criar_schema(engine: Engine, caminho_sql: str) -> None:
    with open(caminho_sql, encoding="utf-8") as arquivo:
        script = arquivo.read()
    with engine.begin() as conexao:
        conexao.execute(text(script))

# carrega dados no stage do banco de dados
# stage é um ponto intermediario de dados
def carregar_stg_acoes(engine: Engine, linhas: list[dict]) -> None:
    # linhas são listas de dict, onde temos todos os valores do csv
    if not linhas:
        return
    parametros = [{coluna: linha[coluna] for coluna in COLUNAS_STG_ACOES} for linha in linhas]
    sql = text(
        f"INSERT INTO stg_acoes ({', '.join(COLUNAS_STG_ACOES)}) "
        f"VALUES ({', '.join(':' + c for c in COLUNAS_STG_ACOES)}) "
        "ON CONFLICT (papel, coletado_em) DO NOTHING"
    )
    with engine.begin() as conexao:
        conexao.execute(sql, parametros)
