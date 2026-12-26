# SmartBiz AI - E-commerce Analytics Dashboard

A production-style e-commerce analytics dashboard for the UCI Online Retail
dataset. The repository contains both the original Streamlit application and a
Vercel-compatible FastAPI plus static frontend architecture.

## Features

- Vercel-compatible serverless FastAPI backend
- Static responsive dashboard frontend
- Read-only packaged SQLite analytics database
- Revenue, order, customer, and average-order KPIs
- Daily/monthly sales, country, product, and hourly demand views
- RFM customer segmentation with K-Means
- Linear-regression monthly sales forecast
- Responsive custom CSS and Plotly visualizations
- Data-quality checks

## Local Streamlit Setup

1. Install Python 3.10-3.13.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install Streamlit dependencies:

   ```powershell
   python -m pip install -r requirements-streamlit.txt
   ```

5. Run the dashboard:

   ```powershell
   streamlit run app.py
   ```

The original Streamlit app uses `data/database/smartbiz.db` when available.

## Local Vercel-Compatible API

Install the backend dependencies and run the ASGI app:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn api.index:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` for the dashboard or
`http://127.0.0.1:8000/api/health` for the health endpoint.

## Vercel Deployment

The Vercel entrypoint is explicitly configured in `pyproject.toml` as
`api.index:app`. `vercel.json` selects the FastAPI framework preset. Vercel
loads the FastAPI ASGI application as a serverless function and serves the
static dashboard from the same application.

Production URL:

https://smart-biz-ai-dashboard.vercel.app

To deploy from the CLI:

```powershell
npx vercel@latest login
npx vercel@latest link
npx vercel@latest --prod
```

Alternatively, import the GitHub repository in the Vercel dashboard and select
the project root as the root directory. No custom build command or output
directory is required.

The SQLite database is opened with `mode=ro`. Serverless filesystems are
read-only, so the dashboard does not attempt to initialize or modify SQLite
inside a Vercel request. Database updates must be performed locally and
committed as a new packaged database artifact.

## Tests

```powershell
python -m pytest -q
```

## Project Structure

- `app.py` - original Streamlit application
- `api/index.py` - Vercel Python entrypoint
- `src/api.py` - FastAPI routes and dashboard response model
- `frontend/` - static dashboard HTML, CSS, and Plotly JavaScript
- `src/data_loader.py` - dataset download, cleaning, and caching
- `src/database.py` - SQLite persistence
- `src/analytics.py` - KPI and BI calculations
- `src/ml_models.py` - K-Means and sales forecast
- `src/charts.py` - Plotly chart definitions
- `src/ui.py` - custom CSS and UI helpers
- `pyproject.toml` - Vercel entrypoint configuration
- `vercel.json` - official Vercel framework configuration

## Data Source

UCI Machine Learning Repository: **Online Retail** (December 2010 - December 2011).
