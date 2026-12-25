# AutoCommerce
A Multi-Agent Retrieval Augmented Framework for Intelligent Product Discovery and Customer Assistance in eCommerce.

## Features
- Multi-agent routing: recommender / retriever / customer support
- Retrieval-Augmented Generation (RAG): chunking + embeddings + vector search
- Logging, error handling, configuration with .env
- Works in demo mode without OpenAI; supports OpenAI when API key is provided

## Setup
```bash
pip install -r requirements.txt
python -m src.main --query "Suggest best wireless headphones under 3000"
```

## Run the web application
From the project directory:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The AutoCommerce storefront includes a filterable product catalog and a chat
assistant connected to the existing multi-agent RAG pipeline. Offline demo
mode is enabled by default and requires no API key. Turn it off in the sidebar
to use OpenAI embeddings and generated answers; configure a valid
`OPENAI_API_KEY` in `.env` first. Set `VECTOR_BACKEND=memory` to use the
built-in in-memory vector store instead of FAISS when not in offline mode.


