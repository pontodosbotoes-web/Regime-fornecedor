import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text


def fmt_br(valor, casas=0):
    """Formata número no padrão brasileiro: 1.234,56"""
    if valor is None:
        return "0"
    s = f"{valor:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_resource
def get_engine():
    """Engine única e cacheada — reaproveitada por todas as consultas."""
    cred = st.secrets["sql_server"]
    db_url = f"mssql+pymssql://{cred['username']}:{cred['password']}@{cred['server']}:{cred['port']}/{cred['database']}"
    return create_engine(db_url)


# ==============================================================================
# CONSULTA A — Busca por nome (com ValorComprado)
# ==============================================================================
@st.cache_data(ttl=600)
def consultar_por_nome(nome: str):
    """Retorna os fornecedores cujo NomeCliFor ou RazaoSocial contém o texto."""
    engine = get_engine()

    query = """
        DECLARE @Nome NVARCHAR(200) = :nome;
        DECLARE @Busca NVARCHAR(200);
        SET @Busca = REPLACE(REPLACE(REPLACE(REPLACE(@Nome, '\\', '\\\\'), '%', '\\%'), '_', '\\_'), '[', '\\[');

        ;WITH FornecedoresCasados AS (
            SELECT
                cf.CodCliFor, cf.NomeCliFor, cf.RazaoSocial,
                cf.CPFCGCCLIFOR, cf.RGIECLIFOR
            FROM dbo.Cli_For AS cf WITH (NOLOCK)
            WHERE cf.NomeCliFor  LIKE '%' + @Busca + '%' ESCAPE '\\'
               OR cf.RazaoSocial LIKE '%' + @Busca + '%' ESCAPE '\\'
        ),
        MovimentoMaisRecente AS (
            SELECT
                m.CodCliFor, m.IdMov,
                ROW_NUMBER() OVER (
                    PARTITION BY m.CodCliFor
                    ORDER BY m.DtMov DESC, m.IdMov DESC
                ) AS rn
            FROM dbo.Movimento AS m WITH (NOLOCK)
            INNER JOIN FornecedoresCasados AS fc
                ON fc.CodCliFor = m.CodCliFor
            WHERE m.TipoMov = '1.1'
        ),
        RegimeDoMovimento AS (
            SELECT
                im.IdMov,
                MAX(im.PercICMS) AS MaxPercICMS,
                COUNT(*)         AS QtdItens,
                SUM(
                    (ISNULL(im.Qtd, 0) - ISNULL(im.QtdCancel, 0))
                    / NULLIF(im.FatorConvUnid, 0)
                    * ISNULL(p.CustoCompra2, 0)
                ) AS ValorComprado
            FROM dbo.ItensMov AS im WITH (NOLOCK)
            INNER JOIN MovimentoMaisRecente AS mr
                ON mr.IdMov = im.IdMov AND mr.rn = 1
            LEFT JOIN dbo.Produtos AS p WITH (NOLOCK)
                ON p.IdProduto = im.IdProduto
            GROUP BY im.IdMov
        )
        SELECT
            fc.CodCliFor,
            fc.NomeCliFor,
            fc.RazaoSocial,
            fc.CPFCGCCLIFOR,
            fc.RGIECLIFOR,
            CASE
                WHEN r.MaxPercICMS >= 7 THEN 'Regime Normal'
                WHEN r.QtdItens > 0     THEN 'Simples Nacional / Não Tributado'
                ELSE                         'Não identificado'
            END AS SituacaoTributaria,
            ISNULL(r.ValorComprado, 0) AS ValorComprado
        FROM FornecedoresCasados AS fc
        INNER JOIN MovimentoMaisRecente AS mr
            ON mr.CodCliFor = fc.CodCliFor AND mr.rn = 1
        LEFT JOIN RegimeDoMovimento AS r
            ON r.IdMov = mr.IdMov
        ORDER BY fc.NomeCliFor, fc.RazaoSocial;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn, params={"nome": nome})

    return df


# ==============================================================================
# CONSULTA B — Lista todos por regime (com ValorComprado)
# ==============================================================================
@st.cache_data(ttl=600)
def consultar_todos_por_regime():
    """Retorna todos os fornecedores com movimento 1.1, classificados por regime."""
    engine = get_engine()

    query = """
        ;WITH MovimentoMaisRecente AS (
            SELECT
                m.CodCliFor, m.IdMov,
                ROW_NUMBER() OVER (
                    PARTITION BY m.CodCliFor
                    ORDER BY m.DtMov DESC, m.IdMov DESC
                ) AS rn
            FROM dbo.Movimento AS m WITH (NOLOCK)
            WHERE m.TipoMov = '1.1'
        ),
        RegimeDoMovimento AS (
            SELECT
                im.IdMov,
                MAX(im.PercICMS) AS MaxPercICMS,
                COUNT(*)         AS QtdItens,
                SUM(
                    (ISNULL(im.Qtd, 0) - ISNULL(im.QtdCancel, 0))
                    / NULLIF(im.FatorConvUnid, 0)
                    * ISNULL(p.CustoCompra2, 0)
                ) AS ValorComprado
            FROM dbo.ItensMov AS im WITH (NOLOCK)
            INNER JOIN MovimentoMaisRecente AS mr
                ON mr.IdMov = im.IdMov AND mr.rn = 1
            LEFT JOIN dbo.Produtos AS p WITH (NOLOCK)
                ON p.IdProduto = im.IdProduto
            GROUP BY im.IdMov
        )
        SELECT
            cf.CodCliFor,
            cf.NomeCliFor,
            cf.RazaoSocial,
            cf.CPFCGCCLIFOR,
            cf.RGIECLIFOR,
            CASE
                WHEN r.MaxPercICMS >= 7 THEN 'Regime Normal'
                WHEN r.QtdItens > 0     THEN 'Simples Nacional / Não Tributado'
                ELSE                         'Não identificado'
            END AS SituacaoTributaria,
            ISNULL(r.ValorComprado, 0) AS ValorComprado
        FROM dbo.Cli_For AS cf WITH (NOLOCK)
        INNER JOIN MovimentoMaisRecente AS mr
            ON mr.CodCliFor = cf.CodCliFor AND mr.rn = 1
        LEFT JOIN RegimeDoMovimento AS r
            ON r.IdMov = mr.IdMov
        ORDER BY
            CASE
                WHEN r.MaxPercICMS >= 7 THEN 1
                WHEN r.QtdItens > 0     THEN 2
                ELSE                         3
            END,
            cf.NomeCliFor, cf.RazaoSocial;
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)

    return df