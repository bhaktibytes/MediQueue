"""
MediQueue Styles Module
-----------------------
Provides lightweight, minimal SaaS-style CSS for the Streamlit dashboard
using the approved warm beige, soft olive, primary olive, and forest green theme.
"""

import streamlit as st


THEME_COLORS = {
    "background": "#F5F2E9",
    "soft_olive": "#E5E8DC",
    "primary_olive": "#596B4F",
    "forest_green": "#26372D",
    "white": "#FFFFFF",
    "border": "#DCE0D2",
    "muted_text": "#5B685F",
}


def load_custom_css() -> str:
    """Return the custom CSS string for MediQueue's SaaS dashboard layout."""
    return f"""
    /* Global canvas and typography */
    .stApp {{
        background-color: {THEME_COLORS["background"]};
        color: {THEME_COLORS["forest_green"]};
        font-family: Inter, -apple-system, BlinkMacSystemFont, "Nirmala UI", Mangal, "Segoe UI", Roboto, sans-serif;
    }}

    .block-container {{
        padding: 1.25rem 1.5rem 1.75rem;
        max-width: none;
    }}

    h1, h2, h3, h4, p, label, span {{
        color: {THEME_COLORS["forest_green"]};
    }}

    /* Sidebar styling */
    [data-testid="stSidebar"] {{
        background-color: {THEME_COLORS["soft_olive"]};
        border-right: 1px solid {THEME_COLORS["border"]};
        width: 260px !important;
        min-width: 260px !important;
        max-width: 260px !important;
    }}

    [data-testid="stSidebar"] .block-container {{
        padding: 1.1rem 0.3rem;
    }}

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label {{
        color: {THEME_COLORS["forest_green"]};
    }}

    /* Clean white inputs inside sidebar filters */
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-testid="stDateInput"] input {{
        background-color: {THEME_COLORS["white"]} !important;
        border: 1px solid {THEME_COLORS["border"]} !important;
        border-radius: 8px !important;
        color: {THEME_COLORS["forest_green"]} !important;
    }}

    [data-testid="stSidebar"] [data-baseweb="select"] > div {{
        min-height: 2.85rem;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInput"] input {{
        min-height: 2.65rem;
        padding-left: 0.3rem !important;
        padding-right: 0.2rem !important;
        font-size: 0.8rem;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInputField"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] .react-aria-ComboBox {{
        background-color: {THEME_COLORS["white"]} !important;
        border: 1px solid {THEME_COLORS["border"]} !important;
        border-radius: 8px !important;
        color: {THEME_COLORS["forest_green"]} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInputField"]:focus-within,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] .react-aria-ComboBox:focus-within {{
        border-color: {THEME_COLORS["primary_olive"]} !important;
        box-shadow: 0 0 0 1px {THEME_COLORS["primary_olive"]} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInputFieldsScroller"] [role="spinbutton"],
    [data-testid="stSidebar"] [data-testid="stDateInputFieldsScroller"] > span,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] input[role="combobox"] {{
        color: {THEME_COLORS["forest_green"]} !important;
        font-size: 0.73rem !important;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInputFieldsScroller"] [role="spinbutton"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] input[role="combobox"] {{
        background-color: transparent !important;
    }}

    [data-testid="stSidebar"] [data-testid="stSelectbox"] .react-aria-ComboBox [role="group"] {{
        background-color: {THEME_COLORS["white"]} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stSelectbox"] .react-aria-ComboBox button {{
        color: {THEME_COLORS["forest_green"]} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] {{
        flex: 1 1 0;
        min-width: 0;
    }}

    [data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] {{
        color: {THEME_COLORS["forest_green"]} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: {THEME_COLORS["muted_text"]};
        font-size: 0.8rem;
        line-height: 1.4;
    }}

    /* Header section */
    .mq-header {{
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid {THEME_COLORS["border"]};
    }}

    .mq-title {{
        font-size: 2rem;
        font-weight: 700;
        color: {THEME_COLORS["forest_green"]};
        margin: 0 0 0.15rem 0;
        letter-spacing: -0.02em;
    }}

    .mq-subtitle {{
        font-size: 0.95rem;
        color: {THEME_COLORS["muted_text"]};
        margin: 0;
    }}

    /* White SaaS KPI cards */
    .mq-kpi-card {{
        background-color: {THEME_COLORS["white"]};
        border: 1px solid {THEME_COLORS["border"]};
        border-radius: 10px;
        padding: 1rem 1.1rem;
        box-shadow: 0 2px 8px rgba(38, 55, 45, 0.05);
        min-height: 132px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}

    .mq-kpi-label {{
        font-size: 0.84rem;
        font-weight: 600;
        color: {THEME_COLORS["muted_text"]};
        margin-bottom: 0.45rem;
    }}

    .mq-kpi-value {{
        font-size: 1.9rem;
        font-weight: 700;
        color: {THEME_COLORS["forest_green"]};
        line-height: 1.2;
        margin-bottom: 0.35rem;
    }}

    .mq-kpi-subtext {{
        font-size: 0.82rem;
        color: {THEME_COLORS["primary_olive"]};
        font-weight: 500;
        margin: 0;
        line-height: 1.35;
    }}

    /* Chart card container styling */
    [data-testid="stPlotlyChart"] {{
        background-color: {THEME_COLORS["white"]};
        border: 1px solid {THEME_COLORS["border"]};
        border-radius: 10px;
        padding: 0.35rem 0.45rem 0.2rem;
        box-shadow: 0 2px 8px rgba(38, 55, 45, 0.05);
    }}

    /* Section spacing */
    .mq-section-title {{
        font-size: 1.05rem;
        font-weight: 600;
        color: {THEME_COLORS["forest_green"]};
        margin: 0.9rem 0 0.6rem;
    }}

    @media (min-width: 601px) and (max-width: 1100px) {{
        .st-key-mq-kpi-grid [data-testid="stHorizontalBlock"] {{
            flex-wrap: wrap;
        }}

        .st-key-mq-kpi-grid [data-testid="stColumn"] {{
            flex: 1 1 calc(50% - 0.5rem) !important;
            width: calc(50% - 0.5rem) !important;
            max-width: calc(50% - 0.5rem) !important;
            min-width: calc(50% - 0.5rem) !important;
        }}
    }}

    @media (max-width: 1000px) {{
        .st-key-mq-chart-grid [data-testid="stHorizontalBlock"] {{
            flex-direction: column;
            gap: 1rem;
        }}

        .st-key-mq-chart-grid [data-testid="stColumn"] {{
            flex: 1 1 100% !important;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 100% !important;
        }}
    }}

    @media (max-width: 600px) {{
        .st-key-mq-kpi-grid [data-testid="stHorizontalBlock"] {{
            flex-direction: column;
        }}

        .st-key-mq-kpi-grid [data-testid="stColumn"] {{
            flex: 1 1 100% !important;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 100% !important;
        }}
    }}

    /* Responsive adjustments for smaller screens */
    @media (max-width: 768px) {{
        .block-container {{
            padding: 1rem 0.85rem 1.25rem;
        }}

        [data-testid="stSidebar"] {{
            min-width: 0 !important;
            max-width: 85vw !important;
            width: 260px !important;
        }}

        .mq-title {{
            font-size: 1.5rem;
        }}

        .mq-kpi-value {{
            font-size: 1.45rem;
        }}

        .mq-kpi-card {{
            min-height: 122px;
            padding: 0.85rem;
        }}
    }}

    @media (min-width: 601px) and (max-width: 768px) {{
        .mq-kpi-card {{
            min-height: 134px;
        }}
    }}
    """


def apply_custom_styles() -> None:
    """Inject MediQueue custom CSS into the active Streamlit app."""
    st.markdown(f"<style>{load_custom_css()}</style>", unsafe_allow_html=True)
