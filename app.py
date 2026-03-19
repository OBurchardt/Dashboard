import streamlit as st

from ui_historicals import render_historicals
from ui_forecasts import render_forecasts


st.set_page_config(page_title="Dashboard Macro Brasil", layout="wide")


def main() -> None:
    st.title("Macro Dashboard")

    # Abas de alto nível
    tab_historicals, tab_forecasts = st.tabs(["Historicals", "Forecasts"])

    # --------- HISTORICALS ---------
    with tab_historicals:
        render_historicals()

    with tab_forecasts:
        render_forecasts()


if __name__ == "__main__":
    main()

