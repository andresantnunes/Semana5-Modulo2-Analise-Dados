import os

PASTA_DADOS = os.environ.get("PASTA_DADOS_ACOES", "database")

POSTGRES = {
    "host": os.environ.get("PGHOST", "localhost"),
    "port": os.environ.get("PGPORT", "5433"),
    "dbname": os.environ.get("PGDATABASE", "acoes_dw"),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "postgres"),
}

# URL de conexão no formato exigido pelo SQLAlchemy (dialect+driver://user:senha@host:porta/banco)
URL_BANCO = (
    f"postgresql+psycopg2://{POSTGRES['user']}:{POSTGRES['password']}"
    f"@{POSTGRES['host']}:{POSTGRES['port']}/{POSTGRES['dbname']}"
)
