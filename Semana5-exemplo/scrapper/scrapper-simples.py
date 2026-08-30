import logging
import time
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configuração de Logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class StaticScraper:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = self._build_resilient_session()

    def _build_resilient_session(self) -> requests.Session:
        """Cria uma sessão com estratégias de retentativa para tratamento de falhas transientes."""
        session = requests.Session()
        
        # Define cabeçalhos padrão simulando um navegador real
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        })
        
        # Configura retentativas para erros 429 (Too Many Requests) e 5xx (Server Error)
        retries = Retry(
            total=3,
            backoff_factor=2,  # Espera 2s, 4s, 8s...
            status_forcelist=[429, 500, 502, 503, 504],
            raise_on_status=False
        )
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def fetch_page(self, url: str) -> Optional[str]:
        """Obtém o conteúdo HTML bruto da página."""
        try:
            logging.info(f"Requisitando URL: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logging.error(f"Erro ao acessar {url}: {e}")
            return None

    def parse_products(self, html: str) -> List[Dict[str, str]]:
        """Processa o HTML e extrai informações estruturadas."""
        soup = BeautifulSoup(html, "html.parser")
        products = []
        
        # Exemplo hipotético de estrutura HTML de um e-commerce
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
    scraper = StaticScraper(base_url=url_alvo)
    
    html_content = scraper.fetch_page(url_alvo)
    if html_content:
        soup = BeautifulSoup(html_content, "html.parser")
        quotes = [
            {
                "texto": q.select_one(".text").get_text(),
                "autor": q.select_one(".author").get_text()
            }
            for q in soup.select(".quote")
        ]
        logging.info(f"Extraídos {len(quotes)} registros com sucesso!")
        print(quotes[:2])