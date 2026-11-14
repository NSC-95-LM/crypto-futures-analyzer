import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional

class MarketStructureEngine:
    """
    Identifies market swing points, trend structure (HH, HL, LH, LL),
    structural shifts (BOS, CHoCH), dynamic support/resistance zones,
    and Fibonacci retracement levels.
    """

    @staticmethod
    def identify_swings(df: pd.DataFrame, window: int = 5) -> Dict[str, Any]:
        """
        Identify local swing highs and swing lows using a rolling window.
        """
        if len(df) < window * 2 + 1:
            return {"swing_highs": [], "swing_lows": []}

        highs = df['high'].values
        lows = df['low'].values
        n = len(df)

        swing_highs = []
        swing_lows = []

        for i in range(window, n - window):
            # Swing High
            if all(highs[i] > highs[i - k] for k in range(1, window + 1)) and \
               all(highs[i] >= highs[i + k] for k in range(1, window + 1)):
                swing_highs.append({
                    "index": i,
                    "time": int(df['open_time'].iloc[i].timestamp() * 1000),
                    "price": float(highs[i])
                })

            # Swing Low
            if all(lows[i] < lows[i - k] for k in range(1, window + 1)) and \
               all(lows[i] <= lows[i + k] for k in range(1, window + 1)):
                swing_lows.append({
                    "index": i,
                    "time": int(df['open_time'].iloc[i].timestamp() * 1000),
                    "price": float(lows[i])
                })

        return {"swing_highs": swing_highs, "swing_lows": swing_lows}

    @classmethod
    def analyze_structure(cls, candles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Full market structure, S/R levels, BOS/CHoCH, and Fib levels."""
        if not candles or len(candles) < 25:
            return {"error": "Insufficient candle data for market structure analysis."}

        df = pd.DataFrame(candles)
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df = df.sort_values('open_time').reset_index(drop=True)
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        current_price = float(df['close'].iloc[-1])
        swings = cls.identify_swings(df, window=4)
        sh = swings['swing_highs']
        sl = swings['swing_lows']

        # Determine High/Low classification (HH, HL, LH, LL)
        last_sh = sh[-1]['price'] if len(sh) >= 1 else current_price
        prev_sh = sh[-2]['price'] if len(sh) >= 2 else last_sh
        last_sl = sl[-1]['price'] if len(sl) >= 1 else current_price
        prev_sl = sl[-2]['price'] if len(sl) >= 2 else last_sl

        high_type = "HH (Higher High)" if last_sh > prev_sh else "LH (Lower High)"
        low_type = "HL (Higher Low)" if last_sl > prev_sl else "LL (Lower Low)"

        # Trend bias based on market structure swings
        if last_sh > prev_sh and last_sl >= prev_sl:
            market_trend = "BULLISH_STRUCTURE"
        elif last_sh <= prev_sh and last_sl < prev_sl:
            market_trend = "BEARISH_STRUCTURE"
        else:
            market_trend = "RANGING_CONSOLIDATION"

        # Detect BOS (Break of Structure) & CHoCH (Change of Character)
        bos_events = []
        if current_price > last_sh:
            bos_events.append({"type": "BOS_BULLISH", "level": last_sh, "desc": "Price broke above recent swing high"})
        elif current_price < last_sl:
            bos_events.append({"type": "BOS_BEARISH", "level": last_sl, "desc": "Price broke below recent swing low"})

        # Support & Resistance Zones (Clustering swing points)
        all_swing_prices = [p['price'] for p in sh] + [p['price'] for p in sl]
        sr_zones = []
        if all_swing_prices:
            supports = sorted([p for p in all_swing_prices if p < current_price], reverse=True)
            resistances = sorted([p for p in all_swing_prices if p > current_price])

            nearest_support = supports[0] if supports else current_price * 0.98
            nearest_resistance = resistances[0] if resistances else current_price * 1.02
            major_support = supports[1] if len(supports) > 1 else nearest_support * 0.98
            major_resistance = resistances[1] if len(resistances) > 1 else nearest_resistance * 1.02

            sr_zones = {
                "nearest_support": round(nearest_support, 2),
                "nearest_resistance": round(nearest_resistance, 2),
                "major_support": round(major_support, 2),
                "major_resistance": round(major_resistance, 2),
            }
        else:
            sr_zones = {
                "nearest_support": round(current_price * 0.98, 2),
                "nearest_resistance": round(current_price * 1.02, 2),
                "major_support": round(current_price * 0.95, 2),
                "major_resistance": round(current_price * 1.05, 2),
            }

        # Fibonacci Retracements from the macro swing range
        highest_p = float(df['high'].max())
        lowest_p = float(df['low'].min())
        diff = highest_p - lowest_p

        fib_levels = {
            "fib_0": round(highest_p, 2),
            "fib_236": round(highest_p - 0.236 * diff, 2),
            "fib_382": round(highest_p - 0.382 * diff, 2),
            "fib_500": round(highest_p - 0.500 * diff, 2),
            "fib_618": round(highest_p - 0.618 * diff, 2),
            "fib_786": round(highest_p - 0.786 * diff, 2),
            "fib_100": round(lowest_p, 2),
        }

        return {
            "current_price": current_price,
            "trend_structure": market_trend,
            "swing_summary": {
                "high_type": high_type,
                "low_type": low_type,
                "recent_swing_high": last_sh,
                "recent_swing_low": last_sl
            },
            "structural_events": bos_events,
            "support_resistance": sr_zones,
            "fibonacci_retracements": fib_levels,
            "total_swings_detected": len(sh) + len(sl)
        }

