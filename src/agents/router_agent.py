from __future__ import annotations
from typing import Dict, Any
from .base import Agent, AgentResult

class RouterAgent(Agent):
    name = "router"

    def run(self, state: Dict[str, Any]) -> AgentResult:
        query = (state.get("query") or "").lower()

        # very simple routing rules (can be upgraded with LLM classification)
        if any(k in query for k in ["recommend", "suggest", "best", "under", "compare", "which one", "top"]):
            route = "recommender"
        elif any(k in query for k in ["return", "refund", "replacement", "warranty", "cancel", "delivery", "shipping"]):
            route = "support"
        else:
            route = "retriever"

        return AgentResult(agent=self.name, output={"route": route})
