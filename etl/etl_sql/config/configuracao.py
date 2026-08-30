import os

PASTA_DADOS = os.environ.get("PASTA_DADOS_ACOES", "database")

POSTGRES = {
    "host": os.environ.get("PGHOST", "localhost"),
    "port": os.environ.get("PGPORT", "5433"),
    "dbname": os.environ.get("PGDATABASE", "acoes_dw"),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "postgres"),
}
