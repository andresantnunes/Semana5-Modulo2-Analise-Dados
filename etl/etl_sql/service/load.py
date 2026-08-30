import psycopg2
from psycopg2.extras import execute_values

from config.configuracao import POSTGRES

COLUNAS_STG_ACOES = [
    "papel", "cotacao", "pl", "pvp", "div_yield", "roic", "roe",
    "liq_2meses", "patrim_liq", "cresc_rec_5a", "classificacao_valuation",
    "coletado_em",
]

def conectar():
    return psycopg2.connect(**POSTGRES)

# sql de criar tabelas
def criar_schema(conexao, caminho_sql: str) -> None:
    with open(caminho_sql, encoding="utf-8") as arquivo:
        script = arquivo.read()
    with conexao.cursor() as cursor:
        cursor.execute(script)
    conexao.commit()

# carrega dados no stage do banco de dados
# stage é um ponto intermediario de dados
def carregar_stg_acoes(conexao, linhas: list[dict]) -> None:
    # linhas são listas de dict, onde temos todos os valores do csv
    if not linhas:
        return
    valores = [[linha[c] for c in COLUNAS_STG_ACOES] for linha in linhas]
    sql = (
        f"INSERT INTO stg_acoes ({', '.join(COLUNAS_STG_ACOES)}) VALUES %s "
        "ON CONFLICT (papel, coletado_em) DO NOTHING"
    )
    with conexao.cursor() as cursor:
        execute_values(cursor, sql, valores)
    conexao.commit()