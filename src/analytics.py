from __future__ import annotations

import pandas as pd


def filter_transactions(
    data: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
    countries: list[str],
) -> pd.DataFrame:
    """Apply dashboard date and country filters."""
    filtered = data[
        (data["Date"] >= start_date.normalize())
        & (data["Date"] <= end_date.normalize())
    ]
    if countries:
        filtered = filtered[filtered["Country"].isin(countries)]
    return filtered.copy()


def calculate_kpis(data: pd.DataFrame) -> dict[str, float]:
    """Calculate headline e-commerce metrics."""
    if data.empty:
        return {
            "revenue": 0.0,
            "orders": 0,
            "customers": 0,
            "average_order": 0.0,
        }
    orders = data["InvoiceNo"].nunique()
    return {
        "revenue": float(data["Revenue"].sum()),
        "orders": int(orders),
        "customers": int(data["CustomerID"].nunique()),
        "average_order": float(data["Revenue"].sum() / orders) if orders else 0.0,
    }


def daily_sales(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby("Date", as_index=False)["Revenue"].sum()
        .sort_values("Date")
        .rename(columns={"Revenue": "Sales"})
    )


def monthly_sales(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby("YearMonth", as_index=False)["Revenue"].sum()
        .sort_values("YearMonth")
        .rename(columns={"Revenue": "Sales"})
    )


def top_products(data: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    return (
        data.groupby("Description", as_index=False)
        .agg(Revenue=("Revenue", "sum"), Quantity=("Quantity", "sum"))
        .sort_values("Revenue", ascending=False)
        .head(limit)
    )


def country_sales(data: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    return (
        data.groupby("Country", as_index=False)
        .agg(Revenue=("Revenue", "sum"), Customers=("CustomerID", "nunique"))
        .sort_values("Revenue", ascending=False)
        .head(limit)
    )


def rfm_analysis(data: pd.DataFrame) -> pd.DataFrame:
    """Create Recency, Frequency, and Monetary customer features."""
    snapshot = data["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        data.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda values: (snapshot - values.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("Revenue", "sum"),
        )
        .reset_index()
    )
    rfm["AverageOrderValue"] = rfm["Monetary"] / rfm["Frequency"].clip(lower=1)
    return rfm


def hourly_heatmap(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby(["WeekdayNumber", "DayName", "Hour"], as_index=False)["Revenue"]
        .sum()
        .pivot(index="DayName", columns="Hour", values="Revenue")
        .fillna(0)
        .reindex(
            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        )
    )
