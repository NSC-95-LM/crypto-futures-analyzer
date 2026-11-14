import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.binance.client import binance_client
from app.indicators.engine import TechnicalAnalysisEngine
from app.market_structure.engine import MarketStructureEngine
from app.orderbook.intelligence import OrderBookIntelligenceEngine

logger = logging.getLogger("decision_engine")

class DecisionPredictionEngine:
    """
    Module Eight: Decision and Prediction Engine (README Section 11 & 12).
    Combines:
      - Trend Analysis (20%)
      - Momentum (20%)
      - Volume & Flow (15%)
      - Market Structure (20%)
      - Order Book Intelligence (15%)
      - Futures Intelligence (10%)
    Performs Multi-Timeframe Confluence (15m, 1h, 4h), calculates Entry Zones,
    Stop Loss (ATR/Structure based), Target 1 & Target 2, Risk/Reward ratio,
    and returns a definitive status: LONG, SHORT, or HOLD / NO TRADE.
    """

    WEIGHTS = {
        "trend": 0.20,
        "momentum": 0.20,
        "volume": 0.15,
        "market_structure": 0.20,
        "order_book": 0.15,
        "futures_intelligence": 0.10,
    }

    @classmethod
    def evaluate_trend(cls, indicators: Dict[str, Any], current_price: float) -> Dict[str, Any]:
        trend_data = indicators.get("trend", {})
        ema_20 = trend_data.get("ema_20") or current_price
        ema_50 = trend_data.get("ema_50") or current_price
        ema_200 = trend_data.get("ema_200")
        adx = trend_data.get("adx") or 20.0

        long_sub = 50.0
        short_sub = 50.0

        if current_price > ema_20:
            long_sub += 18
            short_sub -= 18
        else:
            short_sub += 18
            long_sub -= 18

        if ema_20 > ema_50:
            long_sub += 18
            short_sub -= 18
        else:
            short_sub += 18
            long_sub -= 18

        if ema_200:
            if current_price > ema_200:
                long_sub += 14
                short_sub -= 14
            else:
                short_sub += 14
                long_sub -= 14

        # Strong trend bonus via ADX
        if adx > 25.0:
            if long_sub > short_sub:
                long_sub += 10
            else:
                short_sub += 10

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "adx": round(adx, 1),
            "alignment": "BULLISH" if long_sub > 65 else ("BEARISH" if short_sub > 65 else "NEUTRAL")
        }

    @classmethod
    def evaluate_momentum(cls, indicators: Dict[str, Any]) -> Dict[str, Any]:
        mom_data = indicators.get("momentum", {})
        rsi = mom_data.get("rsi_14") or 50.0
        macd = mom_data.get("macd", {})
        hist = macd.get("histogram") or 0.0

        long_sub = 50.0
        short_sub = 50.0

        # RSI momentum bands
        if 52 <= rsi <= 68:
            long_sub += 25
            short_sub -= 15
        elif rsi > 70:
            long_sub -= 10
            short_sub += 15
        elif 32 <= rsi <= 48:
            short_sub += 25
            long_sub -= 15
        elif rsi < 30:
            short_sub -= 10
            long_sub += 15

        # MACD histogram expansion
        if hist > 0:
            long_sub += 25
            short_sub -= 20
        else:
            short_sub += 25
            long_sub -= 20

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "rsi": round(rsi, 1),
            "state": "POSITIVE" if long_sub > 60 else ("NEGATIVE" if short_sub > 60 else "BALANCED")
        }

    @classmethod
    def evaluate_volume(cls, indicators: Dict[str, Any]) -> Dict[str, Any]:
        vol_data = indicators.get("volume", {})
        rvol = vol_data.get("rvol") or 1.0
        taker_ratio = vol_data.get("taker_buy_sell_ratio") or 1.0

        long_sub = 50.0
        short_sub = 50.0

        if rvol > 1.25:
            # High activity volume confirmation
            if taker_ratio > 1.1:
                long_sub += 25
                short_sub -= 15
            elif taker_ratio < 0.9:
                short_sub += 25
                long_sub -= 15
            else:
                long_sub += 10
                short_sub += 10
        elif rvol < 0.7:
            # Low volume warning
            long_sub -= 10
            short_sub -= 10

        if taker_ratio > 1.2:
            long_sub += 25
            short_sub -= 20
        elif taker_ratio < 0.8:
            short_sub += 25
            long_sub -= 20

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "rvol": round(rvol, 2),
            "flow": "AGGRESSIVE_BUYING" if taker_ratio > 1.15 else ("AGGRESSIVE_SELLING" if taker_ratio < 0.85 else "NORMAL")
        }

    @classmethod
    def evaluate_structure(cls, structure: Dict[str, Any]) -> Dict[str, Any]:
        trend_struct = structure.get("trend_structure", "RANGING_CONSOLIDATION")
        recent_breakout = structure.get("recent_breakout", "NONE")

        long_sub = 50.0
        short_sub = 50.0

        if "UPTREND" in trend_struct or "BULLISH" in trend_struct:
            long_sub += 30
            short_sub -= 25
        elif "DOWNTREND" in trend_struct or "BEARISH" in trend_struct:
            short_sub += 30
            long_sub -= 25

        if recent_breakout == "BULLISH_BOS":
            long_sub += 20
            short_sub -= 20
        elif recent_breakout == "BEARISH_BOS":
            short_sub += 20
            long_sub -= 20

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "structure": trend_struct,
            "breakout": recent_breakout
        }

    @classmethod
    def evaluate_orderbook(cls, ob_intel: Dict[str, Any]) -> Dict[str, Any]:
        pressure = ob_intel.get("pressure", "BALANCED")
        imbalance = ob_intel.get("imbalance_percent_bid", 50.0)

        long_sub = 50.0
        short_sub = 50.0

        if imbalance > 58.0:
            long_sub += 30
            short_sub -= 25
        elif imbalance < 42.0:
            short_sub += 30
            long_sub -= 25

        if pressure == "HEAVY_BUY_PRESSURE":
            long_sub += 20
            short_sub -= 15
        elif pressure == "HEAVY_SELL_PRESSURE":
            short_sub += 20
            long_sub -= 15

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "pressure": pressure,
            "bid_weight": imbalance
        }

    @classmethod
    def evaluate_futures(cls, mark_data: Dict[str, Any]) -> Dict[str, Any]:
        funding = float(mark_data.get("lastFundingRate", 0.0))
        long_sub = 50.0
        short_sub = 50.0

        if funding < -0.0003:
            # Negative funding -> Shorts pay Longs -> Short squeeze potential
            long_sub += 35
            short_sub -= 15
        elif funding > 0.0006:
            # Highly positive funding -> Longs pay Shorts -> Long squeeze / flush risk
            short_sub += 35
            long_sub -= 15

        return {
            "long": max(0, min(100, int(round(long_sub)))),
            "short": max(0, min(100, int(round(short_sub)))),
            "funding_rate": funding,
            "bias": "SHORT_SQUEEZE_BIAS" if funding < -0.0002 else ("LONG_SQUEEZE_RISK" if funding > 0.0005 else "NEUTRAL")
        }

    @classmethod
    async def analyze_decision(
        cls, 
        symbol: str = "BTCUSDT",
        primary_interval: str = "1h"
    ) -> Dict[str, Any]:
        symbol = symbol.upper()

        # Multi-timeframe fetch: 15m (Intraday), 1h (Primary/Broader), 4h (Major Trend)
        fetch_15m = binance_client.get_klines(symbol=symbol, interval="15m", limit=100)
        fetch_1h = binance_client.get_klines(symbol=symbol, interval="1h", limit=150)
        fetch_4h = binance_client.get_klines(symbol=symbol, interval="4h", limit=100)
        fetch_depth = binance_client.get_depth(symbol=symbol, limit=50)
        fetch_mark = binance_client.get_mark_price(symbol=symbol)

        klines_15m, klines_1h, klines_4h, depth_data, mark_data = await asyncio.gather(
            fetch_15m, fetch_1h, fetch_4h, fetch_depth, fetch_mark
        )

        if not klines_1h or len(klines_1h) < 30:
            return {"error": f"Insufficient kline data for {symbol}"}

        # Indicators across timeframes
        ind_1h = TechnicalAnalysisEngine.calculate_all(klines_1h)
        ind_15m = TechnicalAnalysisEngine.calculate_all(klines_15m) if klines_15m and len(klines_15m) >= 30 else ind_1h
        ind_4h = TechnicalAnalysisEngine.calculate_all(klines_4h) if klines_4h and len(klines_4h) >= 30 else ind_1h

        struct_1h = MarketStructureEngine.analyze_structure(klines_1h)
        ob_intel = OrderBookIntelligenceEngine.analyze_order_book(depth_data)

        current_price = ind_1h.get("current_price", 0.0)
        atr_14 = ind_1h.get("volatility", {}).get("atr_14") or (current_price * 0.015)

        # Evaluate 6 Modules
        mod_trend = cls.evaluate_trend(ind_1h, current_price)
        mod_mom = cls.evaluate_momentum(ind_1h)
        mod_vol = cls.evaluate_volume(ind_1h)
        mod_struct = cls.evaluate_structure(struct_1h)
        mod_ob = cls.evaluate_orderbook(ob_intel)
        mod_fut = cls.evaluate_futures(mark_data)

        # Multi-timeframe Confluence
        tf_15m_bullish = (ind_15m.get("trend", {}).get("ema_20") or 0) > (ind_15m.get("trend", {}).get("ema_50") or 0)
        tf_1h_bullish = mod_trend["alignment"] == "BULLISH"
        tf_4h_bullish = (ind_4h.get("trend", {}).get("ema_20") or 0) > (ind_4h.get("trend", {}).get("ema_50") or 0)

        # Weighted LONG & SHORT Score computation (100% total)
        weighted_long = (
            mod_trend["long"] * cls.WEIGHTS["trend"] +
            mod_mom["long"] * cls.WEIGHTS["momentum"] +
            mod_vol["long"] * cls.WEIGHTS["volume"] +
            mod_struct["long"] * cls.WEIGHTS["market_structure"] +
            mod_ob["long"] * cls.WEIGHTS["order_book"] +
            mod_fut["long"] * cls.WEIGHTS["futures_intelligence"]
        )

        weighted_short = (
            mod_trend["short"] * cls.WEIGHTS["trend"] +
            mod_mom["short"] * cls.WEIGHTS["momentum"] +
            mod_vol["short"] * cls.WEIGHTS["volume"] +
            mod_struct["short"] * cls.WEIGHTS["market_structure"] +
            mod_ob["short"] * cls.WEIGHTS["order_book"] +
            mod_fut["short"] * cls.WEIGHTS["futures_intelligence"]
        )

        # Multi-timeframe alignment multiplier
        mtf_confluence = "MIXED"
        if tf_15m_bullish and tf_1h_bullish and tf_4h_bullish:
            mtf_confluence = "FULL_BULLISH_ALIGNMENT"
            weighted_long = min(100.0, weighted_long * 1.08)
            weighted_short = max(0.0, weighted_short * 0.90)
        elif not tf_15m_bullish and not tf_1h_bullish and not tf_4h_bullish:
            mtf_confluence = "FULL_BEARISH_ALIGNMENT"
            weighted_short = min(100.0, weighted_short * 1.08)
            weighted_long = max(0.0, weighted_long * 0.90)

        final_long = max(0, min(100, int(round(weighted_long))))
        final_short = max(0, min(100, int(round(weighted_short))))

        # Decision Direction & Thresholding (Calibrated for dynamic volatile markets)
        # If one score has clear dominance over the other (>= 58 and delta >= 6)
        if final_long >= 58 and final_long >= (final_short + 6):
            direction = "LONG"
            status = "STRONG_BULLISH_CONVICTION" if final_long >= 75 else "DEVELOPING_BULLISH_OPPORTUNITY"
        elif final_short >= 58 and final_short >= (final_long + 6):
            direction = "SHORT"
            status = "STRONG_BEARISH_CONVICTION" if final_short >= 75 else "DEVELOPING_BEARISH_OPPORTUNITY"
        elif final_long > final_short:
            direction = "LEANING_LONG"
            status = "MILD_BULLISH_BIAS"
        elif final_short > final_long:
            direction = "LEANING_SHORT"
            status = "MILD_BEARISH_BIAS"
        else:
            direction = "HOLD / NO TRADE"
            status = "NEUTRAL_RANGE_OR_CONFLICTING"

        # Calculated Trade Parameters: Entry, Stop Loss, Target 1, Target 2, Risk/Reward
        support = struct_1h.get("support_resistance", {}).get("nearest_support") or (current_price - 1.5 * atr_14)
        resistance = struct_1h.get("support_resistance", {}).get("nearest_resistance") or (current_price + 1.5 * atr_14)

        if "LONG" in direction:
            entry_low = round(max(support, current_price - 0.3 * atr_14), 2)
            entry_high = round(current_price + 0.1 * atr_14, 2)
            entry_zone = f"${entry_low:,.2f} - ${entry_high:,.2f}"
            stop_loss = round(min(support - 0.2 * atr_14, current_price - 1.5 * atr_14), 2)
            risk = max(current_price - stop_loss, current_price * 0.005)
            target_1 = round(current_price + (risk * 1.5), 2)
            target_2 = round(current_price + (risk * 2.5), 2)
            rr_ratio = round((target_1 - current_price) / risk, 2) if risk > 0 else 1.5
        elif "SHORT" in direction:
            entry_high = round(min(resistance, current_price + 0.3 * atr_14), 2)
            entry_low = round(current_price - 0.1 * atr_14, 2)
            entry_zone = f"${entry_low:,.2f} - ${entry_high:,.2f}"
            stop_loss = round(max(resistance + 0.2 * atr_14, current_price + 1.5 * atr_14), 2)
            risk = max(stop_loss - current_price, current_price * 0.005)
            target_1 = round(current_price - (risk * 1.5), 2)
            target_2 = round(current_price - (risk * 2.5), 2)
            rr_ratio = round((current_price - target_1) / risk, 2) if risk > 0 else 1.5
        else:
            entry_zone = "No Trade Recommended"
            stop_loss = None
            target_1 = None
            target_2 = None
            rr_ratio = None

        return {
            "symbol": symbol,
            "direction": direction,
            "status": status,
            "current_price": current_price,
            "scores": {
                "long_score": final_long,
                "short_score": final_short,
            },
            "trade_setup": {
                "entry_zone": entry_zone,
                "stop_loss": stop_loss,
                "target_1": target_1,
                "target_2": target_2,
                "risk_reward_ratio": rr_ratio,
                "atr_14": round(atr_14, 2)
            },
            "multi_timeframe_analysis": {
                "confluence": mtf_confluence,
                "tf_15m": "BULLISH" if tf_15m_bullish else "BEARISH",
                "tf_1h": "BULLISH" if tf_1h_bullish else "BEARISH",
                "tf_4h": "BULLISH" if tf_4h_bullish else "BEARISH",
            },
            "module_evaluations": {
                "trend": {
                    "weight": "20%",
                    "long": mod_trend["long"],
                    "short": mod_trend["short"],
                    "summary": f"{mod_trend['alignment']} (ADX: {mod_trend['adx']})"
                },
                "momentum": {
                    "weight": "20%",
                    "long": mod_mom["long"],
                    "short": mod_mom["short"],
                    "summary": f"{mod_mom['state']} (RSI: {mod_mom['rsi']})"
                },
                "volume": {
                    "weight": "15%",
                    "long": mod_vol["long"],
                    "short": mod_vol["short"],
                    "summary": f"{mod_vol['flow']} (RVOL: {mod_vol['rvol']}x)"
                },
                "market_structure": {
                    "weight": "20%",
                    "long": mod_struct["long"],
                    "short": mod_struct["short"],
                    "summary": f"{mod_struct['structure']} ({mod_struct['breakout']})"
                },
                "order_book": {
                    "weight": "15%",
                    "long": mod_ob["long"],
                    "short": mod_ob["short"],
                    "summary": f"{mod_ob['pressure']} (Bid {mod_ob['bid_weight']}%)"
                },
                "futures_intelligence": {
                    "weight": "10%",
                    "long": mod_fut["long"],
                    "short": mod_fut["short"],
                    "summary": f"{mod_fut['bias']} (Funding: {mod_fut['funding_rate']:.4%})"
                }
            }
        }

decision_engine = DecisionPredictionEngine()

