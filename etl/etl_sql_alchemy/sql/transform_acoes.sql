-- --- dim_tempo: um registro por dia de coleta -------------------------------
INSERT INTO dim_tempo (id_data, data, ano, mes, dia, trimestre)
SELECT DISTINCT
    CAST(TO_CHAR(coletado_em::timestamptz, 'YYYYMMDD') AS INTEGER) AS id_data,
    coletado_em::timestamptz::date AS data,
    EXTRACT(YEAR FROM coletado_em::timestamptz)::int AS ano,
    EXTRACT(MONTH FROM coletado_em::timestamptz)::int AS mes,
    EXTRACT(DAY FROM coletado_em::timestamptz)::int AS dia,
    EXTRACT(QUARTER FROM coletado_em::timestamptz)::int AS trimestre
FROM stg_acoes
ON CONFLICT (id_data) DO NOTHING;

-- --- dim_papel: um registro por ticker ---------------------------------------
-- codigo_base é o prefixo de letras do ticker (ex: PETR4 -> PETR) e
-- tipo_papel deriva do sufixo numérico (3=ON, 4=PN, 5=PNA, 6=PNB, 11=UNIT).
-- Ambos são calculados em SQL puro a partir do próprio papel, sem precisar
-- de nenhuma fonte de dados extra.
INSERT INTO dim_papel (papel, codigo_base, tipo_papel)
SELECT DISTINCT
    papel,
    regexp_replace(papel, '[0-9]+$', '') AS codigo_base,
    CASE substring(papel FROM '[0-9]+$')
        WHEN '3' THEN 'ON'
        WHEN '4' THEN 'PN'
        WHEN '5' THEN 'PNA'
        WHEN '6' THEN 'PNB'
        WHEN '11' THEN 'UNIT'
        ELSE 'OUTRO'
    END AS tipo_papel
FROM stg_acoes
ON CONFLICT (papel) DO UPDATE SET
    codigo_base = EXCLUDED.codigo_base,
    tipo_papel = EXCLUDED.tipo_papel;

-- --- fato_acao: métricas convertidas para numérico --------------------------
INSERT INTO fato_acao (
    papel, id_data, coletado_em, cotacao, pl, pvp, div_yield, roic, roe,
    liq_2meses, patrim_liq, cresc_rec_5a, classificacao_valuation
)
SELECT
    papel,
    CAST(TO_CHAR(coletado_em::timestamptz, 'YYYYMMDD') AS INTEGER) AS id_data,
    coletado_em::timestamptz,
    cotacao::numeric(14, 2),
    pl::numeric(10, 2),
    pvp::numeric(10, 2),
    div_yield::numeric(8, 2),
    roic::numeric(8, 2),
    roe::numeric(8, 2),
    liq_2meses::numeric(18, 2),
    patrim_liq::numeric(18, 2),
    cresc_rec_5a::numeric(8, 2),
    classificacao_valuation
FROM stg_acoes
ON CONFLICT (papel, coletado_em) DO UPDATE SET
    cotacao = EXCLUDED.cotacao,
    pl = EXCLUDED.pl,
    pvp = EXCLUDED.pvp,
    div_yield = EXCLUDED.div_yield,
    roic = EXCLUDED.roic,
    roe = EXCLUDED.roe,
    liq_2meses = EXCLUDED.liq_2meses,
    patrim_liq = EXCLUDED.patrim_liq,
    cresc_rec_5a = EXCLUDED.cresc_rec_5a,
    classificacao_valuation = EXCLUDED.classificacao_valuation;
