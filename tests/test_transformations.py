"""Business rule checks for each transformation in sql/transform.sql."""
import pytest

from etl.schemas import VALID_STATUSES


@pytest.mark.transformation
def test_status_is_normalised_to_upper_case(q):
    statuses = set(q("SELECT DISTINCT status FROM fact_orders").status)
    assert statuses <= set(VALID_STATUSES)


@pytest.mark.transformation
def test_line_total_is_quantity_times_unit_price(q):
    bad = q("""SELECT f.order_id FROM fact_orders f JOIN dim_product p USING (product_id)
               WHERE f.line_total <> round(f.quantity * p.unit_price, 2)""")
    assert bad.empty, bad.order_id.tolist()


@pytest.mark.transformation
def test_emails_are_lower_case_and_trimmed(q):
    emails = q("SELECT email FROM dim_customer").email
    assert (emails == emails.str.strip().str.lower()).all()


@pytest.mark.transformation
def test_full_name_is_first_plus_last(source, q):
    src = source["customers"]
    expected = dict(zip(src.customer_id.astype(int), src.first_name + " " + src.last_name))
    df = q("SELECT customer_id, full_name FROM dim_customer")
    assert dict(zip(df.customer_id, df.full_name)) == expected
