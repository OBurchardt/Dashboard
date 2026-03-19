from __future__ import annotations

"""Requisitos de dados (ATIVIDADE) — roadmap

- Atividade real
  - PIB (trimestral)
  - IBC-Br (mensal)
  - Produção Industrial (PIM)
  - Varejo (PMC)
  - Serviços (PMS)

Padrão de entrega:
- DatetimeIndex, ordenado
- colunas: ACTIVITY_*
"""

import pandas as pd


def get_activity_robust(*args, **kwargs) -> pd.DataFrame:
    _ = (args, kwargs)
    return pd.DataFrame()
