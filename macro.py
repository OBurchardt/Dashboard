from __future__ import annotations

from datetime import date
from pathlib import Path

import httpx
import pandas as pd
from bcb import sgs
from bcb.sgs import SGSError

from config import SGS_CODES


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
MACRO_CACHE_PATH = DATA_DIR / "macro_cache.csv"


def get_macro_robust(start: date, end: date) -> pd.DataFrame:
    """
    Busca séries macro básicas (Selic, IPCA, câmbio, Focus) com fallback em cache local.
    """
    macro_keys = [
        "SELIC_META",
        "IPCA_MENSAL",
        "CAMBIO_USD",
        "FOCUS_SELIC_2026",
        "FOCUS_SELIC_2027",
        "FOCUS_IPCA_2026",
        "FOCUS_IPCA_2027",
    ]

    available_keys = [k for k in macro_keys if k in SGS_CODES]
    if not available_keys:
        return pd.DataFrame()

    codes = [SGS_CODES[k] for k in available_keys]
    df = pd.DataFrame()

    try:
        df_raw = sgs.get(codes, start=start, end=end)
        if df_raw is not None and not df_raw.empty:
            df_raw.index = pd.to_datetime(df_raw.index)
            df_raw = df_raw.sort_index()
            df_raw.columns = df_raw.columns.astype(str)

            code_to_key = {str(SGS_CODES[k]): k for k in available_keys}
            df = df_raw.rename(columns=code_to_key)

            # salva / atualiza cache em CSV
            df.to_csv(MACRO_CACHE_PATH)
    except (SGSError, httpx.ReadTimeout, Exception):
        # Se a API falhar, vamos tentar o cache abaixo
        pass

    if (df is None or df.empty) and MACRO_CACHE_PATH.exists():
        try:
            df = pd.read_csv(MACRO_CACHE_PATH, index_col=0, parse_dates=True)
        except Exception:
            df = pd.DataFrame()

    if df is None or df.empty:
        return pd.DataFrame()

    df = df.loc[(df.index >= pd.to_datetime(start)) & (df.index <= pd.to_datetime(end))]
    return df

