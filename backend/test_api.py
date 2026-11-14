import asyncio
import httpx
import uvicorn
import threading
import time
from main import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")

async def test_endpoints():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
        # Health
        res = await client.get("/api/health")
        print("Backend Health:", res.status_code, res.json())
        assert res.status_code == 200

        # Market Status
        res = await client.get("/api/market/status")
        print("Market Status:", res.status_code, res.json())
        assert res.status_code == 200
        assert res.json().get("status") == "connected"

        # Active Pairs
        res = await client.get("/api/market/active-pairs")
        data = res.json()
        print(f"Active Pairs: status {res.status_code}, count: {data.get('active_usdt_perpetuals_count')}")
        assert res.status_code == 200
        assert data.get("active_usdt_perpetuals_count", 0) > 100

        # Ticker 24h
        res = await client.get("/api/market/ticker-24h?symbol=BTCUSDT")
        data = res.json()
        print("Ticker BTCUSDT:", res.status_code, "Last Price:", data.get("lastPrice"))
        assert res.status_code == 200

if __name__ == "__main__":
    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    time.sleep(2)
    asyncio.run(test_endpoints())
    print("All backend Phase 1 API integration tests passed successfully!")

