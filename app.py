import streamlit as st
import pandas as pd
from db import consultar_por_nome, consultar_todos_por_regime, fmt_br

st.set_page_config(page_title="Consulta Situação Fornecedor", layout="wide", page_icon="🏢")

URL_RECEITA_CNPJ = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cnpj"

# ==============================================================================
# CSS (mesma identidade visual do projeto)
# ==============================================================================
st.markdown("""
    <style>
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 0rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }

        .titulo-pagina {
            font-size: 1.6rem;
            font-weight: bold;
            text-align: center;
            margin-top: 0px;
            margin-bottom: 25px;
            color: #F1F5F9;
        }

        div[data-testid="stButton"] button {
            width: 100% !important;
            border-radius: 6px !important;
            font-size: 1rem !important;
        }
        button[kind="primary"] {
            background-color: #3B82F6 !important;
            color: white !important;
            border: none !important;
        }
        button[kind="primary"]:hover { background-color: #2563EB !important; }

        button[kind="secondary"] {
            background-color: #334155 !important;
            color: #F1F5F9 !important;
            border: none !important;
        }
        button[kind="secondary"]:hover { background-color: #475569 !important; }

        .card-metrica {
            background-color: #111111;
            border-radius: 8px;
            padding: 14px 16px;
            border: 1px solid #334155;
            border-left: 4px solid #3B82F6;
        }
        .card-metrica .rotulo {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #94A3B8;
            margin-bottom: 6px;
        }
        .card-metrica .valor {
            font-size: 1.3rem;
            font-weight: 800;
            color: #F1F5F9;
        }
        .card-metrica .valor .pct {
            font-size: 0.95rem;
            font-weight: 600;
            color: #94A3B8;
            margin-left: 6px;
        }
        .card-metrica.verde    { border-left-color: #22C55E; }
        .card-metrica.ambar    { border-left-color: #F59E0B; }
        .card-metrica.vermelho { border-left-color: #EF4444; }
        .card-metrica.azul     { border-left-color: #3B82F6; }

        .sec-titulo {
            font-size: 1.05rem;
            font-weight: 700;
            color: #F1F5F9;
            margin-top: 20px;
            margin-bottom: 10px;
            padding-bottom: 6px;
            border-bottom: 1px solid #334155;
        }
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# HELPERS DE EXIBIÇÃO
# ==============================================================================
def _card(rotulo, valor, cor="azul", pct=""):
    """Card executivo: valor à esquerda e percentual entre parênteses ao lado."""
    pct_html = f'<span class="pct">({pct})</span>' if pct else ""
    return f'''
    <div class="card-metrica {cor}" style="padding:18px 20px;">
        <div class="rotulo">{rotulo}</div>
        <div class="valor" style="font-size:1.5rem;">{valor}{pct_html}</div>
    </div>
    '''


def _pct(parte, total):
    if total <= 0:
        return "0,0%"
    return f"{fmt_br(parte / total * 100, 1)}%"


def _cards_resumo(df):
    total = len(df)
    normal = int((df["SituacaoTributaria"] == "Regime Normal").sum())
    simples = int((df["SituacaoTributaria"] == "Simples Nacional / Não Tributado").sum())
    nao_id = int((df["SituacaoTributaria"] == "Não identificado").sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(_card("Total de Fornecedores", fmt_br(total), "azul"), unsafe_allow_html=True)
    with c2:
        st.markdown(
            _card("Regime Normal", fmt_br(normal), "verde", _pct(normal, total)),
            unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            _card("Simples / Não Tributado", fmt_br(simples), "ambar", _pct(simples, total)),
            unsafe_allow_html=True
        )
    with c4:
        st.markdown(
            _card("Não identificado", fmt_br(nao_id), "vermelho", _pct(nao_id, total)),
            unsafe_allow_html=True
        )


def _grade(df):
    df_show = pd.DataFrame({
        "Código": df["CodCliFor"].astype(str).values,
        "Nome": df["NomeCliFor"].astype(str).values,
        "Razão Social": df["RazaoSocial"].astype(str).values,
        "CNPJ": df["CPFCGCCLIFOR"].astype(str).values,
        "IE": df["RGIECLIFOR"].astype(str).values,
        "Situação Tributária": df["SituacaoTributaria"].astype(str).values,
    })
    st.dataframe(
        df_show,
        use_container_width=True,
        hide_index=True,
        height=380,
        column_config={
            "Código": st.column_config.TextColumn("Código", width=80),
            "Nome": st.column_config.TextColumn("Nome", width=250),
            "Razão Social": st.column_config.TextColumn("Razão Social", width=280),
            "CNPJ": st.column_config.TextColumn("CNPJ", width=160),
            "IE": st.column_config.TextColumn("IE", width=140),
            "Situação Tributária": st.column_config.TextColumn("Situação Tributária", width=220),
        }
    )


def _secao_receita(df, key_prefix):
    """Seção 'Consultar situação fiscal na Receita Federal' (Opção 2)."""
    st.markdown('<div class="sec-titulo">Consultar situação fiscal na Receita Federal</div>', unsafe_allow_html=True)

    opcoes = df.apply(
        lambda r: f"{r['CodCliFor']} — {r['NomeCliFor']} — {r['CPFCGCCLIFOR']}",
        axis=1
    ).tolist()

    escolha = st.selectbox(
        "Selecione o fornecedor para consultar:",
        opcoes,
        key=f"{key_prefix}_sel_receita"
    )
    cnpj_sel = escolha.split(" — ")[-1].strip()

    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        st.caption("CNPJ selecionado (clique no ícone para copiar):")
        st.code(cnpj_sel, language=None)
    with col_b:
        st.caption("Abrir o site oficial da Receita Federal:")
        st.link_button(
            "🔗 Abrir Receita Federal",
            URL_RECEITA_CNPJ,
            use_container_width=True
        )


def _limpar_aba_nome():
    st.session_state["nome_busca"] = ""
    if "df_nome" in st.session_state:
        del st.session_state["df_nome"]
    if "nome_atual" in st.session_state:
        del st.session_state["nome_atual"]


def _limpar_aba_todos():
    if "df_todos" in st.session_state:
        del st.session_state["df_todos"]


# ==============================================================================
# LAYOUT PRINCIPAL
# ==============================================================================
st.markdown('<div class="titulo-pagina">🏢 Consulta Situação Fornecedor</div>', unsafe_allow_html=True)

aba1, aba2 = st.tabs(["🔎 Consulta por Nome", "📋 Todos por Regime"])

# ------------------------------------------------------------------------------
# ABA 1 — Consulta por nome
# ------------------------------------------------------------------------------
with aba1:
    st.markdown('<div class="sec-titulo">Digite o nome do fornecedor (ou parte do nome)</div>', unsafe_allow_html=True)

    col_nome, col_btn, col_limpar = st.columns([3.6, 1, 1])
    with col_nome:
        nome_digitado = st.text_input(
            "Nome do fornecedor",
            placeholder="Ex.: ACME, distribuidora, joão...",
            key="nome_busca",
            label_visibility="collapsed"
        )
    with col_btn:
        btn_buscar = st.button("Consultar", type="primary", use_container_width=True, key="btn_nome")
    with col_limpar:
        st.button(
            "Limpar",
            type="secondary",
            use_container_width=True,
            key="btn_limpar_nome",
            on_click=_limpar_aba_nome
        )

    if btn_buscar:
        if not nome_digitado or not nome_digitado.strip():
            st.warning("Digite um nome (ou parte do nome) para consultar.")
        else:
            with st.spinner("Consultando banco de dados..."):
                df_nome = consultar_por_nome(nome_digitado.strip())
            st.session_state["df_nome"] = df_nome
            st.session_state["nome_atual"] = nome_digitado.strip()

    if "df_nome" in st.session_state:
        df_nome = st.session_state["df_nome"]
        if df_nome.empty:
            st.info(f"Nenhum fornecedor encontrado para **{st.session_state.get('nome_atual','')}**.")
        else:
            _cards_resumo(df_nome)
            st.markdown('<div class="sec-titulo">Resultado</div>', unsafe_allow_html=True)
            _grade(df_nome)
            _secao_receita(df_nome, "receita_nome")
    else:
        st.info("Digite um nome e clique em **Consultar**.")

# ------------------------------------------------------------------------------
# ABA 2 — Todos por regime
# ------------------------------------------------------------------------------
with aba2:
    st.markdown('<div class="sec-titulo">Lista completa por regime tributário</div>', unsafe_allow_html=True)

    col_vazio, col_btn_todos, col_limpar_todos = st.columns([3.6, 1, 1])
    with col_btn_todos:
        btn_todos = st.button("Carregar todos", type="primary", use_container_width=True, key="btn_todos")
    with col_limpar_todos:
        st.button(
            "Limpar",
            type="secondary",
            use_container_width=True,
            key="btn_limpar_todos",
            on_click=_limpar_aba_todos
        )

    if btn_todos:
        with st.spinner("Consultando banco de dados..."):
            df_todos = consultar_todos_por_regime()
        st.session_state["df_todos"] = df_todos

    if "df_todos" in st.session_state:
        df_todos = st.session_state["df_todos"]
        if df_todos.empty:
            st.info("Nenhum fornecedor com movimento de compra encontrado.")
        else:
            _cards_resumo(df_todos)
            st.markdown('<div class="sec-titulo">Resultado</div>', unsafe_allow_html=True)
            _grade(df_todos)
            _secao_receita(df_todos, "receita_todos")
    else:
        st.info("Clique em **Carregar todos** para listar os fornecedores por regime.")