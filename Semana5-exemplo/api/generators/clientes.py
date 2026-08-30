import random
from faker import Faker

from api.database import db, proximo_id

fake = Faker("pt_BR")

TIPOS_CLIENTE = ["Pessoa Física", "Pessoa Jurídica"]


def gerar_cliente() -> dict:
    tipo = random.choice(TIPOS_CLIENTE)
    documento = fake.cpf() if tipo == "Pessoa Física" else fake.cnpj()
    cliente = {
        "id_cliente": proximo_id("id_cliente"),
        "nome_cliente": fake.name() if tipo == "Pessoa Física" else fake.company(),
        "documento": documento,
        "tipo_cliente": tipo,
        "email": fake.email(),
    }
    db["clientes"].append(cliente)
    return cliente


def gerar_clientes(quantidade: int) -> list[dict]:
    return [gerar_cliente() for _ in range(quantidade)]
