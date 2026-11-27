"""
MediQueue – Hospital Appointment & Queue Analytics Dashboard
------------------------------------------------------------
Main Streamlit entry point displaying KPI cards, date and department filters,
and interactive Plotly analytics charts.
"""

import html
import streamlit as st

from src.analytics import (
    get_daily_trends,
    get_department_workload,
    get_kpi_summary,
)
from src.charts import (
    create_daily_trend_chart,
    create_department_workload_chart,
    create_status_distribution_chart,
    create_waiting_time_chart,
)
from src.db import (
    DB_PATH,
    fetch_appointments,
    fetch_date_bounds,
    fetch_departments,
)
from src.styles import apply_custom_styles
from src.translations import (
    DEFAULT_LANGUAGE,
    DEPARTMENT_OPTIONS,
    LANGUAGES,
    translate,
    translate_department,
)


def render_kpi_card(label: str, value: str, subtext: str) -> None:
    """Render a single white SaaS-style KPI card using MediQueue CSS classes."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_subtext = html.escape(subtext)
    st.markdown(
        f"""
        <div class="mq-kpi-card">
            <div class="mq-kpi-label">{safe_label}</div>
            <div class="mq-kpi-value">{safe_value}</div>
            <p class="mq-kpi-subtext">{safe_subtext}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header(language: str) -> None:
    """Render the clean dashboard header."""
    st.markdown(
        f"""
        <div class="mq-header">
            <h1 class="mq-title">MediQueue</h1>
            <p class="mq-subtitle">{html.escape(translate("subtitle", language))}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Run the MediQueue Streamlit dashboard."""
    language = st.session_state.get("dashboard_language", DEFAULT_LANGUAGE)
    if language not in LANGUAGES:
        language = DEFAULT_LANGUAGE

    st.set_page_config(
        page_title=translate("page_title", language),
        layout="wide",
        initial_sidebar_state="expanded",
    )
    apply_custom_styles()

    with st.sidebar:
        language = st.selectbox(
            translate("language", language),
            options=LANGUAGES,
            index=LANGUAGES.index(language),
            key="dashboard_language",
            help=translate("language_help", language),
        )
        st.subheader(translate("filters", language))

    render_header(language)

    # Load filter metadata from SQLite
    try:
        min_date, max_date = fetch_date_bounds()
        departments = fetch_departments()
    except FileNotFoundError:
        st.error(translate("database_missing", language).format(path=DB_PATH))
        st.stop()

    if min_date is None or max_date is None or not departments:
        st.info(translate("no_database_records", language))
        st.stop()

    # Sidebar: keep only Date Range and Department filters
    with st.sidebar:
        date_selection = st.date_input(
            translate("date_range", language),
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="appointment_date_range",
            help=translate("date_range_help", language),
        )

        # Handle single-date intermediate selection gracefully
        if isinstance(date_selection, tuple) and len(date_selection) == 2:
            start_date, end_date = date_selection
        elif isinstance(date_selection, tuple) and len(date_selection) == 1:
            start_date = end_date = date_selection[0]
        elif not isinstance(date_selection, tuple) and date_selection is not None:
            start_date = end_date = date_selection
        else:
            start_date, end_date = min_date, max_date

        selected_department_value = st.session_state.get(
            "selected_department_value", DEPARTMENT_OPTIONS[0]
        )
        if selected_department_value not in DEPARTMENT_OPTIONS:
            selected_department_value = DEPARTMENT_OPTIONS[0]

        department_labels = tuple(
            translate_department(value, language) for value in DEPARTMENT_OPTIONS
        )
        selected_department_label = st.selectbox(
            translate("department", language),
            options=department_labels,
            index=DEPARTMENT_OPTIONS.index(selected_department_value),
            key=f"department_filter_{language}",
            help=translate("department_help", language),
        )
        selected_department = DEPARTMENT_OPTIONS[
            department_labels.index(selected_department_label)
        ]
        st.session_state["selected_department_value"] = selected_department
        st.caption(translate("filter_note", language))

    if start_date > end_date:
        st.warning(translate("date_range_invalid", language))
        st.stop()

    # Query filtered appointments and compute analytics
    df = fetch_appointments(
        start_date=start_date,
        end_date=end_date,
        departments=(
            None if selected_department == "All Departments" else [selected_department]
        ),
    )
    kpis = get_kpi_summary(df)
    workload_df = get_department_workload(df)
    trends_df = get_daily_trends(df)

    # Top Row: Four KPI Cards
    total = kpis["total_appointments"]
    completed = kpis["completed_appointments"]
    cancelled = kpis["cancelled_appointments"]
    avg_wait = kpis["avg_waiting_time_minutes"]

    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0.0
    wait_display = (
        f"{avg_wait:.1f} {translate('minutes', language)}"
        if avg_wait is not None
        else translate("not_available", language)
    )
    wait_subtext = (
        translate("wait_kpi_detail", language)
        if avg_wait is not None
        else translate("wait_kpi_detail_empty", language)
    )

    with st.container(key="mq-kpi-grid"):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            render_kpi_card(
                translate("total_appointments", language),
                f"{total:,}",
                translate("total_kpi_detail", language).format(
                    scheduled=f"{kpis['scheduled_appointments']:,}",
                    no_show=f"{kpis['noshow_appointments']:,}",
                ),
            )
        with col2:
            render_kpi_card(
                translate("completed_appointments", language),
                f"{completed:,}",
                translate("completed_kpi_detail", language).format(
                    percent=f"{completion_rate:.1f}"
                ),
            )
        with col3:
            render_kpi_card(
                translate("cancelled_appointments", language),
                f"{cancelled:,}",
                translate("cancelled_kpi_detail", language).format(
                    percent=f"{kpis['cancellation_rate']:.2f}"
                ),
            )
        with col4:
            render_kpi_card(
                translate("average_wait_time", language),
                wait_display,
                wait_subtext,
            )

    if df.empty:
        st.info(translate("no_filter_results", language))

    # Charts Grid (2x2)
    section_title = html.escape(translate("section_analytics", language))
    st.markdown(
        f'<div class="mq-section-title">{section_title}</div>',
        unsafe_allow_html=True,
    )
    plotly_config = {"displayModeBar": False}

    with st.container(key="mq-chart-grid"):
        row1_left, row1_right = st.columns(2)
        with row1_left:
            st.plotly_chart(
                create_daily_trend_chart(trends_df, language),
                width="stretch",
                config=plotly_config,
            )
        with row1_right:
            st.plotly_chart(
                create_department_workload_chart(workload_df, language),
                width="stretch",
                config=plotly_config,
            )

        row2_left, row2_right = st.columns(2)
        with row2_left:
            st.plotly_chart(
                create_status_distribution_chart(workload_df, language),
                width="stretch",
                config=plotly_config,
            )
        with row2_right:
            st.plotly_chart(
                create_waiting_time_chart(workload_df, language),
                width="stretch",
                config=plotly_config,
            )


if __name__ == "__main__":
    main()

