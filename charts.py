from __future__ import annotations

from typing import Iterable, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _apply_finance_theme(fig: go.Figure, *, y_is_percent: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        legend_title_text="Séries",
        margin=dict(l=10, r=10, t=60, b=10),
    )
    fig.update_xaxes(
        title_text="Data",
        showgrid=True,
        tickformat="%d/%m/%Y",
    )
    if y_is_percent:
        fig.update_yaxes(
            title_text="%",
            tickformat=".2f",
            ticksuffix="%",
            showgrid=True,
        )
    else:
        fig.update_yaxes(showgrid=True)
    return fig


def line_comparison_chart(
    df: pd.DataFrame,
    columns: Iterable[str],
    title: str,
) -> go.Figure:
    """
    Gráfico de linha comparando séries ao longo do tempo.
    """
    if df is None or df.empty:
        return go.Figure()

    cols = [c for c in columns if c in df.columns]
    if not cols:
        return go.Figure()

    fig = px.line(
        df[cols],
        x=df.index,
        y=cols,
        labels={"value": "%", "index": "Data", "variable": "Série"},
        title=title,
    )
    return _apply_finance_theme(fig, y_is_percent=True)


def breakeven_chart(
    series: pd.Series,
    title: str = "Inflação Implícita (Breakeven)",
) -> go.Figure:
    """
    Gráfico de linha da inflação implícita ao longo do tempo.
    """
    if series is None or series.empty:
        return go.Figure()

    df = series.to_frame(name="Breakeven")
    fig = px.line(
        df,
        x=df.index,
        y="Breakeven",
        labels={"Breakeven": "%", "index": "Data"},
        title=title,
    )
    return _apply_finance_theme(fig, y_is_percent=True)


def curve_by_maturity_chart(
    df_curve: pd.DataFrame,
    date_filter: Optional[pd.Timestamp] = None,
    title: str = "Curva de Juros por Vencimento",
) -> go.Figure:
    """
    Plota curva por vencimento em uma data específica (ou última disponível).
    Espera DataFrame com índice de data e colunas representando vencimentos.
    """
    if df_curve is None or df_curve.empty:
        return go.Figure()

    if date_filter is None:
        date_filter = df_curve.index.max()

    if date_filter not in df_curve.index:
        # Usa a data mais próxima anterior
        date_filter = df_curve.index[df_curve.index <= date_filter].max()

    row = df_curve.loc[date_filter].dropna()
    if row.empty:
        return go.Figure()

    fig = px.line(
        x=row.index,
        y=row.values,
        labels={"x": "Vencimento", "y": "Taxa (%)"},
        title=title + f" - {date_filter.date()}",
        markers=True,
    )
    fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=60, b=10))
    fig.update_yaxes(title_text="%", tickformat=".2f", ticksuffix="%")
    fig.update_xaxes(title_text="Vencimento")
    return fig

