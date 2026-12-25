from __future__ import annotations
from typing import Dict, Any
from .base import Agent, AgentResult
from src.rag.retriever import Retriever

class RetrieverAgent(Agent):
    name = "retriever_agent"

    def __init__(self, retriever: Retriever):
        self.retriever = retriever

    def run(self, state: Dict[str, Any]) -> AgentResult:
        query = state["query"]
        docs = self.retriever.retrieve(query)
        return AgentResult(agent=self.name, output={"retrieved": docs})
