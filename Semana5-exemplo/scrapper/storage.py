import csv
import os
from datetime import datetime


def trimestre_da_data(data_iso: str) -> str:
    data = datetime.fromisoformat(data_iso)
    trimestre = (data.month - 1) // 3 + 1
    return f"{data.year}-T{trimestre}"


def salvar_csv(caminho: str, linhas: list[dict]) -> None:
    if not linhas:
        return
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys())
        escritor.writeheader()
        escritor.writerows(linhas)


def salvar_dimensoes(dados: dict, pasta_base: str) -> None:
    tabelas_dimensao = ["clientes", "categorias", "marcas", "produtos", "lojas"]
    for tabela in tabelas_dimensao:
        caminho = os.path.join(pasta_base, "dimensoes", f"{tabela}.csv")
        salvar_csv(caminho, dados[tabela])


def salvar_vendas_por_trimestre(dados: dict, pasta_base: str) -> None:
    trimestre_por_pedido = {
        pedido["id_pedido"]: trimestre_da_data(pedido["data_pedido"])
        for pedido in dados["pedidos"]
    }

    pedidos_por_trimestre: dict[str, list] = {}
    for pedido in dados["pedidos"]:
        trimestre = trimestre_por_pedido[pedido["id_pedido"]]
        pedidos_por_trimestre.setdefault(trimestre, []).append(pedido)

    itens_por_trimestre: dict[str, list] = {}
    for item in dados["itens_pedido"]:
        trimestre = trimestre_por_pedido.get(item["id_pedido"])
        if trimestre:
            itens_por_trimestre.setdefault(trimestre, []).append(item)

    for trimestre, pedidos in pedidos_por_trimestre.items():
        caminho = os.path.join(pasta_base, trimestre, "pedidos.csv")
        salvar_csv(caminho, pedidos)

    for trimestre, itens in itens_por_trimestre.items():
        caminho = os.path.join(pasta_base, trimestre, "itens_pedido.csv")
        salvar_csv(caminho, itens)
