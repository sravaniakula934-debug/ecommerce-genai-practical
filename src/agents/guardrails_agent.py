from __future__ import annotations
from typing import Dict, Any
from .base import Agent, AgentResult

class GuardrailsAgent(Agent):
    name = "guardrails"

    def run(self, state: Dict[str, Any]) -> AgentResult:
        query = state.get("query", "")

        # basic safety & quality checks (expand for your academic report)
        blocked = ["credit card number", "password", "otp"]
        if any(b in query.lower() for b in blocked):
            return AgentResult(agent=self.name, output={"blocked": True, "message": "Sensitive data detected. Please do not share it."})

        return AgentResult(agent=self.name, output={"blocked": False})
