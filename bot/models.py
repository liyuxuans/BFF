from __future__ import annotations

import dataclasses


@dataclasses.dataclass
class TokenPair:
    mint: str
    symbol: str
    price_usd: float
    liquidity_usd: float
    volume_24h_usd: float
    price_change_24h_pct: float
    age_hours: int


@dataclasses.dataclass
class Position:
    mint: str
    symbol: str
    qty: float
    entry_price_usd: float
    peak_price_usd: float
    worst_price_usd: float
    max_pnl_pct: float = 0.0
    max_drawdown_pct: float = 0.0


@dataclasses.dataclass
class ExitDecision:
    should_exit: bool
    reason: str = ""


@dataclasses.dataclass
class EntryDecision:
    should_enter: bool
    reason: str = ""
