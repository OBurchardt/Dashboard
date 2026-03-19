from __future__ import annotations

"""
Requisitos de dados (JUROS / MONETÁRIA) — roadmap

- Taxas básicas
  - Selic meta (SGS) e ETTJ/curta se aplicável

- Curva DI (crítico)
  - Garantir que estamos lidando com **taxas (% a.a.)** e não PU/preço.
  - Vértices alvo (swap DI x Pré): 6M, 1A, 2A, 3A, 5A, 10A
  - Padronização:
    - valores em % (ex.: 10.50 significa 10,50%)
    - índice: DatetimeIndex (timezone-naive), ordenado

- Títulos públicos (Tesouro Direto)
  - Manter taxa (% a.a.) separada de preços; aqui usamos apenas taxa de compra (manhã)
"""

from datetime import date
from pathlib import Path

import httpx
import pandas as pd
from bcb import sgs
from bcb.sgs import SGSError

import processing

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
CURVA_DI_CACHE_PATH = DATA_DIR / "curva_di_cache.csv"
TITULOS_CACHE_PATH = DATA_DIR / "titulos_cache.csv"


def get_curva_di_robust(start: date, end: date) -> pd.DataFrame:
    """
    Curva DI (vértices de swap) com fallback local.
    Códigos SGS: 11756 (6m), 11757 (1a), 11758 (2a), 11759 (3a), 11761 (5a), 11763 (10a).
    """
    di_codes = {
        "DI_6M": 11756,
        "DI_1A": 11757,
        "DI_2A": 11758,
        "DI_3A": 11759,
        "DI_5A": 11761,
        "DI_10A": 11763,
    }
    codes = list(di_codes.values())
    df = pd.DataFrame()

    try:
        df_raw = sgs.get(codes, start=start, end=end)
        if df_raw is not None and not df_raw.empty:
            df_raw.index = pd.to_datetime(df_raw.index)
            df_raw = df_raw.sort_index()
            df_raw.columns = df_raw.columns.astype(str)

            code_to_key = {str(v): k for k, v in di_codes.items()}
            df = df_raw.rename(columns=code_to_key)

            df = df.sort_index().ffill()
            for c in df.columns:
                df[c] = processing.normalize_percent_series(df[c])
            df.to_csv(CURVA_DI_CACHE_PATH)
    except (SGSError, httpx.ReadTimeout, Exception):
        pass

    if (df is None or df.empty) and CURVA_DI_CACHE_PATH.exists():
        try:
            df = pd.read_csv(CURVA_DI_CACHE_PATH, index_col=0, parse_dates=True)
        except Exception:
            df = pd.DataFrame()

    if df is None or df.empty:
        return pd.DataFrame()

    df = df.loc[(df.index >= pd.to_datetime(start)) & (df.index <= pd.to_datetime(end))]
    return df


TESOURO_URL = (
    "https://www.tesourotransparente.gov.br/ckan/dataset/"
    "df56114f-2e4a-4cc1-8699-d9d3048dabd7/resource/"
    "796079f1-4441-433b-8a41-08175e4060ee/download/PrecoTaxaTesouroDireto.csv"
)


def get_titulos_tesouro_robust(start: date, end: date) -> pd.DataFrame:
    """
    Lê CSV do Tesouro Direto com fallback em cache local.

    Mantém:
    - Tesouro Prefixado (2026, 2029)
    - Tesouro Prefixado com Juros Semestrais (2031)
    - Tesouro IPCA+ (2029, 2035, 2045)
    """
    df = pd.DataFrame()

    try:
        df_raw = pd.read_csv(TESOURO_URL, sep=";", decimal=",", encoding="latin1")
        cols = ["Tipo Titulo", "Data Base", "Data Vencimento", "Taxa Compra Manha"]
        df_raw = df_raw[cols]

        df_raw["Data Base"] = pd.to_datetime(df_raw["Data Base"], dayfirst=True, errors="coerce")
        df_raw["Data Vencimento"] = pd.to_datetime(
            df_raw["Data Vencimento"], dayfirst=True, errors="coerce"
        )
        df_raw = df_raw.dropna(subset=["Data Base", "Data Vencimento"])

        mask = (
            (
                (df_raw["Tipo Titulo"] == "Tesouro Prefixado")
                & (df_raw["Data Vencimento"].dt.year.isin([2026, 2029]))
            )
            | (
                (df_raw["Tipo Titulo"] == "Tesouro Prefixado com Juros Semestrais")
                & (df_raw["Data Vencimento"].dt.year == 2031)
            )
            | (
                (df_raw["Tipo Titulo"] == "Tesouro IPCA+")
                & (df_raw["Data Vencimento"].dt.year.isin([2029, 2035, 2045]))
            )
        )
        df_filt = df_raw.loc[mask].copy()

        df_filt["Ativo"] = (
            df_filt["Tipo Titulo"].str.replace("Tesouro ", "", regex=False)
            + " "
            + df_filt["Data Vencimento"].dt.year.astype(int).astype(str)
        )

        df_pivot = df_filt.pivot_table(
            index="Data Base",
            columns="Ativo",
            values="Taxa Compra Manha",
            aggfunc="last",
        ).sort_index()

        df = df_pivot
        df.to_csv(TITULOS_CACHE_PATH)
    except Exception:
        pass

    if (df is None or df.empty) and TITULOS_CACHE_PATH.exists():
        try:
            df = pd.read_csv(TITULOS_CACHE_PATH, index_col=0, parse_dates=True)
        except Exception:
            df = pd.DataFrame()

    if df is None or df.empty:
        return pd.DataFrame()

    df = df.loc[(df.index >= pd.to_datetime(start)) & (df.index <= pd.to_datetime(end))]
    return df

