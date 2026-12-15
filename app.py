import streamlit as st
import pandas as pd
from db import consultar_por_nome, consultar_todos_por_regime, fmt_br

st.set_page_config(page_title="Consulta Situação Fornecedor", layout="wide", page_icon="🏢")

URL_RECEITA_CNPJ = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cnpj"
ITENS_POR_PAGINA = 10

# ==============================================================================
# CSS GLOBAL — ULTRA COMPACTO + RESPONSIVO
# ==============================================================================
st.markdown("""
    <style>
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .block-container {
            padding-top: 0.3rem !important;
            padding-bottom: 0rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
            max-width: 100% !important;
        }

        .titulo-pagina {
            font-size: 1.05rem; font-weight: 800; text-align: center;
            margin: 0 0 2px 0; color: #F1F5F9; letter-spacing: 0.02em;
        }

        /* Abas ultra compactas */
        .stTabs [data-baseweb="tab-list"] { gap: 2px; margin-bottom: 0; }
        .stTabs [data-baseweb="tab"] {
            padding: 2px 10px; font-size: 0.82rem; height: 26px; min-height: 26px;
        }
        .stTabs [data-baseweb="tab-panel"] { padding-top: 2px; }
        .stTabs [data-baseweb="tab-highlight"] { height: 2px; }

        .sec-titulo {
            font-size: 0.82rem; font-weight: 700; color: #F1F5F9;
            margin: 4px 0 2px 0; padding-bottom: 2px;
            border-bottom: 1px solid #1E293B;
        }

        /* Cards de resumo */
        .card-metrica {
            background-color: #0F1115; border-radius: 5px;
            padding: 5px 10px; border: 1px solid #1E293B; border-left: 3px solid #3B82F6;
        }
        .card-metrica .rotulo {
            font-size: 0.6rem; font-weight: 700; letter-spacing: 0.04em;
            text-transform: uppercase; color: #94A3B8; margin-bottom: 1px;
        }
        .card-metrica .valor { font-size: 0.95rem; font-weight: 800; color: #F1F5F9; }
        .card-metrica .valor .pct {
            font-size: 0.72rem; font-weight: 600; color: #94A3B8; margin-left: 4px;
        }
        .card-metrica.verde    { border-left-color: #22C55E; }
        .card-metrica.ambar    { border-left-color: #F59E0B; }
        .card-metrica.vermelho { border-left-color: #EF4444; }
        .card-metrica.azul     { border-left-color: #3B82F6; }

        /* Botões nativos do Streamlit */
        div[data-testid="stButton"] button {
            width: 100% !important; border-radius: 5px !important;
            font-size: 0.78rem !important; min-height: 28px !important;
            padding: 1px 8px !important;
            transition: all 0.15s ease !important;
        }
        button[kind="primary"] {
            background-color: #3B82F6 !important; color: white !important; border: none !important;
        }
        button[kind="primary"]:hover { background-color: #2563EB !important; }
        button[kind="secondary"] {
            background-color: #1E293B !important; color: #CBD5E1 !important;
            border: 1px solid #334155 !important;
        }
        button[kind="secondary"]:hover {
            background-color: #334155 !important; color: #F1F5F9 !important;
            border-color: #475569 !important;
        }
        button:disabled { opacity: 0.4 !important; cursor: not-allowed !important; }

        .stTextInput input { height: 30px !important; font-size: 0.85rem !important; }

        /* Selectbox compacto (usado na linha do título Resultado) */
        div[data-baseweb="select"] > div { min-height: 28px !important; font-size: 0.78rem !important; }

        /* ===== LISTA DE FORNECEDORES ===== */
        .lista-wrap { width: 100%; }

        .cabecalho-lista {
            display: flex; align-items: center;
            padding: 1px 8px 2px 8px;
            color: #64748B; font-size: 0.6rem; font-weight: 700;
            text-transform: uppercase; letter-spacing: 0.04em;
            border-bottom: 1px solid #1E293B;
            margin-bottom: 2px;
        }

        .row-card {
            display: flex; align-items: center;
            background-color: #0F1115;
            border-bottom: 1px solid #1E293B;
            border-left: 2px solid transparent;
            padding: 4px 8px;
            color: #E2E8F0; font-size: 0.72rem;
            transition: background-color 0.15s, border-color 0.15s;
        }
        .row-card:hover {
            background-color: #161B22;
            border-left-color: #3B82F6;
        }
        .row-card .col {
            padding-right: 6px; overflow: hidden;
            text-overflow: ellipsis; white-space: nowrap;
        }
        .row-card .acoes { display: flex; gap: 4px; flex-shrink: 0; }
        .row-card .acoes > * { width: 86px; }

        /* Botões de ação dentro da linha */
        .btn-acao {
            display: inline-flex; align-items: center; justify-content: center;
            height: 24px; padding: 0 6px; border-radius: 5px;
            border: 1px solid transparent;
            font-size: 0.67rem; font-weight: 600; cursor: pointer;
            text-decoration: none; box-sizing: border-box;
            white-space: nowrap; width: 100%;
            transition: all 0.15s ease;
        }
        /* Copiar: secundário, outline suave */
        .btn-copiar {
            background-color: #1E293B;
            color: #CBD5E1;
            border-color: #334155;
        }
        .btn-copiar:hover {
            background-color: #334155;
            color: #FFFFFF;
            border-color: #475569;
        }
        /* Receita: verde GitHub */
        .btn-site {
            background-color: #238636;
            color: #FFFFFF;
            border-color: #2EA043;
        }
        .btn-site:hover {
            background-color: #2EA043;
            border-color: #3FB950;
        }

        /* Badges de situação com ponto colorido */
        .badge-normal  { color: #22C55E; font-weight: 700; }
        .badge-simples { color: #F59E0B; font-weight: 700; }
        .badge-nao     { color: #EF4444; font-weight: 700; }
        .dot { display: inline-block; width: 6px; height: 6px; border-radius: 50%; margin-right: 4px; vertical-align: middle; }
        .dot-normal  { background-color: #22C55E; }
        .dot-simples { background-color: #F59E0B; }
        .dot-nao     { background-color: #EF4444; }

        /* ===================== CELULAR ===================== */
        @media (max-width: 640px) {
            .block-container {
                padding-left: 0.5rem !important; padding-right: 0.5rem !important;
                padding-top: 0.2rem !important;
            }
            .titulo-pagina { font-size: 0.95rem; margin-bottom: 2px; }
            .cabecalho-lista { display: none !important; }

            div[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 4px !important; }
            div[data-testid="column"] { min-width: 46% !important; flex: 1 1 46% !important; }
            div[data-testid="column"]:has(input) { min-width: 100% !important; flex: 1 1 100% !important; }
            div[data-testid="stButton"] button { font-size: 0.9rem !important; min-height: 40px; }

            .row-card {
                flex-direction: column; align-items: stretch;
                padding: 8px 10px; font-size: 0.85rem;
                border: 1px solid #1E293B; border-radius: 6px;
                margin-bottom: 6px;
            }
            .row-card .col {
                white-space: normal; padding: 3px 0;
                border-bottom: 1px dashed #1E293B;
                display: flex; justify-content: space-between; gap: 8px;
                overflow: visible; text-overflow: clip;
            }
            .row-card .col::before {
                content: attr(data-label);
                color: #64748B; font-size: 0.62rem; font-weight: 700;
                text-transform: uppercase; flex-shrink: 0;
            }
            .row-card .acoes { display: flex; gap: 6px; margin-top: 8px; width: 100%; }
            .row-card .acoes > * { flex: 1; width: auto; }
            .btn-acao { height: 40px; font-size: 0.8rem; border-radius: 6px; }
        }
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# HELPERS
# ==============================================================================
def _card(rotulo, valor, cor="azul", pct=""):
    pct_html = f'<span class="pct">({pct})</span>' if pct else ""
    return f'''
    <div class="card-metrica {cor}">
        <div class="rotulo">{rotulo}</div>
        <div class="valor">{valor}{pct_html}</div>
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


def _texto_limpo(valor) -> str:
    if valor is None:
        return "—"
    try:
        if pd.isna(valor):
            return "—"
    except (TypeError, ValueError):
        pass
    s = str(valor).strip()
    if s.lower() in ("", "nan", "none", "null"):
        return "—"
    return s


def _formatar_cnpj(cnpj) -> str:
    digitos = "".join(filter(str.isdigit, str(cnpj)))
    if len(digitos) == 14:
        return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"
    return _texto_limpo(cnpj)


def _badge(situacao: str) -> str:
    if situacao == "Regime Normal":
        return '<span class="badge-normal"><span class="dot dot-normal"></span>Regime Normal</span>'
    if situacao.startswith("Simples"):
        return f'<span class="badge-simples"><span class="dot dot-simples"></span>{situacao}</span>'
    return f'<span class="badge-nao"><span class="dot dot-nao"></span>{situacao}</span>'


def _linha_html(row, idx, key_prefix) -> str:
    cnpj_fmt = _formatar_cnpj(row["CPFCGCCLIFOR"])
    cnpj_limpo = "".join(filter(str.isdigit, str(row["CPFCGCCLIFOR"])))
    if not cnpj_limpo:
        cnpj_limpo = _texto_limpo(row["CPFCGCCLIFOR"])
    btn_id = f"btn-{key_prefix}-{idx}"

    return f"""
    <div class="row-card">
        <div class="col" data-label="Código" style="flex: 0.7;">{_texto_limpo(row['CodCliFor'])}</div>
        <div class="col" data-label="Nome" style="flex: 1.8;">{_texto_limpo(row['NomeCliFor'])}</div>
        <div class="col" data-label="Razão Social" style="flex: 2.2;">{_texto_limpo(row['RazaoSocial'])}</div>
        <div class="col" data-label="CNPJ" style="flex: 1.3; font-variant-numeric: tabular-nums;">{cnpj_fmt}</div>
        <div class="col" data-label="IE" style="flex: 1.0;">{_texto_limpo(row['RGIECLIFOR'])}</div>
        <div class="col" data-label="Situação" style="flex: 1.5;">{_badge(str(row['SituacaoTributaria']))}</div>
        <div class="acoes">
            <button id="{btn_id}" class="btn-acao btn-copiar" onclick="navigator.clipboard.writeText('{cnpj_limpo}').then(function(){{document.getElementById('{btn_id}').innerText='✅ Copiado!';document.getElementById('{btn_id}').style.backgroundColor='#238636';document.getElementById('{btn_id}').style.color='#FFFFFF';document.getElementById('{btn_id}').style.borderColor='#2EA043';setTimeout(function(){{document.getElementById('{btn_id}').innerText='📋 Copiar';document.getElementById('{btn_id}').style.backgroundColor='';document.getElementById('{btn_id}').style.color='';document.getElementById('{btn_id}').style.borderColor='';}},1500);}});">📋 Copiar</button>
            <a href="{URL_RECEITA_CNPJ}" target="_blank" class="btn-acao btn-site" title="Abrir Receita Federal em nova aba">↗ Receita</a>
        </div>
    </div>
    """


def _lista_paginada(df, key_prefix):
    """Título 'Resultado' + paginação na mesma linha; lista compacta."""
    total = len(df)
    total_paginas = max(1, (total + ITENS_POR_PAGINA - 1) // ITENS_POR_PAGINA)

    pag_key = f"{key_prefix}_pagina"
    if pag_key not in st.session_state:
        st.session_state[pag_key] = 1
    pagina = st.session_state[pag_key]

    ini = (pagina - 1) * ITENS_POR_PAGINA
    fim = ini + ITENS_POR_PAGINA
    df_pag = df.iloc[ini:fim]

    # ==========================================================================
    # LINHA DO TÍTULO "RESULTADO" + PAGINAÇÃO (na mesma linha)
    # ==========================================================================
    col_titulo, col_info, col_prev, col_goto, col_next = st.columns([1.6, 1.8, 0.9, 1.6, 0.9])

    with col_titulo:
        st.markdown(
            '<div style="font-size:0.95rem; font-weight:800; color:#F1F5F9; '
            'border-bottom:1px solid #1E293B; padding-bottom:2px; margin-bottom:2px;">Resultado</div>',
            unsafe_allow_html=True
        )

    with col_info:
        st.caption(f"Exibindo {ini + 1} a {min(fim, total)} de {total} fornecedores")

    with col_prev:
        if st.button("⬅️ Anterior", key=f"{key_prefix}_prev",
                     disabled=(pagina <= 1), use_container_width=True):
            st.session_state[pag_key] = pagina - 1
            st.rerun()

    with col_goto:
        opcoes = list(range(1, total_paginas + 1))
        pagina_escolhida = st.selectbox(
            "Ir para página",
            opcoes,
            index=pagina - 1,
            key=f"{key_prefix}_goto",
            label_visibility="collapsed",
            format_func=lambda p: f"Página {p} de {total_paginas}"
        )
        if pagina_escolhida != pagina:
            st.session_state[pag_key] = pagina_escolhida
            st.rerun()

    with col_next:
        if st.button("Próxima ➡️", key=f"{key_prefix}_next",
                     disabled=(pagina >= total_paginas), use_container_width=True):
            st.session_state[pag_key] = pagina + 1
            st.rerun()

    # ==========================================================================
    # LISTA COMPACTA
    # ==========================================================================
    linhas = "".join(_linha_html(row, idx, key_prefix) for idx, row in df_pag.iterrows())

    html = f"""
    <div class="lista-wrap">
        <div class="cabecalho-lista">
            <div style="flex: 0.7;">Código</div>
            <div style="flex: 1.8;">Nome</div>
            <div style="flex: 2.2;">Razão Social</div>
            <div style="flex: 1.3;">CNPJ</div>
            <div style="flex: 1.0;">IE</div>
            <div style="flex: 1.5;">Situação</div>
            <div style="width: 86px; margin-right:4px; text-align:center;">Copiar</div>
            <div style="width: 86px; text-align:center;">Receita</div>
        </div>
        {linhas}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def _limpar_aba_nome():
    st.session_state["nome_busca"] = ""
    for chave in ("df_nome", "nome_atual", "receita_nome_pagina", "receita_nome_goto"):
        if chave in st.session_state:
            del st.session_state[chave]


def _limpar_aba_todos():
    for chave in ("df_todos", "receita_todos_pagina", "receita_todos_goto"):
        if chave in st.session_state:
            del st.session_state[chave]


# ==============================================================================
# LAYOUT PRINCIPAL
# ==============================================================================
st.markdown('<div class="titulo-pagina">🏢 Consulta Situação Fornecedor</div>', unsafe_allow_html=True)

aba1, aba2 = st.tabs(["🔎 Consulta por Nome", "📋 Todos por Regime"])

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
            if "receita_nome_goto" in st.session_state:
                del st.session_state["receita_nome_goto"]

    if "df_nome" in st.session_state:
        df_nome = st.session_state["df_nome"]
        if df_nome.empty:
            st.info(f"Nenhum fornecedor encontrado para **{st.session_state.get('nome_atual','')}**.")
        else:
            _cards_resumo(df_nome)
            _lista_paginada(df_nome, "receita_nome")
    else:
        st.info("Digite um nome e clique em **Consultar**.")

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
        if "receita_todos_goto" in st.session_state:
            del st.session_state["receita_todos_goto"]

    if "df_todos" in st.session_state:
        df_todos = st.session_state["df_todos"]
        if df_todos.empty:
            st.info("Nenhum fornecedor com movimento de compra encontrado.")
        else:
            _cards_resumo(df_todos)
            _lista_paginada(df_todos, "receita_todos")
    else:
        st.info("Clique em **Carregar todos** para listar os fornecedores por regime.")