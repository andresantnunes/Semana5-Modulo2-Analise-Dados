from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.database import db, resetar_db
from api.generators.categorias import gerar_categorias
from api.generators.marcas import gerar_marcas
from api.generators.clientes import gerar_clientes
from api.generators.lojas import gerar_lojas
from api.generators.produtos import gerar_produtos
from api.generators.vendas import gerar_lote_vendas


def seed_dados_base():
    gerar_categorias()
    gerar_marcas()
    gerar_clientes(50)
    gerar_lojas(10)
    gerar_produtos(80)


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_dados_base()
    yield


app = FastAPI(title="API de Vendas Fake", lifespan=lifespan)


@app.post("/vendas/gerar")
def gerar_vendas():
    gerar_lote_vendas()
    return db


@app.get("/vendas")
def listar_dados():
    return db


@app.post("/reset")
def resetar_dados():
    resetar_db()
    seed_dados_base()
    return {"mensagem": "dados reiniciados"}
