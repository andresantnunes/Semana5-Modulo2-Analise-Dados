# Diferenças entre as abordagens de scraping

Comparação entre [`scrapper-simples.py`](scrapper-simples.py) (requests + BeautifulSoup) e
[`scrapper-navegador.py`](scrapper-navegador.py) (Playwright).

## 1. O que cada um faz

**`scrapper-simples.py`** — o "modo rápido"
- Pede o HTML da página com `requests` (baixa a página como um arquivo de texto).
- Lê esse texto com `BeautifulSoup`, procurando classes como `.quote`, `.text`, `.author`.
- Não abre navegador nenhum, não executa JavaScript.
- Site alvo: `quotes.toscrape.com/` (versão estática, sem JS).

**`scrapper-navegador.py`** — o "modo navegador"
- Usa **Playwright** para abrir um Chromium de verdade, invisível ("headless").
- Manda esse navegador navegar até a página, **esperar o JavaScript rodar**
  (`wait_until="networkidle"` e `wait_for_selector`) e só então lê os elementos.
- Site alvo: `quotes.toscrape.com/js/` — a versão do mesmo site que só mostra as
  citações depois que o JavaScript as insere na página.

## 2. Por que a diferença importa

Se `scrapper-simples.py` (requests) tentasse ler o site `/js/`, o HTML chegaria
**vazio** de citações, porque elas só existem depois que o JavaScript roda no
navegador — e o `requests` não executa JavaScript, só baixa o HTML original.

Por isso o `scrapper-navegador.py` precisa do Playwright: ele abre um navegador de
verdade, deixa o JS rodar, espera o conteúdo aparecer na tela e só aí coleta os
dados — como um usuário humano veria a página.

## 3. Tabela resumo

| | `scrapper-simples.py` (requests) | `scrapper-navegador.py` (Playwright) |
|---|---|---|
| O que faz | Baixa o HTML puro | Abre um navegador real e renderiza a página |
| Executa JavaScript? | Não | Sim |
| Velocidade / consumo | Leve e rápido | Mais pesado e lento (abre navegador) |
| Quando usar | Sites estáticos (HTML pronto) | Sites dinâmicos (SPA, conteúdo carregado via JS) |
| Tipo de espera | Bloqueante (`session.get` para tudo até a resposta) | Não-bloqueante (`async`/`await`) |

## 4. O que é o Playwright

Biblioteca de **automação de navegador**. Em vez de só baixar o HTML, ela:
- Abre um navegador real por trás dos panos (Chromium, Firefox ou WebKit),
  geralmente em modo headless (sem interface visível).
- Executa o JavaScript da página, então vê conteúdo carregado dinamicamente.
- Interage com a página como um humano: clica em botões, preenche formulários,
  rola a tela, espera um elemento aparecer.
- Consegue tirar screenshots, gerar PDFs, simular diferentes dispositivos.

## 5. Por que `scrapper-navegador.py` usa `async`/`await`

Controlar um navegador envolve ações que **levam tempo** (abrir página, esperar
JS carregar, ler elemento). Em vez de travar o programa parado esperando cada
uma, o `async` permite esperar de forma não-bloqueante.

- `async def scrape_dynamic_page(...)` — declara uma coroutine (função "pausável").
- `async with async_playwright() as p:` — abre o Playwright como contexto assíncrono.
- Cada `await` (`page.goto`, `wait_for_selector`, `inner_text`, `browser.close`...) —
  pausa naquele ponto até a ação terminar, sem travar o resto do programa.
- `asyncio.run(scrape_dynamic_page(target_url))` — como o bloco `if __name__ ==
  "__main__":` não é assíncrono, esse é o "motor de partida" que executa a
  coroutine e espera ela terminar.

### Por que `scrapper-simples.py` NÃO usa async

O `requests` é uma biblioteca **síncrona/bloqueante**: `session.get(url)` já
para o programa ali mesmo até a resposta chegar — não há "pausa cooperativa",
é uma espera simples e direta. Como não há navegador nem operações concorrentes
para gerenciar, não há motivo para usar `async`.
