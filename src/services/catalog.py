from __future__ import annotations
import pandas as pd
from typing import List, Dict, Any
from src.core.errors import DataError
from src.core.validation import validate_products_df
from src.core.utils import clean_text

def load_products_csv(path: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except FileNotFoundError as e:
        raise DataError(f"Products file not found: {path}") from e
    except Exception as e:
        raise DataError(f"Failed to read products CSV: {e}") from e

    # Normalize expected columns
    df.columns = [c.strip().lower() for c in df.columns]
    validate_products_df(df)

    # Clean text fields
    df["title"] = df["title"].astype(str).map(clean_text)
    df["category"] = df["category"].astype(str).map(clean_text)
    df["brand"] = df["brand"].astype(str).map(clean_text)
    df["description"] = df["description"].astype(str).map(clean_text)

    return df

def to_documents(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Convert product rows into retrievable documents.
    Each document has: id, text, metadata
    """
    docs: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        pid = str(row["product_id"])
        text = (
            f"Title: {row['title']}\n"
            f"Brand: {row['brand']}\n"
            f"Category: {row['category']}\n"
            f"Price: {row['price']}\n"
            f"Description: {row['description']}\n"
        )
        docs.append(
            {
                "id": pid,
                "text": text,
                "metadata": {
                    "product_id": pid,
                    "title": row["title"],
                    "brand": row["brand"],
                    "category": row["category"],
                    "price": float(row["price"]),
                },
            }
        )
    return docs
