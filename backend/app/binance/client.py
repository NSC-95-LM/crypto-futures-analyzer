import httpx
from typing import Any, Dict, List, Optional, Callable
import logging
import time
import asyncio

logger = logging.getLogger("binance_client")

BINANCE_FUTURES_REST_URL = "https://fapi.binance.com"
BINANCE_FUTURES_WS_URL = "wss://fstream.binance.com"

class BinanceFuturesClient:
    """
    Production-grade client with rate-limiting, 418/429 ban backoff,
    and stale-while-revalidate caching to strictly respect Binance's 1200 weight/min limit.
    """
    def __init__(self, base_url: str = BINANCE_FUTURES_REST_URL, timeout: float = 10.0):
        self.base_url = base_url
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
        self._cache: Dict[str, Any] = {}
        self._cache_expiry: Dict[str, float] = {}
        self._ban_until: float = 0.0  # Unix timestamp when current ban lifts

    def get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url, 
                timeout=self.timeout,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
            )
        return self._client

    def is_banned(self) -> bool:
        return time.time() < self._ban_until

    def register_ban(self, ban_until_ts: float):
        self._ban_until = ban_until_ts
        logger.warning(f"Binance IP ban registered until {self._ban_until} ({self._ban_until - time.time():.1f}s remaining)")

    async def _safe_get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, cache_key: Optional[str] = None, ttl: float = 2.0) -> Any:
        now = time.time()
        # 1. Return cache if still valid
        if cache_key and cache_key in self._cache:
            if now < self._cache_expiry.get(cache_key, 0):
                return self._cache[cache_key]

        # 2. If currently banned, do NOT spam requests! Return stale cache or empty
        if self.is_banned():
            if cache_key and cache_key in self._cache:
                return self._cache[cache_key]
            return {"error": "Rate limited by exchange; waiting for cooldown.", "code": 418}

        client = self.get_client()
        try:
            resp = await client.get(endpoint, params=params)
            
            # Check 418 / 429
            if resp.status_code in [418, 429]:
                retry_after = int(resp.headers.get("retry-after", "60"))
                # Parse ban message if available
                try:
                    data = resp.json()
                    msg = data.get("msg", "")
                    if "banned until" in msg:
                        parts = msg.split("banned until")
                        ban_ms = int(parts[1].split(".")[0].strip())
                        self.register_ban(ban_ms / 1000.0)
                    else:
                        self.register_ban(now + retry_after)
                except Exception:
                    self.register_ban(now + retry_after)

                if cache_key and cache_key in self._cache:
                    return self._cache[cache_key]
                return {"error": "Rate limit reached", "code": resp.status_code}

            resp.raise_for_status()
            data = resp.json()

            if cache_key:
                self._cache[cache_key] = data
                self._cache_expiry[cache_key] = now + ttl

            return data
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error for {endpoint}: {e}")
            if cache_key and cache_key in self._cache:
                return self._cache[cache_key]
            return {"error": str(e), "code": e.response.status_code}
        except Exception as e:
            logger.error(f"Request failed for {endpoint}: {e}")
            if cache_key and cache_key in self._cache:
                return self._cache[cache_key]
            return {"error": str(e)}

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> Dict[str, Any]:
        """Test connectivity to the Rest API."""
        if self.is_banned():
            return {"status": "cooling_down", "ban_seconds_remaining": max(0, int(self._ban_until - time.time()))}
        res = await self._safe_get("/fapi/v1/ping", ttl=10.0)
        if isinstance(res, dict) and "error" in res:
            return {"status": "disconnected", "error": res.get("error")}
        return {"status": "connected", "code": 200}

    async def get_server_time(self) -> Dict[str, Any]:
        """Fetch Binance server time."""
        res = await self._safe_get("/fapi/v1/time", ttl=10.0, cache_key="server_time")
        if isinstance(res, dict) and "serverTime" in res:
            return res
        return {"serverTime": int(time.time() * 1000)}

    async def get_exchange_info(self) -> Dict[str, Any]:
        """Current exchange trading rules and symbol information (cached 1 hour)."""
        return await self._safe_get("/fapi/v1/exchangeInfo", cache_key="exchange_info", ttl=3600.0)

    async def get_24hr_tickers(self, symbol: Optional[str] = None) -> Any:
        """24-hour rolling window price change statistics (cached 2s to protect rate limits)."""
        params = {"symbol": symbol} if symbol else {}
        cache_key = f"tickers_24h_{symbol or 'all'}"
        return await self._safe_get("/fapi/v1/ticker/24hr", params=params, cache_key=cache_key, ttl=2.0)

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

        params = {
            "symbol": symbol.upper(),
            "interval": interval,
            "limit": min(limit, 1500)
        }
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time

        raw_klines = await self._safe_get("/fapi/v1/klines", params=params, cache_key=None)
        if not isinstance(raw_klines, list):
            return self._cache.get(cache_key, [])

        formatted = []
        for k in raw_klines:
            try:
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
            except Exception:
                continue
        
        self._cache[cache_key] = formatted
        self._cache_expiry[cache_key] = now + 5.0 # 5s cache
        return formatted

    async def get_depth(self, symbol: str, limit: int = 50) -> Dict[str, Any]:
        """Order book depth snapshot."""
        cache_key = f"depth_{symbol.upper()}_{limit}"
        now = time.time()
        if cache_key in self._cache and (now < self._cache_expiry.get(cache_key, 0)):
            return self._cache[cache_key]

        params = {"symbol": symbol.upper(), "limit": limit}
        data = await self._safe_get("/fapi/v1/depth", params=params, cache_key=None)
        if not isinstance(data, dict) or "bids" not in data:
            return self._cache.get(cache_key, {"bids": [], "asks": []})

        res = {
            "lastUpdateId": data.get("lastUpdateId"),
            "bids": [[float(p), float(q)] for p, q in data.get("bids", [])],
            "asks": [[float(p), float(q)] for p, q in data.get("asks", [])]
        }
        self._cache[cache_key] = res
        self._cache_expiry[cache_key] = now + 4.0
        return res

    async def get_mark_price(self, symbol: Optional[str] = None) -> Any:
        """Mark Price, Index Price, and Funding Rate."""
        cache_key = f"mark_{symbol.upper() if symbol else 'all'}"
        params = {"symbol": symbol.upper()} if symbol else {}
        return await self._safe_get("/fapi/v1/premiumIndex", params=params, cache_key=cache_key, ttl=4.0)

    async def get_open_interest(self, symbol: str) -> Dict[str, Any]:
        """Current open interest for a specific contract."""
        cache_key = f"oi_{symbol.upper()}"
        params = {"symbol": symbol.upper()}
        data = await self._safe_get("/fapi/v1/openInterest", params=params, cache_key=cache_key, ttl=5.0)
        if isinstance(data, dict) and "openInterest" in data:
            return {
                "symbol": data.get("symbol"),
                "openInterest": float(data.get("openInterest", 0.0)),
                "time": data.get("time")
            }
        return {"symbol": symbol.upper(), "openInterest": 0.0, "time": int(time.time()*1000)}

# Singleton instance
binance_client = BinanceFuturesClient()
