"""
MediQueue Charts Module
-----------------------
Builds clean, minimal, interactive Plotly visualizations styled with the
MediQueue warm beige, soft olive, primary olive, and forest green palette.
"""

import pandas as pd
import plotly.graph_objects as go

from src.translations import (
    DEFAULT_LANGUAGE,
    translate,
    translate_department,
)


# Approved MediQueue Color Palette
PALETTE = {
    "beige": "#F5F2E9",
    "soft_olive": "#E5E8DC",
    "primary_olive": "#596B4F",
    "forest_green": "#26372D",
    "muted_sage": "#9BA88D",
    "warm_sand": "#C9C2B2",
    "white": "#FFFFFF",
    "grid": "#ECEEE7",
    "muted_text": "#5B685F",
}

FONT_FAMILY = (
    "Inter, -apple-system, BlinkMacSystemFont, 'Nirmala UI', Mangal, "
    "'Segoe UI', Roboto, sans-serif"
)


def _localized_departments(
    df: pd.DataFrame, language: str
) -> pd.Series:
    """Translate department names for chart display without changing data."""
    return df["department"].map(
        lambda department: translate_department(department, language)
    )


def _apply_base_layout(
    fig: go.Figure,
    title: str,
    xaxis_title: str = "",
    yaxis_title: str = "",
    height: int = 390,
) -> go.Figure:
    """Apply consistent SaaS-style layout, typography, and minimal gridlines."""
    fig.update_layout(
        title={
            "text": title,
            "x": 0.0,
            "xanchor": "left",
            "font": {"size": 16, "color": PALETTE["forest_green"], "family": FONT_FAMILY},
        },
        paper_bgcolor=PALETTE["white"],
        plot_bgcolor=PALETTE["white"],
        font={"family": FONT_FAMILY, "size": 12, "color": PALETTE["forest_green"]},
        height=height,
        margin={"l": 54, "r": 32, "t": 60, "b": 72},
        hovermode="closest",
        xaxis={
            "title": {"text": xaxis_title, "font": {"size": 12, "color": PALETTE["muted_text"]}},
            "showgrid": False,
            "linecolor": PALETTE["soft_olive"],
            "tickfont": {"color": PALETTE["muted_text"]},
            "automargin": True,
        },
        yaxis={
            "title": {"text": yaxis_title, "font": {"size": 12, "color": PALETTE["muted_text"]}},
            "showgrid": True,
            "gridcolor": PALETTE["grid"],
            "gridwidth": 1,
            "zeroline": False,
            "tickfont": {"color": PALETTE["muted_text"]},
            "automargin": True,
        },
    )
    return fig


def _create_empty_chart(title: str, message: str, height: int = 390) -> go.Figure:
    """Return a clean empty-state Plotly figure when no data matches the filters."""
    fig = go.Figure()
    _apply_base_layout(fig, title=title, height=height)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 13, "color": PALETTE["muted_text"], "family": FONT_FAMILY},
    )
    return fig


