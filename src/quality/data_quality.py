import logging
from sqlalchemy import text

logger = logging.getLogger("data_quality")


def run_quality_checks(engine):
    checks = {
        "Total records": """
            SELECT COUNT(*) FROM sales
        """,
        "Duplicate order IDs": """
            SELECT COUNT(*) FROM (
                SELECT order_id
                FROM sales
                GROUP BY order_id
                HAVING COUNT(*) > 1
            ) duplicates
        """,
        "Null order IDs": """
            SELECT COUNT(*) FROM sales
            WHERE order_id IS NULL
        """,
        "Invalid quantities": """
            SELECT COUNT(*) FROM sales
            WHERE quantity <= 0
        """,
        "Invalid prices": """
            SELECT COUNT(*) FROM sales
            WHERE unit_price < 0
        """,
        "Incorrect totals": """
            SELECT COUNT(*) FROM sales
            WHERE total_amount <> quantity * unit_price
        """
    }

    results = {}

    with engine.connect() as connection:
        for name, query in checks.items():
            results[name] = connection.execute(
                text(query)
            ).scalar_one()

    for name, value in results.items():
        logger.info("%s: %s", name, value)

    failed = {
        name: value
        for name, value in results.items()
        if name != "Total records" and value != 0
    }

    if failed:
        raise ValueError(f"Data quality checks failed: {failed}")

    logger.info("ALL DATA QUALITY CHECKS PASSED")

    return results
