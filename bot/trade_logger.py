from __future__ import annotations

import csv
import dataclasses
from pathlib import Path


@dataclasses.dataclass
class TradeRecord:
    token: str
    entry: float
    exit: float
    pnl_pct: float
    max_pnl_pct: float
    drawdown_pct: float


class TradeLogger:
    def __init__(self, output_path: str) -> None:
        self.output_path = Path(output_path)
        if not self.output_path.exists():
            self._write_header()

    def _write_header(self) -> None:
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        with self.output_path.open("w", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp)
            writer.writerow(["Token", "Entry", "Exit", "PnL", "MaxPnL", "Drawdown"])

    def append(self, record: TradeRecord) -> None:
        with self.output_path.open("a", newline="", encoding="utf-8") as fp:
            writer = csv.writer(fp)
            writer.writerow(
                [
                    record.token,
                    f"{record.entry:.10f}",
                    f"{record.exit:.10f}",
                    f"{record.pnl_pct:.4%}",
                    f"{record.max_pnl_pct:.4%}",
                    f"{record.drawdown_pct:.4%}",
                ]
            )
