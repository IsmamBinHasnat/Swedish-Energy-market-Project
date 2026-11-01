#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME="${1:-sweden-electricity-flexibility}"

if [ -e "$PROJECT_NAME" ]; then
  echo "Error: '$PROJECT_NAME' already exists."
  exit 1
fi

echo "Creating $PROJECT_NAME ..."
mkdir -p "$PROJECT_NAME"/{docs,src,sql,tests,data/{raw,processed},powerbi,outputs/{charts,screenshots},.github/workflows}
cd "$PROJECT_NAME"

cat > README.md <<'TXT'
# Sweden Electricity Flexibility Analysis

Analysis of Swedish electricity price differences and the historical value of shifting flexible electricity demand between periods.

## Project structure

- `docs/` - Project documentation, methodology, sources, and data dictionary
- `src/` - Python data collection and validation
- `sql/` - DuckDB transformations and analysis
- `tests/` - Automated tests
- `data/raw/` - Source data, excluded from Git
- `data/processed/` - Regenerable analytical outputs, excluded from Git
- `powerbi/` - Power BI project/report files
- `outputs/` - Approved charts and portfolio screenshots

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate with:

```powershell
.venv\\Scripts\\Activate.ps1
```
TXT

cat > .gitignore <<'TXT'
# Python
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
venv/

# Secrets and local environment
.env
*.env
!.env.example

# Raw and generated data
data/raw/*
!data/raw/.gitkeep
data/processed/*
!data/processed/.gitkeep

# DuckDB local databases
*.duckdb
*.duckdb.wal

# Power BI temporary/local artifacts
*.pbix.tmp

# IDE / OS
.vscode/
.DS_Store
Thumbs.db
TXT

cat > requirements.txt <<'TXT'
pandas
duckdb
pyarrow
requests
pytest
python-dotenv
TXT

cat > .env.example <<'TXT'
# Copy this file to .env for local configuration.
# Never commit .env or credentials.
DATA_DIR=data
TXT

cat > docs/project_brief.md <<'TXT'
# Project Brief

## Problem
Electricity prices can vary between regions. These differences may affect electricity purchasing costs and the benefits of using electricity at more flexible times.

## Primary user
A market analyst studying flexible electricity use in a specific electricity market area.

## Decision supported
Identify periods that need closer attention and estimate the historical wholesale-price saving from shifting some electricity use from expensive periods to cheaper periods.

## Non-goals
This project does not forecast future prices, prove why a particular price difference occurred, calculate a customer's full electricity bill, or recommend grid dispatch.
TXT

cat > docs/source_register.md <<'TXT'
# Source Register

| Source | Dataset | Geography | Frequency | Access method | Coverage | Timezone | Units | Licence/reuse | Notes |
|---|---|---|---|---|---|---|---|---|---|
TXT

cat > docs/methodology.md <<'TXT'
# Methodology

1. Data acquisition
2. Data validation
3. Timezone and daylight-saving handling
4. Missing-value treatment
5. Price cleaning and normalization
6. Regional price-spread calculation
7. Definition of flexible load
8. Demand-shift constraints
9. Historical wholesale-price saving calculation
10. Limitations and quality checks
TXT

cat > docs/data_dictionary.md <<'TXT'
# Data Dictionary

| Field | Meaning | Type | Unit |
|---|---|---|---|
| timestamp | Delivery timestamp | datetime | - |
| bidding_area | Swedish electricity bidding area | string | SE1-SE4 |
| price_eur_mwh | Day-ahead electricity price | decimal | EUR/MWh |
TXT

cat > src/config.py <<'PY'
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
PY

cat > src/collect_data.py <<'PY'
"""Data collection entry point.

Add source-specific collection functions here. Raw source files should be
written to data/raw/ and documented in docs/source_register.md.
"""


def main() -> None:
    print("Data collection is not configured yet.")


if __name__ == "__main__":
    main()
PY

cat > src/validate_data.py <<'PY'
"""Reusable validation checks for collected electricity-market data."""


def required_columns_present(columns, required_columns) -> bool:
    return set(required_columns).issubset(set(columns))
PY

cat > tests/test_validation.py <<'PY'
from src.validate_data import required_columns_present


def test_required_columns_present():
    columns = ["timestamp", "bidding_area", "price_eur_mwh"]
    assert required_columns_present(columns, columns)
PY

cat > sql/01_clean_prices.sql <<'SQL'
-- Clean and standardize source price data.
SQL
cat > sql/02_price_spreads.sql <<'SQL'
-- Calculate price differences across Swedish bidding areas.
SQL
cat > sql/03_flexibility.sql <<'SQL'
-- Apply constrained demand-shifting logic and calculate historical savings.
SQL
cat > sql/04_export_powerbi.sql <<'SQL'
-- Create/export the final analytical dataset used by Power BI.
SQL

cat > .github/workflows/tests.yml <<'YML'
name: Tests

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest -q
YML

touch data/raw/.gitkeep data/processed/.gitkeep powerbi/.gitkeep outputs/charts/.gitkeep outputs/screenshots/.gitkeep
touch src/__init__.py

git init
git add .
git commit -m "Initial project structure" || {
  echo
  echo "Files were created, but Git could not create the initial commit."
  echo "Configure your identity, then run:"
  echo "  git config user.name \"Your Name\""
  echo "  git config user.email \"you@example.com\""
  echo "  git add . && git commit -m \"Initial project structure\""
}

echo
echo "Repository setup complete: $(pwd)"
echo "Next: cd $PROJECT_NAME (if run from its parent), create .env if needed, create a virtual environment, install requirements, then connect the repository to GitHub."
