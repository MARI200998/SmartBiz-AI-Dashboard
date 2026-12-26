from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DATABASE_DIR = DATA_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "smartbiz.db"
PROCESSED_DATA_PATH = PROCESSED_DATA_DIR / "online_retail_clean.csv"
RAW_ZIP_PATH = RAW_DATA_DIR / "online_retail.zip"
RAW_XLSX_PATH = RAW_DATA_DIR / "Online Retail.xlsx"
DATA_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"

for directory in (RAW_DATA_DIR, PROCESSED_DATA_DIR, DATABASE_DIR):
    directory.mkdir(parents=True, exist_ok=True)
