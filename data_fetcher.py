from datetime import date

import pandas as pd
import streamlit as st

from data_sources.inflation import get_inflation_robust
from data_sources.macro import get_macro_robust
from data_sources.monetary import get_curva_di_robust, get_titulos_tesouro_robust


@st.cache_data(show_spinner=False)
def get_base_series(start: date, end: date) -> pd.DataFrame:
    """
    Agrega as séries de diferentes categorias (macro, monetária, títulos, etc.)
    em um único DataFrame com índice de data.
    """
    dfs: list[pd.DataFrame] = []

    df_macro = get_macro_robust(start, end)
    if df_macro is not None and not df_macro.empty:
        dfs.append(df_macro)

    df_infl = get_inflation_robust(start, end)
    if df_infl is not None and not df_infl.empty:
        if df_macro is not None and not df_macro.empty:
            df_infl = df_infl.loc[:, [c for c in df_infl.columns if c not in df_macro.columns]]
        if not df_infl.empty:
            dfs.append(df_infl)

    df_di = get_curva_di_robust(start, end)
    if df_di is not None and not df_di.empty:
        dfs.append(df_di)

    df_titulos = get_titulos_tesouro_robust(start, end)
    if df_titulos is not None and not df_titulos.empty:
        dfs.append(df_titulos)

    if not dfs:
        return pd.DataFrame()

    df_all = pd.concat(dfs, axis=1)
    df_all = df_all.sort_index()
    return df_all


