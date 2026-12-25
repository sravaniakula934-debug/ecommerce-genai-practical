from __future__ import annotations
from typing import Dict, Any, Optional, List
from src.core.logger import setup_logger
from src.rag.prompts import ANSWER_TEMPLATE, SYSTEM_ASSISTANT
from src.core.errors import LLMError

logger = setup_logger("orchestrator")

class Orchestrator:
    def __init__(
        self,
        router,
        guardrails,
        retriever_agent,
        recommender,
        support,
        llm_client: Optional[object] = None,
    ):
        self.router = router
        self.guardrails = guardrails
        self.retriever_agent = retriever_agent
        self.recommender = recommender
        self.support = support
        self.llm_client = llm_client  # optional OpenAI chat client wrapper

    def run(self, query: str) -> Dict[str, Any]:
        state: Dict[str, Any] = {"query": query}

        g = self.guardrails.run(state).output
        if g.get("blocked"):
            return {
                "final": g["message"],
                "trace": [{"guardrails": g}],
                "route": "blocked",
                "products": [],
            }

        r = self.router.run(state).output
        route = r["route"]
        trace = [{"router": r}]

        if route in ("retriever", "recommender"):
            ret = self.retriever_agent.run(state).output
            state.update(ret)
            trace.append({"retriever_agent": {"count": len(ret.get("retrieved", []))}})

        if route == "support":
            s = self.support.run(state).output
            trace.append({"support": s})
            return {
                "final": s["support_answer"],
                "trace": trace,
                "route": route,
                "products": [],
            }

        if route == "recommender":
            rec = self.recommender.run(state).output
            state.update(rec)
            trace.append({"recommender": {"count": len(rec.get("recommendations", []))}})

        final_text = self._answer_with_context(state)
        return {
            "final": final_text,
            "trace": trace,
            "route": route,
            "products": state.get("recommendations") or state.get("retrieved") or [],
        }

    def _answer_with_context(self, state: Dict[str, Any]) -> str:
        query = state["query"]
        retrieved: List[Dict[str, Any]] = state.get("recommendations") or state.get("retrieved") or []

        context_lines = []
        for d in retrieved[:8]:
            meta = d.get("metadata", {})
            context_lines.append(
                f"- {meta.get('title','')} | {meta.get('brand','')} | {meta.get('category','')} | ₹{meta.get('price','')}\n"
                f"  {d.get('text','')[:300]}..."
            )

        context = "\n".join(context_lines) if context_lines else "(No relevant products found.)"
        prompt = ANSWER_TEMPLATE.format(query=query, context=context)

        # If no LLM configured, return a strong template output (still valid for project demo)
        if self.llm_client is None:
            return (
                "AutoCommerce (Template Answer)\n\n"
                f"{prompt}\n\n"
                "Note: Connect an LLM (OpenAI) for more natural responses."
            )

        try:
            return self.llm_client.chat(system=SYSTEM_ASSISTANT, user=prompt)
        except Exception as e:
            logger.exception("LLM call failed")
            raise LLMError(f"Chat failed: {e}") from e
