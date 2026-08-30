import os

from service.extract import extrair_acoes
from service.load import carregar_stg_acoes, conectar, criar_schema
from service.transform import transformar_acoes

PASTA_SQL = os.path.join(os.path.dirname(__file__), "sql")
CAMINHO_SCHEMA = os.path.join(PASTA_SQL, "create_tables.sql")
CAMINHO_TRANSFORM = os.path.join(PASTA_SQL, "transform_acoes.sql")


def executar() -> None:
    # --- Extract ---------------------------------------------------------
    acoes = extrair_acoes()
    if not acoes:
        print(
            "Nenhum CSV encontrado em 'dados_acoes/'. Rode antes:\n"
            "  python scrapper_acoes.py --tickers PETR4,VALE3,ITUB4"
        )
        return

    conexao = conectar()
    try:
        criar_schema(conexao, CAMINHO_SCHEMA)

        # --- Load (dados crus, sem transformação) -------------------------
        # coloca dados crus no SQL
        carregar_stg_acoes(conexao, acoes)

        # --- Transform (dentro do banco, via SQL) --------------------------
        transformar_acoes(conexao, CAMINHO_TRANSFORM)

        print(f"PostgreSQL atualizado: {len(acoes)} linhas de ações processadas (ELT)")
    finally:
        conexao.close()

# ponto inicial do código
if __name__ == "__main__":
    executar()



