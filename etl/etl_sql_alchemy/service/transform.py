from sqlalchemy import text
from sqlalchemy.engine import Engine

def transformar_acoes(engine: Engine, caminho_sql: str) -> None:
    with open(caminho_sql, encoding="utf-8") as arquivo: # Abre um arquivo de sql
        script = arquivo.read()
    with engine.begin() as conexao:
        conexao.execute(text(script)) # executa o SQL
