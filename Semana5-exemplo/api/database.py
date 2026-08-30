# Banco de dados em memória: guarda tudo que já foi gerado

db = {
    "clientes": [],
    "categorias": [],
    "marcas": [],
    "produtos": [],
    "lojas": [],
    "pedidos": [],
    "itens_pedido": [],
}

contadores = {
    "id_cliente": 0,
    "id_categoria": 0,
    "id_marca": 0,
    "id_produto": 0,
    "id_loja": 0,
    "id_pedido": 0,
    "id_item_pedido": 0,
}


def proximo_id(chave: str) -> int:
    contadores[chave] += 1
    return contadores[chave]


def resetar_db():
    for lista in db.values():
        lista.clear()
    for chave in contadores:
        contadores[chave] = 0
