from __future__ import annotations

from io import BytesIO
from typing import Iterable, Optional

import numpy as np
import pandas as pd

from config import SERIES_LABELS


def align_and_fill(df: pd.DataFrame, method: str = "ffill") -> pd.DataFrame:
    """
    Alinha séries no mesmo índice de datas e aplica preenchimento.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    df = df.copy()
    df = df.sort_index()

    if method:
        df = df.fillna(method=method)

    return df


def normalize_percent_series(series: pd.Series) -> pd.Series:
    """
    Normaliza séries que deveriam estar em percentual (%).
    - Se valores parecem estar em fração (ex.: 0.1375), converte para % (13.75).
    - Se valores parecem estar em basis points (ex.: 1375), converte para % (13.75).
    Não tenta corrigir PU/preço unitário; nesse caso o caller deve tratar como fonte errada.
    """
    if series is None or series.empty:
        return series

    s = series.astype(float)
    med = float(s.dropna().median()) if not s.dropna().empty else 0.0

    if 0 < med < 1.0:
        return s * 100.0
    if med > 100.0 and med < 10000.0:
        return s / 100.0
    return s


def annualize_rate(series: pd.Series, period: str = "daily") -> pd.Series:
    """
    Converte uma taxa simples para taxa anualizada.
    Espera valores em percentual (ex.: 13.75) e retorna também em percentual.
    """
    if series is None or series.empty:
        return series

    r = series / 100.0

    if period == "daily":
        factor = 252  # dias úteis aproximados
    elif period == "monthly":
        factor = 12
    else:
        factor = 1

    annual = (1 + r) ** factor - 1
    return annual * 100.0


def calculate_breakeven(
    nominal: pd.Series,
    real: pd.Series,
    *,
    nominal_is_annualized: bool = True,
    real_is_annualized: bool = True,
) -> pd.Series:
    """
    Calcula a inflação implícita (breakeven) a partir de uma taxa nominal e uma taxa real.

    Fórmula: (1 + i_nominal) / (1 + i_real) - 1
    Entradas e saída em percentual.
    """
    if nominal is None or real is None:
        return pd.Series(dtype=float)

    s_nom = nominal.astype(float)
    s_real = real.astype(float)

    aligned = pd.concat([s_nom, s_real], axis=1).dropna()
    if aligned.empty:
        return pd.Series(dtype=float, name="breakeven")

    i_nom = aligned.iloc[:, 0] / 100.0
    i_real = aligned.iloc[:, 1] / 100.0

    be = (1 + i_nom) / (1 + i_real) - 1
    be_pct = be * 100.0
    be_pct.name = "breakeven"
    return be_pct


def prepare_curve_dataframe(
    df: pd.DataFrame,
    columns: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """
    Prepara um DataFrame em formato \"longo\" para plot de curva por vencimento.
    Assume que cada coluna representa um vencimento diferente.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    if columns is not None:
        df = df[list(columns)]

    df_long = (
        df.reset_index()
        .melt(id_vars=df.index.name or "index", var_name="vencimento", value_name="taxa")
        .rename(columns={df.index.name or "index": "data"})
    )
    return df_long


def dataframe_to_excel_bytes(
    df: pd.DataFrame,
    sheet_name: str = "Dados",
    use_human_labels: bool = True,
) -> BytesIO:
    """
    Converte um DataFrame em um buffer Excel em memória.

    Se use_human_labels=True, tenta substituir os códigos SGS pelas labels
    definidas em SERIES_LABELS para facilitar a leitura no Excel.
    """
    output = BytesIO()
    if df is None or df.empty:
        return output

    df_to_export = df.copy()
    if use_human_labels:
        df_to_export = df_to_export.rename(columns=SERIES_LABELS)

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df_to_export.to_excel(writer, index=True, sheet_name=sheet_name)

    output.seek(0)
    return output

