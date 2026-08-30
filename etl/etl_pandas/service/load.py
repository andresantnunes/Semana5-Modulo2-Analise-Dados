import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

def criar_schema(criar_motor:create_engine, caminho_sql: str) -> any:
    with open(caminho_sql, encoding="utf-8") as arquivo:
        script = arquivo.read()
    
    # engine.begin() abre uma transação e faz o commit automaticamente ao final do bloco
    conexao = criar_motor.begin()
    conexao.execute(text(script))
    conexao.dispose

def _obter_registros(df: pd.DataFrame) -> list[dict]:
    return df.where(pd.notna(df), None).to_dict(orient='records')


def carregar_dim_papel(criar_motor:create_engine, dim_papel: pd.DataFrame) -> None:
    if dim_papel.empty:
        return

    # para usar dataframe em um insert sql podemos usar o nome das colunas do dataframe
    sql = text("""
        INSERT INTO dim_papel (papel, codigo_base, tipo_papel) 
        VALUES (:papel, :codigo_base, :tipo_papel)
        ON CONFLICT (papel) DO UPDATE SET 
        codigo_base = EXCLUDED.codigo_base, tipo_papel = EXCLUDED.tipo_papel
    """)
    
    with criar_motor.begin() as conexao:
        conexao.execute(sql, _obter_registros(dim_papel))


def carregar_dim_tempo(criar_motor, dim_tempo: pd.DataFrame) -> None:
    if dim_tempo.empty:
        return
        
    sql = text("""
        INSERT INTO dim_tempo (id_data, data, ano, mes, dia, trimestre) 
        VALUES (:id_data, :data, :ano, :mes, :dia, :trimestre)
        ON CONFLICT (id_data) DO NOTHING
    """)
    
    with criar_motor.begin() as conexao:
        conexao.execute(sql, _obter_registros(dim_tempo))


def carregar_fato_acao(criar_motor, fato_acao: pd.DataFrame) -> None:
    if fato_acao.empty:
        return
        
    colunas = list(fato_acao.columns)
    
    # Cria a string de binds: :coluna1, :coluna2, :coluna3...
    binds = ", ".join(f":{c}" for c in colunas)
    colunas_str = ", ".join(colunas)
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in colunas if c not in ("papel", "coletado_em"))

    sql = text(f"""
        INSERT INTO fato_acao ({colunas_str}) 
        VALUES ({binds})
        ON CONFLICT (papel, coletado_em) DO UPDATE SET 
        {updates}
    """)
    
    with criar_motor.begin() as conexao:
        conexao.execute(sql, _obter_registros(fato_acao))