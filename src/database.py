import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.exc import OperationalError
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type

BASE_DIR = Path(__file__).resolve().parents[1]

logger = logging.getLogger("database")

load_dotenv(BASE_DIR / ".env")


def create_database_engine():
    password = os.getenv("POSTGRES_PASSWORD")

    if not password:
        raise ValueError("POSTGRES_PASSWORD missing from .env")

    url = URL.create(
        "postgresql+psycopg",
        username="analytics_user",
        password=password,
        host="127.0.0.1",
        port=5433,
        database="analytics_db",
    )

    return create_engine(url, pool_pre_ping=True)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(2),
    retry=retry_if_exception_type(OperationalError),
    before_sleep=lambda retry_state: logger.warning(
        "Database connection failed. Retrying attempt %s...",
        retry_state.attempt_number + 1,
    ),
)
def check_database_connection(engine):
    with engine.connect() as connection:
        return connection.execute(
            __import__("sqlalchemy").text("SELECT 1")
        ).scalar_one()
