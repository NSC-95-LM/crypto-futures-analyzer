from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect
from typing import Optional, List
import asyncio
import json
from app.binance.client import binance_client
from app.binance.websocket import ws_manager
from app.indicators.engine import TechnicalAnalysisEngine
from app.market_structure.engine import MarketStructureEngine
from app.orderbook.intelligence import OrderBookIntelligenceEngine
from app.scanner.engine import scanner_engine
from app.decision.engine import decision_engine
from app.backtest.engine import backtest_engine

router = APIRouter(prefix="/market", tags=["Market Data"])

@router.get("/status")
async def get_connection_status():
    """Verify Binance API health and server latency."""
    ping_res = await binance_client.ping()
    time_res = await binance_client.get_server_time()
    return {
        "status": ping_res.get("status"),
        "http_code": ping_res.get("code"),
        "server_time": time_res.get("serverTime"),
        "endpoints": {
            "rest": binance_client.base_url,
            "ws": ws_manager.base_url
        }
    }

@router.get("/ticker-24h")
async def get_ticker(symbol: Optional[str] = Query(None, description="Symbol name, e.g. BTCUSDT")):
    """Get 24hr ticker price change statistics."""
    res = await binance_client.get_24hr_tickers(symbol=symbol)
    if isinstance(res, dict) and "error" in res:
        raise HTTPException(status_code=502, detail=res["error"])
    return res

@router.get("/active-pairs")
async def get_active_pairs():
    """Get list of active USDT perpetual pairs with basic stats."""
    info = await binance_client.get_exchange_info()
    if "error" in info:
        raise HTTPException(status_code=502, detail=info["error"])

    symbols = info.get("symbols", [])
    active_usdt_perps = [
        s["symbol"] for s in symbols
        if s.get("quoteAsset") == "USDT" 
        and s.get("contractType") == "PERPETUAL" 
        and s.get("status") == "TRADING"
    ]
    
    return {
        "total_exchange_symbols": len(symbols),
        "active_usdt_perpetuals_count": len(active_usdt_perps),
        "pairs": active_usdt_perps
    }

@router.get("/scanner")
async def run_market_scanner(
    min_volume_m: float = Query(25.0, description="Minimum 24h volume in millions USDT"),
    interval: str = Query("1h", description="Candle interval (15m, 1h, 4h, 1d)"),
    limit: int = Query(25, ge=5, le=50, description="Number of pairs to scan")
):
    """
    Phase 6: Multi-coin market scanner analyzing top liquid USDT perpetuals.
    Returns ranked LONG and SHORT candidates with 0-100 scores.
    """
    scan_results = await scanner_engine.scan_market(
        min_24h_quote_volume_m=min_volume_m,
        interval=interval,
        limit_pairs=limit
    )
    return scan_results

@router.get("/decision")
async def get_trading_decision(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Primary timeframe")
):
    """
    Phase 7: Decision and Prediction Engine (README Section 11 & 12).
    Combines Trend (20%), Momentum (20%), Volume (15%), Structure (20%),
    Order Book (15%), and Futures Intelligence (10%) with Multi-Timeframe Confluence.
    Calculates Entry Zones, Stop Loss, Target 1, Target 2, Risk/Reward, and Direction.
    """
    decision = await decision_engine.analyze_decision(symbol=symbol, primary_interval=interval)
    if "error" in decision:
        raise HTTPException(status_code=400, detail=decision["error"])
    return decision

@router.get("/backtest")
async def run_backtest_simulation(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Candle interval (15m, 1h, 4h)"),
    limit: int = Query(300, ge=100, le=1000, description="Historical candles count")
):
    """
    Phase 8: Quantitative Backtesting Engine (README Section 15 & 16).
    Evaluates signal performance with realistic taker fees (0.05%) and slippage (0.02%).
    """
    klines = await binance_client.get_klines(symbol=symbol.upper(), interval=interval, limit=limit)
    if not klines or len(klines) < 50:
        raise HTTPException(status_code=400, detail="Insufficient candle data to run backtest simulation.")
    
    backtest_res = backtest_engine.run_backtest(klines)
    backtest_res["symbol"] = symbol.upper()
    backtest_res["interval"] = interval
    backtest_res["candles_evaluated"] = len(klines)
    return backtest_res

@router.get("/klines")
async def get_klines(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Candle interval (1m, 5m, 15m, 1h, 4h, 1d)"),
    limit: int = Query(500, ge=1, le=1500, description="Number of candles")
):
    """Retrieve historical OHLCV candlestick data."""
    klines = await binance_client.get_klines(symbol=symbol, interval=interval, limit=limit)
    return {
        "symbol": symbol.upper(),
        "interval": interval,
        "count": len(klines),
        "candles": klines
    }

@router.get("/indicators")
async def get_technical_indicators(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Candle interval (1m, 5m, 15m, 1h, 4h, 1d)"),
    limit: int = Query(250, ge=30, le=1000, description="Number of candles for indicator history")
):
    """Phase 4: Compute full technical indicators across Trend, Momentum, Volatility and Volume."""
    klines = await binance_client.get_klines(symbol=symbol, interval=interval, limit=limit)
    if not klines or len(klines) < 20:
        raise HTTPException(status_code=400, detail="Insufficient candle data to compute indicators.")
    
    results = TechnicalAnalysisEngine.calculate_all(klines)
    results["symbol"] = symbol.upper()
    results["interval"] = interval
    return results

