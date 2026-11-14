import asyncio
from app.binance.client import binance_client

async def main():
    ping = await binance_client.ping()
    print("Ping Result:", ping)
    ticker = await binance_client.get_24hr_tickers("BTCUSDT")
    print("BTC Price:", ticker.get("lastPrice"), "Volume:", ticker.get("volume"))
    pairs = await binance_client.get_exchange_info()
    perps = [s["symbol"] for s in pairs.get("symbols", []) if s.get("quoteAsset") == "USDT" and s.get("contractType") == "PERPETUAL"]
    print(f"Total USDT Perpetuals: {len(perps)}")
    await binance_client.close()

if __name__ == "__main__":
    asyncio.run(main())

