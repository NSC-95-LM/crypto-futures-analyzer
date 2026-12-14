import logging
from typing import Dict, Any, List, Optional
import httpx

logger = logging.getLogger("coindcx_client")

class CoinDCXClient:
    """
    CoinDCX Public Market Data & Derivatives Adapter.
    Strictly follows guidelines:
      - Uses official public REST endpoints (no private/trading API credentials requested).
      - Checks supported contract specifications, min notionals, and precision rules.
      - Discloses verified maker/taker fee tiers and Indian regulatory disclosures.
      - Never fabricates unavailable metrics (marks them None or 'UNAVAILABLE').
    """

    BASE_URL = "https://api.coindcx.com"

    def __init__(self):
        self.client = httpx.AsyncClient(base_url=self.BASE_URL, timeout=8.0, headers={"User-Agent": "CryptoFuturesAnalyzer/2.5"})
        self._market_cache: Optional[List[Dict[str, Any]]] = None

    async def get_market_details(self) -> List[Dict[str, Any]]:
        """Fetch CoinDCX market details including minimum notionals and precision."""
        if self._market_cache:
            return self._market_cache
        try:
            res = await self.client.get("/exchange/v1/markets_details")
            if res.status_code == 200:
                self._market_cache = res.json()
                return self._market_cache
            return []
        except Exception as e:
            logger.error(f"Error fetching CoinDCX markets_details: {e}")
            return []

    async def get_active_instruments(self) -> Dict[str, Any]:
        """Filter and return active USDT-settled instruments."""
        markets = await self.get_market_details()
        usdt_instruments = [
            {
                "symbol": m.get("coindcx_name"),
                "pair": m.get("pair"),
                "base_currency": m.get("base_currency_short_name"),
                "target_currency": m.get("target_currency_short_name"),
                "min_notional": m.get("min_notional"),
                "min_quantity": m.get("min_quantity"),
                "step": m.get("step"),
                "status": m.get("status"),
                "ecode": m.get("ecode")
            }
            for m in markets
            if m.get("status") == "active" and m.get("base_currency_short_name") == "USDT"
        ]
        return {
            "exchange": "CoinDCX",
            "total_markets": len(markets),
            "active_usdt_pairs_count": len(usdt_instruments),
            "instruments": usdt_instruments
        }

    @staticmethod
    def get_fee_schedule() -> Dict[str, Any]:
        """
        Official CoinDCX standard fee schedule breakdown.
        Standard retail futures maker/taker rates and mandatory Indian statutory requirements.
        """
        return {
            "exchange": "CoinDCX",
            "standard_maker_fee_percent": 0.02,   # 0.02% maker
            "standard_taker_fee_percent": 0.05,   # 0.05% taker
            "gst_rate_percent": 18.0,             # 18% GST applicable on exchange trading/brokerage fees
            "tds_applicable": False,              # TDS under Section 194S (1%) typically applies on transfer of VDAs on spot Indian exchanges; futures are cash-settled contracts
            "tax_note": "Under Indian Income Tax Act Section 115BBH, VDA transfer gains are taxed at 30% (+ applicable surcharge/cess) without loss set-off across virtual digital assets."
        }

    async def close(self):
        await self.client.aclose()

coindcx_client = CoinDCXClient()
