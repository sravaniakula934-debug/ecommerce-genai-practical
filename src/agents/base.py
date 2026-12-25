from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class AgentResult:
    agent: str
    output: Dict[str, Any]

class Agent:
    name: str = "base"

    def run(self, state: Dict[str, Any]) -> AgentResult:
        raise NotImplementedError
