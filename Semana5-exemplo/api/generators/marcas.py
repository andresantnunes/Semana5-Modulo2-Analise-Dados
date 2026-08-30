from api.database import db, proximo_id

NOMES_MARCAS = [
    "Samsung", "Apple", "LG", "Motorola", "Sony",
    "Nike", "Adidas", "Philips", "Electrolux", "Xiaomi",
]


def gerar_marcas() -> list[dict]:
    for nome in NOMES_MARCAS:
        db["marcas"].append({
            "id_marca": proximo_id("id_marca"),
            "nome_marca": nome,
        })
    return db["marcas"]
