from __future__ import annotations
import pandas as pd
from config.settings import settings
from src.core.logger import setup_logger
from src.core.utils import clean_text
from src.core.errors import DataError

logger = setup_logger("generate_descriptions")

def run():
    try:
        df = pd.read_csv(settings.raw_products_path)
    except Exception as e:
        raise DataError(f"Failed to read raw products: {e}") from e

    df.columns = [c.strip().lower() for c in df.columns]

    # Create a richer combined text field
    df["description"] = df["description"].astype(str).map(clean_text)
    df["title"] = df["title"].astype(str).map(clean_text)
    df["brand"] = df["brand"].astype(str).map(clean_text)
    df["category"] = df["category"].astype(str).map(clean_text)

    df["rag_text"] = (
        "Title: " + df["title"] +
        " | Brand: " + df["brand"] +
        " | Category: " + df["category"] +
        " | Description: " + df["description"]
    )

    out_cols = ["product_id", "title", "brand", "category", "price", "rag_text"]
    out = df[out_cols].copy()

    out_path = settings.processed_products_path
    out.to_csv(out_path, index=False)
    logger.info("Saved processed file: %s (rows=%d)", out_path, len(out))

if __name__ == "__main__":
    run()
