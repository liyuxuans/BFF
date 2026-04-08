from __future__ import annotations

from bot.config import Settings
from bot.models import ExitDecision, Position


class RiskManager:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.realized_pnl_usd: float = 0.0

    def can_open_new_position(self, current_positions: int) -> bool:
        if current_positions >= self.settings.max_positions:
            return False
        if self.realized_pnl_usd <= -self.settings.max_daily_loss_usd:
            return False
        return True

    def update_realized_pnl(self, pnl_usd: float) -> None:
        self.realized_pnl_usd += pnl_usd

    def should_exit(self, position: Position, current_price_usd: float) -> ExitDecision:
        if current_price_usd <= 0:
            return ExitDecision(False)

        pnl_pct = (current_price_usd - position.entry_price_usd) / position.entry_price_usd
        drawdown_from_peak = (position.peak_price_usd - current_price_usd) / position.peak_price_usd

        if pnl_pct <= -self.settings.stop_loss_pct:
            return ExitDecision(True, f"stop_loss:{pnl_pct:.2%}")
        if pnl_pct >= self.settings.take_profit_pct:
            return ExitDecision(True, f"take_profit:{pnl_pct:.2%}")
        if drawdown_from_peak >= self.settings.trailing_stop_pct and pnl_pct > 0:
            return ExitDecision(True, f"trailing_stop:{pnl_pct:.2%}")

        return ExitDecision(False)
