"""Every fact row must point at an existing dimension row."""
import pytest


@pytest.mark.integrity
@pytest.mark.parametrize("fk,dim,pk", [("customer_id", "dim_customer", "customer_id"),
                                       ("product_id", "dim_product", "product_id")])
def test_fact_foreign_keys_exist_in_dimensions(q, fk, dim, pk):
    orphans = q(f"SELECT f.order_id FROM fact_orders f LEFT JOIN {dim} d ON f.{fk} = d.{pk} WHERE d.{pk} IS NULL")
    assert orphans.empty, orphans.order_id.tolist()


@pytest.mark.integrity
def test_orphan_source_order_is_quarantined_not_loaded(q):
    assert q("SELECT count(*) n FROM fact_orders WHERE customer_id = 99").n[0] == 0
    assert q("SELECT count(*) n FROM quarantine_orders WHERE customer_id = 99").n[0] == 1
