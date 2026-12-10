"""Extract CSVs -> load to DuckDB staging -> transform with SQL into a small star schema."""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "source"
SQL = ROOT / "sql" / "transform.sql"


def extract(source_dir: Path = SOURCE) -> dict[str, pd.DataFrame]:
    return {
        "customers": pd.read_csv(source_dir / "customers.csv", dtype={"customer_id": "Int64"}),
        "products": pd.read_csv(source_dir / "products.csv"),
        "orders": pd.read_csv(source_dir / "orders.csv", dtype={"quantity": "Int64", "customer_id": "Int64"}),
    }


def run(db_path: str = ":memory:", source_dir: Path = SOURCE) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(db_path)
    frames = extract(source_dir)
    for name, df in frames.items():
        con.register(f"df_{name}", df)
        con.execute(f"CREATE OR REPLACE TABLE stg_{name} AS SELECT * FROM df_{name}")
    con.execute(SQL.read_text())
    return con


if __name__ == "__main__":
    Path(ROOT / "warehouse").mkdir(exist_ok=True)
    c = run(str(ROOT / "warehouse" / "dw.duckdb"))
    for t in ["dim_customer", "dim_product", "fact_orders", "quarantine_orders"]:
        print(t, c.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
