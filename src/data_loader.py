from __future__ import annotations

import zipfile
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

from .config import (
    DATA_URL,
    PROCESSED_DATA_PATH,
    RAW_DATA_DIR,
    RAW_XLSX_PATH,
    RAW_ZIP_PATH,
)


REQUIRED_COLUMNS = {
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
}


def download_dataset() -> Path:
    """Download and extract the UCI Online Retail dataset."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not RAW_XLSX_PATH.exists():
        urlretrieve(DATA_URL, RAW_ZIP_PATH)
        with zipfile.ZipFile(RAW_ZIP_PATH) as archive:
            archive.extractall(RAW_DATA_DIR)
    if not RAW_XLSX_PATH.exists():
        raise FileNotFoundError("UCI archive did not contain Online Retail.xlsx")
    return RAW_XLSX_PATH


def clean_retail_data(raw: pd.DataFrame) -> pd.DataFrame:
    """Clean UCI retail transactions and add analysis fields."""
    missing = REQUIRED_COLUMNS.difference(raw.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    data = raw.copy()
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["CustomerID"] = pd.to_numeric(data["CustomerID"], errors="coerce")

    data = data[~data["InvoiceNo"].astype(str).str.startswith("C")]
    data = data[
        data["InvoiceDate"].notna()
        & data["Description"].notna()
        & data["CustomerID"].notna()
        & (data["Quantity"] > 0)
        & (data["UnitPrice"] > 0)
    ].copy()
    data["CustomerID"] = data["CustomerID"].astype(int)
    data["Description"] = data["Description"].astype(str).str.strip()
    data["Country"] = data["Country"].astype(str).str.strip()
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]
    data["Date"] = data["InvoiceDate"].dt.normalize()
    data["YearMonth"] = data["InvoiceDate"].dt.to_period("M").astype(str)
    data["DayName"] = data["InvoiceDate"].dt.day_name()
    data["Hour"] = data["InvoiceDate"].dt.hour
    data["WeekdayNumber"] = data["InvoiceDate"].dt.weekday
    return data.sort_values("InvoiceDate").reset_index(drop=True)


def process_dataset() -> pd.DataFrame:
    """Download, clean, and cache the dataset."""
    raw_path = download_dataset()
    raw = pd.read_excel(raw_path, engine="openpyxl")
    clean = clean_retail_data(raw)
    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(PROCESSED_DATA_PATH, index=False)
    return clean


def load_processed_dataset() -> pd.DataFrame:
    """Load cached processed data, creating it if necessary."""
    if not PROCESSED_DATA_PATH.exists():
        return process_dataset()
    data = pd.read_csv(PROCESSED_DATA_PATH, parse_dates=["InvoiceDate", "Date"])
    if data.empty:
        return process_dataset()
    return data
