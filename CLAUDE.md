# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run the app
streamlit run app/main.py

# Install dependencies
python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt

# Run tests
pytest tests/ -v
pytest tests/test_app.py -v          # single file
pytest --cov=app tests/ -v           # with coverage

# Lint / format
black app/ scripts/ tests/
flake8 app/ scripts/ tests/
pylint app/ scripts/
```

## Architecture

**Entry point**: [app/main.py](app/main.py) — Streamlit page router (Home / Data Analysis / About). Loads CSV files on startup into `st.session_state` and caches them with `@st.cache_data`.

**Data flow**:
```
data/raw/ CSVs → app/utils/file_loader.py → st.session_state → Streamlit UI pages
```

**Key utilities** (all in [app/utils/](app/utils/)):

| File | Responsibility |
|------|----------------|
| [file_loader.py](app/utils/file_loader.py) | Load, parse, and clean the three raw CSV files; regex-extracts dividend values, bonus/split ratios from corporate actions |
| [validators.py](app/utils/validators.py) | Column presence checks, numeric coercions, missing-value handling |
| [formatters.py](app/utils/formatters.py) | Display formatting — ₹ currency, percentages, color coding |
| [date_utils.py](app/utils/date_utils.py) | India financial-year utilities (Apr–Mar); date filtering helpers |
| [streamlit_helpers.py](app/utils/streamlit_helpers.py) | Session-state init, metric columns, error/info message wrappers, CSV download |

**Configuration**: [config/config.py](config/config.py) reads `.env` (copy from `.env.example`). Key env vars: `DEBUG`, `LOG_LEVEL`, `DATA_PATH`, `FY_START_MONTH=4`, `THRESHOLD_NEAR_52W_HIGH=0.95`.

**Required data files** (place in `data/raw/`):
- `Corporate-Action.csv` / `Dividend-data.csv` — columns: SYMBOL, COMPANY NAME, PURPOSE, EX-DATE, RECORD DATE
- `clean_z_trans_sector.csv` — columns: Symbol, Sector, Industry
- `nifty.csv` — columns: Date, Open, High, Low, Close, Volume

## Code Standards

Full standards live in [.instructions.md](.instructions.md) — read it once per session, then reference by name only (don't paste its content back).

**Critical rules**:
- Type hints on every function; docstrings on functions only (not inline comments).
- `@st.cache_data` for data loaders; `@st.cache_resource` for connections/models.
- `st.session_state` for persisting data across Streamlit reruns.
- Stock symbols: UPPERCASE, strip `-E`/`-EQ` suffixes and whitespace.
- Financial year: Apr 1 – Mar 31 (FY2024 = Apr 1 2023 – Mar 31 2024).
- Currency: ₹ with Indian comma separators (₹ 12,34,567.89).
- Logging via `logging` module — no `print` statements.
- Update existing files in `app/utils/`; do not create new utility files.

## Efficiency & Token-Saving

### Where to look first (skip broad exploration)

| Symptom | File to check |
|---------|---------------|
| Wrong data loaded or parsed | `file_loader.py` |
| Wrong display / formatting | `formatters.py` |
| Date or FY filter bug | `date_utils.py` |
| Column missing / type error | `validators.py` |
| Streamlit UI layout / messages | `streamlit_helpers.py` or `main.py` |

### Read strategy

- **Grep before Read**: locate a function with Grep rather than reading the whole file.
- **Targeted reads**: use `offset` + `limit` when you know the approximate line. Avoid reading 500-line files in full for a one-function change.
- **Don't re-read after edit**: trust that Edit/Write succeeded unless an error was returned.

### Reuse existing helpers — don't write new code for these

```python
format_currency(value)              # formatters.py  — ₹ display
format_percentage(value)            # formatters.py  — % display
filter_by_financial_year(df, fy)    # date_utils.py  — FY slice
validate_dataframe_columns(df, cols)# validators.py  — column check
show_error_message(msg)             # streamlit_helpers.py — error banner
show_info_message(msg)              # streamlit_helpers.py — info banner
download_dataframe_as_csv(df, name) # streamlit_helpers.py — CSV export
```

**Sys-path pattern** (copy from `main.py`, don't reinvent):
```python
APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
```

### Minimal-scope rule

One file per task where possible. Data parsing → `file_loader.py`. Display → `formatters.py` or `streamlit_helpers.py`. Resist cross-file edits unless the task explicitly requires them.

### Request style that reduces back-and-forth

- **Specific**: "Add pagination to the sector table in `show_data_analysis()`" — not "improve the table".
- **Path-only references**: "Update `app/utils/formatters.py`" — don't paste its full content.
- **One concern per message** when changes are unrelated to each other.
- **Reference `.instructions.md` by name** instead of repeating its rules in prompts.
