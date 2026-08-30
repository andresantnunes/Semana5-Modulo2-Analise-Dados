import asyncio
import logging
from typing import Dict, List
from playwright.async_api import async_playwright

logging.basicConfig(level=logging.INFO)

async def scrape_dynamic_page(url: str) -> List[Dict[str, str]]:
    """Abre um navegador headless, espera o JavaScript renderizar o DOM e extrai os dados."""
    data = []
    
    async with async_playwright() as p:
        # Lança o navegador Chromium em modo headless (sem interface gráfica)
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()
        
        logging.info(f"Navegando para: {url}")
        await page.goto(url, wait_until="networkidle")  # Espera a rede ficar ociosa
        
        # Espera o seletor dinâmico carregar na tela
        await page.wait_for_selector(".quote", timeout=10000)
        
        # Seleciona os elementos renderizados
        elements = await page.query_selector_all(".quote")
        for el in elements:
            texto_el = await el.query_selector(".text")
            autor_el = await el.query_selector(".author")
            
            texto = await texto_el.inner_text() if texto_el else None
            autor = await autor_el.inner_text() if autor_el else None
            
            data.append({"texto": texto, "autor": autor})
            
        await browser.close()
    return data

# --- Execução Local ---
if __name__ == "__main__":
    target_url = "https://quotes.toscrape.com/js/"  # Versão renderizada via JS
    results = asyncio.run(scrape_dynamic_page(target_url))
    logging.info(f"Dados dinâmicos coletados: {len(results)}")
    print(results[:2])