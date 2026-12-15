import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from db import consultar_por_nome, consultar_todos_por_regime, fmt_br

st.set_page_config(page_title="Consulta Situação Fornecedor", layout="wide", page_icon="🏢")

URL_RECEITA_CNPJ = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cnpj"
ITENS_POR_PAGINA = 10

# ==============================================================================
# CSS GLOBAL — COMPACTO PARA CABER NA TELA
# ==============================================================================
st.markdown("""
    <style>
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .block-container {
            padding-top: 0.6rem !important;
            padding-bottom: 0.2rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            max-width: 100% !important;
        }

        .titulo-pagina {
            font-size: 1.15rem; font-weight: 800; text-align: center;
            margin: 0 0 6px 0; color: #F1F5F9; letter-spacing: 0.02em;
        }

        /* Abas mais compactas */
        .stTabs [data-baseweb="tab-list"] { gap: 4px; }
        .stTabs [data-baseweb="tab"] {
            padding: 4px 12px; font-size: 0.9rem; height: 32px;
        }
        .stTabs [data-baseweb="tab-panel"] { padding-top: 6px; }

        /* Subtítulo de seção menor */
        .sec-titulo {
            font-size: 0.9rem; font-weight: 700; color: #F1F5F9;
            margin: 6px 0 4px 0; padding-bottom: 3px;
            border-bottom: 1px solid #334155;
        }

        /* Cards compactos */
        .card-metrica {
            background-color: #111111; border-radius: 6px;
            padding: 8px 12px; border: 1px solid #334155; border-left: 3px solid #3B82F6;
        }
        .card-metrica .rotulo {
            font-size: 0.65rem; font-weight: 700; letter-spacing: 0.04em;
            text-transform: uppercase; color: #94A3B8; margin-bottom: 2px;
        }
        .card-metrica .valor { font-size: 1.05rem; font-weight: 800; color: #F1F5F9; }
        .card-metrica .valor .pct {
            font-size: 0.78rem; font-weight: 600; color: #94A3B8; margin-left: 4px;
        }
        .card-metrica.verde    { border-left-color: #22C55E; }
        .card-metrica.ambar    { border-left-color: #F59E0B; }
        .card-metrica.vermelho { border-left-color: #EF4444; }
        .card-metrica.azul     { border-left-color: #3B82F6; }

        /* Botões de ação compactos */
        div[data-testid="stButton"] button {
            width: 100% !important; border-radius: 5px !important;
            font-size: 0.85rem !important; min-height: 32px !important;
            padding: 2px 8px !important;
        }
        button[kind="primary"] {
            background-color: #3B82F6 !important; color: white !important; border: none !important;
        }
        button[kind="primary"]:hover { background-color: #2563EB !important; }
        button[kind="secondary"] {
            background-color: #334155 !important; color: #F1F5F9 !important; border: none !important;
        }
        button[kind="secondary"]:hover { background-color: #475569 !important; }

        .stTextInput input { height: 34px !important; }

        /* Cabeçalho da lista (desktop) */
        .cabecalho-lista {
            display: flex; align-items: center;
            padding: 2px 10px 4px 10px;
            color: #94A3B8; font-size: 0.65rem; font-weight: 700;
            text-transform: uppercase; border-bottom: 1px solid #334155;
            margin-bottom: 4px;
        }

        /* Linha do fornecedor — compacta no desktop */
        .row-card {
            display: flex; align-items: center;
            background-color: #111111; border: 1px solid #334155;
            border-radius: 5px; padding: 5px 10px; margin-bottom: 4px;
            color: #F1F5F9; font-size: 0.78rem;
            transition: background-color 0.15s;
        }
        .row-card:hover { background-color: #1E293B; border-color: #475569; }
        .row-card .col {
            padding-right: 8px; overflow: hidden;
            text-overflow: ellipsis; white-space: nowrap;
        }
        .row-card .acoes { display: flex; gap: 4px; flex-shrink: 0; }
        .row-card .acoes > * { width: 90px; }

        .btn-acao {
            display: inline-flex; align-items: center; justify-content: center;
            height: 26px; padding: 0 6px; border-radius: 4px; border: none;
            font-size: 0.7rem; font-weight: 600; cursor: pointer;
            text-decoration: none; box-sizing: border-box;
            white-space: nowrap; width: 100%;
        }
        .btn-copiar { background-color: #334155; color: #F1F5F9; }
        .btn-copiar:hover { background-color: #475569; }
        .btn-site { background-color: #3B82F6; color: #FFFFFF; }
        .btn-site:hover { background-color: #2563EB; }

        .badge-normal  { color: #22C55E; font-weight: 700; }
        .badge-simples { color: #F59E0B; font-weight: 700; }
        .badge-nao     { color: #EF4444; font-weight: 700; }

        /* Navegação de páginas compacta */
        div[data-testid="stButton"] button[kind="secondary"] { min-height: 30px !important; }

        /* ===================== RESPONSIVO (CELULAR) ===================== */
        @media (max-width: 640px) {
            .block-container {
                padding-left: 0.6rem !important; padding-right: 0.6rem !important;
                padding-top: 0.4rem !important;
            }
            .titulo-pagina { font-size: 1rem; margin-bottom: 6px; }
            .cabecalho-lista { display: none !important; }

            div[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 6px !important; }
            div[data-testid="column"] { min-width: 46% !important; flex: 1 1 46% !important; }
            div[data-testid="column"]:has(input) { min-width: 100% !important; flex: 1 1 100% !important; }
            div[data-testid="stButton"] button { font-size: 0.95rem !important; min-height: 44px; }

            .row-card {
                flex-direction: column; align-items: stretch;
                padding: 8px 10px; font-size: 0.88rem;
            }
            .row-card .col {
                white-space: normal; padding: 3px 0;
                border-bottom: 1px dashed #334155;
                display: flex; justify-content: space-between; gap: 8px;
                overflow: visible; text-overflow: clip;
            }
            .row-card .col::before {
                content: attr(data-label);
                color: #94A3B8; font-size: 0.65rem; font-weight: 700;
                text-transform: uppercase; flex-shrink: 0;
            }
            .row-card .acoes { display: flex; gap: 6px; margin-top: 8px; width: 100%; }
            .row-card .acoes > * { flex: 1; width: auto; }
            .btn-acao { height: 42px; font-size: 0.82rem; }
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


def _formatar_cnpj(cnpj: str) -> str:
    digitos = "".join(filter(str.isdigit, str(cnpj)))
    if len(digitos) == 14:
        return f"{digitos[:2]}.{digitos[2:5]}.{digitos[5:8]}/{digitos[8:12]}-{digitos[12:]}"
    return str(cnpj)


def _badge(situacao: str) -> str:
    if situacao == "Regime Normal":
        return f'<span class="badge-normal">{situacao}</span>'
    if situacao.startswith("Simples"):
        return f'<span class="badge-simples">{situacao}</span>'
    return f'<span class="badge-nao">{situacao}</span>'


def _linha_html(row, idx, key_prefix) -> str:
    cnpj_fmt = _formatar_cnpj(row["CPFCGCCLIFOR"])
    cnpj_limpo = "".join(filter(str.isdigit, str(row["CPFCGCCLIFOR"]))) or str(row["CPFCGCCLIFOR"])
    btn_id = f"btn-{key_prefix}-{idx}"

    return f"""
    <div class="row-card">
        <div class="col" data-label="Código" style="flex: 0.7;">{row['CodCliFor']}</div>
        <div class="col" data-label="Nome" style="flex: 1.8;">{row['NomeCliFor']}</div>
        <div class="col" data-label="Razão Social" style="flex: 2.2;">{row['RazaoSocial']}</div>
        <div class="col" data-label="CNPJ" style="flex: 1.3; font-variant-numeric: tabular-nums;">{cnpj_fmt}</div>
        <div class="col" data-label="IE" style="flex: 1.0;">{row['RGIECLIFOR']}</div>
        <div class="col" data-label="Situação" style="flex: 1.5;">{_badge(str(row['SituacaoTributaria']))}</div>
        <div class="acoes">
            <button id="{btn_id}" class="btn-acao btn-copiar" onclick="navigator.clipboard.writeText('{cnpj_limpo}').then(function(){{document.getElementById('{btn_id}').innerText='✅ Copiado!';setTimeout(function(){{document.getElementById('{btn_id}').innerText='📋 Copiar';}},1500);}});">📋 Copiar</button>
            <a href="{URL_RECEITA_CNPJ}" target="_blank" class="btn-acao btn-site">🔗 Receita</a>
        </div>
    </div>
    """


def _lista_paginada(df, key_prefix):
    """Lista paginada com um único components.html e auto-ajuste de altura via JS."""
    total = len(df)
    total_paginas = max(1, (total + ITENS_POR_PAGINA - 1) // ITENS_POR_PAGINA)

    pag_key = f"{key_prefix}_pagina"
    if pag_key not in st.session_state:
        st.session_state[pag_key] = 1
    pagina = st.session_state[pag_key]

    ini = (pagina - 1) * ITENS_POR_PAGINA
    fim = ini + ITENS_POR_PAGINA
    df_pag = df.iloc[ini:fim]

    st.caption(f"Exibindo {ini + 1} a {min(fim, total)} de {total} fornecedores — Página {pagina} de {total_paginas}")

    linhas = "".join(_linha_html(row, idx, key_prefix) for idx, row in df_pag.iterrows())

    html = f"""
    <style>
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; padding: 0; background: transparent; font-family: 'Source Sans Pro', sans-serif; }}
        .lista-wrap {{ width: 100%; }}
        .cabecalho-lista {{
            display: flex; align-items: center;
            padding: 2px 10px 4px 10px; color: #94A3B8; font-size: 0.65rem; font-weight: 700;
            text-transform: uppercase; border-bottom: 1px solid #334155; margin-bottom: 4px;
        }}
        .row-card {{
            display: flex; align-items: center;
            background-color: #111111; border: 1px solid #334155; border-radius: 5px;
            padding: 5px 10px; margin-bottom: 4px; color: #F1F5F9; font-size: 0.78rem;
            transition: background-color 0.15s;
        }}
        .row-card:hover {{ background-color: #1E293B; border-color: #475569; }}
        .row-card .col {{ padding-right: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
        .row-card .acoes {{ display: flex; gap: 4px; flex-shrink: 0; }}
        .row-card .acoes > * {{ width: 90px; }}
        .btn-acao {{
            display: inline-flex; align-items: center; justify-content: center;
            height: 26px; padding: 0 6px; border-radius: 4px; border: none;
            font-size: 0.7rem; font-weight: 600; cursor: pointer;
            text-decoration: none; white-space: nowrap; width: 100%;
        }}
        .btn-copiar {{ background-color: #334155; color: #F1F5F9; }}
        .btn-copiar:hover {{ background-color: #475569; }}
        .btn-site {{ background-color: #3B82F6; color: #FFFFFF; }}
        .btn-site:hover {{ background-color: #2563EB; }}
        .badge-normal  {{ color: #22C55E; font-weight: 700; }}
        .badge-simples {{ color: #F59E0B; font-weight: 700; }}
        .badge-nao     {{ color: #EF4444; font-weight: 700; }}

        @media (max-width: 640px) {{
            .cabecalho-lista {{ display: none !important; }}
            .row-card {{ flex-direction: column; align-items: stretch; padding: 8px 10px; font-size: 0.88rem; }}
            .row-card .col {{
                white-space: normal; padding: 3px 0; border-bottom: 1px dashed #334155;
                display: flex; justify-content: space-between; gap: 8px;
                overflow: visible; text-overflow: clip;
            }}
            .row-card .col::before {{
                content: attr(data-label); color: #94A3B8; font-size: 0.65rem;
                font-weight: 700; text-transform: uppercase; flex-shrink: 0;
            }}
            .row-card .acoes {{ display: flex; gap: 6px; margin-top: 8px; width: 100%; }}
            .row-card .acoes > * {{ flex: 1; width: auto; }}
            .btn-acao {{ height: 42px; font-size: 0.82rem; }}
        }}
    </style>
    <div class="lista-wrap" id="lista-wrap">
        <div class="cabecalho-lista">
            <div style="flex: 0.7;">Código</div>
            <div style="flex: 1.8;">Nome</div>
            <div style="flex: 2.2;">Razão Social</div>
            <div style="flex: 1.3;">CNPJ</div>
            <div style="flex: 1.0;">IE</div>
            <div style="flex: 1.5;">Situação</div>
            <div style="width: 90px; margin-right:4px; text-align:center;">Copiar</div>
            <div style="width: 90px; text-align:center;">Receita</div>
        </div>
        {linhas}
    </div>
    <script>
        // Auto-ajusta a altura do iframe conforme o conteúdo real (desktop ou mobile)
        function ajustarAltura() {{
            const h = document.getElementById('lista-wrap').scrollHeight + 6;
            window.parent.postMessage({{type: 'streamlit:setFrameHeight', height: h}}, '*');
        }}
        ajustarAltura();
        window.addEventListener('resize', ajustarAltura);
        new ResizeObserver(ajustarAltura).observe(document.getElementById('lista-wrap'));
    </script>
    """
    components.html(html, height=100, scrolling=False)

    st.write("")
    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if st.button("⬅️ Anterior", key=f"{key_prefix}_prev", disabled=(pagina <= 1), use_container_width=True):
            st.session_state[pag_key] = pagina - 1
            st.rerun()
    with nav3:
        if st.button("Próxima ➡️", key=f"{key_prefix}_next", disabled=(pagina >= total_paginas), use_container_width=True):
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