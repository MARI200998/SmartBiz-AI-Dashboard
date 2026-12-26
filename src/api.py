from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .analytics import (
    calculate_kpis,
    country_sales,
    daily_sales,
    filter_transactions,
    hourly_heatmap,
    monthly_sales,
    top_products,
)
from .database import load_transactions
from .ml_models import customer_segments, forecast_monthly_sales


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(
    title="SmartBiz AI Analytics API",
    description="Serverless analytics API for the SmartBiz AI dashboard.",
    version="1.0.0",
)


@lru_cache(maxsize=1)
def get_transactions() -> pd.DataFrame:
    """Load the packaged SQLite database once per serverless instance."""
    return load_transactions()


def parse_date(value: str | None, fallback: pd.Timestamp) -> pd.Timestamp:
    if value is None:
        return fallback
    try:
        parsed = pd.Timestamp(value)
    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=f"Invalid date: {value}") from error
    if pd.isna(parsed):
        raise HTTPException(status_code=400, detail=f"Invalid date: {value}")
    return parsed


def records(data: pd.DataFrame) -> list[dict[str, object]]:
    return data.where(pd.notna(data), None).to_dict(orient="records")


def dynamic_insights(
    filtered: pd.DataFrame,
    country_data: pd.DataFrame,
    product_data: pd.DataFrame,
    segments: pd.DataFrame,
    forecast: pd.DataFrame,
) -> list[str]:
    insights: list[str] = []
    total_revenue = filtered["Revenue"].sum()
    if not country_data.empty:
        top_country = country_data.iloc[0]
        share = top_country["Revenue"] / total_revenue * 100 if total_revenue else 0
        insights.append(
            f"{top_country['Country']} leads regional revenue at "
            f"£{top_country['Revenue']:,.0f} ({share:.1f}% of filtered revenue)."
        )
    if not product_data.empty:
        top_product = product_data.iloc[0]
        insights.append(
            f"{top_product['Description']} is the top product, generating "
            f"£{top_product['Revenue']:,.0f}."
        )
    if not segments.empty:
        strongest = segments.loc[segments["Monetary"].idxmax()]
        insights.append(
            f"The highest-value customer segment is {strongest['Segment']}, "
            f"with £{strongest['Monetary']:,.0f} in revenue."
        )
    actual = forecast[forecast["Type"] == "Actual"]["Sales"]
    projected = forecast[forecast["Type"] == "Forecast"]["Sales"]
    if not actual.empty and not projected.empty and actual.iloc[-1] > 0:
        change = (projected.iloc[-1] / actual.iloc[-1] - 1) * 100
        direction = "growth" if change >= 0 else "decline"
        insights.append(
            f"The forecast indicates {direction} of {abs(change):.1f}% "
            "from the latest actual month."
        )
    return insights


@app.get("/", include_in_schema=False)
def dashboard_home() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/assets", StaticFiles(directory=FRONTEND_DIR), name="assets")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "SmartBiz AI Analytics"}


@app.get("/api/meta")
def metadata() -> dict[str, object]:
    data = get_transactions()
    return {
        "min_date": data["Date"].min().strftime("%Y-%m-%d"),
        "max_date": data["Date"].max().strftime("%Y-%m-%d"),
        "countries": sorted(data["Country"].dropna().unique().tolist()),
    }


@app.get("/api/dashboard")
def dashboard(
    start_date: str | None = None,
    end_date: str | None = None,
    countries: list[str] | None = Query(default=None),
    clusters: int = Query(default=4, ge=2, le=6),
    forecast_months: int = Query(default=6, ge=3, le=12),
) -> dict[str, object]:
    data = get_transactions()
    min_date = data["Date"].min()
    max_date = data["Date"].max()
    start = parse_date(start_date, min_date)
    end = parse_date(end_date, max_date)
    if start > end:
        raise HTTPException(
            status_code=400, detail="start_date must be before or equal to end_date"
        )

    selected_countries = countries or []
    filtered = filter_transactions(data, start, end, selected_countries)
    if filtered.empty:
        raise HTTPException(
            status_code=404, detail="No transactions match the selected filters"
        )

    daily = daily_sales(filtered)
    daily["Date"] = daily["Date"].dt.strftime("%Y-%m-%d")
    monthly = monthly_sales(filtered)
    countries_data = country_sales(filtered)
    products = top_products(filtered)
    segments = customer_segments(filtered, clusters)
    segment_summary = (
        segments.groupby("Segment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            AvgRevenue=("Monetary", "mean"),
            AvgFrequency=("Frequency", "mean"),
        )
        .sort_values("AvgRevenue")
    )
    forecast, coefficients = forecast_monthly_sales(filtered, forecast_months)
    heatmap = hourly_heatmap(filtered)

    quality = [
        {"Check": "Rows loaded", "Result": int(len(filtered))},
        {
            "Check": "Missing customer IDs",
            "Result": int(filtered["CustomerID"].isna().sum()),
        },
        {
            "Check": "Missing invoice dates",
            "Result": int(filtered["InvoiceDate"].isna().sum()),
        },
        {
            "Check": "Negative quantities",
            "Result": int((filtered["Quantity"] <= 0).sum()),
        },
        {
            "Check": "Invalid unit prices",
            "Result": int((filtered["UnitPrice"] <= 0).sum()),
        },
    ]

    return {
        "kpis": calculate_kpis(filtered),
        "daily_sales": records(daily),
        "monthly_sales": records(monthly),
        "country_sales": records(countries_data),
        "top_products": records(products),
        "customer_segments": records(segments),
        "segment_summary": records(segment_summary),
        "hourly_heatmap": {
            "x": [str(hour) for hour in heatmap.columns],
            "y": heatmap.index.tolist(),
            "z": heatmap.to_numpy().tolist(),
        },
        "forecast": records(forecast),
        "model": records(coefficients),
        "quality": quality,
        "insights": dynamic_insights(
            filtered, countries_data, products, segments, forecast
        ),
    }
