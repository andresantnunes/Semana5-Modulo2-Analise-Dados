# Aula: como o projeto funciona por dentro

Vamos percorrer o projeto como se fosse a primeira vez que você vê esse código. A ideia é entender **o que cada biblioteca faz**, **quais métodos usamos** e **por que** usamos cada um deles. O projeto tem três partes que conversam entre si:

```
api  --gera-->  scrapper  --salva CSV-->  etl  --carrega-->  banco de dados
```

---

## 1. Bibliotecas usadas — visão geral

| Biblioteca | Onde é usada | Para que serve |
|---|---|---|
| `fastapi` | `api/` | criar a API web (os "endereços" que respondem HTTP) |
| `faker` | `api/generators/` | inventar nomes, e-mails, CPFs, cidades falsas mas com "cara" de reais |
| `random` (stdlib) | `api/generators/` | sortear valores aleatórios (preço, quantidade, status...) |
| `datetime` (stdlib) | vários | trabalhar com datas e horários |
| `pydantic` | `api/schemas.py` | descrever o "formato" dos dados (BaseModel) |
| `requests` | `scrapper/client.py` | fazer chamadas HTTP para a API, como um navegador faria |
| `csv` (stdlib) | `scrapper/storage.py`, `etl/extract.py` | ler e escrever arquivos `.csv` |
| `argparse` (stdlib) | `scrapper/main.py` | ler opções digitadas no terminal (`--ambiente local`) |
| `glob` (stdlib) | `etl/extract.py` | encontrar arquivos/pastas que seguem um padrão de nome |
| `os` (stdlib) | vários | mexer em caminhos de arquivo e variáveis de ambiente |
| `psycopg2` | `etl/load_postgres.py` | conectar e enviar comandos SQL para o PostgreSQL |
| `google-cloud-bigquery` | `etl/load_bigquery.py` | conectar e enviar dados para o BigQuery (Google Cloud) |

"stdlib" quer dizer que a biblioteca já vem instalada junto com o Python — não precisa dar `pip install`.

---

## 2. A API (`api/`) — quem cria os dados

### `fastapi`

`FastAPI` é uma classe que representa "o site/servidor". Criamos um objeto dela:

```python
app = FastAPI(title="API de Vendas Fake")
```

Depois usamos **decoradores** (aquele `@algumacoisa` em cima de uma função) para dizer "quando alguém acessar essa URL, rode essa função":

- `@app.on_event("startup")` → roda a função **uma vez**, assim que o servidor liga. Usamos isso em [main.py](api/main.py) para já deixar clientes, produtos e lojas prontos antes de qualquer pedido chegar.
- `@app.get("/vendas")` → quando alguém faz um `GET` nesse endereço, devolve os dados. `GET` é o verbo HTTP usado para **buscar** informação, sem alterar nada.
- `@app.post("/vendas/gerar")` → quando alguém faz um `POST`, a função roda e **cria** coisas novas (nesse caso, 100 vendas). `POST` é o verbo usado quando a ação muda o estado do servidor.

A função só precisa devolver um dicionário Python (`return db`) — o FastAPI converte isso para JSON sozinho.

### `pydantic` — [schemas.py](api/schemas.py)

`BaseModel` é a classe-base para descrever "a forma" de um dado. Por exemplo:

```python
class Cliente(BaseModel):
    id_cliente: int
    nome_cliente: str
```

Isso é como preencher uma ficha: dizemos que todo `Cliente` tem um `id_cliente` (número inteiro) e um `nome_cliente` (texto). Isso serve de documentação e, se quiséssemos, o FastAPI poderia validar as respostas automaticamente contra esses modelos.

### `faker`

```python
fake = Faker("pt_BR")
fake.name()      # "Sra. Sara Silveira"
fake.cpf()       # "406.928.571-76"
fake.email()     # "eduardo14@example.org"
fake.city()      # "da Rosa do Amparo"
```

O `Faker("pt_BR")` cria um "gerador de dados falsos" configurado para o padrão brasileiro (nomes, CPF, CNPJ). Cada método (`.name()`, `.cpf()`, `.email()`...) sorteia um valor diferente a cada chamada — é assim que criamos 50 clientes diferentes sem escrever cada um à mão.

### `random` (biblioteca padrão do Python)

- `random.choice(lista)` → sorteia **um item** dentro de uma lista. Usamos para escolher um cliente, uma loja ou um status aleatório (`"Pendente"`, `"Concluído"`...).
- `random.randint(a, b)` → sorteia um **número inteiro** entre `a` e `b`, incluindo os dois extremos. Usamos para a quantidade de itens de um pedido.
- `random.uniform(a, b)` → sorteia um **número decimal** entre `a` e `b`. Usamos para o preço dos produtos.

