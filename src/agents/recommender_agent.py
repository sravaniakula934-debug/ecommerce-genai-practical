from __future__ import annotations
from typing import Dict, Any, List
from .base import Agent, AgentResult

class RecommenderAgent(Agent):
    name = "recommender"

    def run(self, state: Dict[str, Any]) -> AgentResult:
        retrieved: List[Dict[str, Any]] = state.get("retrieved", [])
        # pick top unique products by parent_id if chunked
        seen = set()
        picks = []
        for d in retrieved:
            pid = d.get("metadata", {}).get("parent_id") or d.get("metadata", {}).get("product_id")
            if not pid or pid in seen:
                continue
            seen.add(pid)
            picks.append(d)
            if len(picks) >= 5:
                break

        return AgentResult(agent=self.name, output={"recommendations": picks})
