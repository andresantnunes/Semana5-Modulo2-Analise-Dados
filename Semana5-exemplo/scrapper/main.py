import argparse

from scrapper.config import obter_url_base, PASTA_DADOS
from scrapper.client import buscar_dados, gerar_novo_lote
from scrapper.storage import salvar_dimensoes, salvar_vendas_por_trimestre


def executar(ambiente: str, gerar_lote: bool) -> None:
    url_base = obter_url_base(ambiente)
    print(f"Coletando dados de: {url_base}")

    if gerar_lote:
        dados = gerar_novo_lote(url_base)
    else:
        dados = buscar_dados(url_base)

    salvar_dimensoes(dados, PASTA_DADOS)
    salvar_vendas_por_trimestre(dados, PASTA_DADOS)

    print(f"Dados salvos em: {PASTA_DADOS}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrapper da API de vendas")
    parser.add_argument("--ambiente", choices=["local", "cloud"], default="local")
    parser.add_argument("--gerar-lote", action="store_true", help="pede um novo lote de 100 vendas antes de coletar")
    args = parser.parse_args()

    executar(args.ambiente, args.gerar_lote)
