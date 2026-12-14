from fastapi import APIRouter, HTTPException, Query, WebSocket, WebSocketDisconnect
from typing import Optional, List
import asyncio
import json
import time
from app.binance.client import binance_client
from app.binance.websocket import ws_manager
from app.coindcx.client import coindcx_client
from app.indicators.engine import TechnicalAnalysisEngine
from app.market_structure.engine import MarketStructureEngine
from app.orderbook.intelligence import OrderBookIntelligenceEngine
from app.scanner.engine import scanner_engine
from app.decision.engine import decision_engine
from app.risk.manager import risk_manager
from app.backtest.engine import backtest_engine

router = APIRouter(prefix="/market", tags=["Market Data"])

@router.get("/status")
async def get_connection_status():
    """Verify Binance and CoinDCX API connectivity and server latency."""
    ping_res = await binance_client.ping()
    time_res = await binance_client.get_server_time()
    return {
        "status": ping_res.get("status"),
        "http_code": ping_res.get("code"),
        "server_time": time_res.get("serverTime"),
        "endpoints": {
            "rest": binance_client.base_url,
            "ws": ws_manager.base_url,
            "coindcx": coindcx_client.BASE_URL
        }
    }

@router.get("/ticker-24h")
async def get_ticker(symbol: Optional[str] = None):
    """Get 24hr ticker price change statistics for crypto perpetual contracts only."""
    res = await binance_client.get_24hr_tickers(symbol=symbol)
    if isinstance(res, dict) and "error" in res:
        raise HTTPException(status_code=502, detail=res["error"])

    if isinstance(res, list):
        info = await binance_client.get_exchange_info()
        valid_crypto_pairs = {
            s["symbol"] for s in info.get("symbols", [])
            if s.get("quoteAsset") == "USDT" 
            and s.get("contractType") == "PERPETUAL" 
            and s.get("status") == "TRADING"
        }
        res = [t for t in res if t.get("symbol") in valid_crypto_pairs]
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

@router.get("/coindcx/instruments")
async def get_coindcx_instruments():
    """CoinDCX USDT-margined instruments and verified fee schedule."""
    data = await coindcx_client.get_active_instruments()
    fees = coindcx_client.get_fee_schedule()
    data["fee_schedule"] = fees
    return data

@router.get("/scanner")
async def run_market_scanner(
    min_volume_m: float = Query(20.0, description="Minimum 24h volume in millions USDT"),
    interval: str = Query("1h", description="Candle interval (15m, 1h, 4h, 1d)"),
    limit: int = Query(25, ge=5, le=50, description="Number of pairs to scan")
):
    """
    Tiered multi-coin market scanner.
    Returns ranked LONG and SHORT candidates with scores matching the unified Decision Engine.
    """
    scan_results = await scanner_engine.scan_market(
        min_24h_quote_volume_m=min_volume_m,
        interval=interval,
        limit_pairs=limit
    )
    return scan_results

@router.get("/dual-scanner")
async def run_dual_scanner(
    min_volume_m: float = Query(15.0, description="Minimum 24h volume in millions USDT"),
    limit: int = Query(25, ge=5, le=50, description="Number of pairs to scan")
):
    """
    Dual-Engine Scanner (Engine A 4H and Engine B 15M).
    Returns 4 separate recommendation lists: 4H Bullish/Bearish and 15M Bullish/Bearish.
    """
    dual_results = await scanner_engine.scan_dual_engines(
        min_24h_quote_volume_m=min_volume_m,
        limit_pairs=limit
    )
    return dual_results

@router.get("/decision")
async def get_trading_decision(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Primary timeframe")
):
    """
    Unified Decision & Quantitative Prediction Engine (Version 2.5).
    Combines Trend, Momentum, Volume, Structure, Order Book, Futures, and Custom Indicators.
    Includes automated Professional Risk Management & Cost Breakdown (10 USDT account / 2 USDT planned risk).
    """
    decision = await decision_engine.analyze_decision(symbol=symbol, primary_interval=interval)
    if "error" in decision:
        raise HTTPException(status_code=400, detail=decision["error"])
    return decision

@router.get("/risk-calculator")
async def calculate_risk_parameters(
    account_equity: float = Query(10.0, description="Account balance in USDT"),
    risk_budget: float = Query(2.0, description="Risk budget in USDT"),
    entry_price: float = Query(..., description="Entry price"),
    stop_loss: float = Query(..., description="Stop-loss price"),
    take_profit_1: Optional[float] = Query(None, description="TP 1 price"),
    take_profit_2: Optional[float] = Query(None, description="TP 2 price"),
    direction: str = Query("LONG", description="LONG or SHORT"),
    exchange: str = Query("BINANCE", description="BINANCE or COINDCX"),
    order_type: str = Query("TAKER", description="MAKER or TAKER")
):
    """
    Professional Trade Risk Management & Cost Calculator.
    Calculates position sizing, required leverage, liquidation price, fees, slippage, and Indian taxes.
    """
    return risk_manager.calculate_trade_risk(
        account_equity=account_equity,
        risk_budget_usdt=risk_budget,
        entry_price=entry_price,
        stop_loss_price=stop_loss,
        take_profit_1=take_profit_1,
        take_profit_2=take_profit_2,
        direction=direction,
        exchange=exchange,
        order_execution=order_type
    )

@router.get("/backtest")
async def run_backtest_simulation(
    symbol: str = Query("BTCUSDT", description="Futures Symbol"),
    interval: str = Query("1h", description="Candle interval (15m, 1h, 4h)"),
    limit: int = Query(300, ge=100, le=1000, description="Historical candles count")
):
    """Quantitative Backtesting Engine with realistic taker fees (0.05%) and slippage (0.02%)."""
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
    """Compute full technical indicators across Trend, Momentum, Volatility and Volume."""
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
    """Comprehensive Market Intelligence (Structure, Order Book, Derivatives)."""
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
    """Rate-Safe High-Frequency Realtime Stream."""
    await websocket.accept()
    client = binance_client.get_client()
    cached_ticks = []
    try:
        while True:
            try:
                if not binance_client.is_banned():
                    res = await client.get(f"{binance_client.base_url}/fapi/v1/ticker/price", timeout=3.0)
                    if res.status_code == 200:
                        raw_prices = res.json()
                        info = await binance_client.get_exchange_info()
                        valid_crypto_pairs = {
                            s["symbol"] for s in info.get("symbols", [])
                            if s.get("quoteAsset") == "USDT" 
                            and s.get("contractType") == "PERPETUAL" 
                            and s.get("status") == "TRADING"
                        }
                        cached_ticks = [
                            {"s": p["symbol"], "c": p["price"], "t": p["time"]}
                            for p in raw_prices if p.get("symbol") in valid_crypto_pairs
                        ]
                    elif res.status_code in [418, 429]:
                        binance_client.register_ban(time.time() + 60)
                
                if cached_ticks:
                    await websocket.send_text(json.dumps(cached_ticks))
            except Exception:
                pass
            await asyncio.sleep(1.25)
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
