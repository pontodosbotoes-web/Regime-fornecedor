# Consulta Situação Fornecedor

Aplicação Streamlit para consultar a **situação tributária** de fornecedores
(Simples Nacional / Não Tributado ou Regime Normal), com base no movimento de
compra mais recente (`TipoMov = '1.1'`) e no `PercICMS` dos itens.

## Funcionalidades

- **Consulta por Nome** — digite o nome (ou parte) do fornecedor e veja a situação.
- **Todos por Regime** — lista completa dos fornecedores classificados por regime.
- Cards de resumo (total, Normal, Simples/Não Tributado, Não identificado).
- Grade com Código, Nome, Razão Social, CNPJ, IE e Situação Tributária.

## Regra de classificação

- Existe item com `PercICMS >= 7` → **Regime Normal**
- Há itens, todos `< 7` ou nulos → **Simples Nacional / Não Tributado**
- Movimento sem itens → **Não identificado**

> O banco é usado **somente para leitura** (nenhuma alteração).

## Estrutura
