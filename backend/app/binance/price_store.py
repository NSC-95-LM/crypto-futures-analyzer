import time
import logging
from typing import Dict, Any, Optional
from decimal import Decimal

logger = logging.getLogger("price_store")

class PriceStore:
    def __init__(self):
        self._prices: Dict[str, Dict[str, Any]] = {}
        self._precisions: Dict[str, Dict[str, Any]] = {}

    def load_precisions(self, exchange_info: Dict[str, Any]):
        for s in exchange_info.get("symbols", []):
            sym = s.get("symbol")
            if not sym:
                continue
            p_prec = s.get("pricePrecision", 2)
            tick_size = "0.01"
            for f in s.get("filters", []):
                if f.get("filterType") == "PRICE_FILTER":
                    tick_size = f.get("tickSize", "0.01")
                    break

            display_decimals = p_prec
            if "." in tick_size:
                decimals_part = tick_size.split(".")[1]
                display_decimals = len(decimals_part)

            self._precisions[sym] = {
                "pricePrecision": p_prec,
                "tickSize": tick_size,
                "display_decimals": display_decimals
            }

    def get_precision(self, symbol: str) -> Dict[str, Any]:
        return self._precisions.get(symbol.upper(), {
            "pricePrecision": 2,
            "tickSize": "0.01",
            "display_decimals": 2
        })

    def format_price(self, symbol: str, price_val: Any) -> str:
        if price_val is None:
            return "0.00"
        prec = self.get_precision(symbol)
        dec = prec.get("display_decimals", 2)
        try:
            d = Decimal(str(price_val))
            return f"{d:.{dec}f}"
        except Exception:
            return str(price_val)

    def update_price(self, symbol: str, price: Any, exchange_time: int, change_24h: Any = None, volume_24h: Any = None):
        sym = symbol.upper()
        now_ms = int(time.time() * 1000)
        formatted_price = self.format_price(sym, price)
        self._prices[sym] = {
            "s": sym,
            "c": formatted_price,
            "t": exchange_time or now_ms,
            "P": str(change_24h) if change_24h is not None else "0.00",
            "v": str(volume_24h) if volume_24h is not None else "0.00"
        }

    def get_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        return self._prices.get(symbol.upper())

    def get_all_prices(self) -> Dict[str, Dict[str, Any]]:
        return self._prices

price_store = PriceStore()
