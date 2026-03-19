from __future__ import annotations

from typing import Literal

import pandas as pd


def get_international_robust(
    indicator: Literal["gdp", "unemployment", "inflation", "interest_rate"] | None = None,
) -> pd.DataFrame:
    """
    Stub temporário para dados internacionais.

    Retorna DataFrame vazio; o painel internacional do app trata esse caso
    mostrando uma mensagem amigável. Depois podemos preencher com OECD.
    """
    _ = indicator  # mantido para compatibilidade de assinatura
    return pd.DataFrame()

