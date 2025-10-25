from __future__ import annotations
from dataclasses import dataclass

@dataclass
class RiskRules:
    per_trade_pct: float
    daily_loss_pct: float
    max_positions: int

    def validate_trade(self, balance: float, risk_amount: float) -> bool:
        return (risk_amount / balance * 100.0) <= self.per_trade_pct