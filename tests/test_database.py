import os

import pandas as pd
import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

from src.etl_pipeline import load


@pytest.fixture
def db_engine():
    project_dir = os.path.dirname(os.path.dirname(__file__))
    load_dotenv(os.path.join(project_dir, ".env"))

    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        pytest.skip("POSTGRES_PASSWORD not configured")

    url = URL.create(
        "postgresql+psycopg",
        username="analytics_user",
        password=password,
        host="127.0.0.1",
        port=5433,
        database="analytics_db",
    )

    engine = create_engine(url)
    yield engine
    engine.dispose()


def test_incremental_load_skips_existing_records(db_engine):
    df = pd.DataFrame([{
        "order_id": 1001,
        "customer_name": "Ahamed",
        "city": "Colombo",
        "product": "Laptop",
        "quantity": 1,
        "unit_price": 250000,
        "total_amount": 250000,
    }])

    with db_engine.connect() as connection:
        before = connection.execute(
            text("SELECT COUNT(*) FROM sales")
        ).scalar_one()

    load(df, db_engine)

    with db_engine.connect() as connection:
        after = connection.execute(
            text("SELECT COUNT(*) FROM sales")
        ).scalar_one()

    assert after == before


def test_data_quality_checks_pass(db_engine):
    from src.quality.data_quality import run_quality_checks

    results = run_quality_checks(db_engine)

    assert results["Total records"] >= 5
    assert results["Duplicate order IDs"] == 0
    assert results["Null order IDs"] == 0
    assert results["Invalid quantities"] == 0
    assert results["Invalid prices"] == 0
    assert results["Incorrect totals"] == 0


def test_data_quality_checks_pass(db_engine):
    from src.quality.data_quality import run_quality_checks

    results = run_quality_checks(db_engine)

    assert results["Total records"] >= 5
    assert results["Duplicate order IDs"] == 0
    assert results["Null order IDs"] == 0
    assert results["Invalid quantities"] == 0
    assert results["Invalid prices"] == 0
    assert results["Incorrect totals"] == 0


def test_database_connection_manager(db_engine):
    from src.database import check_database_connection

    result = check_database_connection(db_engine)

    assert result == 1
