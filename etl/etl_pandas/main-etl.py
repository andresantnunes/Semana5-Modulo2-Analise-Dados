import os
# funções de cada módulo python
from service.extract import extrair_acoes
from service.load import carregar_dim_papel, carregar_dim_tempo, carregar_fato_acao, criar_schema
from service.transform import transformar_acoes, criar_dim_papel, criar_dim_tempo, criar_fato_acao
from config.configuracao import criar_motor
import logging

PASTA_SQL = os.path.join(
    os.path.dirname(__file__), "sql"
)

PASTA_ACOES = os.path.join(
    os.path.dirname(__file__), "base"
)
CAMINHO_SCHEMA = os.path.join(PASTA_SQL, "criar_tabelas.sql")

logging.basicConfig(
    level=logging.INFO, # Info, Warn, Error 
    format="%(asctime)s - %(levelname)s - %(message)s"
#   2026-08-24 21:40:50,102 - INFO - Requisitando URL: https://quotes.toscrape.com/
)

def executar() -> None:
    # --- Extract ---------------------------------------------------------
    bruto = extrair_acoes(PASTA_ACOES) # 
    if bruto.empty:
        logging.info(
            "Nenhum CSV encontrado em 'dados_acoes/'. Rode antes:\n"
            "  python scrapper_acoes.py --tickers PETR4,VALE3,ITUB4"
        )
        return

    # --- Transform (pandas, em memória, antes de qualquer carga) -----------
    tratado = transformar_acoes(bruto)
    logging.info("Dados tratados. \n%s", tratado)

    dim_papel = criar_dim_papel(tratado)
    logging.info("Dim papel. \n%s", dim_papel)

    dim_tempo = criar_dim_tempo(tratado)
    logging.info("Dim tempo. \n%s", dim_tempo)

    fato_acao = criar_fato_acao(tratado)
    logging.info("Fato acao. \n%s", fato_acao)

    conexao = criar_motor()
    try:
        criar_schema(conexao, CAMINHO_SCHEMA)

        # --- Load (dados já transformados, direto no modelo dimensional) ---
        carregar_dim_papel(conexao, dim_papel)
        carregar_dim_tempo(conexao, dim_tempo)
        carregar_fato_acao(conexao, fato_acao)

        logging.info(f"PostgreSQL atualizado: {len(fato_acao)} linhas de ações processadas (ETL)")
    finally:
        conexao.close()

# ponto inicial do código
if __name__ == "__main__":
    executar()



