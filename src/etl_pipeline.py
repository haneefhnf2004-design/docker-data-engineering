import logging

import pandas as pd
from sqlalchemy import text

from src.database import (
    create_database_engine,
    check_database_connection,
)
from src.quality.data_quality import run_quality_checks

BASE_DIR = __import__("pathlib").Path(__file__).resolve().parents[1]
CSV_FILE = BASE_DIR / "data" / "sales.csv"
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "etl_pipeline.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("sales_etl")

REQUIRED_COLUMNS = [
    "order_id", "customer_name", "city",
    "product", "quantity", "unit_price",
]


def extract():
    logger.info("STEP 1: Extracting CSV")

    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_FILE}")

    df = pd.read_csv(CSV_FILE)

    if df.empty:
        raise ValueError("CSV contains no records")

    logger.info("Extracted %s records", len(df))
    return df


def transform(df):
    logger.info("STEP 2: Transforming data")

    if not all(col in df.columns for col in REQUIRED_COLUMNS):
        raise ValueError("Required CSV columns are missing")

    df = df[REQUIRED_COLUMNS].copy()

    for col in ["customer_name", "city", "product"]:
        df[col] = df[col].astype("string").str.strip()

    for col in ["order_id", "quantity", "unit_price"]:
        df[col] = pd.to_numeric(df[col], errors="raise")

    if df.isnull().any().any():
        raise ValueError("Missing values found")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found")

    if (df["quantity"] <= 0).any():
        raise ValueError("Quantity must be positive")

    if (df["unit_price"] < 0).any():
        raise ValueError("Unit price cannot be negative")

    if not (df["order_id"] % 1 == 0).all():
        raise ValueError("Order IDs must be integers")

    if not (df["quantity"] % 1 == 0).all():
        raise ValueError("Quantities must be integers")

    df["order_id"] = df["order_id"].astype("int64")
    df["quantity"] = df["quantity"].astype("int32")
    df["total_amount"] = df["quantity"] * df["unit_price"]

    logger.info("Transformed %s records", len(df))
    return df


def load(df, engine):
    logger.info("STEP 3: Loading into PostgreSQL")

    insert_sql = text("""
        INSERT INTO sales (
            order_id, customer_name, city, product,
            quantity, unit_price, total_amount
        )
        VALUES (
            :order_id, :customer_name, :city, :product,
            :quantity, :unit_price, :total_amount
        )
        ON CONFLICT (order_id) DO NOTHING
    """)

    records = df.to_dict(orient="records")

    with engine.begin() as connection:
        result = connection.execute(insert_sql, records)

    inserted = result.rowcount
    skipped = len(df) - inserted

    logger.info("Inserted: %s | Skipped: %s", inserted, skipped)


def main():
    engine = None

    try:
        logger.info("========== ETL PIPELINE STARTED ==========")

        engine = create_database_engine()

        check_database_connection(engine)
        logger.info("Database connection successful")

        df = extract()
        transformed_df = transform(df)

        load(transformed_df, engine)

        logger.info("STEP 4: Running data quality checks")
        quality_results = run_quality_checks(engine)

        with engine.connect() as connection:
            summary = connection.execute(text("""
                SELECT
                    COUNT(*) AS total_records,
                    COALESCE(SUM(total_amount), 0) AS total_sales
                FROM sales
            """)).mappings().one()

        logger.info("========== FINAL ETL REPORT ==========")
        logger.info("Total records: %s", summary["total_records"])
        logger.info("Total revenue: LKR %s", summary["total_sales"])
        logger.info("Quality checks: PASSED")
        logger.info("========== PIPELINE SUCCESS ==========")

        return {
            "total_records": summary["total_records"],
            "total_sales": summary["total_sales"],
            "quality": quality_results,
        }

    except Exception:
        logger.exception("ETL PIPELINE FAILED")
        raise

    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
