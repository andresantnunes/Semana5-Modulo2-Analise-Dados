
import pandas as pd

# São as colunas da tabela fato
COLUNAS_NUMERICAS = [
    "cotacao", "pl", "pvp", "div_yield", "roic", "roe",
    "liq_2meses", "patrim_liq", "cresc_rec_5a",
]


# Sufixo numérico do ticker -> tipo de papel (3=ON, 4=PN, 5=PNA, 6=PNB, 11=UNIT).
SUFIXO_TIPO_PAPEL = {"3": "ON", "4": "PN", "5": "PNA", "6": "PNB", "11": "UNIT"}

def transformar_acoes(bruto: pd.DataFrame) -> pd.DataFrame:
    if bruto.empty:
       return bruto

    df = bruto.copy() # crio um novo objeto do Dataframe para não alterar o objeto original

    for coluna in COLUNAS_NUMERICAS:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    # adicionando momento de coleta dos dados
    df["coletado_em"] = pd.to_datetime(df["coletado_em"], utc=True)

    # remove duplicatas
    df = df.drop_duplicates(subset=["papel", "coletado_em"])

    # Chave composta de dados -> coluna derivada\
    # dim_papel
    df["codigo_base"] = df["papel"].astype(str) + "_" + df["coletado_em"].astype(str)
    sufixo = df["papel"].str.extract(r"(\d+)$")[0] # retorna o papel que termine com numero
    df["tipo_papel"] = sufixo.map(SUFIXO_TIPO_PAPEL).fillna("OUTRO")

    # dim_tempo
    df["id_data"] = df["coletado_em"].dt.strftime("%Y%m%d").astype(int)
    df["data"] = df["coletado_em"].dt.date
    df["ano"] = df["coletado_em"].dt.year
    df["mes"] = df["coletado_em"].dt.month
    df["dia"] = df["coletado_em"].dt.day
    df["trimestre"] = df["coletado_em"].dt.quarter

    return df

def criar_dim_papel(df: pd.DataFrame) -> pd.DataFrame:
    return ( # Cria um dataframe com apenas as colunas do dataframe original
             # Se houverem duplicatas, ele deleta
        df[["papel", "codigo_base", "tipo_papel"]]
        .drop_duplicates(subset=["papel"])
        .reset_index(drop=True)
    )


# papel data
# PE3   10/10/2010
# PE3   10/10/2010 - drop de valores repetidos
def criar_dim_tempo(df: pd.DataFrame) -> pd.DataFrame:
    print(df.head())

    return (
        df[["id_data", "data", "ano", "mes", "dia", "trimestre"]]
        .drop_duplicates(subset=["id_data"])
        .reset_index(drop=True) # criar um novo indice para o dataframe
    )


def criar_fato_acao(df: pd.DataFrame) -> pd.DataFrame:
    colunas = [
        "papel", "id_data", "coletado_em", "cotacao", "pl", "pvp",
        "div_yield", "roic", "roe", "liq_2meses", "patrim_liq",
        "cresc_rec_5a", "classificacao_valuation",
    ]
    return df[colunas].reset_index(drop=True)