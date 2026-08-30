import os

URL_LOCAL = "http://127.0.0.1:8000"
URL_CLOUD = os.environ.get("API_URL_CLOUD", "https://sua-api-na-nuvem.exemplo.com")

PASTA_DADOS = os.path.join(os.path.dirname(__file__), "dados_vendas")


def obter_url_base(ambiente: str) -> str:
    if ambiente == "cloud":
        return os.environ.get("API_URL_CLOUD", URL_CLOUD)
    return os.environ.get("API_URL_LOCAL", URL_LOCAL)
