from __future__ import annotations

import time
from typing import List

import requests

from bot.config import Settings
from bot.models import TokenPair


class DexScreenerProvider:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def list_candidates(self) -> List[TokenPair]:
        url = "https://api.dexscreener.com/latest/dex/pairs/solana"
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()

        raw_pairs = resp.json().get("pairs", [])
        parsed: List[TokenPair] = []

        for item in raw_pairs:
            token = self._parse_pair(item)
            if not token:
                continue
            if token.liquidity_usd < self.settings.min_liquidity_usd:
                continue
            if token.volume_24h_usd < self.settings.min_volume_24h_usd:
                continue
            if token.age_hours < self.settings.min_age_hours:
                continue
            parsed.append(token)

        parsed.sort(key=lambda x: x.volume_24h_usd, reverse=True)
        return parsed[:30]

    def fetch_price_usd(self, mint: str) -> float:
        url = f"https://api.dexscreener.com/latest/dex/tokens/{mint}"
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        pairs = resp.json().get("pairs") or []
        if not pairs:
            return 0.0
        return self._to_float(pairs[0].get("priceUsd"))

    def _parse_pair(self, item: dict) -> TokenPair | None:
        mint = ((item.get("baseToken") or {}).get("address")) or ""
        symbol = ((item.get("baseToken") or {}).get("symbol")) or "UNKNOWN"
        if not mint:
            return None

        created_ms = item.get("pairCreatedAt")
        age_hours = 9999
        if created_ms:
            age_hours = max(0, int((time.time() * 1000 - int(created_ms)) / 1000 / 3600))

        return TokenPair(
            mint=mint,
            symbol=symbol,
            price_usd=self._to_float(item.get("priceUsd")),
            liquidity_usd=self._to_float((item.get("liquidity") or {}).get("usd")),
            volume_24h_usd=self._to_float((item.get("volume") or {}).get("h24")),
            price_change_24h_pct=self._to_float((item.get("priceChange") or {}).get("h24")),
            age_hours=age_hours,
        )

    @staticmethod
    def _to_float(value) -> float:
        try:
            return float(value)
        except Exception:
            return 0.0
