# Semana 5 – Módulo 2 – Análise de Dados

Este repositório reúne os exemplos práticos da Semana 5: um scrapper que coleta
dados de ações na web e três versões diferentes de um pipeline de ETL/ELT que
carregam esses dados em um banco PostgreSQL.

Abaixo está a explicação de cada pasta e arquivo do projeto.

---

## `aula1/`
Scripts usados na primeira aula para explicar o que é um scrapper, em ordem
crescente de complexidade:

- **`exemplo-scrapper.py`** — versão mais simples, só para mostrar a ideia de
  baixar uma página e ler o HTML.
- **`exemplo-scrapper-dinamico.py`** — mostra como lidar com páginas que
  carregam conteúdo via JavaScript (conteúdo "dinâmico").
- **`exemplo-scrapper-complexo`** — junta as técnicas anteriores em um
  exemplo mais completo.

## `dados_acoes/`
Pasta onde ficam os arquivos CSV gerados pelo `etl/scrapper-acoes.py`. Cada
arquivo é uma "foto" (snapshot) dos dados de ações coletados em um momento —
por isso o nome tem a data/hora no final (ex.: `acoes_fundamentus_20260827T003609Z.csv`).
Esses CSVs são a fonte de dados usada pelos pipelines de ETL.

## `docker-compose.yml`
Sobe um banco **PostgreSQL** em um container Docker (porta `5433` para não
conflitar com um Postgres que já esteja instalado na máquina). É o banco que
os pipelines em `etl/` usam para gravar os dados. Para subir: `docker compose up -d`.

## `Exemplo-Proj-Org/`
Um **modelo de organização de projeto**, não é código funcional para rodar —
serve de referência de como estruturar pastas (dados, banco, gráficos,
serviços) e como escrever o `README` de um projeto de dados (objetivo, como
executar, documentação, melhorias futuras).

---

## `etl/`
Pasta com o scrapper de ações e três implementações diferentes do pipeline
que leva esses dados até o banco. As três fazem a mesma coisa no final, mas
usando abordagens diferentes — é proposital, para comparar as técnicas.

- **`scrapper-acoes.py`** — coleta dados fundamentalistas de ações
  (cotação, P/L, P/VP, dividend yield, ROIC, ROE etc.) direto da web e salva
  como CSV dentro de `dados_acoes/`. É o ponto de partida: sem rodar esse
  script antes, não existe CSV para os pipelines lerem.
- **`sql/criar_tabelas.sql`** — script SQL original de criação das tabelas
  (staging + modelo dimensional). Hoje esse mesmo script vive dentro de cada
  pasta de pipeline (`etl_pandas`, `etl_sql`, `etl_sql_alchemy`).

### `etl/etl_pandas/` — ETL "clássico" (transforma em Python)
Aqui a transformação dos dados acontece **em Python, com pandas**, antes de
gravar no banco (por isso é "ETL": Extract → Transform → Load).

- `config/configuracao.py` — configurações (pasta dos dados, credenciais do
  Postgres).
- `service/extract.py` — lê os CSVs de ações.
- `service/transform.py` — usa pandas para limpar/converter os dados e montar
  as tabelas do modelo dimensional (`dim_papel`, `dim_tempo`, `fato_acao`).
- `service/load.py` — grava os DataFrames já transformados no Postgres.
- `sql/criar_tabelas.sql` — cria as tabelas no banco.
- `base/` — um CSV de exemplo para testar sem precisar rodar o scrapper.
- `main-etl.py` — arquivo principal, roda o pipeline do início ao fim.

### `etl/etl_sql/` — ELT com SQL puro (transforma no banco, com `psycopg2`)
Aqui a ordem muda: os dados **crus** vão direto para uma tabela de staging no
banco, e é o **próprio banco (via SQL)** quem faz a transformação — por isso
é "ELT": Extract → Load → Transform. A conexão com o Postgres usa a
biblioteca `psycopg2` diretamente.

- `config/configuracao.py` — mesmas configurações de conexão.
- `service/extract.py` — lê os CSVs (igual ao `etl_pandas`).
- `service/load.py` — conecta no Postgres, cria o schema e insere os dados
  crus na tabela `stg_acoes` (staging).
- `service/transform.py` — executa o script SQL de transformação dentro do
  banco.
