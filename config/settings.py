from __future__ import annotations
from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "dev")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    openai_embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

    vector_backend: str = os.getenv("VECTOR_BACKEND", "faiss")  # faiss | memory
    top_k: int = int(os.getenv("TOP_K", "5"))

    raw_products_path: str = os.getenv("RAW_PRODUCTS_PATH", "data/raw/products.csv")
    processed_products_path: str = os.getenv("PROCESSED_PRODUCTS_PATH", "data/processed/product_descriptions.csv")

settings = Settings()
