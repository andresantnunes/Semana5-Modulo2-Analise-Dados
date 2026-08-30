# Versão pandas
import glob
import os
import pandas as pd


def extrair_acoes(pasta_base: str) -> pd.DataFrame:
    padrao = os.path.join(pasta_base, "acoes_fundamentus_*.csv")
    arquivos = sorted(glob.glob(padrao))

    if not arquivos:
        return pd.DataFrame()

                # 1 - Função                            2 - Loop, o resultado é uma lista de Dataframes
    lista_dfs = [pd.read_csv(caminho, encoding="utf-8") for caminho in arquivos]

    # for caminho in arquivos:
    #     pd.read_csv(caminho, encoding="utf-8")

    return pd.concat(lista_dfs, ignore_index=True) # retorno é a concatenação de todos os dataframes juntos