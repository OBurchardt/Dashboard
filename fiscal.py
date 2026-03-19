from __future__ import annotations

"""Requisitos de dados (FISCAL) — roadmap

- Setor público
  - Resultado primário/nominal
  - Dívida bruta/líquida (% PIB)
  - Receitas e despesas

Padrão de entrega:
- DatetimeIndex, ordenado
- colunas: FISCAL_*
"""

import pandas as pd


def get_fiscal_robust(*args, **kwargs) -> pd.DataFrame:
    _ = (args, kwargs)
    return pd.DataFrame()
