from __future__ import annotations
import pandas as pd
from .errors import ValidationError

REQUIRED_COLUMNS = {"product_id", "title", "category", "price", "brand", "description"}

def validate_products_df(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValidationError(f"Missing required columns: {sorted(missing)}")

    if df.empty:
        raise ValidationError("Products dataframe is empty.")

    if df["product_id"].isna().any():
        raise ValidationError("product_id has null values.")

    # Basic checks
    if (df["price"] < 0).any():
        raise ValidationError("price contains negative values.")