- `sql/create_tables.sql` — cria a staging e as tabelas do modelo dimensional.
- `sql/transform_acoes.sql` — o "T" do ELT: SQL que lê da staging, limpa/
  converte os tipos e preenche `dim_papel`, `dim_tempo` e `fato_acao`.
- `database/` — CSV de exemplo para testar.
- `main_sql.py` — arquivo principal do pipeline.

### `etl/etl_sql_alchemy/` — o mesmo ELT, mas usando SQLAlchemy
Pipeline **idêntico ao `etl_sql`** (mesma lógica, mesmas tabelas, mesmos
scripts SQL), só que reescrito usando **SQLAlchemy** no lugar do `psycopg2`
puro — mostrando outra forma de conectar e executar SQL em Python.

- `config/configuracao.py` — monta a URL de conexão que o SQLAlchemy usa
  (`postgresql+psycopg2://usuario:senha@host:porta/banco`).
- `service/extract.py` — lê os CSVs (igual às outras versões).
- `service/load.py` — usa `create_engine` do SQLAlchemy para criar o schema
  e inserir os dados crus na staging.
- `service/transform.py` — executa o SQL de transformação usando o
  SQLAlchemy.
- `sql/create_tables.sql` e `sql/transform_acoes.sql` — mesmos scripts do
  `etl_sql`.
- `database/` — CSV de exemplo para testar.
- `main_sql_alchemy.py` — arquivo principal do pipeline.

---

## `Semana5-exemplo/`
> ⚠️ Material **extra**, não explicado em aula. Fica aqui como referência
> para quem quiser estudar por conta própria — as descrições abaixo são só
> um resumo do que cada pasta parece conter, para servir de mapa inicial.

- **`api/`** — uma API (parece usar FastAPI, pelos arquivos `main.py`,
  `schemas.py`, `database.py`) que provavelmente expõe os dados coletados
  para serem consultados pela web.
- **`scrapper/`** — outras versões de scrapper (`scrapper-simples.py`,
  `scrapper-navegador.py`, `scrapper-mercado-financeiro.py`), incluindo um
  arquivo `DIFERENCAS.md` que já explica as diferenças entre elas.
- **`etl/`** — outro exemplo de pipeline ETL (`extract.py`, `transform.py`,
  `load_postgres.py`, `main.py`), separado do pipeline principal da pasta
  `etl/` da raiz.
- **`dados_mercado/`** — dados de exemplo já coletados: ações, cotações de
  moedas e indicadores do Banco Central (BCB), em CSV e um "snapshot" em
  JSON.
- **`sql/`** — scripts de criação de tabelas para **PostgreSQL** e para
  **BigQuery** (mostra a mesma modelagem em dois bancos diferentes).
- **`docker-compose.yml`** e **`requirements.txt`** — sobem o ambiente
  (banco) e instalam as dependências desse exemplo específico.
- **`vendas_estrela.db`** — um banco SQLite de exemplo (nome sugere um
  modelo estrela de vendas).
- **`EXPLICACAO_TECNICA.md`** e **`FLUXO_EXECUCAO.md`** — documentação já
  pronta explicando a técnica e o fluxo de execução desse material extra.
- Notebooks (`.ipynb`):
  - `Aula_3_BigQuery_em_Producao.ipynb` — uso do BigQuery em produção.
  - `PySpark_Instalacao_Local_e_Cloud.ipynb` — como instalar e usar PySpark
    localmente e na nuvem.
  - `processamento_transformacao_dados.ipynb` — exemplos de processamento e
    transformação de dados.
- **`.venv/`** — ambiente virtual Python já criado para esse exemplo (não é
  código, pode ser ignorado/recriado).

---

## Como rodar (resumo)

1. Suba o banco: `docker compose up -d` (na raiz do projeto).
2. Gere os dados: `python etl/scrapper-acoes.py --tickers PETR4,VALE3,ITUB4`
   (cria os CSVs em `dados_acoes/`).
3. Rode um dos pipelines, de dentro da sua pasta:
   - `python etl/etl_pandas/main-etl.py`
   - `python etl/etl_sql/main_sql.py`
   - `python etl/etl_sql_alchemy/main_sql_alchemy.py`

Os três terminam no mesmo lugar: as tabelas `dim_papel`, `dim_tempo` e
`fato_acao` preenchidas no Postgres — a diferença é **onde** e **como** a
transformação dos dados acontece.
