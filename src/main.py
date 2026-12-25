from __future__ import annotations
import argparse
from rich import print
from config.settings import settings
from src.core.logger import setup_logger
from src.services.catalog import load_products_csv, to_documents
from src.rag.chunking import chunk_documents
from src.rag.embeddings import SimpleHashEmbedder, OpenAIEmbedder
from src.rag.vector_store import InMemoryVectorStore, FaissVectorStore
from src.rag.retriever import Retriever

from src.agents.router_agent import RouterAgent
from src.agents.guardrails_agent import GuardrailsAgent
from src.agents.retriever_agent import RetrieverAgent
from src.agents.recommender_agent import RecommenderAgent
from src.agents.support_agent import SupportAgent
from src.agents.orchestrator import Orchestrator

logger = setup_logger("main", settings.log_level)

def build_rag_index(offline: bool = False):
    logger.info("Loading products from: %s", settings.raw_products_path)
    df = load_products_csv(settings.raw_products_path)
    docs = to_documents(df)
    chunked = chunk_documents(docs, chunk_size=450, overlap=50)
    logger.info("Docs: %d | Chunked: %d", len(docs), len(chunked))

    # Choose embedder
    if settings.openai_api_key and not offline:
        embedder = OpenAIEmbedder(api_key=settings.openai_api_key, model=settings.openai_embedding_model)
        logger.info("Using OpenAI embeddings: %s", settings.openai_embedding_model)
    else:
        embedder = SimpleHashEmbedder(dim=384)
        logger.info("Using offline SimpleHashEmbedder (demo mode)")

    vectors = embedder.embed([d["text"] for d in chunked])
    dim = vectors.shape[1]

    # Choose vector store
    if settings.vector_backend == "faiss" and not offline:
        store = FaissVectorStore(dim=dim)
        logger.info("Using FAISS vector store")
    else:
        store = InMemoryVectorStore()
        logger.info("Using InMemory vector store")

    store.add(vectors, chunked)
    retriever = Retriever(embedder=embedder, store=store, top_k=settings.top_k)
    return retriever

def build_orchestrator(retriever, offline: bool = False):
    router = RouterAgent()
    guardrails = GuardrailsAgent()
    retriever_agent = RetrieverAgent(retriever)
    recommender = RecommenderAgent()
    support = SupportAgent()

    llm_client = None
    if settings.openai_api_key and not offline:
        from src.rag.llm_client import OpenAIChatClient
        llm_client = OpenAIChatClient(api_key=settings.openai_api_key, model=settings.openai_model)
        logger.info("LLM enabled: %s", settings.openai_model)
    else:
        logger.info("LLM disabled (template answers only). Add OPENAI_API_KEY to enable.")

    return Orchestrator(
        router=router,
        guardrails=guardrails,
        retriever_agent=retriever_agent,
        recommender=recommender,
        support=support,
        llm_client=llm_client,
    )

def main():
    parser = argparse.ArgumentParser(description="AutoCommerce - Multi Agent RAG for eCommerce")
    parser.add_argument("--query", type=str, required=True, help="User query")
    args = parser.parse_args()

    retriever = build_rag_index()
    orch = build_orchestrator(retriever)

    result = orch.run(args.query)
    print("\n[bold cyan]Final Answer[/bold cyan]\n")
    print(result["final"])

    print("\n[bold yellow]Trace (debug)[/bold yellow]\n")
    print(result["trace"])

if __name__ == "__main__":
    main()
