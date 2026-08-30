import csv
import glob
import os

from scrapper.config import PASTA_DADOS


def ler_csv(caminho: str) -> list[dict]:
    if not os.path.exists(caminho):
        return []
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def extrair_dimensoes(pasta_base: str = PASTA_DADOS) -> dict:
    pasta = os.path.join(pasta_base, "dimensoes")
    return {
        "clientes": ler_csv(os.path.join(pasta, "clientes.csv")),
        "categorias": ler_csv(os.path.join(pasta, "categorias.csv")),
        "marcas": ler_csv(os.path.join(pasta, "marcas.csv")),
        "produtos": ler_csv(os.path.join(pasta, "produtos.csv")),
        "lojas": ler_csv(os.path.join(pasta, "lojas.csv")),
    }


def extrair_vendas(pasta_base: str = PASTA_DADOS) -> dict:
    pedidos = []
    itens_pedido = []
    for pasta_trimestre in sorted(glob.glob(os.path.join(pasta_base, "*-T*"))):
        pedidos.extend(ler_csv(os.path.join(pasta_trimestre, "pedidos.csv")))
        itens_pedido.extend(ler_csv(os.path.join(pasta_trimestre, "itens_pedido.csv")))
    return {"pedidos": pedidos, "itens_pedido": itens_pedido}
