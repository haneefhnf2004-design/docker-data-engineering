import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

from src.quality.data_quality import run_quality_checks

BASE_DIR = Path(__file__).resolve().parents[2]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

load_dotenv(BASE_DIR / ".env")

password = os.getenv("POSTGRES_PASSWORD")

if not password:
    raise ValueError("POSTGRES_PASSWORD missing from .env")

url = URL.create(
    "postgresql+psycopg",
    username="analytics_user",
    password=password,
    host="127.0.0.1",
    port=5433,
    database="analytics_db"
)

engine = create_engine(url)

try:
    results = run_quality_checks(engine)
    print("\nDATA QUALITY REPORT")
    for name, value in results.items():
        print(f"{name}: {value}")
finally:
    engine.dispose()
