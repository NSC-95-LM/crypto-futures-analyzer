import httpx
from typing import Any, Dict, List, Optional
import logging
import time

logger = logging.getLogger("binance_client")

BINANCE_FUTURES_REST_URL = "https://fapi.binance.com"
BINANCE_FUTURES_WS_URL = "wss://fstream.binance.com"

class BinanceFuturesClient:
    def __init__(self, base_url: str = BINANCE_FUTURES_REST_URL, timeout: float = 10.0):
        self.base_url = base_url
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
        self._cache: Dict[str, Any] = {}
        self._cache_expiry: Dict[str, float] = {}

    def get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout)
        return self._client

    async def _get_cached_or_fetch(self, key: str, ttl: float, fetch_fn):
        now = time.time()
        if key in self._cache and now < self._cache_expiry.get(key, 0):
            return self._cache[key]
        try:
            val = await fetch_fn()
            if val:
                self._cache[key] = val
                self._cache_expiry[key] = now + ttl
            return val
        except Exception:
            return self._cache.get(key)

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> Dict[str, Any]:
        """Test connectivity to the Rest API."""
        try:
            client = self.get_client()
            resp = await client.get("/fapi/v1/ping")
            resp.raise_for_status()
            return {"status": "connected", "code": resp.status_code}
        except Exception as e:
            logger.error(f"Binance ping failed: {e}")
            return {"status": "disconnected", "error": str(e)}

    async def get_server_time(self) -> Dict[str, Any]:
        """Fetch Binance server time."""
        try:
            client = self.get_client()
            resp = await client.get("/fapi/v1/time")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Binance time check failed: {e}")
            return {"error": str(e)}

    async def get_exchange_info(self) -> Dict[str, Any]:
        """Current exchange trading rules and symbol information."""
        try:
            client = self.get_client()
            resp = await client.get("/fapi/v1/exchangeInfo")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Failed to fetch exchangeInfo: {e}")
            return {"error": str(e)}

    async def get_24hr_tickers(self, symbol: Optional[str] = None) -> Any:
        """24-hour rolling window price change statistics."""
        try:
            client = self.get_client()
            params = {"symbol": symbol} if symbol else {}
            resp = await client.get("/fapi/v1/ticker/24hr", params=params)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Failed to fetch 24hr ticker for {symbol}: {e}")
            return {"error": str(e)}

    async def get_klines(
        self, 
        symbol: str, 
        interval: str = "1h", 
        limit: int = 500, 
        start_time: Optional[int] = None, 
        end_time: Optional[int] = None
    ) -> List[Any]:
        cache_key = f"klines_{symbol.upper()}_{interval}_{limit}"
        now = time.time()
        if cache_key in self._cache and (now < self._cache_expiry.get(cache_key, 0)):
            return self._cache[cache_key]

        try:
            client = self.get_client()
            params = {
                "symbol": symbol.upper(),
                "interval": interval,
                "limit": min(limit, 1500)
            }
            if start_time:
                params["startTime"] = start_time
            if end_time:
                params["endTime"] = end_time

            resp = await client.get("/fapi/v1/klines", params=params)
            resp.raise_for_status()
            raw_klines = resp.json()

            formatted = []
            for k in raw_klines:
                formatted.append({
                    "open_time": k[0],
                    "open": float(k[1]),
                    "high": float(k[2]),
                    "low": float(k[3]),
                    "close": float(k[4]),
                    "volume": float(k[5]),
                    "close_time": k[6],
                    "quote_volume": float(k[7]),
                    "trades_count": int(k[8]),
                    "taker_buy_volume": float(k[9]),
                    "taker_buy_quote_volume": float(k[10])
                })
            
            self._cache[cache_key] = formatted
            self._cache_expiry[cache_key] = now + 4.0 # 4s cache prevents IP bans
            return formatted
        except Exception as e:
            logger.error(f"Failed to fetch klines for {symbol}: {e}")
            return self._cache.get(cache_key, [])

    async def get_depth(self, symbol: str, limit: int = 100) -> Dict[str, Any]:
        """Order book depth snapshot."""
        cache_key = f"depth_{symbol.upper()}_{limit}"
        now = time.time()
        if cache_key in self._cache and (now < self._cache_expiry.get(cache_key, 0)):
            return self._cache[cache_key]

        try:
            client = self.get_client()
            params = {"symbol": symbol.upper(), "limit": limit}
            resp = await client.get("/fapi/v1/depth", params=params)
            resp.raise_for_status()
            data = resp.json()
            res = {
                "lastUpdateId": data.get("lastUpdateId"),
                "bids": [[float(p), float(q)] for p, q in data.get("bids", [])],
                "asks": [[float(p), float(q)] for p, q in data.get("asks", [])]
            }
            self._cache[cache_key] = res
            self._cache_expiry[cache_key] = now + 4.0
            return res
        except Exception as e:
            logger.error(f"Failed to fetch depth for {symbol}: {e}")
            return self._cache.get(cache_key, {"bids": [], "asks": []})

    async def get_agg_trades(self, symbol: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Recent aggregate trades."""
        try:
            client = self.get_client()
            params = {"symbol": symbol.upper(), "limit": limit}
            resp = await client.get("/fapi/v1/aggTrades", params=params)
            resp.raise_for_status()
            trades = resp.json()
            return [
                {
                    "trade_id": t["a"],
                    "price": float(t["p"]),
                    "quantity": float(t["q"]),
                    "first_trade_id": t["f"],
                    "last_trade_id": t["l"],
                    "timestamp": t["T"],
                    "is_buyer_maker": t["m"]  # True = Sell aggressor, False = Buy aggressor
                }
                for t in trades
            ]
        except Exception as e:
            logger.error(f"Failed to fetch aggTrades for {symbol}: {e}")
            return []

    async def get_mark_price(self, symbol: Optional[str] = None) -> Any:
        """Mark Price, Index Price, and Funding Rate."""
        cache_key = f"mark_{symbol.upper() if symbol else 'all'}"
        now = time.time()
        if cache_key in self._cache and (now < self._cache_expiry.get(cache_key, 0)):
            return self._cache[cache_key]

        try:
            client = self.get_client()
            params = {"symbol": symbol.upper()} if symbol else {}
            resp = await client.get("/fapi/v1/premiumIndex", params=params)
            resp.raise_for_status()
            res = resp.json()
            self._cache[cache_key] = res
            self._cache_expiry[cache_key] = now + 4.0
            return res
        except Exception as e:
            logger.error(f"Failed to fetch mark price for {symbol}: {e}")
            return self._cache.get(cache_key, {})

    async def get_open_interest(self, symbol: str) -> Dict[str, Any]:
        """Current open interest for a specific contract."""
        try:
            client = self.get_client()
            params = {"symbol": symbol.upper()}
            resp = await client.get("/fapi/v1/openInterest", params=params)
            resp.raise_for_status()
            data = resp.json()
            return {
                "symbol": data.get("symbol"),
                "openInterest": float(data.get("openInterest", 0.0)),
                "time": data.get("time")
            }
        except Exception as e:
            logger.error(f"Failed to fetch open interest for {symbol}: {e}")
            return {"error": str(e)}

# Singleton instance
binance_client = BinanceFuturesClient()
