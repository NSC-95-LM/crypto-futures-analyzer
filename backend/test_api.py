import asyncio
import httpx
import uvicorn
import threading
import time
from main import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8002, log_level="warning")

async def test_endpoints():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8002", timeout=20.0) as client:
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
        res = await client.get("/api/market/ticker-24h", params={"symbol": "BTCUSDT"})
        data = res.json()
        print("Ticker BTCUSDT:", res.status_code, "Last Price:", data.get("lastPrice"))
        assert res.status_code == 200

        # Decision Engine with Risk Plan
        res = await client.get("/api/market/decision", params={"symbol": "BTCUSDT", "interval": "4h"})
        data = res.json()
        print("Decision 4H BTCUSDT Direction:", data.get("direction"), "Score Long:", data.get("scores", {}).get("long_score"), "Short:", data.get("scores", {}).get("short_score"))
        assert res.status_code == 200
        assert "risk_management" in data
        assert data["risk_management"]["account_equity_usdt"] == 10.0

        # Risk Calculator
        res = await client.get("/api/market/risk-calculator", params={
            "account_equity": 10.0,
            "risk_budget": 2.0,
            "entry_price": 60000.0,
            "stop_loss": 58800.0,
            "direction": "LONG",
            "exchange": "BINANCE"
        })
        r_data = res.json()
        print("Risk Calculator Max Planned Loss:", r_data.get("pnl_and_costs", {}).get("maximum_planned_loss_usdt"), "Leverage:", r_data.get("position_sizing", {}).get("recommended_leverage"))
        assert res.status_code == 200
        assert r_data.get("risk_percent_of_account") == 20.0

        # CoinDCX Instruments
        res = await client.get("/api/market/coindcx/instruments")
        cx_data = res.json()
        print("CoinDCX USDT pairs count:", cx_data.get("active_usdt_pairs_count"), "Fee Schedule:", cx_data.get("fee_schedule", {}).get("exchange"))
        assert res.status_code == 200

if __name__ == "__main__":
    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    time.sleep(2)
    asyncio.run(test_endpoints())
    print("ALL Version 2.5 API integration tests PASSED successfully!")
