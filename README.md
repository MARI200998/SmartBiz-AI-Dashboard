# SmartBiz AI - E-commerce Analytics Dashboard

A production-style Streamlit dashboard for exploring the UCI Online Retail dataset.
It combines interactive BI, SQLite storage, RFM customer segmentation, and a
monthly revenue forecast.

## Features

- Automatic UCI dataset download and cleaning
- SQLite persistence
- Revenue, order, customer, and average-order KPIs
- Daily/monthly sales, country, product, and hourly demand views
- RFM customer segmentation with K-Means
- Linear-regression monthly sales forecast
- Responsive custom CSS and Plotly visualizations
- Data-quality checks

## Setup

1. Install Python 3.10-3.13.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Run the dashboard:

   ```powershell
   streamlit run app.py
   ```

The app downloads the UCI dataset on first launch, cleans it, caches a CSV, and
imports it into `data/database/smartbiz.db`. An internet connection is required
for the first launch only.

## Tests

```powershell
python -m pytest -q
```

## Project Structure

- `app.py` - Streamlit application and page orchestration
- `src/data_loader.py` - dataset download, cleaning, and caching
- `src/database.py` - SQLite persistence
- `src/analytics.py` - KPI and BI calculations
- `src/ml_models.py` - K-Means and sales forecast
- `src/charts.py` - Plotly chart definitions
- `src/ui.py` - custom CSS and UI helpers

## Data Source

UCI Machine Learning Repository: **Online Retail** (December 2010 - December 2011).
