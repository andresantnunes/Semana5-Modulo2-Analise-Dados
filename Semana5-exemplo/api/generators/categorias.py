from api.database import db, proximo_id

NOMES_CATEGORIAS = [
    "Eletrônicos", "Informática", "Eletrodomésticos", "Móveis",
    "Vestuário", "Calçados", "Esporte e Lazer", "Livros",
    "Beleza e Perfumaria", "Brinquedos",
]


def gerar_categorias() -> list[dict]:
    for nome in NOMES_CATEGORIAS:
        db["categorias"].append({
            "id_categoria": proximo_id("id_categoria"),
            "nome_categoria": nome,
        })
    return db["categorias"]
