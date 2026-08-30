import random
from datetime import datetime, timedelta

from api.database import db, proximo_id

STATUS_PEDIDO = ["Concluído", "Pendente", "Cancelado", "Em Transporte"]

LOTE_VENDAS = 100


def gerar_pedido() -> dict:
    cliente = random.choice(db["clientes"])
    loja = random.choice(db["lojas"])
    data = datetime.now() - timedelta(days=random.randint(0, 365))
    pedido = {
        "id_pedido": proximo_id("id_pedido"),
        "id_cliente": cliente["id_cliente"],
        "id_loja": loja["id_loja"],
        "data_pedido": data.isoformat(),
        "status_pedido": random.choice(STATUS_PEDIDO),
    }
    db["pedidos"].append(pedido)
    gerar_itens_pedido(pedido["id_pedido"])
    return pedido


def gerar_itens_pedido(id_pedido: int) -> list[dict]:
    itens = []
    for _ in range(random.randint(1, 5)):
        produto = random.choice(db["produtos"])
        variacao = random.uniform(0.9, 1.1)
        item = {
            "id_item_pedido": proximo_id("id_item_pedido"),
            "id_pedido": id_pedido,
            "id_produto": produto["id_produto"],
            "quantidade": random.randint(1, 10),
            "preco_unitario_praticado": round(produto["preco_unitario_tabela"] * variacao, 2),
        }
        db["itens_pedido"].append(item)
        itens.append(item)
    return itens


def gerar_lote_vendas() -> list[dict]:
    return [gerar_pedido() for _ in range(LOTE_VENDAS)]
