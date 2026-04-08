from __future__ import annotations

import json
from abc import ABC, abstractmethod


class TradeExecutor(ABC):
    @abstractmethod
    def swap(self, in_mint: str, out_mint: str, amount: float, reason: str) -> None:
        raise NotImplementedError


class DryRunExecutor(TradeExecutor):
    def __init__(self, slippage_bps: int) -> None:
        self.slippage_bps = slippage_bps

    def swap(self, in_mint: str, out_mint: str, amount: float, reason: str) -> None:
        payload = {
            "in_mint": in_mint,
            "out_mint": out_mint,
            "amount": amount,
            "slippage_bps": self.slippage_bps,
            "reason": reason,
            "mode": "DRY_RUN",
        }
        print("[SWAP]", json.dumps(payload, ensure_ascii=False))


class JupiterLiveExecutor(TradeExecutor):
    def swap(self, in_mint: str, out_mint: str, amount: float, reason: str) -> None:
        raise NotImplementedError(
            "Implement Jupiter quote/swap API integration and transaction signing first."
        )
