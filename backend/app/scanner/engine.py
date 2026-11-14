import asyncio
import logging
from typing import List, Dict, Any, Optional
from app.binance.client import binance_client
from app.indicators.engine import TechnicalAnalysisEngine

logger = logging.getLogger("market_scanner")

class MultiCoinScannerEngine:
    """
    Scans multiple Binance USD(S)-M Futures perpetual contracts simultaneously.
    Filters by 24h trading volume and liquidity.
    Calculates independent LONG and SHORT signal scores (0-100) per contract.
    """

    @staticmethod
    def calculate_signal_scores(
        indicators: Dict[str, Any], 
        ticker: Dict[str, Any], 
        mark_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Computes independent LONG Score (0-100) and SHORT Score (0-100)
        based on Trend, Momentum, Volatility, and Volume indicators.
        """
        long_score = 50.0
        short_score = 50.0

        trend = indicators.get("trend", {})
        momentum = indicators.get("momentum", {})
        volatility = indicators.get("volatility", {})
        volume_data = indicators.get("volume", {})

        current_price = indicators.get("current_price", float(ticker.get("lastPrice", 0.0)))
        ema_20 = trend.get("ema_20") or current_price
        ema_50 = trend.get("ema_50") or current_price
        ema_200 = trend.get("ema_200")
        rsi_14 = momentum.get("rsi_14") or 50.0
        macd = momentum.get("macd", {})
        macd_hist = macd.get("histogram") or 0.0
        rvol = volume_data.get("rvol") or 1.0
        taker_ratio = volume_data.get("taker_buy_sell_ratio") or 1.0

        # --- 1. Trend Factor (Weight ~25%) ---
        if current_price > ema_20:
            long_score += 8
            short_score -= 8
        else:
            short_score += 8
            long_score -= 8

        if ema_20 > ema_50:
            long_score += 9
            short_score -= 9
        else:
            short_score += 9
            long_score -= 9

        if ema_200:
            if current_price > ema_200:
                long_score += 8
                short_score -= 8
            else:
                short_score += 8
                long_score -= 8

        # --- 2. Momentum Factor (Weight ~30%) ---
        # RSI analysis
        if 50 <= rsi_14 <= 68:
            long_score += 10 # Healthy bullish momentum
        elif rsi_14 > 72:
            long_score -= 6  # Overextended
            short_score += 4
        elif 32 <= rsi_14 < 50:
            short_score += 10 # Healthy bearish momentum
        elif rsi_14 < 28:
            short_score -= 6 # Oversold
            long_score += 4

        # MACD histogram expansion
        if macd_hist > 0:
            long_score += 8
            short_score -= 6
        else:
            short_score += 8
            long_score -= 6

        # --- 3. Volume & Flow Factor (Weight ~25%) ---
        if rvol > 1.2: # Strong volume confirmation
            if current_price > ema_20:
                long_score += 7
            else:
                short_score += 7

        if taker_ratio > 1.15:
            long_score += 8
            short_score -= 6
        elif taker_ratio < 0.85:
            short_score += 8
            long_score -= 6

        # --- 4. Futures Funding Bias (Weight ~10%) ---
        if mark_data:
            funding = float(mark_data.get("lastFundingRate", 0.0))
            if funding < -0.0003: # High negative funding -> Short squeeze potential (Long bias)
                long_score += 6
            elif funding > 0.0006: # Crowded longs -> Long flush potential (Short bias)
                short_score += 6

        # Clamp between 0 and 100
        final_long = max(0, min(100, int(round(long_score))))
        final_short = max(0, min(100, int(round(short_score))))

        def classify(score: int) -> str:
            if score >= 90: return "Exceptional"
            if score >= 80: return "Strong"
            if score >= 70: return "Developing"
            return "Weak"

        return {
            "long_score": final_long,
            "short_score": final_short,
            "long_classification": classify(final_long),
            "short_classification": classify(final_short),
        }

    @classmethod
    async def scan_market(
        cls, 
        min_24h_quote_volume_m: float = 20.0, 
        interval: str = "1h", 
        limit_pairs: int = 25
    ) -> Dict[str, Any]:
        """
        Scans top Binance USDT perpetual pairs, applies liquidity filter,
        calculates indicators and scores, and ranks candidates.
        """
        # 1. Fetch 24hr tickers for all symbols
        all_tickers = await binance_client.get_24hr_tickers()
        if not isinstance(all_tickers, list):
            return {"error": "Failed to fetch 24hr tickers for scanner"}

        # 2. Filter for USDT perpetuals with minimum 24h volume
        eligible = []
        for t in all_tickers:
            sym = t.get("symbol", "")
            if sym.endswith("USDT"):
                quote_vol = float(t.get("quoteVolume", 0.0))
                # Check volume threshold in millions of USDT
                if quote_vol >= (min_24h_quote_volume_m * 1_000_000):
                    eligible.append(t)

        # Sort by 24h quote volume descending and limit
        eligible.sort(key=lambda x: float(x.get("quoteVolume", 0.0)), reverse=True)
        target_pairs = eligible[:limit_pairs]

        # 3. Analyze each pair with controlled concurrency
        sem = asyncio.Semaphore(10)

        async def analyze_pair(t: Dict[str, Any]):
            async with sem:
                symbol = t.get("symbol")
                try:
                    klines = await binance_client.get_klines(symbol, interval=interval, limit=100)
                    if not klines or len(klines) < 20:
                        return None
                    indicators = TechnicalAnalysisEngine.calculate_all(klines)
                    scores = cls.calculate_signal_scores(indicators, t)
                    
                    return {
                        "symbol": symbol,
                        "price": float(t.get("lastPrice", 0.0)),
                        "price_change_percent": float(t.get("priceChangePercent", 0.0)),
                        "volume_24h_usdt": float(t.get("quoteVolume", 0.0)),
                        "high_24h": float(t.get("highPrice", 0.0)),
                        "low_24h": float(t.get("lowPrice", 0.0)),
                        "trend": indicators.get("trend", {}).get("status", "NEUTRAL"),
                        "rsi": indicators.get("momentum", {}).get("rsi_14"),
                        "rvol": indicators.get("volume", {}).get("rvol"),
                        "long_score": scores["long_score"],
                        "short_score": scores["short_score"],
                        "long_classification": scores["long_classification"],
                        "short_classification": scores["short_classification"],
                    }
                except Exception as e:
                    logger.error(f"Error scanning {symbol}: {e}")
                    return None

        tasks = [analyze_pair(t) for t in target_pairs]
        results = await asyncio.gather(*tasks)
        scanned_pairs = [r for r in results if r is not None]

        # Rank Longs and Shorts independently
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

# Singleton instance
scanner_engine = MultiCoinScannerEngine()

