import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from db import consultar_por_nome, consultar_todos_por_regime, fmt_br

st.set_page_config(page_title="Consulta Situação Fornecedor", layout="wide", page_icon="🏢")

URL_RECEITA_CNPJ = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cnpj"
ITENS_POR_PAGINA = 10

# ==============================================================================
# CSS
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
            font-size: 1.6rem; font-weight: bold; text-align: center;
            margin-top: 0px; margin-bottom: 25px; color: #F1F5F9;
        }

        div[data-testid="stButton"] button {
            width: 100% !important; border-radius: 6px !important; font-size: 0.9rem !important;
        }
        button[kind="primary"] {
            background-color: #3B82F6 !important; color: white !important; border: none !important;
        }
        button[kind="primary"]:hover { background-color: #2563EB !important; }
        button[kind="secondary"] {
            background-color: #334155 !important; color: #F1F5F9 !important; border: none !important;
        }
        button[kind="secondary"]:hover { background-color: #475569 !important; }

        .card-metrica {
            background-color: #111111; border-radius: 8px; padding: 14px 16px;
            border: 1px solid #334155; border-left: 4px solid #3B82F6;
        }
        .card-metrica .rotulo {
            font-size: 0.72rem; font-weight: 700; letter-spacing: 0.04em;
            text-transform: uppercase; color: #94A3B8; margin-bottom: 6px;
        }
        .card-metrica .valor { font-size: 1.3rem; font-weight: 800; color: #F1F5F9; }
        .card-metrica .valor .pct {
            font-size: 0.95rem; font-weight: 600; color: #94A3B8; margin-left: 6px;
        }
        .card-metrica.verde    { border-left-color: #22C55E; }
        .card-metrica.ambar    { border-left-color: #F59E0B; }
        .card-metrica.vermelho { border-left-color: #EF4444; }
        .card-metrica.azul     { border-left-color: #3B82F6; }

        .sec-titulo {
            font-size: 1.05rem; font-weight: 700; color: #F1F5F9;
            margin-top: 20px; margin-bottom: 10px; padding-bottom: 6px;
            border-bottom: 1px solid #334155;
        }

        .linha-fornecedor {
            background-color: #111111; border: 1px solid #334155; border-radius: 8px;
            padding: 10px 14px; margin-bottom: 8px;
            font-size: 0.88rem; color: #F1F5F9;
        }
        .linha-fornecedor .campo { color: #94A3B8; font-size: 0.72rem; text-transform: uppercase; }
        .linha-fornecedor .valor { color: #F1F5F9; font-weight: 600; }
        .badge-normal { color: #22C55E; font-weight: 700; }
        .badge-simples { color: #F59E0B; font-weight: 700; }
        .badge-nao { color: #EF4444; font-weight: 700; }
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# HELPERS
# ==============================================================================
def _card(rotulo, valor, cor="azul", pct=""):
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
        st.markdown(_card("Regime Normal", fmt_br(normal), "verde", _pct(normal, total)), unsafe_allow_html=True)
    with c3:
        st.markdown(_card("Simples / Não Tributado", fmt_br(simples), "ambar", _pct(simples, total)), unsafe_allow_html=True)
    with c4:
        st.markdown(_card("Não identificado", fmt_br(nao_id), "vermelho", _pct(nao_id, total)), unsafe_allow_html=True)


def _badge_situacao(situacao: str) -> str:
    if situacao == "Regime Normal":
        return f'<span class="badge-normal">{situacao}</span>'
    if situacao.startswith("Simples"):
        return f'<span class="badge-simples">{situacao}</span>'
    return f'<span class="badge-nao">{situacao}</span>'


def _botao_copiar(cnpj: str, key: str):
    """Botão de copiar CNPJ via clipboard (HTML/JS)."""
    cnpj_js = cnpj.replace("'", "\\'")
    html = f"""
    <button onclick="navigator.clipboard.writeText('{cnpj_js}').then(function(){{
        var b=document.getElementById('btn-{key}'); b.innerText='✅ Copiado!';
        setTimeout(function(){{ b.innerText='📋 Copiar CNPJ'; }}, 1500);
    }});" id="btn-{key}"
    style="width:100%; padding:6px 8px; border-radius:6px; border:none;
           background:#334155; color:#F1F5F9; font-size:0.8rem; cursor:pointer;">
        📋 Copiar CNPJ
    </button>
    """
    components.html(html, height=44)


def _botao_site(key: str):
    """Botão que abre o site da Receita Federal em nova aba."""
    html = f"""
    <a href="{URL_RECEITA_CNPJ}" target="_blank" id="link-{key}"
       style="display:block; width:100%; padding:6px 8px; border-radius:6px;
              background:#3B82F6; color:white; font-size:0.8rem; text-align:center;
              text-decoration:none; box-sizing:border-box;">
        🔗 Ir à Receita
    </a>
    """
    components.html(html, height=44)


def _lista_paginada(df, key_prefix):
    """Lista os fornecedores (10 por página) com botões Copiar CNPJ + Ir ao site."""
    total = len(df)
    total_paginas = max(1, (total + ITENS_POR_PAGINA - 1) // ITENS_POR_PAGINA)

    pag_key = f"{key_prefix}_pagina"
    if pag_key not in st.session_state:
        st.session_state[pag_key] = 1
    pagina = st.session_state[pag_key]

    # Cabeçalho da página
    ini = (pagina - 1) * ITENS_POR_PAGINA
    fim = ini + ITENS_POR_PAGINA
    df_pag = df.iloc[ini:fim]

    st.caption(f"Exibindo {ini + 1} a {min(fim, total)} de {total} fornecedores — Página {pagina} de {total_paginas}")

    # Cabeçalho das colunas
    cab = st.columns([0.7, 2.0, 2.2, 1.3, 1.1, 1.7, 1.0, 1.0])
    for c, titulo in zip(cab, ["Código", "Nome", "Razão Social", "CNPJ", "IE", "Situação", "", ""]):
        c.markdown(f"**{titulo}**")

    # Linhas
    for idx, row in df_pag.iterrows():
        cols = st.columns([0.7, 2.0, 2.2, 1.3, 1.1, 1.7, 1.0, 1.0])
        cols[0].write(str(row["CodCliFor"]))
        cols[1].write(str(row["NomeCliFor"]))
        cols[2].write(str(row["RazaoSocial"]))
        cols[3].write(str(row["CPFCGCCLIFOR"]))
        cols[4].write(str(row["RGIECLIFOR"]))
        cols[5].markdown(_badge_situacao(str(row["SituacaoTributaria"])), unsafe_allow_html=True)
        with cols[6]:
            _botao_copiar(str(row["CPFCGCCLIFOR"]), f"{key_prefix}_{idx}")
        with cols[7]:
            _botao_site(f"{key_prefix}_{idx}")

    # Navegação de páginas
    st.write("")
    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if st.button("⬅️ Anterior", key=f"{key_prefix}_prev",
                     disabled=(pagina <= 1), use_container_width=True):
            st.session_state[pag_key] = pagina - 1
            st.rerun()
    with nav3:
        if st.button("Próxima ➡️", key=f"{key_prefix}_next",
                     disabled=(pagina >= total_paginas), use_container_width=True):
            st.session_state[pag_key] = pagina + 1
            st.rerun()


def _limpar_aba_nome():
    st.session_state["nome_busca"] = ""
    for chave in ("df_nome", "nome_atual", "receita_nome_pagina"):
        if chave in st.session_state:
            del st.session_state[chave]


def _limpar_aba_todos():
    for chave in ("df_todos", "receita_todos_pagina"):
        if chave in st.session_state:
            del st.session_state[chave]


# ==============================================================================
# LAYOUT PRINCIPAL
# ==============================================================================
st.markdown('<div class="titulo-pagina">🏢 Consulta Situação Fornecedor</div>', unsafe_allow_html=True)

aba1, aba2 = st.tabs(["🔎 Consulta por Nome", "📋 Todos por Regime"])

# ------------------------------------------------------------------------------
# ABA 1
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
        st.button("Limpar", type="secondary", use_container_width=True,
                  key="btn_limpar_nome", on_click=_limpar_aba_nome)

    if btn_buscar:
        if not nome_digitado or not nome_digitado.strip():
            st.warning("Digite um nome (ou parte do nome) para consultar.")
        else:
            with st.spinner("Consultando banco de dados..."):
                df_nome = consultar_por_nome(nome_digitado.strip())
            st.session_state["df_nome"] = df_nome
            st.session_state["nome_atual"] = nome_digitado.strip()
            st.session_state["receita_nome_pagina"] = 1

    if "df_nome" in st.session_state:
        df_nome = st.session_state["df_nome"]
        if df_nome.empty:
            st.info(f"Nenhum fornecedor encontrado para **{st.session_state.get('nome_atual','')}**.")
        else:
            _cards_resumo(df_nome)
            st.markdown('<div class="sec-titulo">Resultado</div>', unsafe_allow_html=True)
            _lista_paginada(df_nome, "receita_nome")
    else:
        st.info("Digite um nome e clique em **Consultar**.")

# ------------------------------------------------------------------------------
# ABA 2
# ------------------------------------------------------------------------------
with aba2:
    st.markdown('<div class="sec-titulo">Lista completa por regime tributário</div>', unsafe_allow_html=True)

    col_vazio, col_btn_todos, col_limpar_todos = st.columns([3.6, 1, 1])
    with col_btn_todos:
        btn_todos = st.button("Carregar todos", type="primary", use_container_width=True, key="btn_todos")
    with col_limpar_todos:
        st.button("Limpar", type="secondary", use_container_width=True,
                  key="btn_limpar_todos", on_click=_limpar_aba_todos)

    if btn_todos:
        with st.spinner("Consultando banco de dados..."):
            df_todos = consultar_todos_por_regime()
        st.session_state["df_todos"] = df_todos
        st.session_state["receita_todos_pagina"] = 1

    if "df_todos" in st.session_state:
        df_todos = st.session_state["df_todos"]
        if df_todos.empty:
            st.info("Nenhum fornecedor com movimento de compra encontrado.")
        else:
            _cards_resumo(df_todos)
            st.markdown('<div class="sec-titulo">Resultado</div>', unsafe_allow_html=True)
            _lista_paginada(df_todos, "receita_todos")
    else:
        st.info("Clique em **Carregar todos** para listar os fornecedores por regime.")