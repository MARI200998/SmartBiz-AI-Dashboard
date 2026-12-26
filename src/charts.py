from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


COLORS = {
    "primary": "#6C63FF",
    "secondary": "#00C2A8",
    "warning": "#FFB547",
    "danger": "#FF5C75",
    "dark": "#1E293B",
}


def style_figure(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        font={"family": "Inter, Arial", "color": COLORS["dark"]},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    )
    return fig


def sales_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.line(
        data,
        x="Date",
        y="Sales",
        title="Daily Revenue Trend",
        labels={"Sales": "Revenue (£)"},
    )
    fig.update_traces(line_color=COLORS["primary"], line_width=3)
    fig.update_yaxes(tickformat=",")
    return style_figure(fig)


def monthly_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        data,
        x="YearMonth",
        y="Sales",
        title="Monthly Revenue",
        labels={"Sales": "Revenue (£)", "YearMonth": "Month"},
        color_discrete_sequence=[COLORS["secondary"]],
    )
    fig.update_yaxes(tickformat=",")
    return style_figure(fig)


def top_products_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        data.sort_values("Revenue"),
        x="Revenue",
        y="Description",
        orientation="h",
        title="Top Products by Revenue",
        labels={"Revenue": "Revenue (£)", "Description": "Product"},
        color="Revenue",
        color_continuous_scale=["#C9C5FF", COLORS["primary"]],
    )
    fig.update_layout(coloraxis_showscale=False)
    return style_figure(fig)


def country_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        data,
        x="Country",
        y="Revenue",
        title="Revenue by Country",
        labels={"Revenue": "Revenue (£)"},
        color="Revenue",
        color_continuous_scale=["#A8EEE3", COLORS["secondary"]],
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(tickformat=",")
    return style_figure(fig)


def rfm_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        data,
        x="Recency",
        y="Monetary",
        size="Frequency",
        color="Segment",
        hover_data=["CustomerID", "Frequency", "AverageOrderValue"],
        title="Customer Segments (RFM)",
        labels={
            "Recency": "Days Since Last Purchase",
            "Monetary": "Customer Revenue (£)",
        },
        color_discrete_sequence=[
            COLORS["danger"],
            COLORS["warning"],
            COLORS["secondary"],
            COLORS["primary"],
        ],
    )
    return style_figure(fig)


def heatmap_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.imshow(
        data,
        aspect="auto",
        color_continuous_scale="Purples",
        title="Revenue by Day and Hour",
        labels={"x": "Hour", "y": "Day", "color": "Revenue (£)"},
    )
    return style_figure(fig)


def forecast_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.line(
        data,
        x="YearMonth",
        y="Sales",
        color="Type",
        markers=True,
        title="Monthly Sales Forecast",
        labels={"Sales": "Revenue (£)", "YearMonth": "Month"},
        color_discrete_map={"Actual": COLORS["primary"], "Forecast": COLORS["danger"]},
    )
    fig.update_yaxes(tickformat=",")
    return style_figure(fig)
