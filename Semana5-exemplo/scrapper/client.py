import requests


def buscar_dados(url_base: str) -> dict:
    resposta = requests.get(f"{url_base}/vendas", timeout=30)
    resposta.raise_for_status()
    return resposta.json()


def gerar_novo_lote(url_base: str) -> dict:
    resposta = requests.post(f"{url_base}/vendas/gerar", timeout=30)
    resposta.raise_for_status()
    return resposta.json()
