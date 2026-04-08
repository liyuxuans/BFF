#!/usr/bin/env python3
"""Entrypoint for Solana meme bot."""

import os

from bot.config import Settings
from bot.data_provider import DexScreenerProvider
from bot.engine import TradingEngine
from bot.execution import DryRunExecutor, JupiterLiveExecutor
from bot.risk import RiskManager
from bot.strategy import MomentumEntryStrategy, PositionSizer
from bot.trade_logger import TradeLogger


def build_engine(settings: Settings) -> TradingEngine:
    provider = DexScreenerProvider(settings)
    strategy = MomentumEntryStrategy(settings)
    sizer = PositionSizer(settings)
    risk = RiskManager(settings)
    logger = TradeLogger(os.getenv("TRADE_LOG_PATH", "logs/trades.csv"))
    executor = DryRunExecutor(settings.slippage_bps) if settings.dry_run else JupiterLiveExecutor()

    return TradingEngine(
        settings=settings,
        provider=provider,
        strategy=strategy,
        sizer=sizer,
        risk=risk,
        executor=executor,
        trade_logger=logger,
    )


def main() -> None:
    settings = Settings()
    engine = build_engine(settings)
    duration_hours = float(os.getenv("RUN_DURATION_HOURS", "72"))
    engine.run(duration_hours=duration_hours)


if __name__ == "__main__":
    main()
