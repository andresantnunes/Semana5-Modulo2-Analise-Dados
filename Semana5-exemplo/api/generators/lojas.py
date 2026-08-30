import random
from faker import Faker

from api.database import db, proximo_id

fake = Faker("pt_BR")

ESTADOS = ["SP", "RJ", "MG", "RS", "PR", "SC", "BA", "PE", "CE", "DF"]


def gerar_loja() -> dict:
    loja = {
        "id_loja": proximo_id("id_loja"),
        "nome_loja": f"Loja {fake.city()}",
        "cidade": fake.city(),
        "estado": random.choice(ESTADOS),
    }
    db["lojas"].append(loja)
    return loja


def gerar_lojas(quantidade: int) -> list[dict]:
    return [gerar_loja() for _ in range(quantidade)]
