"""Completeness, uniqueness and validity checks on the warehouse."""
import pytest

KEY_COLUMNS = {
    "dim_customer": ["customer_id", "email"],
    "dim_product": ["product_id", "unit_price"],
    "fact_orders": ["order_id", "customer_id", "product_id", "quantity", "line_total"],
}


@pytest.mark.quality
@pytest.mark.parametrize("table,columns", KEY_COLUMNS.items(), ids=list(KEY_COLUMNS))
def test_no_nulls_in_key_columns(q, table, columns):
    nulls = q(f"SELECT {', '.join(f'count(*) FILTER (WHERE {c} IS NULL) AS {c}' for c in columns)} FROM {table}")
    assert nulls.sum(axis=1)[0] == 0, nulls.to_dict("records")


@pytest.mark.quality
@pytest.mark.parametrize("table,key", [("dim_customer", "customer_id"), ("dim_product", "product_id"),
                                       ("fact_orders", "order_id")])
def test_primary_keys_are_unique(q, table, key):
    dupes = q(f"SELECT {key}, count(*) c FROM {table} GROUP BY 1 HAVING count(*) > 1")
    assert dupes.empty, dupes.to_dict("records")


@pytest.mark.quality
def test_source_duplicates_were_detected(source):
    """The source really does contain a duplicate, so the dedup rule is exercised."""
    assert source["orders"].duplicated().sum() == 1


@pytest.mark.quality
def test_order_dates_are_not_in_the_future_or_before_signup(q):
    bad = q("""SELECT f.order_id FROM fact_orders f JOIN dim_customer c USING (customer_id)
               WHERE f.order_date > current_date OR f.order_date < c.signup_date""")
    assert bad.empty, bad.order_id.tolist()
