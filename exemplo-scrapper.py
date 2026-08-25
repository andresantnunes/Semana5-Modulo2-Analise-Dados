import logging
import time
from typing import Dict, List, Optional
import requests # controla requisições de dados
from bs4 import BeautifulSoup # Le arquivos HTML
from requests.adapters import HTTPAdapter # Leitura via HTTP -> toda busca HTTP é uma requisição
from urllib3.util.retry import Retry # Retentar requesições

# Configuração de Logs
logging.basicConfig(
    level=logging.INFO, # Info, Warn, Error 
    format="%(asctime)s - %(levelname)s - %(message)s"
#   2026-08-24 21:40:50,102 - INFO - Requisitando URL: https://quotes.toscrape.com/
)

# Classe que encapsula as operações de Raspagem
class StaticScraper:
    def __init__(self, base_url: str):
        self.base_url = base_url # URL base
        self.session = self._construtor_conexao_http() # Estamos utilizando o Método para gerar a instancia da Session

    def _construtor_conexao_http(self) -> requests.Session:
        """Cria uma sessão com estratégias de retentativa para tratamento de falhas transientes."""
        session = requests.Session()
        
        # Define cabeçalhos padrão simulando um navegador real
        # Simula o pedido de um navegador que quer receber dados compatíveis com vários navegadores
        session.headers.update({ 
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        })
        
        # Configura retentativas para erros 429 (Too Many Requests) e 5xx (Server Error)
        retries = Retry(
            total=3, # Total de retentativas
            backoff_factor=2,  # Espera 2s, 4s, 8s...
            status_forcelist=[429, 500, 502, 503, 504], # Status HTTP que irão gerar Retentativa
            raise_on_status=False
        )
        adapter = HTTPAdapter(max_retries=retries) # Adpatador de Rede para conectar com a internet
        session.mount("http://", adapter) # sessão HTTP 
        session.mount("https://", adapter) # sessão HTTPS
        return session

    def ler_pagina_web(self, url: str) -> Optional[str]:
        """Obtém o conteúdo HTML bruto da página."""
        try:
            logging.info(f"Requisitando URL: {url}")
            response = self.session.get(url, timeout=10) # Session para tentar fazer uma busca, ela tem um timeout de 10 segundo
            response.raise_for_status() # Se a resposta foir um erro ele vai gerar uma Exception do tipo RequestException, ex: Status 400
            return response.text
        except requests.exceptions.RequestException as e:
            logging.error(f"Erro ao acessar {url}: {e}") # Quando tempso uma excepction geramos um log de erro
            return None

    def mapeia_produto(self, html: str) -> List[Dict[str, str]]:
        """Processa o HTML e extrai informações estruturadas."""
        soup = BeautifulSoup(html, "html.parser")
        products = [] # Lista de dicionários
        
        # Exemplo hipotético de estrutura HTML de um e-commerce
        # Usa um mapeamento manual
        # Podemos fazer o mesmo com o Pandas
        for item in soup.select(".product-card"):
            title = item.select_one(".product-title")
            price = item.select_one(".product-price")
            link = item.select_one("a")
            
            products.append({
                "titulo": title.get_text(strip=True) if title else None,
                "preco": price.get_text(strip=True) if price else None,
                "url": link["href"] if link and "href" in link.attrs else None
            })
            
        return products

# --- Execução Local ---
if __name__ == "__main__":
    url_alvo = "https://quotes.toscrape.com/"  # Site seguro para testes
    scraper = StaticScraper(base_url=url_alvo) # instancia de um Scrapper/Raspador
    # Instancias é a mesma coisa que um objeto
    
    conteudo_html = scraper.ler_pagina_web(url_alvo)
    if conteudo_html: # se o conteúdo não estiver vazio executa o if
        soup = BeautifulSoup(conteudo_html, "html.parser")
        quotes = [
            {
                "texto": q.select_one(".text").get_text(),
                "autor": q.select_one(".author").get_text()
            }
            for q in soup.select(".quote")
        ]
        logging.info(f"Extraídos {len(quotes)} registros com sucesso!")
        print(quotes[:2])