### `datetime` (biblioteca padrão)

- `datetime.now()` → pega a data/hora atual da máquina.
- `timedelta(days=N)` → representa "N dias". `datetime.now() - timedelta(days=random.randint(0, 365))` significa: "pega hoje e volta um número aleatório de dias, entre 0 e 365" — é assim que criamos pedidos espalhados ao longo do último ano.
- `.isoformat()` → transforma uma data em texto no formato `"2026-01-15T10:30:00"`, que é o jeito padrão de guardar datas em JSON/CSV.

### Como os módulos se organizam

Cada arquivo dentro de [api/generators/](api/generators) cuida de **uma única tabela**:

- [clientes.py](api/generators/clientes.py), [categorias.py](api/generators/categorias.py), [marcas.py](api/generators/marcas.py), [produtos.py](api/generators/produtos.py), [lojas.py](api/generators/lojas.py) → criam os dados "fixos" (dimensões), uma vez, no startup.
- [vendas.py](api/generators/vendas.py) → cria os pedidos e os itens de pedido, em lotes de 100, cada vez que alguém chama `POST /vendas/gerar`.

O "banco de dados" em [database.py](api/database.py) é só um **dicionário Python guardado na memória** (`db = {"clientes": [], ...}`). Não é um banco de verdade — é uma simulação simples, que se perde quando o servidor reinicia. A função `proximo_id()` garante que cada novo registro ganhe um ID sequencial (1, 2, 3...), do mesmo jeito que um `PRIMARY KEY AUTO_INCREMENT` faria em um banco real.

---

## 3. O Scrapper (`scrapper/`) — quem busca e salva os dados

Um "scrapper" (ou "coletor") é um programa que **busca dados de outro lugar** — nesse caso, da nossa própria API — e os transforma em arquivos.

### `requests` — [client.py](scrapper/client.py)

```python
resposta = requests.get(f"{url_base}/vendas", timeout=30)
resposta.raise_for_status()
return resposta.json()
```

- `requests.get(url)` → faz uma chamada HTTP `GET`, exatamente como um navegador faz ao abrir uma página. `timeout=30` diz "se não responder em 30 segundos, desiste e dá erro" (evita ficar travado para sempre).
- `resposta.raise_for_status()` → se o servidor respondeu com erro (por exemplo, código 500), essa linha "levanta uma exceção" e para o programa ali, em vez de seguir com dados quebrados.
- `resposta.json()` → converte o texto JSON que veio na resposta em um dicionário Python, pronto para usar.

`requests.post(url)` funciona igual, mas usa o verbo `POST` — usamos para pedir um novo lote de vendas.

### `argparse` — [main.py](scrapper/main.py)

```python
parser = argparse.ArgumentParser(...)
parser.add_argument("--ambiente", choices=["local", "cloud"], default="local")
args = parser.parse_args()
```

Isso permite rodar `python -m scrapper.main --ambiente cloud` no terminal. O `argparse` lê o que foi digitado depois do nome do programa e transforma em um objeto (`args.ambiente`) que o código pode usar. `choices=[...]` já valida que só aceitamos "local" ou "cloud".

### `os` — [config.py](scrapper/config.py)

```python
os.environ.get("API_URL_CLOUD", URL_CLOUD)
```

`os.environ` é um dicionário com todas as **variáveis de ambiente** do sistema operacional (coisas configuradas fora do código, tipo senhas ou endereços). `.get(chave, padrão)` busca essa chave; se ela não existir, usa o valor padrão. É assim que trocamos a URL da API sem mexer no código — só definindo `API_URL_CLOUD` antes de rodar.

### `csv` e `os` — [storage.py](scrapper/storage.py)

```python
with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
    escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys())
    escritor.writeheader()
    escritor.writerows(linhas)
```

- `open(caminho, "w", ...)` → abre (ou cria) um arquivo para escrita. O `with` garante que o arquivo é fechado sozinho ao final, mesmo se der erro no meio.
- `csv.DictWriter(arquivo, fieldnames=...)` → prepara um "escritor" que sabe transformar dicionários Python em linhas de CSV, usando `fieldnames` (as chaves do dicionário) como cabeçalho.
- `.writeheader()` → escreve a primeira linha do CSV (os nomes das colunas).
- `.writerows(linhas)` → escreve uma linha para cada dicionário da lista.

