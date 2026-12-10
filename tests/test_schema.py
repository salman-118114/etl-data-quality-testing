"""Schema and contract checks with pandera and the DuckDB catalog."""
import pytest

from etl.schemas import dim_customer_schema, fact_orders_schema


@pytest.mark.schema
def test_fact_orders_columns_and_types(q):
    cols = q("SELECT column_name, data_type FROM information_schema.columns "
             "WHERE table_name = 'fact_orders' ORDER BY ordinal_position")
    assert list(cols.column_name) == ["order_id", "customer_id", "product_id", "quantity",
                                      "order_date", "status", "line_total"]
    types = dict(zip(cols.column_name, cols.data_type))
    assert types["order_date"] == "DATE"
    assert types["line_total"].startswith("DECIMAL")


@pytest.mark.schema
def test_dim_customer_matches_pandera_contract(q):
    dim_customer_schema.validate(q("SELECT * FROM dim_customer"), lazy=True)


@pytest.mark.schema
def test_fact_orders_matches_pandera_contract(q):
    fact_orders_schema.validate(q("SELECT * FROM fact_orders"), lazy=True)
