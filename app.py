import streamlit as st
import pandas as pd
from db import consultar_por_nome, consultar_todos_por_regime, fmt_br

st.set_page_config(page_title="Consulta Situação Fornecedor", layout="wide", page_icon="🏢")

URL_RECEITA_CNPJ = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cnpj"
ITENS_POR_PAGINA = 10

# ==============================================================================
# CSS GLOBAL
# ==============================================================================
st.markdown("""
    <style>
        header {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        .block-container {
            padding-top: 0.75rem !important;
            padding-bottom: 0.4rem !important;
            padding-left: 1.2rem !important;
            padding-right: 1.2rem !important;
            max-width: 100% !important;
        }

        .titulo-pagina {
            font-size: 1.3rem; font-weight: 800; text-align: center;
            margin: 0 0 10px 0; color: #F8FAFC; letter-spacing: 0.02em;
        }

        /* ===================== ABAS ===================== */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px; border-bottom: 1px solid #1E293B; margin-bottom: 0;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 4px 14px; font-size: 0.88rem; height: 34px; min-height: 34px;
            color: #94A3B8;
        }
        .stTabs [aria-selected="true"] { color: #F1F5F9 !important; font-weight: 600; }
        .stTabs [data-baseweb="tab-panel"] { padding-top: 8px; }

        .sec-titulo {
            font-size: 0.88rem; font-weight: 700; color: #E2E8F0;
            margin: 0; padding: 0;
            text-align: left;
            white-space: nowrap;   /* impede quebra de linha no desktop */
        }

        /* ===================== CARDS ===================== */
        .card-metrica {
            background-color: #0F131A; border-radius: 8px;
            padding: 10px 14px; border: 1px solid #1E293B; border-left: 4px solid #3B82F6;
            margin-bottom: 6px;
        }
        .card-metrica .rotulo {
            font-size: 0.65rem; font-weight: 700; letter-spacing: 0.05em;
            text-transform: uppercase; color: #94A3B8; margin-bottom: 3px;
        }
        .card-metrica .valor { font-size: 1.15rem; font-weight: 800; color: #F8FAFC; }
        .card-metrica .valor .pct {
            font-size: 0.8rem; font-weight: 600; color: #94A3B8; margin-left: 5px;
        }
        .card-metrica.verde    { border-left-color: #22C55E; }
        .card-metrica.ambar    { border-left-color: #F59E0B; }
        .card-metrica.vermelho { border-left-color: #EF4444; }
        .card-metrica.azul     { border-left-color: #3B82F6; }

        /* ===================== BOTÕES NATIVOS ===================== */
        div[data-testid="stButton"] button {
            width: 100% !important; border-radius: 6px !important;
            font-size: 0.82rem !important; height: 34px !important; min-height: 34px !important;
            padding: 0 10px !important; margin: 0 !important;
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
        button:disabled {
            background-color: #161B22 !important;
            color: #475569 !important;
            border: 1px solid #1E293B !important;
            opacity: 1 !important;
        }

        .stTextInput { margin: 0 !important; }

        /* ALINHAMENTO VERTICAL PERFEITO DAS COLUNAS */
        div[data-testid="stHorizontalBlock"] {
            align-items: center !important;
        }

        div[data-testid="stMarkdownContainer"]:has(.barra-resultado) p {
            margin-bottom: 0 !important;
        }

        /* ===================== BARRA DE RESULTADO ===================== */
        .barra-resultado {
            display: flex; align-items: center; justify-content: space-between;
            background-color: transparent;
            border: none;
            padding: 0; margin: 0;
            /* sem height/line-height fixos: deixa o texto centralizar com o botão */
        }
        .barra-resultado .titulo { font-size: 0.95rem; font-weight: 800; color: #F8FAFC; }
        .barra-resultado .info   { font-size: 0.78rem; color: #94A3B8; }

        /* Alinha o wrapper do botão nativo ao centro (sem forçar a coluna a flex) */
        div[data-testid="stHorizontalBlock"] { align-items: center !important; }
        div[data-testid="stButton"] { margin-top: 0 !important; margin-bottom: 0 !important; }

        /* ===================== LISTA ===================== */
        .lista-wrap { width: 100%; margin-top: 4px; }

        .cabecalho-lista {
            display: flex; align-items: center;
            padding: 4px 10px 5px 10px;
            color: #94A3B8; font-size: 0.68rem; font-weight: 700;
            text-transform: uppercase; letter-spacing: 0.05em;
            border-bottom: 1px solid #334155;
            margin-bottom: 2px;
        }

        .row-card {
            display: flex; align-items: center;
            background-color: #11151C;
            border-bottom: 1px solid #1E293B;
            border-left: 3px solid transparent;
            padding: 6px 10px;
            color: #E2E8F0; font-size: 0.78rem;
            transition: background-color 0.12s, border-color 0.12s;
        }
        .row-card:nth-child(even) { background-color: #0D1016; }
        .row-card:hover {
            background-color: #1A202C;
            border-left-color: #3B82F6;
        }
        .row-card .col {
            padding-right: 8px; overflow: hidden;
            text-overflow: ellipsis; white-space: nowrap;
        }
        .row-card .acoes { display: flex; gap: 5px; flex-shrink: 0; }
        .row-card .acoes > * { width: 90px; }

        .btn-acao {
            display: inline-flex; align-items: center; justify-content: center;
            height: 28px; padding: 0 8px; border-radius: 5px;
            border: 1px solid transparent;
            font-size: 0.7rem; font-weight: 600; cursor: pointer;
            text-decoration: none; box-sizing: border-box;
            white-space: nowrap; width: 100%;
            transition: all 0.15s ease;
        }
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
        .btn-site {
            background-color: #238636;
            color: #FFFFFF !important;
            border-color: #2EA043;
        }
        .btn-site:hover {
            background-color: #2EA043;
            color: #FFFFFF !important;
            border-color: #3FB950;
        }

        /* Badges */
        .badge-normal  { color: #22C55E; font-weight: 700; }
        .badge-simples { color: #F59E0B; font-weight: 700; }
        .badge-nao     { color: #EF4444; font-weight: 700; }
        .dot {
            display: inline-block; width: 6px; height: 6px;
            border-radius: 50%; margin-right: 5px; vertical-align: middle;
        }
        .dot-normal  { background-color: #22C55E; }
        .dot-simples { background-color: #F59E0B; }
        .dot-nao     { background-color: #EF4444; }

        /* ===================== TOAST (AVISO DE CÓPIA) ===================== */
        #toast-copia {
            position: fixed;
            bottom: 24px;
            left: 50%;
            transform: translateX(-50%) translateY(20px);
            background-color: #0D1117;
            border: 1px solid #2EA043;
            color: #FFFFFF;
            padding: 10px 18px;
            border-radius: 8px;
            font-size: 0.9rem;
            font-weight: 600;
            box-shadow: 0 4px 16px rgba(0,0,0,0.6);
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.25s ease, transform 0.25s ease;
            z-index: 99999;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        #toast-copia.show {
            opacity: 1;
            transform: translateX(-50%) translateY(0);
        }

        /* ===================== CELULAR ===================== */
        @media (max-width: 640px) {
            .block-container {
                padding-left: 0.6rem !important; padding-right: 0.6rem !important;
                padding-top: 0.4rem !important;
            }
            .titulo-pagina { font-size: 1.05rem; margin-bottom: 6px; }
            .cabecalho-lista { display: none !important; }

            .sec-titulo { white-space: normal !important; font-size: 0.85rem; }

            /* Empilha os blocos horizontais no mobile */
            div[data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: 6px !important;
                align-items: stretch !important;
            }
            div[data-testid="column"] {
                min-width: 100% !important;
                flex: 1 1 100% !important;
            }
            div[data-testid="column"]:has(button) {
                min-width: 47% !important;
                flex: 1 1 47% !important;
            }
            div[data-testid="column"]:has(input) {
                min-width: 100% !important;
                flex: 1 1 100% !important;
            }

            div[data-testid="stButton"] button {
                font-size: 0.9rem !important;
                height: 42px !important;
                min-height: 42px !important;
            }

            /* ===== BARRA DE RESULTADO NO MOBILE ===== */
            .barra-resultado {
                flex-direction: column;
                align-items: flex-start;
                gap: 2px;
                width: 100%;
                height: auto;
                line-height: 1.25;
                padding: 4px 0;
                overflow: hidden;
                position: static;
            }
            .barra-resultado .titulo { font-size: 0.95rem; }
            .barra-resultado .info   { font-size: 0.72rem; color: #94A3B8; }

            /* Garante que a coluna do Resultado ocupe a linha toda */
            div[data-testid="column"]:has(.barra-resultado) {
                min-width: 100% !important;
                flex: 1 1 100% !important;
                order: 1;
            }

            /* Botões Anterior/Próxima vão para a linha de baixo */
            div[data-testid="column"]:has(button) {
                order: 2;
            }

            .row-card {
                flex-direction: column; align-items: stretch;
                padding: 9px 12px; font-size: 0.85rem;
                border: 1px solid #1E293B; border-radius: 8px;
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
                color: #94A3B8; font-size: 0.65rem; font-weight: 700;
                text-transform: uppercase; flex-shrink: 0;
            }
            .row-card .acoes { display: flex; gap: 6px; margin-top: 8px; width: 100%; }
            .row-card .acoes > * { flex: 1; width: auto; }
            .btn-acao { height: 42px; font-size: 0.82rem; border-radius: 6px; }
        }
    </style>
""", unsafe_allow_html=True)