- `os.makedirs(pasta, exist_ok=True)` → cria a pasta (e as pastas "pai" que faltarem) antes de salvar o arquivo. `exist_ok=True` evita erro caso a pasta já exista.

### A lógica de separar por trimestre

```python
def trimestre_da_data(data_iso: str) -> str:
    data = datetime.fromisoformat(data_iso)
    trimestre = (data.month - 1) // 3 + 1
    return f"{data.year}-T{trimestre}"
```

- `datetime.fromisoformat(texto)` → é o caminho inverso do `.isoformat()`: pega o texto (`"2026-01-15T10:30:00"`) e devolve um objeto `datetime` de verdade, com `.year`, `.month`, `.day` etc.
- A conta `(mes - 1) // 3 + 1` é um truque de matemática para transformar o mês (1 a 12) em trimestre (1 a 4): `//` é a **divisão inteira** (descarta a parte decimal). Janeiro/Fevereiro/Março → `(0,1,2)//3 = 0` → trimestre 1. Abril/Maio/Junho → trimestre 2. E assim por diante.

Depois disso, agrupamos os pedidos em um dicionário (`{"2026-T1": [pedido1, pedido2, ...]}`) e salvamos um CSV por trimestre.

---

## 4. O ETL (`etl/`) — quem organiza e carrega os dados no banco final

"ETL" significa **Extract, Transform, Load** (extrair, transformar, carregar) — o nome já descreve as três etapas, e cada uma virou um arquivo:

### Extract — [extract.py](etl/extract.py)

```python
def ler_csv(caminho: str) -> list[dict]:
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))
```

`csv.DictReader` faz o caminho inverso do `DictWriter`: lê um CSV e devolve cada linha já como um dicionário, usando o cabeçalho como chaves. `list(...)` transforma tudo em uma lista, para podermos usar (senão viria como um "leitor" que só serve uma vez).

```python
for pasta_trimestre in sorted(glob.glob(os.path.join(pasta_base, "*-T*"))):
```

- `glob.glob(padrão)` → procura, no sistema de arquivos, todos os caminhos que combinam com aquele padrão. `"*-T*"` significa "qualquer nome, seguido de `-T`, seguido de qualquer coisa" — pega `2025-T3`, `2026-T1`, etc.
- `sorted(...)` → ordena a lista (aqui, coloca os trimestres em ordem cronológica, já que o nome da pasta começa pelo ano).

### Transform — [transform.py](etl/transform.py)

Aqui não tem biblioteca nova, é Python "puro" — mas vale entender as ferramentas usadas:

```python
categoria_por_id = {int(c["id_categoria"]): c["nome_categoria"] for c in categorias}
```

Isso é uma **dict comprehension**: para cada `c` na lista `categorias`, cria uma entrada no dicionário onde a chave é o ID (convertido pra `int`, porque vem como texto do CSV) e o valor é o nome. Isso serve como uma espécie de "tabela de consulta rápida" (lookup table) — em vez de procurar a categoria de um produto percorrendo a lista inteira toda vez, a gente já monta um dicionário e consulta em O(1) (tempo constante).

```python
return [
    {"id_produto": int(p["id_produto"]), ...}
    for p in produtos
]
```

Isso é uma **list comprehension**: monta uma lista nova, aplicando a mesma transformação (o dicionário `{...}`) em cada `p` da lista `produtos`. É a forma "pythônica" de escrever um `for` que constrói uma lista, em uma linha só.

A função `transformar_fato_vendas` faz a parte mais importante: junta pedidos (que têm cliente, loja, data) com os itens do pedido (que têm produto, quantidade, preço), calculando `valor_total = quantidade * preco_unitario`. Isso é literalmente o trabalho de um `JOIN` em SQL, só que feito manualmente com dicionários Python.

### Load Postgres — [load_postgres.py](etl/load_postgres.py)

```python
def conectar():
    return psycopg2.connect(**POSTGRES)
```

- `psycopg2.connect(...)` → abre uma conexão de rede com o banco PostgreSQL, usando host, porta, usuário e senha. `**POSTGRES` "espalha" o dicionário `POSTGRES` como argumentos nomeados (`host=..., port=..., ...`).

```python
with conexao.cursor() as cursor:
    cursor.execute(script)
conexao.commit()
```

- `conexao.cursor()` → cria um "cursor", que é o objeto usado para **enviar comandos SQL** e ler resultados.
- `cursor.execute(sql)` → manda o comando SQL para o banco executar.
- `conexao.commit()` → confirma a transação. Até esse ponto, tudo o que foi feito fica "provisório"; o `commit()` é quem realmente grava de forma definitiva.

```python
execute_values(cursor, sql, valores)
```

