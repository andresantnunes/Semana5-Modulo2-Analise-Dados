import random
from faker import Faker

from api.database import db, proximo_id

fake = Faker("pt_BR")


def gerar_produto() -> dict:
    categoria = random.choice(db["categorias"])
    marca = random.choice(db["marcas"])
    produto = {
        "id_produto": proximo_id("id_produto"),
        "nome_produto": f"{marca['nome_marca']} {fake.word().capitalize()}",
        "id_categoria": categoria["id_categoria"],
        "id_marca": marca["id_marca"],
        "preco_unitario_tabela": round(random.uniform(20, 5000), 2),
    }
    db["produtos"].append(produto)
    return produto


def gerar_produtos(quantidade: int) -> list[dict]:
    return [gerar_produto() for _ in range(quantidade)]
