-- stage é um ponto intermediário para adição de valores
CREATE TABLE IF NOT EXISTS stg_acoes (
    papel TEXT NOT NULL,
    coletado_em TEXT NOT NULL,
    UNIQUE (papel, coletado_em)
);

-- --- Modelo dimensional (T: preenchido a partir da staging) ----------------
CREATE TABLE IF NOT EXISTS dim_tempo (
    id_data INTEGER PRIMARY KEY            -- formato AAAAMMDD
);

CREATE TABLE IF NOT EXISTS dim_papel (
    papel VARCHAR(10) PRIMARY KEY,         -- ticker da ação, ex: PETR4
    codigo_base VARCHAR(6),                -- prefixo sem o número, ex: PETR
    tipo_papel VARCHAR(10)                 -- ON, PN, PNA, PNB, UNIT ou OUTRO
);

CREATE TABLE IF NOT EXISTS fato_acao (
    id_fato_acao SERIAL PRIMARY KEY,
    papel VARCHAR(10) NOT NULL REFERENCES dim_papel (papel),
    id_data INTEGER NOT NULL REFERENCES dim_tempo (id_data),
    coletado_em TIMESTAMPTZ NOT NULL,
    UNIQUE (papel, coletado_em)
);

-- --- Reparo defensivo -------------------------------------------------------
-- Se essas tabelas já existiam (criadas por uma versão anterior deste script,
-- ou por outro projeto usando o mesmo banco) e estão com colunas faltando,
-- os ALTER TABLE abaixo completam o schema sem apagar dados. Colunas ficam
-- sem NOT NULL aqui de propósito, para não quebrar em cima de linhas
-- pré-existentes; quem garante os valores é o transform_acoes.sql.

ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS cotacao TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS pl TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS pvp TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS div_yield TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS roic TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS roe TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS liq_2meses TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS patrim_liq TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS cresc_rec_5a TEXT;
ALTER TABLE stg_acoes ADD COLUMN IF NOT EXISTS classificacao_valuation TEXT;

ALTER TABLE dim_papel ADD COLUMN IF NOT EXISTS codigo_base VARCHAR(6);
ALTER TABLE dim_papel ADD COLUMN IF NOT EXISTS tipo_papel VARCHAR(10);

ALTER TABLE dim_tempo ADD COLUMN IF NOT EXISTS data DATE;
ALTER TABLE dim_tempo ADD COLUMN IF NOT EXISTS ano INTEGER;
ALTER TABLE dim_tempo ADD COLUMN IF NOT EXISTS mes INTEGER;
ALTER TABLE dim_tempo ADD COLUMN IF NOT EXISTS dia INTEGER;
ALTER TABLE dim_tempo ADD COLUMN IF NOT EXISTS trimestre INTEGER;

ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS cotacao NUMERIC(14, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS pl NUMERIC(10, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS pvp NUMERIC(10, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS div_yield NUMERIC(8, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS roic NUMERIC(8, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS roe NUMERIC(8, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS liq_2meses NUMERIC(18, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS patrim_liq NUMERIC(18, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS cresc_rec_5a NUMERIC(8, 2);
ALTER TABLE fato_acao ADD COLUMN IF NOT EXISTS classificacao_valuation VARCHAR(40);

-- Cria uma forma rápida de busca de dados via data na tabela fato-acao
CREATE INDEX IF NOT EXISTS idx_fato_acao_id_data ON fato_acao (id_data);
