"""Source-to-target reconciliation: every source row is either loaded or quarantined, with a reason."""
import pytest


@pytest.mark.reconciliation
def test_customer_row_count_matches_source(source, q):
    assert q("SELECT count(*) n FROM dim_customer").n[0] == len(source["customers"])


@pytest.mark.reconciliation
def test_product_row_count_matches_source(source, q):
    assert q("SELECT count(*) n FROM dim_product").n[0] == len(source["products"])


@pytest.mark.reconciliation
def test_orders_loaded_plus_quarantined_equals_distinct_source(source, q):
    distinct_source = len(source["orders"].drop_duplicates())
    loaded = q("SELECT count(*) n FROM fact_orders").n[0]
    rejected = q("SELECT count(*) n FROM quarantine_orders").n[0]
    assert loaded + rejected == distinct_source


@pytest.mark.reconciliation
def test_quarantined_rows_have_a_reason(q):
    df = q("SELECT order_id, reject_reason FROM quarantine_orders ORDER BY order_id")
    assert df.reject_reason.notna().all()
    assert dict(zip(df.order_id, df.reject_reason)) == {1010: "unknown_customer", 1011: "missing_quantity"}


@pytest.mark.reconciliation
def test_revenue_reconciles_with_source_calculation(source, q):
    o = source["orders"].drop_duplicates().dropna(subset=["quantity"])
    o = o.merge(source["products"], on="product_id").merge(source["customers"][["customer_id"]], on="customer_id")
    expected = round(float((o.quantity * o.unit_price).sum()), 2)
    actual = float(q("SELECT sum(line_total) t FROM fact_orders").t[0])
    assert actual == pytest.approx(expected)
