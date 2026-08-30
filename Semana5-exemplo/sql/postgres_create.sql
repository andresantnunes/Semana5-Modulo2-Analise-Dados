-- Esquema estrela para PostgreSQL local

CREATE TABLE IF NOT EXISTS dim_cliente (
    id_cliente INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    segmento VARCHAR(30) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_produto (
    id_produto INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    marca VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_loja (
    id_loja INTEGER PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cidade VARCHAR(50) NOT NULL,
    estado CHAR(2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_tempo (
    id_data INTEGER PRIMARY KEY,
    data DATE NOT NULL,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    trimestre INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS fato_vendas (
    id_venda INTEGER PRIMARY KEY,
    id_cliente INTEGER NOT NULL REFERENCES dim_cliente (id_cliente),
    id_produto INTEGER NOT NULL REFERENCES dim_produto (id_produto),
    id_loja INTEGER NOT NULL REFERENCES dim_loja (id_loja),
    id_data INTEGER NOT NULL REFERENCES dim_tempo (id_data),
    quantidade INTEGER NOT NULL,
    preco_unitario NUMERIC(10, 2) NOT NULL,
    valor_total NUMERIC(12, 2) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fato_vendas_id_data ON fato_vendas (id_data);
CREATE INDEX IF NOT EXISTS idx_fato_vendas_id_loja ON fato_vendas (id_loja);
CREATE INDEX IF NOT EXISTS idx_fato_vendas_id_produto ON fato_vendas (id_produto);
