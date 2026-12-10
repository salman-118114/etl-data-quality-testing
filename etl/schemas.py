"""pandera contracts for the warehouse tables."""
import pandera.pandas as pa
from pandera.pandas import Check, Column

VALID_STATUSES = ["PENDING", "SHIPPED", "DELIVERED", "CANCELLED"]

dim_customer_schema = pa.DataFrameSchema(
    {
        "customer_id": Column(int, unique=True, nullable=False),
        "full_name": Column(str, Check.str_matches(r"^\S+ \S+$")),
        "email": Column(str, Check.str_matches(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")),
        "country": Column(str, Check.str_length(2, 2)),
        "signup_date": Column("datetime64[us]", nullable=False, coerce=True),
    },
    strict=True,
)

fact_orders_schema = pa.DataFrameSchema(
    {
        "order_id": Column(int, unique=True, coerce=True),
        "customer_id": Column(int, coerce=True),
        "product_id": Column(str, Check.str_matches(r"^P\d{3}$")),
        "quantity": Column(int, Check.gt(0), coerce=True),
        "order_date": Column("datetime64[us]", coerce=True),
        "status": Column(str, Check.isin(VALID_STATUSES)),
        "line_total": Column(float, Check.gt(0), coerce=True),
    },
    strict=True,
)
