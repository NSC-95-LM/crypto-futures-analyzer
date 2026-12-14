import asyncio
import logging
from typing import List, Dict, Any, Optional
from app.binance.client import binance_client
from app.indicators.engine import TechnicalAnalysisEngine
from app.market_structure.engine import MarketStructureEngine
from app.orderbook.intelligence import OrderBookIntelligenceEngine
from app.decision.engine import decision_engine

logger = logging.getLogger("market_scanner")

class MultiCoinScannerEngine:
    """
    Tiered High-Performance Multi-Coin Scanner Engine (Version 2.5).
    Shares the exact scoring model with the Decision Engine (Single Source of Truth).
    Filters USDT perpetual contracts by volume and liquidity.
    Supports:
      - Engine A: 4H Day-Trading Engine (4H default)
      - Engine B: 15M Fast-Trading Engine (15M default)
      - Full Market Matrix screening
    """

    @classmethod
    async def scan_market(
        cls, 
        min_24h_quote_volume_m: float = 15.0, 
        interval: str = "1h", 
        limit_pairs: int = 25
    ) -> Dict[str, Any]:
        """
        Scans top Binance USDT perpetual pairs using a tiered approach:
        Tier 1: Filter active crypto USDT perpetuals above volume threshold.
        Tier 2: Concurrently fetch OHLCV, calculate technical indicators & market structure.
        Tier 3: Apply unified decision scoring for 100% consistency with Grand Chart.
        """
        all_tickers = await binance_client.get_24hr_tickers()
        if not isinstance(all_tickers, list):
            return {"error": "Failed to fetch 24hr tickers for scanner"}

        info = await binance_client.get_exchange_info()
        valid_crypto_pairs = {
            s["symbol"] for s in info.get("symbols", [])
            if s.get("quoteAsset") == "USDT" 
            and s.get("contractType") == "PERPETUAL" 
            and s.get("status") == "TRADING"
        }

        # Filter strictly for genuine Crypto USDT perpetuals with minimum 24h volume
        eligible = []
        for t in all_tickers:
            sym = t.get("symbol", "")
            if sym in valid_crypto_pairs:
                quote_vol = float(t.get("quoteVolume", 0.0))
                if quote_vol >= (min_24h_quote_volume_m * 1_000_000):
                    eligible.append(t)

        eligible.sort(key=lambda x: float(x.get("quoteVolume", 0.0)), reverse=True)
        target_pairs = eligible[:limit_pairs]

        sem = asyncio.Semaphore(12)

        async def analyze_pair(t: Dict[str, Any]):
            async with sem:
                symbol = t.get("symbol")
                try:
                    klines = await binance_client.get_klines(symbol, interval=interval, limit=120)
                    if not klines or len(klines) < 25:
                        return None

                    indicators = TechnicalAnalysisEngine.calculate_all(klines)
                    structure = MarketStructureEngine.analyze_structure(klines)

                    current_price = float(t.get("lastPrice", 0.0))
                    
                    # Evaluate factors using decision engine modules
                    mod_trend = decision_engine.evaluate_trend(indicators, current_price)
                    mod_mom = decision_engine.evaluate_momentum(indicators)
                    mod_vol = decision_engine.evaluate_volume(indicators)
                    mod_struct = decision_engine.evaluate_structure(structure)
                    mod_ob = {"long": 50, "short": 50, "pressure": "BALANCED", "bid_weight": 50.0}
                    mod_fut = {"long": 50, "short": 50, "funding_rate": 0.0, "bias": "NEUTRAL"}
                    mod_custom = decision_engine.evaluate_custom_indicators(indicators)

                    # Compute unified scores
                    scores = decision_engine.compute_scores_from_modules(
                        mod_trend, mod_mom, mod_vol, mod_struct, mod_ob, mod_fut, mod_custom
                    )

                    long_s = scores["long_score"]
                    short_s = scores["short_score"]

                    def classify(score: int) -> str:
                        if score >= 90: return "Exceptional Opportunity"
                        if score >= 80: return "Strong Opportunity"
                        if score >= 70: return "Developing Opportunity"
                        if score >= 50: return "Weak Opportunity"
                        return "No Valid Opportunity"

                    trend_obj = indicators.get("trend", {})
                    c_intel = indicators.get("candle_intelligence", {})
                    ema_intel = trend_obj.get("ema_crossover_intelligence", {})
                    st_obj = trend_obj.get("supertrend", {})
                    ichi_obj = trend_obj.get("ichimoku", {})

                    return {
                        "symbol": symbol,
                        "interval": interval,
                        "price": current_price,
                        "price_change_percent": float(t.get("priceChangePercent", 0.0)),
                        "volume_24h_usdt": float(t.get("quoteVolume", 0.0)),
                        "high_24h": float(t.get("highPrice", 0.0)),
                        "low_24h": float(t.get("lowPrice", 0.0)),
                        "trend": trend_obj.get("status", "NEUTRAL"),
                        "rsi": indicators.get("momentum", {}).get("rsi_14"),
                        "rvol": indicators.get("volume", {}).get("rvol"),
                        "long_score": long_s,
                        "short_score": short_s,
                        "long_classification": classify(long_s),
                        "short_classification": classify(short_s),
                        "ema_summary": ema_intel.get("summary_verdict", "NEUTRAL"),
                        "ema_crossover": ema_intel.get("cross_7_21", {}).get("status", "NONE"),
                        "supertrend_direction": st_obj.get("status", "NEUTRAL"),
                        "supertrend_confirmation": st_obj.get("confirmation", "UNCONFIRMED"),
                        "ichimoku_condition": ichi_obj.get("verdict", "NEUTRAL"),
                        "vwap_distance_percent": trend_obj.get("vwap_distance_percent", 0.0),
                        "vwap_extension_warning": trend_obj.get("vwap_extension_warning", False),
                        "candle_classification": c_intel.get("classification", "NEUTRAL"),
                        "entry_suitability": indicators.get("final_indicator_verdict", {}).get("entry_suitability", "MODERATE")
                    }
                except Exception as e:
                    logger.error(f"Error scanning {symbol} on {interval}: {e}")
                    return None

        tasks = [analyze_pair(t) for t in target_pairs]
        results = await asyncio.gather(*tasks)
        scanned_pairs = [r for r in results if r is not None]

        ranked_longs = sorted(scanned_pairs, key=lambda x: x["long_score"], reverse=True)
        ranked_shorts = sorted(scanned_pairs, key=lambda x: x["short_score"], reverse=True)

        return {
            "total_screened": len(eligible),
            "analyzed_count": len(scanned_pairs),
            "interval": interval,
            "min_volume_threshold_m": min_24h_quote_volume_m,
            "top_longs": ranked_longs[:8],
            "top_shorts": ranked_shorts[:8],
            "all_scanned": scanned_pairs
        }

    @classmethod
    async def scan_dual_engines(
        cls, 
        min_24h_quote_volume_m: float = 15.0, 
        limit_pairs: int = 30
    ) -> Dict[str, Any]:
        """
        Executes Engine A (4H Day-Trading Engine) and Engine B (15M Fast-Trading Engine) concurrently.
        Returns 4 separate recommendation lists with shared scoring logic:
          - 4H Top Bullish (Up to 5)
          - 4H Top Bearish (Up to 5)
          - 15M Top Bullish (Up to 5)
          - 15M Top Bearish (Up to 5)
        """
        res_4h, res_15m = await asyncio.gather(
            cls.scan_market(min_24h_quote_volume_m=min_24h_quote_volume_m, interval="4h", limit_pairs=limit_pairs),
            cls.scan_market(min_24h_quote_volume_m=min_24h_quote_volume_m, interval="15m", limit_pairs=limit_pairs)
        )

        top_longs_4h = res_4h.get("top_longs", [])[:5]
        top_shorts_4h = res_4h.get("top_shorts", [])[:5]

        top_longs_15m = res_15m.get("top_longs", [])[:5]
        top_shorts_15m = res_15m.get("top_shorts", [])[:5]

        return {
            "engine_4h": {
                "name": "Engine A (4H Day-Trading Engine)",
                "interval": "4h",
                "purpose": "Broader intraday opportunities, emerging trends & fresh crossovers",
                "top_bullish": top_longs_4h,
                "top_bearish": top_shorts_4h,
                "total_analyzed": res_4h.get("analyzed_count", 0)
            },
            "engine_15m": {
                "name": "Engine B (15M Fast-Trading Engine)",
                "interval": "15m",
                "purpose": "Fast-trading opportunities, short-term momentum & candle progression",
                "top_bullish": top_longs_15m,
                "top_bearish": top_shorts_15m,
                "total_analyzed": res_15m.get("analyzed_count", 0)
            }
        }

scanner_engine = MultiCoinScannerEngine()
