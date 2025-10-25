from __future__ import annotations
from typing import Dict

# Placeholder Swarm AI voter: consensus threshold simple majority
class LLMSwarm:
    def __init__(self, use_swarm: bool = False):
        self.use_swarm = use_swarm

    def vote(self, signal: Dict) -> bool:
        if not self.use_swarm:
            return True
        # Fake 6-model vote; approve BUY more often than SELL
        action = signal.get("action", "BUY")
        votes = [action == "BUY", True, True, False, True, False]
        return sum(1 for v in votes if v) >= 4