@router.get("/market-intelligence")
async def get_market_intelligence(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Candle interval (1m, 5m, 15m, 1h, 4h, 1d)")
):
    """Phase 5: Comprehensive Market Intelligence (Structure, Order Book, Derivatives)."""
    symbol = symbol.upper()
    klines_task = binance_client.get_klines(symbol=symbol, interval=interval, limit=200)
    depth_task = binance_client.get_depth(symbol=symbol, limit=50)
    mark_task = binance_client.get_mark_price(symbol=symbol)
    oi_task = binance_client.get_open_interest(symbol=symbol)

    klines, depth, mark_data, oi_data = await asyncio.gather(klines_task, depth_task, mark_task, oi_task)

    structure_res = MarketStructureEngine.analyze_structure(klines)
    orderbook_res = OrderBookIntelligenceEngine.analyze_order_book(depth)

    mark_p = float(mark_data.get("markPrice", 0.0)) if isinstance(mark_data, dict) else 0.0
    funding = float(mark_data.get("lastFundingRate", 0.0)) if isinstance(mark_data, dict) else 0.0
    oi = float(oi_data.get("openInterest", 0.0)) if isinstance(oi_data, dict) else 0.0

    return {
        "symbol": symbol,
        "interval": interval,
        "market_structure": structure_res,
        "order_book_intelligence": orderbook_res,
        "futures_intelligence": {
            "mark_price": mark_p,
            "index_price": float(mark_data.get("indexPrice", 0.0)) if isinstance(mark_data, dict) else 0.0,
            "funding_rate": funding,
            "funding_rate_percentage": round(funding * 100, 4),
            "open_interest": oi,
            "next_funding_time": mark_data.get("nextFundingTime") if isinstance(mark_data, dict) else None,
            "observation": "LONG_BUILDUP" if (funding > 0.0001 and oi > 0) else ("SHORT_ACCUMULATION" if funding < -0.0001 else "BALANCED_DERIVATIVES")
        }
    }

@router.get("/depth")
async def get_depth(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    limit: int = Query(50, ge=5, le=1000, description="Depth level limit")
):
    """Order book depth snapshot."""
    depth = await binance_client.get_depth(symbol=symbol, limit=limit)
    return depth

@router.get("/futures-metrics")
async def get_futures_metrics(symbol: str = Query("BTCUSDT", description="Futures Symbol")):
    """Get Mark price, Funding Rate, and Open Interest in a single call."""
    mark_data = await binance_client.get_mark_price(symbol=symbol)
    oi_data = await binance_client.get_open_interest(symbol=symbol)
    return {
        "symbol": symbol.upper(),
        "mark_price": float(mark_data.get("markPrice", 0.0)) if isinstance(mark_data, dict) else None,
        "index_price": float(mark_data.get("indexPrice", 0.0)) if isinstance(mark_data, dict) else None,
        "estimated_settle_price": float(mark_data.get("estimatedSettlePrice", 0.0)) if isinstance(mark_data, dict) else None,
        "last_funding_rate": float(mark_data.get("lastFundingRate", 0.0)) if isinstance(mark_data, dict) else None,
        "next_funding_time": mark_data.get("nextFundingTime") if isinstance(mark_data, dict) else None,
        "open_interest": oi_data.get("openInterest", 0.0),
        "time": oi_data.get("time")
    }

@router.websocket("/ws/stream")
async def websocket_ultra_live_stream(websocket: WebSocket):
    """
    Version 2.1 Ultra-High-Frequency (500ms / 2x a second) Realtime Stream.
    Pushes live ticker prices directly to connected terminal clients.
    """
    await websocket.accept()
    client = binance_client.get_client()
    try:
        while True:
            try:
                res = await client.get(f"{binance_client.base_url}/fapi/v1/ticker/price", timeout=2.0)
                if res.status_code == 200:
                    raw_prices = res.json()
                    ticks = [
                        {"s": p["symbol"], "c": p["price"], "t": p["time"]}
                        for p in raw_prices if p.get("symbol", "").endswith("USDT")
                    ]
                    await websocket.send_text(json.dumps(ticks))
            except Exception:
                pass
            await asyncio.sleep(0.5)
    except (WebSocketDisconnect, Exception):
        pass

@router.websocket("/ws/live/{symbol}")
async def websocket_live_market(websocket: WebSocket, symbol: str):
    """Client WebSocket stream forwarding live Binance events."""
    await websocket.accept()
    symbol_lower = symbol.lower()
    kline_stream = f"{symbol_lower}@kline_1m"
    ws_manager.subscribe(kline_stream)

    queue = asyncio.Queue()

    def on_message(data: dict):
        if data.get("s", "").lower() == symbol_lower or data.get("e") == "kline":
            queue.put_nowait(data)

    ws_manager.add_listener(on_message)

    try:
        while True:
            msg = await queue.get()
            await websocket.send_text(json.dumps(msg))
    except WebSocketDisconnect:
        pass
    finally:
        ws_manager.remove_listener(on_message)
        ws_manager.unsubscribe(kline_stream)
