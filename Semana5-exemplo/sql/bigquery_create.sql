-- Esquema estrela para BigQuery (substitua seu_projeto.seu_dataset)

CREATE OR REPLACE TABLE `seu_projeto.seu_dataset.Dim_Cliente` (
    ID_Cliente INT64 NOT NULL,
    Nome STRING NOT NULL,
    Segmento STRING NOT NULL
);

CREATE OR REPLACE TABLE `seu_projeto.seu_dataset.Dim_Produto` (
    ID_Produto INT64 NOT NULL,
    Nome STRING NOT NULL,
    Categoria STRING NOT NULL,
    Marca STRING NOT NULL
);

CREATE OR REPLACE TABLE `seu_projeto.seu_dataset.Dim_Loja` (
    ID_Loja INT64 NOT NULL,
    Nome STRING NOT NULL,
    Cidade STRING NOT NULL,
    Estado STRING NOT NULL
);

CREATE OR REPLACE TABLE `seu_projeto.seu_dataset.Dim_Tempo` (
    ID_Data INT64 NOT NULL,
    Data DATE NOT NULL,
    Ano INT64 NOT NULL,
    Mes INT64 NOT NULL,
    Trimestre INT64 NOT NULL
);

CREATE OR REPLACE TABLE `seu_projeto.seu_dataset.Fato_Vendas` (
    ID_Venda INT64 NOT NULL,
    ID_Cliente INT64 NOT NULL,
    ID_Produto INT64 NOT NULL,
    ID_Loja INT64 NOT NULL,
    ID_Data INT64 NOT NULL,
    Quantidade INT64 NOT NULL,
    Preco_Unitario FLOAT64 NOT NULL,
    Valor_Total FLOAT64 NOT NULL
)
PARTITION BY RANGE_BUCKET(ID_Data, GENERATE_ARRAY(20250101, 20301231, 1))
CLUSTER BY ID_Loja, ID_Produto;
