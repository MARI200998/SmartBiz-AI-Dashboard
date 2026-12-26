from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analytics import (
    calculate_kpis,
    country_sales,
    daily_sales,
    filter_transactions,
    hourly_heatmap,
    monthly_sales,
    top_products,
)
from src.charts import (
    country_chart,
    forecast_chart,
    heatmap_chart,
    monthly_chart,
    rfm_chart,
    sales_chart,
    top_products_chart,
)
from src.database import database_is_ready, initialize_database, load_transactions
from src.data_loader import load_processed_dataset
from src.ml_models import customer_segments, forecast_monthly_sales
from src.ui import inject_css, render_header


st.set_page_config(
    page_title="SmartBiz AI - E-commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def get_data() -> pd.DataFrame:
    if database_is_ready():
        return load_transactions()
    data = load_processed_dataset()
    initialize_database(data)
    return data


def format_currency(value: float) -> str:
    return f"£{value:,.0f}"


def render_kpis(data: pd.DataFrame) -> None:
    kpis = calculate_kpis(data)
    columns = st.columns(4)
    metrics = [
        ("Total Revenue", format_currency(kpis["revenue"]), "£"),
        ("Orders", f"{kpis['orders']:,.0f}", "🧾"),
        ("Customers", f"{kpis['customers']:,.0f}", "👥"),
        ("Average Order", format_currency(kpis["average_order"]), "↗"),
    ]
    for column, (label, value, delta) in zip(columns, metrics):
        column.metric(label, value, delta)


def render_overview(data: pd.DataFrame) -> None:
    left, right = st.columns([2, 1])
    with left:
        st.plotly_chart(sales_chart(daily_sales(data)), width="stretch")
    with right:
        st.plotly_chart(country_chart(country_sales(data)), width="stretch")
    st.markdown(
        '<div class="insight"><b>AI Insight:</b> '
        "The dashboard highlights current revenue concentration, customer reach, "
        "and the best-performing markets for immediate action.</div>",
        unsafe_allow_html=True,
    )


def render_sales(data: pd.DataFrame) -> None:
    st.plotly_chart(monthly_chart(monthly_sales(data)), width="stretch")
    st.plotly_chart(heatmap_chart(hourly_heatmap(data)), width="stretch")


def render_products(data: pd.DataFrame) -> None:
    products = top_products(data)
    st.plotly_chart(top_products_chart(products), width="stretch")
    st.dataframe(
        products.style.format({"Revenue": "£{:,.2f}", "Quantity": "{:,.0f}"}),
        width="stretch",
        hide_index=True,
    )


def render_customers(data: pd.DataFrame) -> None:
    clusters = st.slider("Customer segments", 2, 6, 4)
    segments = customer_segments(data, clusters)
    st.plotly_chart(rfm_chart(segments), width="stretch")
    summary = (
        segments.groupby("Segment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            AvgRevenue=("Monetary", "mean"),
            AvgFrequency=("Frequency", "mean"),
        )
        .sort_values("AvgRevenue")
    )
    st.dataframe(
        summary.style.format({"AvgRevenue": "£{:,.2f}", "AvgFrequency": "{:.1f}"}),
        width="stretch",
        hide_index=True,
    )


def render_ml(data: pd.DataFrame) -> None:
    months = st.slider("Forecast horizon (months)", 3, 12, 6)
    forecast, coefficients = forecast_monthly_sales(data, months)
    st.plotly_chart(forecast_chart(forecast), width="stretch")
    left, right = st.columns(2)
    with left:
        st.markdown("### Model information")
        st.write(
            "A linear regression model learns the monthly revenue trend and "
            "projects it into the selected future period."
        )
    with right:
        st.dataframe(coefficients, width="stretch", hide_index=True)


def render_quality(data: pd.DataFrame) -> None:
    quality = pd.DataFrame(
        {
            "Check": [
                "Rows loaded",
                "Missing customer IDs",
                "Missing invoice dates",
                "Negative quantities",
                "Invalid unit prices",
            ],
            "Result": [
                f"{len(data):,.0f}",
                int(data["CustomerID"].isna().sum()),
                int(data["InvoiceDate"].isna().sum()),
                int((data["Quantity"] <= 0).sum()),
                int((data["UnitPrice"] <= 0).sum()),
            ],
        }
    )
    quality["Result"] = quality["Result"].astype(str)
    st.dataframe(quality, width="stretch", hide_index=True)
    st.caption("Source: UCI Machine Learning Repository - Online Retail Dataset")


def main() -> None:
    inject_css()
    render_header()
    try:
        data = get_data()
    except Exception as error:
        st.error(
            "Data setup failed. Check your internet connection and try again. "
            f"Details: {error}"
        )
        st.stop()

    st.sidebar.markdown("## Dashboard Controls")
    min_date = data["Date"].min().date()
    max_date = data["Date"].max().date()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if len(date_range) != 2:
        st.sidebar.caption("Select a start and end date.")
        st.stop()
    countries = st.sidebar.multiselect(
        "Countries",
        options=sorted(data["Country"].unique()),
        default=["United Kingdom"],
    )
    filtered = filter_transactions(
        data,
        pd.Timestamp(date_range[0]),
        pd.Timestamp(date_range[1]),
        countries,
    )
    if filtered.empty:
        st.warning("No transactions match the selected filters.")
        st.stop()

    render_kpis(filtered)
    tab_overview, tab_sales, tab_products, tab_customers, tab_ml, tab_quality = (
        st.tabs(
            [
                "Overview",
                "Sales",
                "Products",
                "Customers",
                "AI Forecast",
                "Data Quality",
            ]
        )
    )
    with tab_overview:
        render_overview(filtered)
    with tab_sales:
        render_sales(filtered)
    with tab_products:
        render_products(filtered)
    with tab_customers:
        render_customers(filtered)
    with tab_ml:
        render_ml(filtered)
    with tab_quality:
        render_quality(filtered)


if __name__ == "__main__":
    main()
