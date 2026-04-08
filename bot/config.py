from __future__ import annotations

import dataclasses
import os


@dataclasses.dataclass(frozen=True)
class Settings:
    # runtime
    poll_interval_sec: int = int(os.getenv("POLL_INTERVAL_SEC", "20"))
    dry_run: bool = os.getenv("DRY_RUN", "true").lower() == "true"

    # chain & wallet
    rpc_url: str = os.getenv("RPC_URL", "https://api.mainnet-beta.solana.com")
    public_key: str = os.getenv("PUBLIC_KEY", "")
    private_key_b58: str = os.getenv("PRIVATE_KEY_B58", "")

    # trading
    base_mint: str = os.getenv("BASE_MINT", "So11111111111111111111111111111111111111112")
    quote_mint: str = os.getenv("QUOTE_MINT", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")
    trade_size_usd: float = float(os.getenv("TRADE_SIZE_USD", "20"))
    slippage_bps: int = int(os.getenv("SLIPPAGE_BPS", "100"))
    max_positions: int = int(os.getenv("MAX_POSITIONS", "3"))
    max_daily_loss_usd: float = float(os.getenv("MAX_DAILY_LOSS_USD", "80"))

    # risk
    stop_loss_pct: float = float(os.getenv("STOP_LOSS_PCT", "0.1"))
    take_profit_pct: float = float(os.getenv("TAKE_PROFIT_PCT", "0.2"))
    trailing_stop_pct: float = float(os.getenv("TRAILING_STOP_PCT", "0.08"))

    # universe filters
    min_liquidity_usd: float = float(os.getenv("MIN_LIQUIDITY_USD", "100000"))
    min_volume_24h_usd: float = float(os.getenv("MIN_VOLUME_24H_USD", "250000"))
    min_age_hours: int = int(os.getenv("MIN_AGE_HOURS", "24"))

    # strategy
    min_momentum_24h_pct: float = float(os.getenv("MIN_MOMENTUM_24H_PCT", "8"))
    max_momentum_24h_pct: float = float(os.getenv("MAX_MOMENTUM_24H_PCT", "55"))
