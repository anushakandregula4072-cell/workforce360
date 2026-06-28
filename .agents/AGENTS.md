# WorkForce360 — Project Agent Rules (AGENTS.md)

## Project Identity
- Project: WorkForce360 — Employee Attrition Intelligence Platform
- Stack: Python, PostgreSQL, XGBoost, SHAP, Streamlit, Plotly
- Dataset: IBM HR Analytics (1,470 records, 35 columns)
- Deployment target: Render (Streamlit)

---

## Folder Structure Rules
- NEVER modify files in `data/raw/` — that directory is read-only source data
- ALL generated/processed files go to `data/processed/` (CSVs, PNGs, SQL result exports)
- Model artifacts (`.pkl` files) go ONLY to `models/artifacts/` — never to `app/` or project root
- SQL query files are named `NN_descriptive_name.sql` (zero-padded number prefix)
- Streamlit pages are named `0N_Page_Name.py` (Streamlit multi-page convention)

---

## Python Rules
- Use `os.path.join()` for all file paths — never hardcode Windows-style backslashes
- All path constructions must be relative to `__file__` or project root via `os.path.dirname`
- Use `matplotlib.use('Agg')` before any matplotlib import in non-notebook scripts (Windows compatibility)
- Always wrap model/artifact loading in try/except with a graceful Streamlit fallback message
- Use `@st.cache_data` for all data loading functions in `app/utils/data_loader.py`
- `warnings.filterwarnings('ignore')` must be included in train.py and eda.ipynb

---

## Secret & Security Rules
- `.env` is NEVER committed — it is in `.gitignore`
- `data/raw/` is in `.gitignore` — raw CSV is never pushed to GitHub
- `models/artifacts/*.pkl` is in `.gitignore` — binary model files are never pushed
- The app must work without a live PostgreSQL connection (use pre-exported CSVs as fallback)
- Database credentials are loaded via `python-dotenv` — never hardcoded

---

## SQL Rules
- All queries target PostgreSQL syntax (use `SERIAL`, `PERCENTILE_CONT`, window functions)
- Column names in SQL use `snake_case` matching the schema.sql definition
- Every query file must have a header comment: `-- File: NN_name.sql` and `-- Business Question:`
- Window functions use explicit `PARTITION BY` and `ORDER BY` clauses

---

## ML Rules
- Target variable is `AttritionBinary` (0/1 integer) — never use raw `Attrition` string in model
- Always use `stratify=y` in `train_test_split`
- Use `scale_pos_weight` for XGBoost to handle class imbalance (~1:5.2 ratio)
- Save ALL three artifacts: `xgb_model.pkl`, `label_encoders.pkl`, `feature_columns.pkl`
- SHAP must use `TreeExplainer` — not `Explainer` (faster, deterministic for tree models)

---

## Streamlit Rules
- Dark mode / gradient header CSS must be in `app/main.py` (applied globally via `st.markdown`)
- Charts are Plotly (interactive) — matplotlib PNGs are embedded only for SHAP/heatmap outputs
- Every Streamlit page must have a `st.set_page_config()` call with page title and icon
- Sidebar filters on EDA page must use `st.multiselect` with `default=all` pattern
- Churn Predictor must show a graceful warning if model artifacts are not yet generated

---

## Workflow Order (Strict Build Sequence)
1. Create folder scaffold + placeholder files
2. Create all SQL files (schema, load, 15 queries)
3. Create `notebooks/eda.ipynb` (12 cells)
4. Create `models/train.py` and `models/predict.py`
5. Create `app/utils/data_loader.py` and `app/utils/chart_helpers.py`
6. Create `app/main.py`
7. Create all 3 Streamlit pages
8. Create `requirements.txt`, `.gitignore`, `.env` (template), `render.yaml`
9. Create `README.md`
10. LAST: Run and verify locally with `streamlit run app/main.py`

---

## Resume / Portfolio Standards
- AUC target: >= 0.80 (must be printed to console at end of train.py)
- SHAP summary PNG and waterfall PNG must be generated and saved
- README must include: badges, architecture, KPI table, setup instructions, live URL placeholder
- All 15 SQL queries must be runnable against the `employee` table without modification
