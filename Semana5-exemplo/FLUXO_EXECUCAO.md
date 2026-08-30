# Fluxo completo de execução

Pipeline: `api` (gera vendas fake) -> `scrapper` (coleta e salva em CSV) -> `etl` (carrega em esquema estrela no Postgres ou BigQuery).

```
api (FastAPI, dados em memória)
   |  GET /vendas ou POST /vendas/gerar
   v
scrapper (salva CSV por trimestre)
   |  scrapper/dados_vendas/AAAA-T#/*.csv
   |  scrapper/dados_vendas/dimensoes/*.csv
   v
etl (extract -> transform -> load)
   |
   +--> Postgres local  (etl/main.py)
   +--> BigQuery cloud  (etl/main_bigquery.py)
```

## 1. Subir a API

```
pip install -r api/requirements.txt
uvicorn api.main:app --reload
```

No startup ela semeia clientes, categorias, marcas, produtos e lojas. Cada chamada a `POST /vendas/gerar` acrescenta um lote de 100 pedidos (com itens) ao banco em memória. `GET /vendas` devolve tudo que já foi gerado até agora.

## 2. Rodar o scrapper

```
pip install -r scrapper/requirements.txt

# API local (http://127.0.0.1:8000)
python -m scrapper.main --ambiente local --gerar-lote

# API na nuvem (defina a URL antes)
API_URL_CLOUD=https://minha-api.com python -m scrapper.main --ambiente cloud --gerar-lote
```

`--gerar-lote` pede um novo lote de 100 vendas antes de coletar; sem a flag ele só lê o que a API já tem acumulado.

Resultado gravado em `scrapper/dados_vendas/`:
- `dimensoes/clientes.csv`, `categorias.csv`, `marcas.csv`, `produtos.csv`, `lojas.csv` (sobrescritos a cada run)
- `AAAA-T#/pedidos.csv` e `AAAA-T#/itens_pedido.csv` (uma pasta por trimestre, conforme `data_pedido`)

## 3. Rodar o ETL

O ETL lê todos os CSVs do scrapper (`etl/extract.py`), monta o esquema estrela (`etl/transform.py`) e carrega no destino escolhido.

### Destino Postgres (local)

```
pip install -r etl/requirements.txt
export PGHOST=localhost PGDATABASE=vendas_dw PGUSER=postgres PGPASSWORD=postgres
python -m etl.main
```

Cria as tabelas (`sql/postgres_create.sql`, se não existirem) e faz upsert em `dim_cliente`, `dim_produto`, `dim_loja`, `dim_tempo`, `fato_vendas`.

### Destino BigQuery (cloud)

```
pip install -r etl/requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS=/caminho/para/credenciais.json
export BQ_PROJECT=meu-projeto BQ_DATASET=meu_dataset
python -m etl.main_bigquery
```

Recria as tabelas (`sql/bigquery_create.sql`, com `seu_projeto.seu_dataset` substituído pelo projeto/dataset reais) e recarrega `Dim_Cliente`, `Dim_Produto`, `Dim_Loja`, `Dim_Tempo`, `Fato_Vendas` por completo (`WRITE_TRUNCATE`).

## Esquema estrela gerado

- **Dim_Cliente**: id, nome, segmento (tipo de cliente)
- **Dim_Produto**: id, nome, categoria e marca já desnormalizados
- **Dim_Loja**: id, nome, cidade, estado
- **Dim_Tempo**: uma linha por data (`AAAAMMDD`), com ano/mês/trimestre
- **Fato_Vendas**: grão por item de pedido — quantidade, preço unitário praticado e valor total, ligado às 4 dimensões acima

## Rodada completa, do zero

```
uvicorn api.main:app &
python -m scrapper.main --ambiente local --gerar-lote
python -m etl.main            # Postgres
python -m etl.main_bigquery   # ou BigQuery
```