# ==============================================================================
# TOAST GLOBAL (injeta uma vez no DOM; reutilizado por todos os botões Copiar)
# ==============================================================================
st.markdown("""
    <div id="toast-copia">✅ CNPJ copiado!</div>
    <script>
        window.mostrarToastCopia = function() {
            var t = document.getElementById('toast-copia');
            if (!t) return;
            t.classList.add('show');
            clearTimeout(window._toastTimer);
            window._toastTimer = setTimeout(function() {
                t.classList.remove('show');
            }, 2000);
        };
    </script>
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

    # ---------- LINHA 1: QUANTIDADE DE FORNECEDORES ----------
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(_card("Total de Fornecedores", fmt_br(total), "azul"), unsafe_allow_html=True)
    with c2:
        st.markdown(_card("Regime Normal", fmt_br(normal), "verde", _pct(normal, total)), unsafe_allow_html=True)
    with c3:
        st.markdown(_card("Simples / Não Tributado", fmt_br(simples), "ambar", _pct(simples, total)), unsafe_allow_html=True)
    with c4:
        st.markdown(_card("Não identificado", fmt_br(nao_id), "vermelho", _pct(nao_id, total)), unsafe_allow_html=True)

    # ---------- LINHA 2: VALOR COMPRADO (R$) ----------
    if "ValorComprado" not in df.columns:
        return

    valor_total = float(df["ValorComprado"].fillna(0).sum())
    valor_normal = float(df.loc[df["SituacaoTributaria"] == "Regime Normal", "ValorComprado"].fillna(0).sum())
    valor_simples = float(df.loc[df["SituacaoTributaria"] == "Simples Nacional / Não Tributado", "ValorComprado"].fillna(0).sum())

    v1, v2, v3 = st.columns(3)
    with v1:
        st.markdown(_card("Total (R$)", f"R$ {fmt_br(valor_total, 2)}", "azul"), unsafe_allow_html=True)
    with v2:
        st.markdown(_card("Normal (R$)", f"R$ {fmt_br(valor_normal, 2)}", "verde", _pct(valor_normal, valor_total)), unsafe_allow_html=True)
    with v3:
        st.markdown(_card("Simples (R$)", f"R$ {fmt_br(valor_simples, 2)}", "ambar", _pct(valor_simples, valor_total)), unsafe_allow_html=True)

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
            <button id="{btn_id}" class="btn-acao btn-copiar" onclick="navigator.clipboard.writeText('{cnpj_limpo}').then(function(){{
                var b = document.getElementById('{btn_id}');
                b.innerText = '✅ Copiado!';
                b.style.backgroundColor = '#238636';
                b.style.color = '#FFFFFF';
                b.style.borderColor = '#2EA043';
                if (window.mostrarToastCopia) window.mostrarToastCopia();
                setTimeout(function(){{
                    b.innerText = '📋 Copiar';
                    b.style.backgroundColor = '';
                    b.style.color = '';
                    b.style.borderColor = '';
                }}, 1500);
            }});">📋 Copiar</button>
            <a href="{URL_RECEITA_CNPJ}" target="_blank" class="btn-acao btn-site" title="Abrir Receita Federal em nova aba">↗ Receita</a>
        </div>
    </div>
    """


def _lista_paginada(df, key_prefix):
    total = len(df)
    total_paginas = max(1, (total + ITENS_POR_PAGINA - 1) // ITENS_POR_PAGINA)

    pag_key = f"{key_prefix}_pagina"
    if pag_key not in st.session_state:
        st.session_state[pag_key] = 1
    pagina = st.session_state[pag_key]

    ini = (pagina - 1) * ITENS_POR_PAGINA
    fim = ini + ITENS_POR_PAGINA
    df_pag = df.iloc[ini:fim]

    # LINHA DO RESULTADO: texto + info à esquerda, botões à direita,
    # tudo centralizado verticalmente pelo próprio Streamlit
    col_titulo, col_prev, col_next = st.columns([6.0, 1.0, 1.0], vertical_alignment="center")

    with col_titulo:
        st.markdown(
            f'<div class="barra-resultado">'
            f'<span class="titulo">Resultado</span>'
            f'<span class="info">Exibindo {ini + 1}–{min(fim, total)} de {total} — Página {pagina} de {total_paginas}</span>'
            f'</div>',
            unsafe_allow_html=True
        )

    with col_prev:
        if st.button("⬅️ Anterior", key=f"{key_prefix}_prev",
                     disabled=(pagina <= 1), use_container_width=True):
            st.session_state[pag_key] = pagina - 1
            st.rerun()

    with col_next:
        if st.button("Próxima ➡️", key=f"{key_prefix}_next",
                     disabled=(pagina >= total_paginas), use_container_width=True):
            st.session_state[pag_key] = pagina + 1
            st.rerun()

    # LISTA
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
            <div style="width: 90px; margin-right:5px; text-align:center;">Copiar</div>
            <div style="width: 90px; text-align:center;">Receita</div>
        </div>
        {linhas}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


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

# ABA 1
with aba1:
    col_tit, col_nome, col_btn, col_limpar = st.columns(
        [1.1, 5.2, 0.9, 0.9], vertical_alignment="center"
    )

    with col_tit:
        st.markdown(
            '<div class="sec-titulo">Digite o nome do fornecedor</div>',
            unsafe_allow_html=True
        )
    with col_nome:
        nome_digitado = st.text_input(
            "Nome do fornecedor",
            placeholder="Ex.: ACME, distribuidora...",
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
            _lista_paginada(df_nome, "receita_nome")
    else:
        st.info("Digite um nome e clique em **Consultar**.")

# ABA 2
with aba2:
    col_tit2, col_btn_todos, col_limpar_todos = st.columns([4.8, 1.0, 1.0])

    with col_tit2:
        st.markdown(
            '<div class="sec-titulo">Lista completa por regime tributário</div>',
            unsafe_allow_html=True
        )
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
            _lista_paginada(df_todos, "receita_todos")
    else:
        st.info("Clique em **Carregar todos** para listar os fornecedores por regime.")