# Versão SQLAlchemy (extração continua sendo leitura simples de CSV)
import csv
import glob
import os

from config.configuracao import PASTA_DADOS

def extrair_acoes(pasta_base: str = PASTA_DADOS) -> list[dict]:
    linhas: list[dict] = []
    padrao = os.path.join(pasta_base, "acoes_fundamentus_*.csv")
    for caminho in sorted(glob.glob(padrao)):
        with open(caminho, newline="", encoding="utf-8") as arquivo:
            linhas.extend(csv.DictReader(arquivo))
    return linhas