`execute_values` (do `psycopg2.extras`) é um jeito rápido de inserir **várias linhas de uma vez só**, em vez de rodar um `INSERT` por linha (o que seria bem mais lento). Usamos junto com `ON CONFLICT (...) DO UPDATE` no SQL — isso é o chamado **upsert**: insere se o registro não existe, ou atualiza se já existir (comparando pelo ID).

### Load BigQuery — [load_bigquery.py](etl/load_bigquery.py)

```python
def conectar() -> bigquery.Client:
    return bigquery.Client(project=BIGQUERY["projeto"])
```

`bigquery.Client` é o objeto que representa "minha conexão autenticada com o Google Cloud". Ele usa, por trás dos panos, as credenciais apontadas pela variável de ambiente `GOOGLE_APPLICATION_CREDENTIALS`.

```python
config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
job = cliente.load_table_from_json(linhas, tabela_stg, job_config=config)
job.result()
```

- Como o BigQuery não tem `ON CONFLICT DO UPDATE` (esse comando é específico do Postgres), o upsert é feito em duas etapas:
  1. As linhas são carregadas inteiras (`WRITE_TRUNCATE`) numa **tabela de staging** temporária (`_stg_<nome>`), que existe só durante a carga.
  2. Um comando `MERGE` compara a staging com a tabela final pela chave de negócio (ex: `ID_Cliente`): quando a chave já existe, faz `UPDATE` dos atributos; quando não existe, faz `INSERT`. A tabela de staging é apagada no final.
- Isso é o mesmo padrão SCD tipo 1 do upsert do Postgres (`ON CONFLICT ... DO UPDATE`): a linha antiga é **sobrescrita**, sem manter histórico da versão anterior — só que aqui o "conflito" é resolvido via `MERGE` em vez de uma cláusula de insert.
- `load_table_from_json(linhas, tabela, ...)` → envia uma lista de dicionários Python para virar linhas em uma tabela do BigQuery.
- `job.result()` → o envio para o BigQuery é **assíncrono** (roda em segundo plano); `.result()` faz o programa **esperar** até o job terminar antes de seguir em frente.

```python
merge_sql = f"""
MERGE `{tabela_destino}` T
USING `{tabela_stg}` S
ON T.{chave} = S.{chave}
WHEN MATCHED THEN
  UPDATE SET {atualizacoes}
WHEN NOT MATCHED THEN
  INSERT ({colunas_str}) VALUES ({valores_str})
"""
cliente.query(merge_sql).result()
```

- `MERGE ... USING ... ON ...` → o "canivete suíço" do SQL para upsert: junta a tabela de destino (`T`) com a staging (`S`) pela chave e decide, linha a linha, se atualiza (`WHEN MATCHED`) ou insere (`WHEN NOT MATCHED`).

```python
cliente.query(script).result()
```

`cliente.query(sql)` manda um comando SQL para o BigQuery executar (nesse caso, o script que cria as tabelas) — também é assíncrono, por isso o `.result()` no final.

---

## 5. Conceitos gerais que aparecem em vários lugares

- **Dicionário (`dict`)**: a estrutura `{"chave": valor}` do Python. Usamos para representar cada "linha" de uma tabela (um cliente, um pedido...).
- **f-string** (`f"{variavel}"`): forma moderna de montar textos inserindo variáveis dentro de `{}`, ex: `f"Loja {fake.city()}"`.
- **`with open(...) as arquivo:`**: padrão chamado *context manager* — garante que o arquivo (ou conexão) é fechado corretamente, mesmo se der erro no meio do bloco.
- **Type hints** (`def funcao(x: int) -> list[dict]:`): anotações que dizem "esse parâmetro deveria ser um `int`" e "essa função devolve uma `list[dict]`". O Python não obriga isso — é só documentação para humanos (e para ferramentas de checagem) entenderem o código mais rápido.

---

## Resumo da aula

- A **API** usa `FastAPI` para expor endereços web e `Faker` + `random` para inventar dados realistas.
- O **scrapper** usa `requests` para "conversar" com a API e `csv` para salvar os dados em arquivos organizados por trimestre.
- O **ETL** usa `csv`/`glob` para ler os arquivos de volta, Python puro (`dict`/`list` comprehensions) para remontar o esquema estrela, e `psycopg2` ou `google-cloud-bigquery` para gravar tudo no banco de dados final.

Cada arquivo tem uma responsabilidade única — essa separação facilita testar, entender e trocar uma peça (por exemplo, trocar o Postgres por outro banco) sem precisar mexer no resto do pipeline.
