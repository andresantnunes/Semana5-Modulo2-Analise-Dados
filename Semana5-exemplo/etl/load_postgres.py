import psycopg2
from psycopg2.extras import execute_values

from etl.config import POSTGRES


def conectar():
    return psycopg2.connect(**POSTGRES)


def criar_schema(conexao, caminho_sql: str) -> None:
    with open(caminho_sql, encoding="utf-8") as arquivo:
        script = arquivo.read()
    with conexao.cursor() as cursor:
        cursor.execute(script)
    conexao.commit()


def _upsert(conexao, tabela: str, colunas: list[str], chave: str, linhas: list[dict]) -> None:
    if not linhas:
        return
    valores = [[linha[c] for c in colunas] for linha in linhas]
    atualizacoes = ", ".join(f"{c} = EXCLUDED.{c}" for c in colunas if c != chave)
    sql = (
        f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES %s "
        f"ON CONFLICT ({chave}) DO UPDATE SET {atualizacoes}"
    )
    with conexao.cursor() as cursor:
        execute_values(cursor, sql, valores)
    conexao.commit()


def carregar_dim_cliente(conexao, linhas: list[dict]) -> None:
    _upsert(conexao, "dim_cliente", ["id_cliente", "nome", "segmento"], "id_cliente", linhas)


def carregar_dim_produto(conexao, linhas: list[dict]) -> None:
    _upsert(conexao, "dim_produto", ["id_produto", "nome", "categoria", "marca"], "id_produto", linhas)


def carregar_dim_loja(conexao, linhas: list[dict]) -> None:
    _upsert(conexao, "dim_loja", ["id_loja", "nome", "cidade", "estado"], "id_loja", linhas)


def carregar_dim_tempo(conexao, linhas: list[dict]) -> None:
    _upsert(conexao, "dim_tempo", ["id_data", "data", "ano", "mes", "trimestre"], "id_data", linhas)


def carregar_fato_vendas(conexao, linhas: list[dict]) -> None:
    colunas = ["id_venda", "id_cliente", "id_produto", "id_loja", "id_data", "quantidade", "preco_unitario", "valor_total"]
    _upsert(conexao, "fato_vendas", colunas, "id_venda", linhas)
