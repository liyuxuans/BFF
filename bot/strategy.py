from __future__ import annotations

from typing import Iterable

from bot.config import Settings
from bot.models import EntryDecision, Position, TokenPair


class MomentumEntryStrategy:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def pick_entry(self, candidates: Iterable[TokenPair], open_mints: set[str]) -> TokenPair | None:
        for token in candidates:
            if token.mint in open_mints:
                continue
            decision = self.should_enter(token)
            if decision.should_enter:
                return token
        return None

    def should_enter(self, token: TokenPair) -> EntryDecision:
        momentum = token.price_change_24h_pct
        if momentum < self.settings.min_momentum_24h_pct:
            return EntryDecision(False, "momentum too weak")
        if momentum > self.settings.max_momentum_24h_pct:
            return EntryDecision(False, "momentum too hot")
        if token.price_usd <= 0:
            return EntryDecision(False, "invalid price")
        return EntryDecision(True, "momentum in range")


class PositionSizer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def calc_qty(self, token: TokenPair) -> float:
        if token.price_usd <= 0:
            return 0.0
        return self.settings.trade_size_usd / token.price_usd

    @staticmethod
    def unrealized_pnl_usd(position: Position, current_price: float) -> float:
        return (current_price - position.entry_price_usd) * position.qty
