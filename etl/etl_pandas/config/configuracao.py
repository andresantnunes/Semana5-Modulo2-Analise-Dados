from sqlalchemy import create_engine
from sqlalchemy.engine import URL
import os

POSTGRES = {
    "host": os.environ.get("PGHOST", "localhost"),
    "port": os.environ.get("PGPORT", "5433"),
    "dbname": os.environ.get("PGDATABASE", "acoes_dw"),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "postgres"),
}

# Monta a URL do SQLAlchemy a partir do dicionário POSTGRES
# Para o projeto use o env
url_conexao = URL.create(
    drivername="postgresql+psycopg2",
    username=POSTGRES.get("user"),
    password=POSTGRES.get("password"),
    host=POSTGRES.get("host"),
    port=POSTGRES.get("port"),
    database=POSTGRES.get("dbname")
    or POSTGRES.get("database"),  # aceita tanto dbname quanto database
)

# Cria o Engine (deve ser criado uma única vez na aplicação)
engine = create_engine(url_conexao)

def criar_motor():
    return engine