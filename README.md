# Docker-Based Data Engineering Pipeline

A practical Data Engineering project using Python, Pandas, PostgreSQL, Docker, SQLAlchemy and Pytest.

## Architecture

CSV Data -> Extract -> Transform -> Validate -> PostgreSQL -> Data Quality -> Analytics

## Technologies

- Python 3.12
- Pandas
- PostgreSQL 18
- Docker and Docker Compose
- SQLAlchemy
- Pytest
- Tenacity

## Features

- CSV data extraction
- Data cleaning and transformation
- Data validation
- Incremental database loading
- PostgreSQL primary key protection
- Duplicate record prevention
- Database connection retry
- Data quality monitoring
- SQL analytics
- Automated testing

## Project Structure

- data/ - Input CSV files
- src/ - ETL and database modules
- src/quality/ - Data quality monitoring
- tests/ - Automated tests
- sql/ - SQL analytics queries
- compose.yaml - Docker services
- README.md - Project documentation

## Setup

Start Docker PostgreSQL:

    docker compose up -d

Activate Python environment:

    source ~/workspace/data-science/.venv/bin/activate

Run ETL:

    python -m src.etl_pipeline

Run automated tests:

    pytest -v

Run SQL analytics:

    docker exec -i ds-postgres psql -U analytics_user -d analytics_db < sql/analytics.sql

## Database

- Database: analytics_db
- Table: sales
- Primary Key: order_id
- PostgreSQL host port: 5433

## Security

Database credentials are stored in .env.
The .env file is excluded from Git.

Never commit passwords or API keys.

## Testing

The current test suite contains 10 automated tests covering transformation, database integration, and data quality.

## Future Improvements

- Apache Airflow orchestration
- Apache Spark processing
- Cloud data pipelines
- Monitoring dashboard