def create_daily_trend_chart(
    trends_df: pd.DataFrame | None,
    language: str = DEFAULT_LANGUAGE,
) -> go.Figure:
    """Create a line chart showing daily appointment volume over time."""
    title = translate("chart_daily", language)
    if trends_df is None or trends_df.empty:
        return _create_empty_chart(title, translate("no_appointments_chart", language))

    df = trends_df.sort_values("appointment_date").copy()

    fig = go.Figure(
        data=[
            go.Scatter(
                x=df["appointment_date"],
                y=df["total_appointments"],
                mode="lines+markers",
                name=translate("axis_appointments", language),
                line={"color": PALETTE["primary_olive"], "width": 2.5},
                marker={"color": PALETTE["forest_green"], "size": 6},
                fill="tozeroy",
                fillcolor="rgba(89, 107, 79, 0.08)",
                hovertemplate=(
                    f"<b>%{{x|%Y-%m-%d}}</b><br>"
                    f"{translate('axis_appointments', language)}: %{{y}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    _apply_base_layout(
        fig,
        title=title,
        xaxis_title=translate("axis_date", language),
        yaxis_title=translate("axis_appointments", language),
        height=390,
    )
    fig.update_xaxes(
        tickformat="%d/%m",
        tickangle=0,
        nticks=7,
        automargin=True,
        tickfont={"size": 12},
    )
    fig.update_yaxes(rangemode="tozero", automargin=True)
    return fig


def create_department_workload_chart(
    workload_df: pd.DataFrame | None,
    language: str = DEFAULT_LANGUAGE,
) -> go.Figure:
    """Create a horizontal bar chart comparing total appointments across departments."""
    title = translate("chart_workload", language)
    if workload_df is None or workload_df.empty:
        return _create_empty_chart(title, translate("no_appointments_chart", language))

    # Sort ascending so the busiest department renders at the top
    df = workload_df.sort_values("total_appointments", ascending=True).copy()
    display_departments = _localized_departments(df, language)

    fig = go.Figure(
        data=[
            go.Bar(
                x=df["total_appointments"],
                y=display_departments,
                orientation="h",
                name=translate("axis_appointments", language),
                marker={"color": PALETTE["primary_olive"]},
                text=df["total_appointments"],
                textposition="outside",
                textfont={"color": PALETTE["forest_green"], "size": 12},
                cliponaxis=False,
                hovertemplate=(
                    f"<b>%{{y}}</b><br>"
                    f"{translate('axis_appointments', language)}: %{{x}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    _apply_base_layout(
        fig,
        title=title,
        xaxis_title=translate("axis_appointments", language),
        yaxis_title="",
        height=390,
    )
    max_value = float(df["total_appointments"].max())
    fig.update_xaxes(
        showgrid=True,
        gridcolor=PALETTE["grid"],
        zeroline=False,
        range=[0, max_value * 1.3 if max_value else 1],
        automargin=True,
    )
    fig.update_yaxes(showgrid=False, automargin=True, tickfont={"size": 12})
    fig.update_layout(margin={"l": 156, "r": 54, "t": 60, "b": 72})
    return fig


def create_status_distribution_chart(
    workload_df: pd.DataFrame | None,
    language: str = DEFAULT_LANGUAGE,
) -> go.Figure:
    """
    Create a stacked bar chart showing Completed, Scheduled, No-show,
    and Cancelled appointments by department.
    """
    title = translate("chart_status", language)
    if workload_df is None or workload_df.empty:
        return _create_empty_chart(title, translate("no_appointments_chart", language))

    df = workload_df.sort_values("total_appointments", ascending=False).copy()
    display_departments = _localized_departments(df, language)

    status_series = [
        ("status_completed", "completed_appointments", PALETTE["forest_green"]),
        ("status_scheduled", "scheduled_appointments", PALETTE["primary_olive"]),
        ("status_no_show", "noshow_appointments", PALETTE["muted_sage"]),
        ("status_cancelled", "cancelled_appointments", PALETTE["warm_sand"]),
    ]

    fig = go.Figure()
    for label_key, col_name, color in status_series:
        label = translate(label_key, language)
        fig.add_trace(
            go.Bar(
                name=label,
                x=display_departments,
                y=df[col_name],
                marker={"color": color},
                hovertemplate=f"<b>%{{x}}</b><br>{label}: %{{y}}<extra></extra>",
            )
        )

    _apply_base_layout(
        fig,
        title=title,
        xaxis_title=translate("axis_department", language),
        yaxis_title=translate("axis_appointments", language),
        height=390,
    )
    fig.update_layout(
        barmode="stack",
        legend={
            "orientation": "v",
            "yanchor": "top",
            "y": 1.0,
            "xanchor": "left",
            "x": 1.02,
            "traceorder": "reversed",
            "font": {"size": 12, "color": PALETTE["forest_green"]},
            "title": {"text": ""},
        },
        margin={"l": 58, "r": 132, "t": 60, "b": 92},
    )
    fig.update_xaxes(tickangle=-30, automargin=True, tickfont={"size": 12})
    fig.update_yaxes(automargin=True)
    return fig


def create_waiting_time_chart(
    workload_df: pd.DataFrame | None,
    language: str = DEFAULT_LANGUAGE,
) -> go.Figure:
    """
    Create a horizontal bar chart comparing average waiting time (in minutes)
    across departments using only valid completed appointments.
    """
    title = translate("chart_wait", language)
    if workload_df is None or workload_df.empty:
        return _create_empty_chart(title, translate("no_appointments_chart", language))

    df = workload_df.dropna(subset=["avg_waiting_time_minutes"]).copy()
    if df.empty:
        return _create_empty_chart(
            title,
            translate("no_wait_data", language),
        )

    # Sort ascending so the highest average wait time appears at the top
    df = df.sort_values("avg_waiting_time_minutes", ascending=True)
    display_departments = _localized_departments(df, language)

    fig = go.Figure(
        data=[
            go.Bar(
                x=df["avg_waiting_time_minutes"],
                y=display_departments,
                orientation="h",
                name=translate("tooltip_average_wait", language),
                marker={"color": PALETTE["forest_green"]},
                text=df["avg_waiting_time_minutes"].map(
                    lambda value: f"{value:.1f} {translate('minutes', language)}"
                ),
                textposition="outside",
                textfont={"color": PALETTE["forest_green"], "size": 12},
                cliponaxis=False,
                hovertemplate=(
                    f"<b>%{{y}}</b><br>"
                    f"{translate('tooltip_average_wait', language)}: "
                    f"%{{x:.1f}} {translate('minutes', language)}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    _apply_base_layout(
        fig,
        title=title,
        xaxis_title=translate("axis_average_wait", language),
        yaxis_title="",
        height=390,
    )
    max_value = float(df["avg_waiting_time_minutes"].max())
    fig.update_xaxes(
        showgrid=True,
        gridcolor=PALETTE["grid"],
        zeroline=False,
        range=[0, max_value * 1.4 if max_value else 1],
        automargin=True,
    )
    fig.update_yaxes(showgrid=False, automargin=True, tickfont={"size": 12})
    fig.update_layout(margin={"l": 156, "r": 72, "t": 60, "b": 72})
    return fig
