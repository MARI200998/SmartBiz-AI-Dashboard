from __future__ import annotations

import streamlit as st


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        .stApp { background: #F5F7FB; }
        [data-testid="stSidebar"] { background: #171A2B; }
        [data-testid="stSidebar"] * { color: #E5E7EB !important; }
        [data-testid="stSidebar"] [data-baseweb="select"] div {
            background: #24273D; border-color: #343852;
        }
        .main-header {
            background: linear-gradient(120deg,#6C63FF,#00C2A8);
            padding: 26px 32px; border-radius: 18px; color: white;
            margin-bottom: 22px; box-shadow: 0 10px 30px rgba(108,99,255,.18);
        }
        .main-header h1 { margin:0; font-size: 2rem; font-weight:700; }
        .main-header p { margin:8px 0 0; opacity:.92; }
        [data-testid="stMetric"] {
            background: white; border: 1px solid #E9ECF4;
            padding: 18px; border-radius: 14px;
            box-shadow: 0 4px 15px rgba(30,41,59,.05);
        }
        [data-testid="stMetricLabel"] { color:#64748B; }
        [data-testid="stMetricValue"] { color:#1E293B; }
        .section-card {
            background:white; border:1px solid #E9ECF4; border-radius:14px;
            padding:18px; box-shadow:0 4px 15px rgba(30,41,59,.05);
        }
        .insight {
            border-left:4px solid #6C63FF; background:#F0EEFF;
            padding:14px 18px; border-radius:8px; color:#334155;
        }
        .stTabs [data-baseweb="tab-list"] { gap:8px; }
        .stTabs [data-baseweb="tab"] {
            background:white; border-radius:10px; padding:10px 18px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="main-header">
          <h1>SmartBiz AI Analytics</h1>
          <p>AI-powered e-commerce intelligence for better, faster decisions</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
