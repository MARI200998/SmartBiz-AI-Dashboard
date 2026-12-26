from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import RobustScaler

from .analytics import rfm_analysis


def segment_customers(rfm: pd.DataFrame, clusters: int = 4) -> pd.DataFrame:
    """Cluster customers using robustly scaled RFM features."""
    features = rfm[["Recency", "Frequency", "Monetary"]].copy()
    if len(features) < clusters:
        clusters = max(1, len(features))
    scaler = RobustScaler()
    scaled = scaler.fit_transform(features)
    model = KMeans(n_clusters=clusters, random_state=42, n_init=10)
    result = rfm.copy()
    result["Cluster"] = model.fit_predict(scaled)
    names = [
        "At Risk",
        "Needs Attention",
        "Potential Loyalists",
        "Champions",
        "High Value",
        "Premium",
    ]
    ordered_clusters = (
        result.groupby("Cluster")["Monetary"].mean().sort_values().index.tolist()
    )
    cluster_names = {
        cluster: names[index] for index, cluster in enumerate(ordered_clusters)
    }
    result["Segment"] = result["Cluster"].map(cluster_names)
    return result


def customer_segments(data: pd.DataFrame, clusters: int = 4) -> pd.DataFrame:
    return segment_customers(rfm_analysis(data), clusters)


def forecast_monthly_sales(
    data: pd.DataFrame, forecast_months: int = 6
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Forecast monthly revenue using linear regression."""
    monthly = (
        data.groupby("YearMonth", as_index=False)["Revenue"]
        .sum()
        .rename(columns={"Revenue": "Sales"})
    )
    monthly["Period"] = np.arange(len(monthly))
    model = LinearRegression()
    model.fit(monthly[["Period"]], monthly["Sales"])

    future_period = np.arange(len(monthly), len(monthly) + forecast_months)
    future_sales = model.predict(
        pd.DataFrame({"Period": future_period})
    )
    last_month = pd.Period(monthly["YearMonth"].iloc[-1], freq="M")
    future_months = [
        str(last_month + offset) for offset in range(1, forecast_months + 1)
    ]

    historical = monthly[["YearMonth", "Sales"]].copy()
    historical["Type"] = "Actual"
    future = pd.DataFrame(
        {"YearMonth": future_months, "Sales": future_sales, "Type": "Forecast"}
    )
    combined = pd.concat([historical, future], ignore_index=True)
    combined["Sales"] = combined["Sales"].clip(lower=0)
    return combined, pd.DataFrame(
        {"Metric": ["Slope", "Intercept"], "Value": [model.coef_[0], model.intercept_]}
    )
