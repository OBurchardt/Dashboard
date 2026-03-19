from __future__ import annotations

from datetime import date
from typing import List

import pandas as pd
import streamlit as st

import charts
import data_fetcher
import processing
from config import (
    DEFAULT_END_DATE,
    DEFAULT_START_DATE,
    SERIES_LABELS,
    SGS_CODES,
)


def render_historicals() -> None:
    st.subheader("Históricos – Brasil")
    st.markdown(
        "Visualização de séries históricas: **taxas domésticas**, **Tesouro Direto** e **Focus**."
    )

    st.sidebar.header("Filtros")
    st.sidebar.caption("Dica: mantenha janelas menores para carregamento mais rápido.")
    start_date = st.sidebar.date_input("Data inicial", value=DEFAULT_START_DATE)
    end_date = st.sidebar.date_input("Data final", value=DEFAULT_END_DATE)

    if isinstance(start_date, list):
        start_date = start_date[0]
    if isinstance(end_date, list):
        end_date = end_date[0]

    if start_date > end_date:
        st.sidebar.error("Data inicial não pode ser maior que a data final.")
        return

    categoria = st.sidebar.selectbox(
        "Categoria de séries (Brasil)",
        [
            "Todas",
            "Monetária",
            "Inflação",
            "Emprego",
            "Atividade",
            "Fiscal",
            "Títulos públicos",
        ],
    )

    all_keys: List[str] = list(SGS_CODES.keys())
    default_selected = ["SELIC_META", "IPCA_MENSAL"]

    def filtra_por_categoria(keys: list[str], cat: str) -> list[str]:
        if cat == "Todas":
            return keys
        if cat == "Monetária":
            return [
                k
                for k in keys
                if k.startswith(("LTN_", "NTN_F_", "NTN_B_", "DI_"))
                or k == "SELIC_META"
            ]
        if cat == "Inflação":
            return [k for k in keys if "IPCA" in k]
        if cat == "Títulos públicos":
            return [k for k in keys if k.startswith(("LTN_", "NTN_F_", "NTN_B_"))]
        return keys

    filtered_keys = filtra_por_categoria(all_keys, categoria)
    series_options = {
        SERIES_LABELS[k]: k for k in filtered_keys if k in SERIES_LABELS
    }

    selected_labels = st.sidebar.multiselect(
        "Séries para comparar (Brasil)",
        options=list(series_options.keys()),
        default=[
            lbl
            for lbl in series_options.keys()
            if series_options[lbl] in default_selected
        ],
    )

    with st.spinner("Carregando dados domésticos (BCB / Tesouro)..."):
        df_raw = data_fetcher.get_base_series(start=start_date, end=end_date)

    if df_raw.empty:
        st.warning("Não há dados domésticos disponíveis para o período selecionado.")
        return

    df_aligned = processing.align_and_fill(df_raw)

    st.markdown("#### Snapshot (último dado disponível)")
    last_dt = df_aligned.dropna(how="all").index.max()
    if pd.isna(last_dt):
        st.info("Sem dados para exibir métricas.")
    else:
        def _metric(key: str, fmt: str = "{:.2f}%") -> tuple[str, str | None, str | None]:
            if key not in df_aligned.columns:
                return SERIES_LABELS.get(key, key), None, None
            s = df_aligned[key].dropna()
            if s.empty:
                return SERIES_LABELS.get(key, key), None, None
            val = float(s.loc[last_dt]) if last_dt in s.index else float(s.iloc[-1])
            prev = s.iloc[-22] if len(s) >= 22 else s.iloc[0]
            delta = val - float(prev)
            return SERIES_LABELS.get(key, key), fmt.format(val), f"{delta:+.2f}pp"

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            label, value, delta = _metric("SELIC_META")
            st.metric(label, value=value, delta=delta)
        with m2:
            label, value, delta = _metric("IPCA_12M")
            st.metric(label, value=value, delta=delta)
        with m3:
            label, value, delta = _metric("CAMBIO_USD", fmt="{:.4f}")
            st.metric(label, value=value, delta=None)
        with m4:
            label, value, delta = _metric("DI_1A")
            st.metric(label, value=value, delta=delta)

    selected_keys = [series_options[lbl] for lbl in selected_labels]

    tab_individual, tab_comparacao, tab_tabela, tab_breakeven, tab_macro = st.tabs(
        [
            "Série individual",
            "Comparação",
            "Tabela / Excel",
            "Breakeven",
            "Painéis por categoria",
        ]
    )

    with tab_individual:
        st.subheader("Visualização de série individual – Brasil")
        if not series_options:
            st.info("Nenhuma série disponível para exibição.")
        else:
            default_label = next(
                (
                    lbl
                    for lbl in series_options.keys()
                    if series_options[lbl] in default_selected
                ),
                list(series_options.keys())[0],
            )
            selected_single_label = st.selectbox(
                "Escolha a série",
                options=list(series_options.keys()),
                index=list(series_options.keys()).index(default_label),
            )
            single_key = series_options[selected_single_label]
            if single_key in df_aligned.columns:
                fig_single = charts.line_comparison_chart(
                    df_aligned,
                    columns=[single_key],
                    title=f"Série: {selected_single_label}",
                )
                st.plotly_chart(fig_single, use_container_width=True)
            else:
                st.info("Não há dados para a série selecionada nesse período.")

    with tab_comparacao:
        st.subheader("Comparação de séries – Brasil")
        if not selected_keys:
            st.info("Selecione ao menos uma série na barra lateral para comparar.")
        else:
            fig_comp = charts.line_comparison_chart(
                df_aligned,
                columns=selected_keys,
                title="Séries domésticas selecionadas",
            )
            st.plotly_chart(fig_comp, use_container_width=True)

    with tab_tabela:
        st.subheader("Tabela de dados – Brasil")
        df_display = df_aligned.rename(columns=SERIES_LABELS)
        st.dataframe(df_display, use_container_width=True, height=520)

        excel_bytes = processing.dataframe_to_excel_bytes(df_aligned)
        with st.expander("Exportação"):
            st.download_button(
                label="Baixar dados em Excel (nomes amigáveis)",
                data=excel_bytes,
                file_name="macro_brasil.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
            )

    with tab_breakeven:
        st.subheader("Inflação Implícita (Breakeven) – Brasil")

        available_cols = set(df_aligned.columns)
        nominal_candidates = [
            k
            for k in all_keys
            if (k.startswith("LTN_") or k.startswith("NTN_F_")) and k in available_cols
        ]
        real_candidates = [
            k for k in all_keys if k.startswith("NTN_B_") and k in available_cols
        ]

        col_n, col_r = st.columns(2)
        with col_n:
            nominal_choice = (
                st.selectbox(
                    "Vencimento nominal (LTN/NTN-F)",
                    options=nominal_candidates,
                    format_func=lambda k: SERIES_LABELS.get(k, k),
                )
                if nominal_candidates
                else None
            )
        with col_r:
            real_choice = (
                st.selectbox(
                    "Vencimento real (NTN-B)",
                    options=real_candidates,
                    format_func=lambda k: SERIES_LABELS.get(k, k),
                )
                if real_candidates
                else None
            )

        if not nominal_choice or not real_choice:
            st.info(
                "Selecione ao menos um vencimento nominal (LTN/NTN-F) e "
                "um real (NTN-B) para visualizar o breakeven."
            )
        else:
            be_series = processing.calculate_breakeven(
                df_aligned[nominal_choice],
                df_aligned[real_choice],
            )
            if be_series.empty:
                st.info(
                    "Não foi possível calcular o breakeven com os dados disponíveis. "
                    "Tente ajustar o período ou escolher outros vencimentos."
                )
            else:
                fig_be = charts.breakeven_chart(
                    be_series,
                    title=(
                        f"Breakeven: {SERIES_LABELS.get(nominal_choice, nominal_choice)} "
                        f"vs {SERIES_LABELS.get(real_choice, real_choice)}"
                    ),
                )
                st.plotly_chart(fig_be, use_container_width=True)

    with tab_macro:
        st.subheader("Painéis por categoria – Brasil")

        cols_all = list(df_aligned.columns)
        cat_map = {
            "Monetária": [
                c
                for c in cols_all
                if c.startswith(("LTN_", "NTN_F_", "NTN_B_", "DI_"))
                or c == "SELIC_META"
            ],
            "Inflação": [c for c in cols_all if "IPCA" in c],
            "Emprego": [c for c in cols_all if c.startswith("LABOR_")],
            "Atividade": [c for c in cols_all if c.startswith("ACTIVITY_")],
            "Fiscal": [c for c in cols_all if c.startswith("FISCAL_")],
            "Títulos públicos": [
                c for c in cols_all if c.startswith(("LTN_", "NTN_F_", "NTN_B_"))
            ],
        }

        cat_escolhida = st.selectbox(
            "Tema do painel (Brasil)",
            options=list(cat_map.keys()),
            index=list(cat_map.keys()).index("Monetária"),
        )

        cols_cat = [
            c for c in cat_map.get(cat_escolhida, []) if c in df_aligned.columns
        ]

        if not cols_cat:
            st.info(
                "Ainda não há séries configuradas para esta categoria ou não há "
                "dados no período selecionado."
            )
        else:
            fig_cat = charts.line_comparison_chart(
                df_aligned,
                columns=cols_cat,
                title=f"Séries – {cat_escolhida}",
            )
            st.plotly_chart(fig_cat, use_container_width=True)

