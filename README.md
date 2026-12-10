# ETL Data Quality Testing

[![Data Quality Tests](https://github.com/salman-118114/etl-data-quality-testing/actions/workflows/tests.yml/badge.svg)](https://github.com/salman-118114/etl-data-quality-testing/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFF000?logo=duckdb&logoColor=black)
![pandas](https://img.shields.io/badge/pandas-3-150458?logo=pandas&logoColor=white)
![Tests](https://img.shields.io/badge/tests-23%20passing-brightgreen)

**Live report:** https://salman-118114.github.io/etl-data-quality-testing/

An automated test suite that validates an **ETL pipeline** end to end with **Python, pytest, pandas, SQL
(DuckDB)** and **pandera**. The pipeline loads three CSV sources (customers, products, orders) into staging tables,
then transforms them with SQL into a small star schema (`dim_customer`, `dim_product`, `fact_orders`) and
quarantines bad rows.

The source data is deliberately messy (a duplicate order, a missing quantity, an orphan customer id, mixed-case
statuses, untidy emails) so every check has something real to catch. It is an open-source demo of how I test
data pipelines and warehouses.

## What it checks

| Category | Tests | Examples |
|---|---|---|
| **Source-to-target reconciliation** | 5 | Row counts per table · loaded + quarantined = distinct source rows · reject reasons · revenue total recomputed from source |
| **Schema / contracts** | 3 | Column order and SQL types from `information_schema` · pandera contracts (types, regex, ranges, strict columns) |
| **Data quality** | 8 | No nulls in key columns · unique primary keys · duplicates detected · dates not in the future or before signup |
| **Transformation rules** | 4 | Status normalised · `line_total = quantity × unit_price` · emails lower-cased and trimmed · full name built correctly |
| **Referential integrity** | 3 | Every fact foreign key exists in its dimension · orphan order quarantined, not loaded |

## Pipeline

```
data/source/*.csv ─► extract (pandas) ─► stg_* tables (DuckDB) ─► sql/transform.sql ─► dim_customer, dim_product, fact_orders
                                                                                    └► quarantine_orders (with reject_reason)
```

## Project structure

```
etl-data-quality-testing/
├── data/source/              # customers.csv, products.csv, orders.csv
├── etl/pipeline.py           # extract + load + run SQL
├── etl/schemas.py            # pandera contracts
├── sql/transform.sql         # transformation rules R1–R6
├── tests/                    # one file per check category
├── conftest.py · pytest.ini
└── .github/workflows/tests.yml
```

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m etl.pipeline           # build warehouse/dw.duckdb and print table counts
pytest                           # all checks, HTML report in reports/report.html
pytest -m reconciliation         # one category
```

The same tests work against another warehouse (Postgres, Snowflake, BigQuery) by swapping the `dw` fixture
for a different connection.

## Report

![pytest-html report](docs/report-screenshot.png)

## Tech stack

Python 3.12 · pytest · pandas · DuckDB (SQL) · pandera · pytest-html · GitHub Actions · GitHub Pages

---

**Author:** Mohammed Salman Khan Pathan, QA Automation Engineer (ETL/data testing, Selenium, Playwright, API and AI/LLM testing)
