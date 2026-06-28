"""
WorkForce360 — Data Loader Utilities
app/utils/data_loader.py

All functions use @st.cache_data to avoid reloading on every interaction.
"""

import os
import pandas as pd
import streamlit as st

# ─── Root paths ───────────────────────────────────────────────────────────────
_APP_DIR      = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_PROCESSED    = os.path.join(_APP_DIR, 'data', 'processed')
_FIGURES      = os.path.join(_PROCESSED, 'figures')
_SQL_RESULTS  = os.path.join(_PROCESSED, 'sql_results')
_RAW_CSV      = os.path.join(_APP_DIR, 'data', 'raw', 'WA_Fn-UseC_-HR-Employee-Attrition.csv')
_CLEAN_CSV    = os.path.join(_PROCESSED, 'hr_clean.csv')


@st.cache_data
def load_hr_data() -> pd.DataFrame:
    """
    Load cleaned HR dataset. Falls back to raw CSV if processed version
    doesn't exist yet (i.e., EDA notebook hasn't been run).
    """
    if os.path.exists(_CLEAN_CSV):
        df = pd.read_csv(_CLEAN_CSV)
    elif os.path.exists(_RAW_CSV):
        df = pd.read_csv(_RAW_CSV)
        # Minimal cleaning so app works before notebook is run
        df.drop(columns=['EmployeeCount', 'Over18', 'StandardHours'],
                inplace=True, errors='ignore')
        df['AttritionBinary'] = (df['Attrition'] == 'Yes').astype(int)
    else:
        st.error("❌ Dataset not found. Place the IBM HR CSV at `data/raw/`.")
        st.stop()
    return df


@st.cache_data
def load_sql_result(name: str) -> pd.DataFrame | None:
    """
    Load a pre-exported SQL result CSV from data/processed/sql_results/.
    Returns None if file doesn't exist (DB not connected yet).
    """
    path = os.path.join(_SQL_RESULTS, f"{name}.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


def figure_path(filename: str) -> str:
    """Return absolute path to a saved figure PNG."""
    return os.path.join(_FIGURES, filename)


def figure_exists(filename: str) -> bool:
    """Check if a figure PNG has been generated."""
    return os.path.exists(os.path.join(_FIGURES, filename))
