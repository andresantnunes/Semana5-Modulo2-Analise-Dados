import os

from etl.extract import extrair_dimensoes, extrair_vendas
from etl.transform import (
    transformar_dim_cliente,
    transformar_dim_produto,
    transformar_dim_loja,
    transformar_dim_tempo,
    transformar_fato_vendas,
)
from etl.load_postgres import (
    conectar,
    criar_schema,
    carregar_dim_cliente,
    carregar_dim_produto,
    carregar_dim_loja,
    carregar_dim_tempo,
    carregar_fato_vendas,
)

CAMINHO_SQL = os.path.join(os.path.dirname(__file__), "..", "sql", "postgres_create.sql")


def executar() -> None:
    dimensoes = extrair_dimensoes()
    vendas = extrair_vendas()

    dim_cliente = transformar_dim_cliente(dimensoes["clientes"])
    dim_produto = transformar_dim_produto(dimensoes["produtos"], dimensoes["categorias"], dimensoes["marcas"])
    dim_loja = transformar_dim_loja(dimensoes["lojas"])
    dim_tempo = transformar_dim_tempo(vendas["pedidos"])
    fato_vendas = transformar_fato_vendas(vendas["pedidos"], vendas["itens_pedido"])

    conexao = conectar()
    try:
        criar_schema(conexao, CAMINHO_SQL)
        carregar_dim_cliente(conexao, dim_cliente)
        carregar_dim_produto(conexao, dim_produto)
        carregar_dim_loja(conexao, dim_loja)
        carregar_dim_tempo(conexao, dim_tempo)
        carregar_fato_vendas(conexao, fato_vendas)
        print(f"PostgreSQL: {len(fato_vendas)} vendas, {len(dim_cliente)} clientes, {len(dim_produto)} produtos")
    finally:
        conexao.close()


if __name__ == "__main__":
    executar()
