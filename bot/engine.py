from __future__ import annotations

import time

from bot.config import Settings
from bot.data_provider import DexScreenerProvider
from bot.execution import TradeExecutor
from bot.models import Position
from bot.risk import RiskManager
from bot.strategy import MomentumEntryStrategy, PositionSizer
from bot.trade_logger import TradeLogger, TradeRecord


class TradingEngine:
    def __init__(
        self,
        settings: Settings,
        provider: DexScreenerProvider,
        strategy: MomentumEntryStrategy,
        sizer: PositionSizer,
        risk: RiskManager,
        executor: TradeExecutor,
        trade_logger: TradeLogger,
    ) -> None:
        self.settings = settings
        self.provider = provider
        self.strategy = strategy
        self.sizer = sizer
        self.risk = risk
        self.executor = executor
        self.trade_logger = trade_logger
        self.positions: dict[str, Position] = {}

    def run(self, duration_hours: float | None = None) -> None:
        print("[START] Trading engine started. dry_run=", self.settings.dry_run)
        started = time.time()
        while True:
            try:
                self._tick()
            except KeyboardInterrupt:
                print("\n[STOP] terminated by user")
                return
            except Exception as exc:
                print(f"[ERROR] {exc}")

            if duration_hours is not None:
                elapsed = (time.time() - started) / 3600
                if elapsed >= duration_hours:
                    print(f"[STOP] duration reached: {duration_hours} hours")
                    return

            time.sleep(self.settings.poll_interval_sec)

    def _tick(self) -> None:
        self._handle_exit()
        self._handle_entry()

    def _handle_entry(self) -> None:
        if not self.risk.can_open_new_position(len(self.positions)):
            return

        candidates = self.provider.list_candidates()
        target = self.strategy.pick_entry(candidates, set(self.positions.keys()))
        if not target:
            print("[ENTRY] no signal")
            return

        qty = self.sizer.calc_qty(target)
        if qty <= 0:
            print("[ENTRY] invalid qty")
            return

        self.executor.swap(
            in_mint=self.settings.base_mint,
            out_mint=target.mint,
            amount=self.settings.trade_size_usd,
            reason=f"entry:{target.symbol}",
        )
        self.positions[target.mint] = Position(
            mint=target.mint,
            symbol=target.symbol,
            qty=qty,
            entry_price_usd=target.price_usd,
            peak_price_usd=target.price_usd,
            worst_price_usd=target.price_usd,
        )
        print(f"[ENTRY] {target.symbol} qty={qty:.4f} entry={target.price_usd:.8f}")

    def _handle_exit(self) -> None:
        closing: list[str] = []
        for mint, pos in self.positions.items():
            current = self.provider.fetch_price_usd(mint)
            if current <= 0:
                continue

            if current > pos.peak_price_usd:
                pos.peak_price_usd = current
            if current < pos.worst_price_usd:
                pos.worst_price_usd = current

            current_pnl_pct = (current - pos.entry_price_usd) / pos.entry_price_usd
            pos.max_pnl_pct = max(pos.max_pnl_pct, current_pnl_pct)
            drawdown_pct = (pos.peak_price_usd - current) / pos.peak_price_usd
            pos.max_drawdown_pct = max(pos.max_drawdown_pct, drawdown_pct)

            decision = self.risk.should_exit(pos, current)
            if not decision.should_exit:
                continue

            self.executor.swap(
                in_mint=mint,
                out_mint=self.settings.base_mint,
                amount=pos.qty,
                reason=decision.reason,
            )
            pnl_usd = self.sizer.unrealized_pnl_usd(pos, current)
            self.risk.update_realized_pnl(pnl_usd)
            self.trade_logger.append(
                TradeRecord(
                    token=pos.symbol,
                    entry=pos.entry_price_usd,
                    exit=current,
                    pnl_pct=current_pnl_pct,
                    max_pnl_pct=pos.max_pnl_pct,
                    drawdown_pct=pos.max_drawdown_pct,
                )
            )
            print(f"[EXIT] {pos.symbol} reason={decision.reason} pnl_usd={pnl_usd:.4f}")
            closing.append(mint)

        for mint in closing:
            self.positions.pop(mint, None)
