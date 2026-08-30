import os

from scrapper.config import PASTA_DADOS

POSTGRES = {
    "host": os.environ.get("PGHOST", "localhost"),
    "port": os.environ.get("PGPORT", "5432"),
    "dbname": os.environ.get("PGDATABASE", "vendas_dw"),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "postgres"),
}

BIGQUERY = {
    "projeto": os.environ.get("BQ_PROJECT", "seu_projeto"),
    "dataset": os.environ.get("BQ_DATASET", "seu_dataset"),
}
