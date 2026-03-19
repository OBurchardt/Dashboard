from __future__ import annotations

"""
Requisitos de dados (INFLAÇÃO) — roadmap

- IPCA cheio
  - **IPCA (var. mensal)**: preferencialmente via SGS (já existe `IPCA_MENSAL`).
  - **IPCA (acum. 12m / anualizado 12 meses)**: preferencialmente via SGS (série "acumulado 12 meses").
    - Fallback: composição geométrica da variação mensal em janela de 12 meses.

- Núcleos de inflação (cores)
  - Núcleo de dupla ponderação (SGS/BCB OpenData)
  - Núcleo de médias aparadas (SGS/BCB OpenData)
  - Núcleo de exclusão (SGS/BCB OpenData)
  - Difusão do IPCA (SGS/BCB OpenData)

Padrão de entrega (tidy/temporal):
- índice: `DatetimeIndex` (timezone-naive), ordenado crescente
- colunas: códigos estáveis (ex.: `IPCA_MENSAL`, `IPCA_12M`, `IPCA_NUCLEO_*`)
- valores: percentuais em nível (ex.: 0.45 para 0,45%), não fração
"""

from datetime import date

import numpy as np
import pandas as pd
from bcb import sgs

from config import SGS_CODES


def _compose_12m_from_monthly(ipca_m: pd.Series) -> pd.Series:
    """
    Composição geométrica em 12 meses a partir de variação mensal em %.
    Retorna % acumulado 12m.
    """
    if ipca_m is None or ipca_m.empty:
        return pd.Series(dtype=float, name="IPCA_12M")
    s = ipca_m.astype(float).sort_index()
    gross = 1.0 + (s / 100.0)
    roll = gross.rolling(12, min_periods=12).apply(np.prod, raw=True)
    out = (roll - 1.0) * 100.0
    out.name = "IPCA_12M"
    return out


def get_inflation_robust(start: date, end: date) -> pd.DataFrame:
    """
    Entrega um DataFrame com colunas de inflação (IPCA mensal e 12m).
    Mantém o app resiliente: tenta SGS para IPCA 12m, senão compõe via IPCA mensal.
    """
    cols: dict[str, pd.Series] = {}

    # IPCA mensal (já padronizado no config)
    if "IPCA_MENSAL" in SGS_CODES:
        s_ipca_m = sgs.get(SGS_CODES["IPCA_MENSAL"], start=start, end=end)
        if s_ipca_m is not None and not s_ipca_m.empty:
            s_ipca_m.index = pd.to_datetime(s_ipca_m.index)
            s_ipca_m = s_ipca_m.sort_index().astype(float)
            s_ipca_m.name = "IPCA_MENSAL"
            cols["IPCA_MENSAL"] = s_ipca_m

    # IPCA 12m (tentativa via SGS; fallback via composição)
    s_ipca_12m = None
    for candidate_code in (
        SGS_CODES.get("IPCA_12M"),
        13522,  # tentativa comum em bases brasileiras (mantido como best-effort)
        189,  # outro candidato frequente em listas antigas (best-effort)
    ):
        if not candidate_code:
            continue
        try:
            s_try = sgs.get(int(candidate_code), start=start, end=end)
        except Exception:
            continue
        if s_try is not None and not s_try.empty:
            s_try.index = pd.to_datetime(s_try.index)
            s_try = s_try.sort_index().astype(float)
            s_try.name = "IPCA_12M"
            s_ipca_12m = s_try
            break

    if s_ipca_12m is None or s_ipca_12m.empty:
        if "IPCA_MENSAL" in cols:
            s_ipca_12m = _compose_12m_from_monthly(cols["IPCA_MENSAL"])

    if s_ipca_12m is not None and not s_ipca_12m.empty:
        cols["IPCA_12M"] = s_ipca_12m

    if not cols:
        return pd.DataFrame()

    df = pd.concat(cols.values(), axis=1).sort_index()
    df = df.loc[(df.index >= pd.to_datetime(start)) & (df.index <= pd.to_datetime(end))]
    return df


