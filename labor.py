from __future__ import annotations

"""Requisitos de dados (EMPREGO) — roadmap

- Mercado de trabalho
  - PNAD: desemprego, participação, ocupação
  - CAGED: saldo, admissões, desligamentos
  - Rendimentos

Padrão de entrega:
- DatetimeIndex, ordenado
- colunas: LABOR_*
"""

import pandas as pd


def get_labor_robust(*args, **kwargs) -> pd.DataFrame:
    _ = (args, kwargs)
    return pd.DataFrame()
