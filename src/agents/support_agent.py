from __future__ import annotations
from typing import Dict, Any
from .base import Agent, AgentResult

class SupportAgent(Agent):
    name = "support"

    def run(self, state: Dict[str, Any]) -> AgentResult:
        query = state.get("query", "").lower()

        # generic policy answers (store policy not provided)
        if "return" in query or "refund" in query:
            ans = (
                "Return/Refund (general): Usually you can return items within a fixed window "
                "(like 7–30 days) if the product is unused and in original packaging. "
                "Please confirm your store’s exact return policy and order details."
            )
        elif "shipping" in query or "delivery" in query:
            ans = (
                "Delivery (general): Shipping time depends on location and seller. "
                "Check the product page for estimated delivery dates and tracking options."
            )
        else:
            ans = "I can help. Please share your order/product details (without sensitive info)."

        return AgentResult(agent=self.name, output={"support_answer": ans})
