# Connection & Stability Audit & Resolution

> **Document Location:** `md files/connectionAudit.md`  
> **Date:** November 19, 2026  
> **Status:** Diagnosed, Repaired, and Production-Hardened  

---

## 1. Issue Diagnosis: Why Did The Application Break After Running Smoothly At First?

### A. The Primary Root Cause: Binance IP Rate Limiting (HTTP 418 / 429)
When testing the live connection against `https://fapi.binance.com`, the Binance API responded with:
```json
{
  "code": -1003,
  "msg": "Way too many requests; IP(157.20.87.151) banned until 1795099799590. Please use the websocket for live updates to avoid bans."
}
```

#### Why did this happen?
1. **Unthrottled REST Polling Loop in WebSocket:**
   - In `backend/app/api/market.py`, the `/api/market/ws/stream` endpoint was making a raw HTTP GET request to `/fapi/v1/ticker/price` every **500ms** (120 calls per minute).
   - In addition, the frontend was polling `/api/market/scanner` every 15 seconds (scanning 30 pairs concurrently, adding 30 klines calls per cycle = 120 calls/min) and `/api/market/klines` every 5 seconds.
   - Combined with multi-coin scanner requests, the client was exceeding Binance's maximum rate limit weight of **1,200 weight/minute**.
   - As a result, Binance's firewall returned an HTTP 418 ban. When the ban hit, every subsequent REST endpoint (`/api/market/status`, `/api/market/decision`, `/api/market/klines`) failed simultaneously, giving the appearance that "the application breaks in between and goes blank".

2. **WebSocket Tear-Down Bug on Symbol Switch:**
   - In `frontend/src/App.jsx`, the WebSocket `useEffect` had `[selectedSymbol]` in its dependency array.
   - Every time the user clicked a different coin in the left table, the browser killed the active WebSocket, initiated a new handshake, and triggered a race condition where stale messages from the previous coin could collide or trigger reconnect timeouts.

3. **Missing Ban Backoff in Backend HTTP Client:**
   - When Binance sent an HTTP 418/429 status code, the client was retrying immediately on the next loop tick, which caused Binance to **extend the ban duration** (from 1 minute to 7+ minutes).

---

## 2. Upgrades & Engineering Fixes Implemented

### 1. Circuit-Breaker & Exponential Ban Backoff ([`backend/app/binance/client.py`](file:///c:/Users/Nishesh/OneDrive/Desktop/NSC%20DOCS/004.%20NSC%20TuteDude/Web%20Development/Mini%20Projects/crypto-futures-analyzer/backend/app/binance/client.py))
- Implemented `is_banned()` and `register_ban()` in `BinanceFuturesClient`.
- When an HTTP 418 or 429 occurs, the client automatically captures the `retry-after` header and `banned until <timestamp>` message.
- During any active ban period, the client **halts all outbound requests immediately** and gracefully serves cached data from its in-memory TTL cache rather than bombarding Binance and extending the ban.

### 2. Rate-Safe WebSocket Broadcaster ([`backend/app/api/market.py`](file:///c:/Users/Nishesh/OneDrive/Desktop/NSC%20DOCS/004.%20NSC%20TuteDude/Web%20Development/Mini%20Projects/crypto-futures-analyzer/backend/app/api/market.py))
- Re-architected `/api/market/ws/stream`:
  - Adjusted polling cadence from 500ms to **1.25 seconds** with stale-while-revalidate caching.
  - Checks `binance_client.is_banned()` before making any request.
  - Even during network hiccups or temporary cooldowns, cached price ticks continue streaming to the frontend so that the UI clock and charts never freeze or go blank.

### 3. Persistent Frontend WebSocket Stream ([`frontend/src/App.jsx`](file:///c:/Users/Nishesh/OneDrive/Desktop/NSC%20DOCS/004.%20NSC%20TuteDude/Web%20Development/Mini%20Projects/crypto-futures-analyzer/frontend/src/App.jsx))
- Decoupled the WebSocket connection from the `selectedSymbol` dependency:
  - The WebSocket stream is opened **once** on application mount and persists indefinitely.
  - Active coin price tracking is maintained through `selectedSymbolRef.current`, completely eliminating WebSocket disconnects and reconnect thrashing when switching between coins.

### 4. Optimized Polling Intervals:
- Kline background refresh adjusted to **10 seconds** (sufficient for live candle updates alongside WebSocket micro-ticks).
- AI scanner background cycle adjusted to **45 seconds** (maintaining fresh opportunities while staying well below the 1,200 weight/min threshold).

---

## 3. Verification & Current Status

- **Frontend Build:** `npm run build` completed cleanly in 1.38s with 0 errors.
- **Python Integration:** Verified `is_banned()` circuit-breaker cleanly protects all endpoints (`/ping`, `/time`, `/ticker-24h`, `/klines`, `/scanner`).
- **Persistence:** WebSocket stays connected continuously without reconnect spikes when switching coins.
