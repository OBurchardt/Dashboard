from datetime import date, timedelta


# Séries novas: Tesouro Direto atuais, macro básico, câmbio e Focus
SGS_CODES = {
    # --- PREFIXADOS (LTN e NTN-F) - Tesouro Direto ---
    "LTN_2026": 24951,
    "LTN_2027": 24952,
    "LTN_2028": 24953,
    "NTN_F_2029": 24957,
    "NTN_F_2031": 24958,

    # --- INDEXADOS AO IPCA (NTN-B / Juro Real) - Tesouro Direto ---
    "NTN_B_2026": 24967,  # Curta
    "NTN_B_2030": 24968,  # Intermediária
    "NTN_B_2035": 24969,  # Longa
    "NTN_B_2045": 24970,  # Ultra-longa

    # --- MACRO BÁSICO ---
    "SELIC_META": 432,
    "IPCA_MENSAL": 433,
    # Observação: preferimos buscar no SGS quando disponível; se não, calculamos via composição.
    # O código SGS de IPCA 12m pode variar conforme fonte; a lógica robusta está em data_sources/inflation.py.
    "CAMBIO_USD": 10813,

    # --- EXPECTATIVAS RELATÓRIO FOCUS (forward looking) ---
    "FOCUS_SELIC_2026": 23330,
    "FOCUS_SELIC_2027": 23331,
    "FOCUS_IPCA_2026": 23321,
    "FOCUS_IPCA_2027": 23322,
}


SERIES_LABELS = {
    # Prefixados
    "LTN_2026": "LTN 2026 (Tesouro Pré)",
    "LTN_2027": "LTN 2027 (Tesouro Pré)",
    "LTN_2028": "LTN 2028 (Tesouro Pré)",
    "NTN_F_2029": "NTN-F 2029 (Tesouro Pré c/ cupom)",
    "NTN_F_2031": "NTN-F 2031 (Tesouro Pré c/ cupom)",

    # IPCA+
    "NTN_B_2026": "NTN-B 2026 (Tesouro IPCA+)",
    "NTN_B_2030": "NTN-B 2030 (Tesouro IPCA+)",
    "NTN_B_2035": "NTN-B 2035 (Tesouro IPCA+)",
    "NTN_B_2045": "NTN-B 2045 (Tesouro IPCA+)",

    # Macro
    "SELIC_META": "Selic Meta",
    "IPCA_MENSAL": "IPCA (var. mensal)",
    "IPCA_12M": "IPCA (acum. 12m)",
    "CAMBIO_USD": "Câmbio PTAX – USD/BRL",

    # Curva DI (swap) — vértices em taxa (% a.a.)
    "DI_6M": "DI 6M (swap)",
    "DI_1A": "DI 1A (swap)",
    "DI_2A": "DI 2A (swap)",
    "DI_3A": "DI 3A (swap)",
    "DI_5A": "DI 5A (swap)",
    "DI_10A": "DI 10A (swap)",

    # Focus
    "FOCUS_SELIC_2026": "Focus: Selic 2026",
    "FOCUS_SELIC_2027": "Focus: Selic 2027",
    "FOCUS_IPCA_2026": "Focus: IPCA 2026",
    "FOCUS_IPCA_2027": "Focus: IPCA 2027",
}


def default_date_range():
    """Retorna datas padrão (últimos 5 anos)."""
    end = date.today()
    start = end - timedelta(days=5 * 365)
    return start, end


DEFAULT_START_DATE, DEFAULT_END_DATE = default_date_range()

