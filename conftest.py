import pandas as pd
import pytest

from etl import pipeline


@pytest.fixture(scope="session")
def source():
    return pipeline.extract()


@pytest.fixture(scope="session")
def dw():
    con = pipeline.run()
    yield con
    con.close()


@pytest.fixture(scope="session")
def q(dw):
    """Run SQL against the warehouse and return a DataFrame."""
    def _q(sql: str) -> pd.DataFrame:
        return dw.execute(sql).df()
    return _q


def pytest_html_report_title(report):
    report.title = "ETL Data Quality Test Report"
