from __future__ import annotations

import pandas as pd

from src.analytics import calculate_kpis, rfm_analysis
from src.data_loader import clean_retail_data
from src.ml_models import forecast_monthly_sales, segment_customers


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "InvoiceNo": ["100", "100", "C101", "102"],
            "StockCode": ["A", "B", "A", "A"],
            "Description": ["Item A", "Item B", "Item A", "Item A"],
            "Quantity": [2, 1, 1, 3],
            "InvoiceDate": [
                "2010-12-01",
                "2010-12-01",
                "2010-12-02",
                "2011-01-01",
            ],
            "UnitPrice": [10.0, 5.0, 10.0, 10.0],
            "CustomerID": [1, 1, 1, 2],
            "Country": ["United Kingdom"] * 4,
        }
    )


def test_cleaning_removes_cancellations_and_adds_fields() -> None:
    cleaned = clean_retail_data(sample_data())
    assert len(cleaned) == 3
    assert "Revenue" in cleaned
    assert cleaned["Revenue"].sum() == 55


def test_kpis_and_rfm() -> None:
    cleaned = clean_retail_data(sample_data())
    kpis = calculate_kpis(cleaned)
    assert kpis["revenue"] == 55
    assert kpis["orders"] == 2
    assert kpis["customers"] == 2
    rfm = rfm_analysis(cleaned)
    assert set(rfm.columns) >= {"CustomerID", "Recency", "Frequency", "Monetary"}


def test_ml_functions() -> None:
    cleaned = clean_retail_data(sample_data())
    cleaned["YearMonth"] = cleaned["InvoiceDate"].dt.to_period("M").astype(str)
    segments = segment_customers(rfm_analysis(cleaned), 2)
    assert "Segment" in segments
    forecast, coefficients = forecast_monthly_sales(cleaned, 3)
    assert len(forecast) == 5
    assert len(coefficients) == 2
