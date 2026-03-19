# Estrutura do projeto (Streamlit Macro Dashboard)

Este documento descreve **responsabilidades** e o **fluxo de dependências/dados** do dashboard.

## Pastas e arquivos (raiz)

- `app.py`
  - **Responsabilidade**: ponto de entrada do Streamlit. Cria o layout de abas de alto nível (`Historicals`, `Forecasts`) e delega a renderização de cada aba para módulos dedicados.
  - **Dependências diretas**: `ui_historicals.py`, `ui_forecasts.py`.

- `ui_historicals.py`
  - **Responsabilidade**: toda a experiência da aba **Historicals – Brasil** (filtros, snapshot, abas internas, gráficos, tabelas).
  - **Dependências diretas**: `data_fetcher.py`, `processing.py`, `charts.py`, `config.py`.

- `ui_forecasts.py`
  - **Responsabilidade**: placeholder para a aba **Forecasts** (futuras projeções).
  - **Dependências diretas**: hoje apenas `streamlit`; futuramente módulos de cenários.

- `config.py`
  - **Responsabilidade**: catálogo de séries e nomes amigáveis.
  - **Conteúdo**:
    - `SGS_CODES`: mapeia chaves estáveis (ex.: `SELIC_META`) para códigos SGS quando aplicável.
    - `SERIES_LABELS`: nomes amigáveis usados na UI.
    - `DEFAULT_START_DATE`, `DEFAULT_END_DATE`.

- `data_fetcher.py`
  - **Responsabilidade**: **agregador**. Chama as fontes de dados por categoria e concatena tudo em um único `DataFrame` (índice de datas, colunas por série).
  - **Dependências diretas**: `data_sources/*`.

- `processing.py`
  - **Responsabilidade**: transformações e utilidades de dados.
  - **Principais funções**:
    - `align_and_fill`: ordena índice e aplica forward-fill.
    - `calculate_breakeven`: breakeven nominal vs real em %.
    - `dataframe_to_excel_bytes`: exportação para Excel.

- `charts.py`
  - **Responsabilidade**: camada de visualização (Plotly). Recebe dados “prontos” e retorna `plotly.graph_objects.Figure`.

- `requirements.txt`
  - **Responsabilidade**: dependências Python.

- `data/`
  - **Responsabilidade**: cache local (CSV) para resiliência quando APIs falham.
  - **Arquivos típicos**:
    - `macro_cache.csv`
    - `curva_di_cache.csv`
    - `titulos_cache.csv`

## Fontes de dados (`data_sources/`)

> Regra de ouro: cada módulo aqui deve **entregar DataFrames com `DatetimeIndex`** e **colunas com chaves estáveis** (ex.: `IPCA_12M`), em valores de **percentual em nível** (ex.: 13.75 para 13,75%).

- `data_sources/__init__.py`
  - **Responsabilidade**: marca o pacote de fontes.

- `data_sources/macro.py`
  - **Responsabilidade**: séries macro básicas via SGS com fallback em cache.
  - **Entrega**: `get_macro_robust(start, end)` → colunas como `SELIC_META`, `IPCA_MENSAL`, `CAMBIO_USD`, `FOCUS_*`.
  - **Cache**: `data/macro_cache.csv`.

- `data_sources/monetary.py`
  - **Responsabilidade**:
    - curva DI (vértices de swap) via SGS com fallback em cache
    - Tesouro Direto (CSV público) com fallback em cache
  - **Entregas**:
    - `get_curva_di_robust(start, end)` → `DI_6M`, `DI_1A`, `DI_2A`, `DI_3A`, `DI_5A`, `DI_10A`
    - `get_titulos_tesouro_robust(start, end)` → colunas por ativo (ex.: `Prefixado 2026`)
  - **Caches**:
    - `data/curva_di_cache.csv`
    - `data/titulos_cache.csv`

- `data_sources/inflation.py`
  - **Responsabilidade**: inflação (IPCA mensal e IPCA 12m) com robustez.
  - **Entrega**: `get_inflation_robust(start, end)` → `IPCA_12M` (e `IPCA_MENSAL` quando necessário).
  - **Observação**: `IPCA_12M` tenta SGS e, se falhar, compõe via IPCA mensal.

- `data_sources/activity.py`, `data_sources/labor.py`, `data_sources/fiscal.py`, `data_sources/international.py`
  - **Responsabilidade**: reservados para expansão por categoria (ainda não integrados na UI).

## Fluxo de dados (end-to-end)

### 1) UI → filtros

- Usuário seleciona `start_date`, `end_date`, categoria e séries no `app.py`.

### 2) Coleta e agregação

- `app.py` chama:
  - `data_fetcher.get_base_series(start, end)`
- `get_base_series` chama (em ordem):
  - `data_sources.macro.get_macro_robust`
  - `data_sources.inflation.get_inflation_robust` (evitando duplicar colunas já vindas de `macro`)
  - `data_sources.monetary.get_curva_di_robust`
  - `data_sources.monetary.get_titulos_tesouro_robust`
- O retorno é um `DataFrame` único com índice de datas e colunas por série.

### 3) Processamento

- `app.py` chama:
  - `processing.align_and_fill(df_raw)` para alinhar e preencher pontas soltas (forward-fill).
- Para breakeven:
  - `processing.calculate_breakeven(nominal, real)`

### 4) Visualização

- Gráficos:
  - `charts.line_comparison_chart(df_aligned, columns=..., title=...)`
  - `charts.breakeven_chart(series, title=...)`
- Tabela/Excel:
  - `st.dataframe(...)`
  - `processing.dataframe_to_excel_bytes(...)` → `st.download_button(...)`

