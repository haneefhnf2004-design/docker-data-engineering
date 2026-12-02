import pandas as pd
import pytest

from src.etl_pipeline import transform


def valid_data():
    return pd.DataFrame({
        "order_id": [1001, 1002],
        "customer_name": [" Ahamed ", "Kamal"],
        "city": [" Colombo ", "Kandy"],
        "product": [" Laptop ", "Mobile"],
        "quantity": [1, 2],
        "unit_price": [250000, 85000],
    })


def test_transform_calculates_total_amount():
    result = transform(valid_data())

    assert result["total_amount"].tolist() == [250000, 170000]


def test_transform_cleans_text():
    result = transform(valid_data())

    assert result.iloc[0]["customer_name"] == "Ahamed"
    assert result.iloc[0]["city"] == "Colombo"


def test_transform_rejects_duplicate_order_ids():
    df = valid_data()
    df.loc[1, "order_id"] = 1001

    with pytest.raises(ValueError, match="Duplicate"):
        transform(df)


def test_transform_rejects_missing_values():
    df = valid_data()
    df.loc[0, "city"] = None

    with pytest.raises(ValueError, match="Missing"):
        transform(df)


def test_transform_rejects_negative_quantity():
    df = valid_data()
    df.loc[0, "quantity"] = -1

    with pytest.raises(ValueError, match="Quantity"):
        transform(df)


def test_transform_rejects_negative_price():
    df = valid_data()
    df.loc[0, "unit_price"] = -100

    with pytest.raises(ValueError, match="Unit price"):
        transform(df)


def test_transform_rejects_missing_columns():
    df = valid_data().drop(columns=["product"])

    with pytest.raises(ValueError, match="columns"):
        transform(df)
