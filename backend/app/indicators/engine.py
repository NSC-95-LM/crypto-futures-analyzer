import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional

class TechnicalAnalysisEngine:
    """
    Centralized technical analysis calculation engine using pandas and numpy.
    Calculates moving averages, momentum, volatility, volume indicators, Ichimoku Cloud,
    SuperTrend, VWAP (UTC daily anchor), and custom candle-based trend intelligence.
    """

    @staticmethod
    def candles_to_dataframe(candles: List[Dict[str, Any]]) -> pd.DataFrame:
        """Convert standard candle dictionaries into a sorted numeric DataFrame."""
        if not candles:
            return pd.DataFrame()
        df = pd.DataFrame(candles)
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df = df.sort_values('open_time').reset_index(drop=True)
        numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'quote_volume', 'taker_buy_volume']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        return df

    @staticmethod
    def calculate_supertrend(df: pd.DataFrame, atr_period: int = 14, multiplier: float = 3.0) -> Dict[str, Any]:
        """
        Standard SuperTrend implementation:
        ATR 14, Multiplier 3.0.
        Returns:
            - direction: Series of 1 (Bullish / Green) or -1 (Bearish / Red)
            - supertrend: Series of supertrend band prices
            - trend_changed: Series of bool indicating flip
        """
        high = df['high']
        low = df['low']
        close = df['close']

        # True Range calculation
        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Wilder's Smoothing / standard RMA or rolling mean for ATR
        atr = tr.ewm(alpha=1.0/atr_period, adjust=False).mean()

        hl2 = (high + low) / 2.0
        upper_basic = hl2 + (multiplier * atr)
        lower_basic = hl2 - (multiplier * atr)

        n = len(df)
        upper_band = np.zeros(n)
        lower_band = np.zeros(n)
        direction = np.zeros(n, dtype=int)
        supertrend = np.zeros(n)

        # Initialize
        direction[0] = 1
        upper_band[0] = upper_basic.iloc[0]
        lower_band[0] = lower_basic.iloc[0]
        supertrend[0] = lower_band[0]

        for i in range(1, n):
            # Final upper band
            if upper_basic.iloc[i] < upper_band[i-1] or close.iloc[i-1] > upper_band[i-1]:
                upper_band[i] = upper_basic.iloc[i]
            else:
                upper_band[i] = upper_band[i-1]

            # Final lower band
            if lower_basic.iloc[i] > lower_band[i-1] or close.iloc[i-1] < lower_band[i-1]:
                lower_band[i] = lower_basic.iloc[i]
            else:
                lower_band[i] = lower_band[i-1]

            # Direction decision
            if direction[i-1] == 1:
                if close.iloc[i] < lower_band[i]:
                    direction[i] = -1
                    supertrend[i] = upper_band[i]
                else:
                    direction[i] = 1
                    supertrend[i] = lower_band[i]
            else:
                if close.iloc[i] > upper_band[i]:
                    direction[i] = 1
                    supertrend[i] = lower_band[i]
                else:
                    direction[i] = -1
                    supertrend[i] = upper_band[i]

        dir_series = pd.Series(direction, index=df.index)
        st_series = pd.Series(supertrend, index=df.index)
        flips = dir_series != dir_series.shift(1)
        flips.iloc[0] = False

        return {
            "direction": dir_series,
            "supertrend": st_series,
            "flips": flips,
            "upper_band": pd.Series(upper_band, index=df.index),
            "lower_band": pd.Series(lower_band, index=df.index)
        }

    @staticmethod
    def calculate_session_vwap(df: pd.DataFrame) -> pd.Series:
        """
        Standard Volume-Weighted Average Price with daily UTC session anchor.
        Typical Price = (High + Low + Close) / 3.
        Resets cumulative values at UTC 00:00:00.
        """
        typical_price = (df['high'] + df['low'] + df['close']) / 3.0
        pv = typical_price * df['volume']

        # Determine daily session groups using open_time in UTC
        dates = df['open_time'].dt.date
        cum_pv = pv.groupby(dates).cumsum()
        cum_vol = df['volume'].groupby(dates).cumsum().replace(0, np.nan)
        
        vwap = cum_pv / cum_vol
        return vwap.ffill()

    @staticmethod
    def calculate_ema_crossover_intelligence(
        close: pd.Series, 
        ema7: pd.Series, 
        ema21: pd.Series, 
        ema50: pd.Series, 
        ema200: pd.Series
    ) -> Dict[str, Any]:
        """
        Evaluate EMA relationships and specific crossover intelligence:
        Pairs monitored: 7/21 (early momentum), 7/50, 21/50, 50/200 (golden/death cross).
        Determines:
          - Developing crossover (intrabar or 0 candle lag)
          - Confirmed crossover (1 candle closed)
          - Confirmed continuation (2+ candles continuing separation)
          - Failed crossover (whipsaw reversal)
        """
        n = len(close)
        if n < 2:
            return {"status": "INSUFFICIENT_DATA"}

        last = n - 1
        prev = n - 2

        def get_cross_state(fast: pd.Series, slow: pd.Series, name: str) -> Dict[str, Any]:
            f_now, s_now = fast.iloc[last], slow.iloc[last]
            f_prev, s_prev = fast.iloc[prev], slow.iloc[prev]
            
            diff_now = f_now - s_now
            diff_prev = f_prev - s_prev

            is_bullish = f_now > s_now
            is_cross_up = diff_prev <= 0 and diff_now > 0
            is_cross_down = diff_prev >= 0 and diff_now < 0

            # Scan back up to 10 candles to find last cross point
            candles_since_cross = None
            cross_direction = None
            for k in range(last, max(0, last - 15), -1):
                if k > 0:
                    d_k = fast.iloc[k] - slow.iloc[k]
                    d_k_prev = fast.iloc[k-1] - slow.iloc[k-1]
                    if (d_k_prev <= 0 and d_k > 0):
                        candles_since_cross = last - k
                        cross_direction = "BULLISH"
                        break
                    elif (d_k_prev >= 0 and d_k < 0):
                        candles_since_cross = last - k
                        cross_direction = "BEARISH"
                        break

            # Classify status
            if is_cross_up:
                status = "DEVELOPING_BULLISH_CROSS"
            elif is_cross_down:
                status = "DEVELOPING_BEARISH_CROSS"
            elif candles_since_cross == 1:
                status = f"CONFIRMED_{cross_direction}_CROSS"
            elif candles_since_cross is not None and candles_since_cross in [2, 3]:
                status = f"CONFIRMED_{cross_direction}_CONTINUATION"
            elif is_bullish:
                status = "BULLISH_ALIGNED"
            else:
                status = "BEARISH_ALIGNED"

            return {
                "pair": name,
                "current_fast": round(float(f_now), 4) if pd.notna(f_now) else None,
                "current_slow": round(float(s_now), 4) if pd.notna(s_now) else None,
                "alignment": "BULLISH" if is_bullish else "BEARISH",
                "status": status,
                "candles_since_cross": candles_since_cross,
                "cross_direction": cross_direction,
                "separation_percent": round(float((diff_now / s_now) * 100), 3) if pd.notna(s_now) and s_now != 0 else 0.0
            }

        cross_7_21 = get_cross_state(ema7, ema21, "EMA_7_21")
        cross_7_50 = get_cross_state(ema7, ema50, "EMA_7_50")
        cross_21_50 = get_cross_state(ema21, ema50, "EMA_21_50")
        cross_50_200 = get_cross_state(ema50, ema200, "EMA_50_200")

        # Overall EMA alignment & fresh score
        bullish_count = sum(1 for c in [cross_7_21, cross_7_50, cross_21_50, cross_50_200] if c["alignment"] == "BULLISH")
        fresh_bullish = any("DEVELOPING_BULLISH" in c["status"] or "CONFIRMED_BULLISH" in c["status"] for c in [cross_7_21, cross_21_50])
        fresh_bearish = any("DEVELOPING_BEARISH" in c["status"] or "CONFIRMED_BEARISH" in c["status"] for c in [cross_7_21, cross_21_50])

        return {
            "cross_7_21": cross_7_21,
            "cross_7_50": cross_7_50,
            "cross_21_50": cross_21_50,
            "cross_50_200": cross_50_200,
            "bullish_count": bullish_count,
            "bearish_count": 4 - bullish_count,
            "fresh_bullish_alert": fresh_bullish,
            "fresh_bearish_alert": fresh_bearish,
            "summary_verdict": "STRONG_BULLISH" if bullish_count == 4 else ("MODERATE_BULLISH" if bullish_count >= 3 else ("STRONG_BEARISH" if bullish_count == 0 else ("MODERATE_BEARISH" if bullish_count == 1 else "MIXED")))
        }

    @staticmethod
    def calculate_candle_intelligence(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Custom Candle-Based Trend Intelligence:
        Compares latest candle vs previous 1-3 candles.
        Evaluates:
          - Strong Bullish: Open/Close breaking above previous candle's High or very close to it.
          - Strong Bearish: Open/Close breaking below previous candle's Low or very close to it.
          - Weak Bullish: Next candle opens near previous candle's Low / Open.
          - Weak Bearish: Next candle opens near previous candle's High / Open.
          - Trend Continuation: 2-3 candles of Higher Highs + Higher Lows (or Lower Highs + Lower Lows).
          - Sideways: Substantial overlap, alternating closes, compressed bodies.
          - Volatility & Wick expansion: False breakout detection, extreme wicks (> 50% of range).
        """
        n = len(df)
        if n < 4:
            return {"classification": "INSUFFICIENT_DATA"}

        c_curr = df.iloc[-1]
        c_prev = df.iloc[-2]
        c_prev2 = df.iloc[-3]

        c_open = float(c_curr['open'])
        c_high = float(c_curr['high'])
        c_low = float(c_curr['low'])
        c_close = float(c_curr['close'])
        c_vol = float(c_curr['volume'])

        p_open = float(c_prev['open'])
        p_high = float(c_prev['high'])
        p_low = float(c_prev['low'])
        p_close = float(c_prev['close'])
        p_vol = float(c_prev['volume'])

        p2_high = float(c_prev2['high'])
        p2_low = float(c_prev2['low'])

        curr_range = max(c_high - c_low, 1e-8)
        curr_body = abs(c_close - c_open)
        upper_wick = c_high - max(c_open, c_close)
        lower_wick = min(c_open, c_close) - c_low
        prev_range = max(p_high - p_low, 1e-8)

        # 1. Opening Classification relative to previous candle
        # Strong Bullish opening: opens breaking above prev high or within top 15% of prev range
        if c_open >= p_high or (p_high - c_open) <= (prev_range * 0.15):
            open_type = "STRONG_BULLISH_OPEN"
        elif c_open <= p_low or (c_open - p_low) <= (prev_range * 0.15):
            open_type = "STRONG_BEARISH_OPEN"
        elif abs(c_open - p_low) <= (prev_range * 0.25) or abs(c_open - p_open) <= (prev_range * 0.20):
            open_type = "WEAK_BULLISH_OPEN"
        elif abs(c_open - p_high) <= (prev_range * 0.25) or abs(c_open - p_open) <= (prev_range * 0.20):
            open_type = "WEAK_BEARISH_OPEN"
        else:
            open_type = "NEUTRAL_OPEN"

        # 2. Candle Body & Direction Classification
        is_bullish_close = c_close > c_open
        body_to_range = curr_body / curr_range

        if is_bullish_close and c_close > p_high and body_to_range >= 0.55:
            classification = "STRONG_BULLISH"
        elif not is_bullish_close and c_close < p_low and body_to_range >= 0.55:
            classification = "STRONG_BEARISH"
        elif is_bullish_close and (c_close > p_close or c_open > p_open):
            classification = "WEAK_BULLISH"
        elif not is_bullish_close and (c_close < p_close or c_open < p_open):
            classification = "WEAK_BEARISH"
        else:
            classification = "SIDEWAYS"

        # 3. Trend Continuation over last 3 candles
        bullish_continuation = (c_high > p_high > p2_high) and (c_low > p_low > p2_low) and (c_close > p_close)
        bearish_continuation = (c_high < p_high < p2_high) and (c_low < p_low < p2_low) and (c_close < p_close)

        continuation_status = "BULLISH_CONTINUATION" if bullish_continuation else (
            "BEARISH_CONTINUATION" if bearish_continuation else "PULLBACK_OR_CONSOLIDATING"
        )

        # 4. Sideways Detection
        # Failure to make new highs/lows + high overlap
        overlap_high = min(c_high, p_high)
        overlap_low = max(c_low, p_low)
        overlap_amount = max(0.0, overlap_high - overlap_low)
        overlap_ratio = overlap_amount / max(curr_range, prev_range)

        is_sideways = (overlap_ratio > 0.65) and not (bullish_continuation or bearish_continuation)
        if is_sideways and classification not in ["STRONG_BULLISH", "STRONG_BEARISH"]:
            classification = "SIDEWAYS"

        # 5. Volatility & Wick Warning (False Breakouts)
        wick_warning = None
        if upper_wick > (curr_range * 0.50) and is_bullish_close:
            wick_warning = "BEARISH_REJECTION_WICK" # Tried to pump, got rejected
        elif lower_wick > (curr_range * 0.50) and not is_bullish_close:
            wick_warning = "BULLISH_ABSORPTION_WICK" # Tried to dump, got bought back

        volume_expansion = c_vol > (p_vol * 1.5)

        return {
            "classification": classification,
            "open_type": open_type,
            "continuation_status": continuation_status,
            "is_sideways": is_sideways,
            "wick_warning": wick_warning,
            "volume_expansion": volume_expansion,
            "body_ratio": round(body_to_range, 2),
            "range_percent": round((curr_range / c_open) * 100, 2),
            "candle_metrics": {
                "open": c_open,
                "high": c_high,
                "low": c_low,
                "close": c_close,
                "volume": c_vol
            }
        }

    @classmethod
    def calculate_all(cls, candles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute complete technical analysis indicators on the given candle dataset."""
        df = cls.candles_to_dataframe(candles)
        if len(df) < 20:
            return {"error": "Insufficient candle data for technical calculations (min 20 required)."}

        close = df['close']
        high = df['high']
        low = df['low']
        volume = df['volume']

        # ---------------------------------------------------------
        # A. Moving Averages & Trend
        # ---------------------------------------------------------
        ema_7 = close.ewm(span=7, adjust=False).mean()
        ema_9 = close.ewm(span=9, adjust=False).mean()
        ema_20 = close.ewm(span=20, adjust=False).mean()
        ema_21 = close.ewm(span=21, adjust=False).mean()
        ema_50 = close.ewm(span=50, adjust=False).mean()
        ema_100 = close.ewm(span=100, adjust=False).mean() if len(df) >= 100 else pd.Series([np.nan]*len(df))
        ema_200 = close.ewm(span=200, adjust=False).mean() if len(df) >= 200 else pd.Series([np.nan]*len(df))
        sma_20 = close.rolling(window=20).mean()

        # Session VWAP (UTC Daily Session Reset)
        vwap = cls.calculate_session_vwap(df)

        # ADX (Average Directional Index, 14-period)
        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr_14 = tr.rolling(window=14).mean()

        up_move = high - high.shift(1)
        down_move = low.shift(1) - low
        pos_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
        neg_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)

        pos_di = 100 * (pd.Series(pos_dm).rolling(14).mean() / atr_14)
        neg_di = 100 * (pd.Series(neg_dm).rolling(14).mean() / atr_14)
        dx = 100 * (pos_di - neg_di).abs() / (pos_di + neg_di).replace(0, np.nan)
        adx_14 = dx.rolling(14).mean()

        # SuperTrend (ATR 14, Multiplier 3.0)
        st_res = cls.calculate_supertrend(df, atr_period=14, multiplier=3.0)
        supertrend_dir = st_res["direction"]
        supertrend_val = st_res["supertrend"]
        supertrend_flips = st_res["flips"]

        # Ichimoku Cloud (Tenkan 9, Kijun 26, Senkou Span A/B displaced 26, Chikou Span -26)
        tenkan_sen = (high.rolling(9).max() + low.rolling(9).min()) / 2.0
        kijun_sen = (high.rolling(26).max() + low.rolling(26).min()) / 2.0
        senkou_span_a = (tenkan_sen + kijun_sen) / 2.0
        senkou_span_b = (high.rolling(52).max() + low.rolling(52).min()) / 2.0
        chikou_span = close.shift(-26) # historical comparison uses current close vs close 26 bars ago

        # EMA Crossover Intelligence
        ema_intel = cls.calculate_ema_crossover_intelligence(close, ema_7, ema_21, ema_50, ema_200)

        # Candle Intelligence
        candle_intel = cls.calculate_candle_intelligence(df)

        # ---------------------------------------------------------
        # B. Momentum
        # ---------------------------------------------------------
        # RSI (14-period)
        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(window=14, min_periods=14).mean()
        avg_loss = loss.rolling(window=14, min_periods=14).mean()
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi_14 = 100.0 - (100.0 / (1.0 + rs))

        # MACD (12, 26, 9)
        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()
        macd_line = ema_12 - ema_26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        macd_histogram = macd_line - signal_line

        # Stochastic RSI (14-period)
        min_rsi = rsi_14.rolling(window=14).min()
        max_rsi = rsi_14.rolling(window=14).max()
        stoch_rsi_k = 100.0 * (rsi_14 - min_rsi) / (max_rsi - min_rsi).replace(0, np.nan)
        stoch_rsi_d = stoch_rsi_k.rolling(window=3).mean()

        # Commodity Channel Index (CCI, 20-period)
        typical_price = (high + low + close) / 3.0
        tp_mean = typical_price.rolling(window=20).mean()
        tp_mad = (typical_price - tp_mean).abs().rolling(window=20).mean()
        cci_20 = (typical_price - tp_mean) / (0.015 * tp_mad).replace(0, np.nan)

        # Rate of Change (ROC 9)
        roc_9 = ((close - close.shift(9)) / close.shift(9)) * 100.0

        # ---------------------------------------------------------
        # C. Volatility
        # ---------------------------------------------------------
        # Bollinger Bands (20, 2 std)
        boll_mid = close.rolling(window=20).mean()
        boll_std = close.rolling(window=20).std()
        boll_upper = boll_mid + (2.0 * boll_std)
        boll_lower = boll_mid - (2.0 * boll_std)
        boll_width = ((boll_upper - boll_lower) / boll_mid) * 100.0

        # Keltner Channels (20 EMA +/- 1.5 * ATR 10)
        kc_mid = close.ewm(span=20, adjust=False).mean()
        tr_10 = tr.rolling(window=10).mean()
        kc_upper = kc_mid + (1.5 * tr_10)
        kc_lower = kc_mid - (1.5 * tr_10)

        # ---------------------------------------------------------
        # D. Volume
        # ---------------------------------------------------------
        volume_sma_20 = volume.rolling(window=20).mean()
        rvol = volume / volume_sma_20.replace(0, np.nan)

        # On-Balance Volume (OBV)
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()

        # Cumulative Volume Delta (CVD estimate via taker buy volume)
        taker_buy = df['taker_buy_volume'] if 'taker_buy_volume' in df.columns else volume * 0.5
        taker_sell = volume - taker_buy
        volume_delta = taker_buy - taker_sell
        cvd = volume_delta.cumsum()

        # Taker Buy/Sell Ratio
        taker_ratio = taker_buy / taker_sell.replace(0, np.nan)

        # ---------------------------------------------------------
        # Extract Latest Values
        # ---------------------------------------------------------
        last_idx = len(df) - 1

        def safe_float(val):
            if pd.isna(val) or np.isinf(val):
                return None
            return round(float(val), 4)

        current_price = float(close.iloc[last_idx])
        current_vwap = safe_float(vwap.iloc[last_idx]) or current_price
        
        # VWAP Distance % = ((Current Price - VWAP) / VWAP) * 100
        vwap_dist_pct = round(((current_price - current_vwap) / current_vwap) * 100, 2)
        vwap_extension_warning = abs(vwap_dist_pct) >= 2.5 # entry risk warning if > 2.5% away
        vwap_movement = "APPROACHING" if abs(vwap_dist_pct) < abs(round(((float(close.iloc[last_idx-1]) - float(vwap.iloc[last_idx-1])) / float(vwap.iloc[last_idx-1])) * 100, 2)) else "EXPANDING"

        # SuperTrend Status
        curr_st_dir = int(supertrend_dir.iloc[last_idx])
        prev_st_dir = int(supertrend_dir.iloc[last_idx-1])
        st_status = "BULLISH" if curr_st_dir == 1 else "BEARISH"
        st_flip = curr_st_dir != prev_st_dir
        st_confirmation = "CONFIRMED_CONTINUATION" if (not st_flip and curr_st_dir == int(supertrend_dir.iloc[max(0, last_idx-2)])) else (
            "DEVELOPING_FLIP" if st_flip else "CONFIRMED_FLIP"
        )

        # Ichimoku Evaluation
        span_a_val = safe_float(senkou_span_a.iloc[last_idx])
        span_b_val = safe_float(senkou_span_b.iloc[last_idx])
        tenkan_val = safe_float(tenkan_sen.iloc[last_idx])
        kijun_val = safe_float(kijun_sen.iloc[last_idx])
        cloud_top = max(span_a_val or 0, span_b_val or 0)
        cloud_bottom = min(span_a_val or 0, span_b_val or 0)

        ichi_bullish = 0
        if current_price > cloud_top: ichi_bullish += 1
        if tenkan_val and kijun_val and tenkan_val > kijun_val: ichi_bullish += 1
        if span_a_val and span_b_val and span_a_val > span_b_val: ichi_bullish += 1
        # Chikou Span comparison: current close vs close 26 periods ago
        if last_idx >= 26 and current_price > float(close.iloc[last_idx - 26]): ichi_bullish += 1

        ichi_verdict = "STRONG_BULLISH" if ichi_bullish >= 3 else ("STRONG_BEARISH" if ichi_bullish == 0 else "NEUTRAL")

        # Trend bias assessment
        trend_score = 0
        if current_price > (safe_float(ema_20.iloc[last_idx]) or current_price): trend_score += 1
        if current_price > (safe_float(ema_50.iloc[last_idx]) or current_price): trend_score += 1
        if (safe_float(ema_20.iloc[last_idx]) or 0) > (safe_float(ema_50.iloc[last_idx]) or 0): trend_score += 1
        trend_status = "BULLISH" if trend_score >= 2 else ("BEARISH" if trend_score == 0 else "NEUTRAL")

        # Momentum assessment
        latest_rsi = safe_float(rsi_14.iloc[last_idx])
        momentum_status = "OVERBOUGHT" if (latest_rsi and latest_rsi > 70) else ("OVERSOLD" if (latest_rsi and latest_rsi < 30) else "NEUTRAL")

        # Final 4-Indicator Unified Verdict
        bullish_signals = []
        bearish_signals = []

        if ema_intel.get("summary_verdict") in ["STRONG_BULLISH", "MODERATE_BULLISH"]:
            bullish_signals.append("EMA Alignment (7/21/50/200)")
        elif ema_intel.get("summary_verdict") in ["STRONG_BEARISH", "MODERATE_BEARISH"]:
            bearish_signals.append("EMA Alignment (7/21/50/200)")

        if st_status == "BULLISH":
            bullish_signals.append("SuperTrend Bullish (14, 3.0)")
        else:
            bearish_signals.append("SuperTrend Bearish (14, 3.0)")

        if ichi_verdict == "STRONG_BULLISH":
            bullish_signals.append("Ichimoku Above Cloud & TK Bullish")
        elif ichi_verdict == "STRONG_BEARISH":
            bearish_signals.append("Ichimoku Below Cloud & TK Bearish")

        if current_price > current_vwap:
            bullish_signals.append("Trading Above Session VWAP")
        else:
            bearish_signals.append("Trading Below Session VWAP")

        if candle_intel.get("classification") in ["STRONG_BULLISH", "WEAK_BULLISH"]:
            bullish_signals.append(f"Candle Structure ({candle_intel.get('classification')})")
        elif candle_intel.get("classification") in ["STRONG_BEARISH", "WEAK_BEARISH"]:
            bearish_signals.append(f"Candle Structure ({candle_intel.get('classification')})")

        b_count = len(bullish_signals)
        s_count = len(bearish_signals)

        if candle_intel.get("is_sideways"):
            final_verdict = "SIDEWAYS"
        elif b_count >= 4:
            final_verdict = "BULLISH"
        elif s_count >= 4:
            final_verdict = "BEARISH"
        elif b_count >= 3 and s_count <= 1:
            final_verdict = "BULLISH"
        elif s_count >= 3 and b_count <= 1:
            final_verdict = "BEARISH"
        else:
            final_verdict = "MIXED"

        entry_suitability = "EXTENDED_WAIT" if vwap_extension_warning else (
            "OPTIMAL" if (final_verdict in ["BULLISH", "BEARISH"] and abs(vwap_dist_pct) < 1.2) else "MODERATE"
        )

        return {
            "symbol": candles[0].get("symbol", "UNKNOWN"),
            "candle_count": len(df),
            "current_price": current_price,
            "trend": {
                "status": trend_status,
                "ema_7": safe_float(ema_7.iloc[last_idx]),
                "ema_9": safe_float(ema_9.iloc[last_idx]),
                "ema_20": safe_float(ema_20.iloc[last_idx]),
                "ema_21": safe_float(ema_21.iloc[last_idx]),
                "ema_50": safe_float(ema_50.iloc[last_idx]),
                "ema_100": safe_float(ema_100.iloc[last_idx]),
                "ema_200": safe_float(ema_200.iloc[last_idx]),
                "sma_20": safe_float(sma_20.iloc[last_idx]),
                "vwap": current_vwap,
                "vwap_distance_percent": vwap_dist_pct,
                "vwap_movement": vwap_movement,
                "vwap_extension_warning": vwap_extension_warning,
                "adx_14": safe_float(adx_14.iloc[last_idx]),
                "supertrend": {
                    "direction": curr_st_dir,
                    "value": safe_float(supertrend_val.iloc[last_idx]),
                    "status": st_status,
                    "confirmation": st_confirmation,
                    "flip": bool(st_flip)
                },
                "ichimoku": {
                    "tenkan_sen": tenkan_val,
                    "kijun_sen": kijun_val,
                    "senkou_span_a": span_a_val,
                    "senkou_span_b": span_b_val,
                    "verdict": ichi_verdict
                },
                "ema_crossover_intelligence": ema_intel
            },
            "candle_intelligence": candle_intel,
            "final_indicator_verdict": {
                "verdict": final_verdict,
                "supporting_evidence": bullish_signals if final_verdict == "BULLISH" else (bearish_signals if final_verdict == "BEARISH" else bullish_signals[:2]),
                "conflicting_evidence": bearish_signals if final_verdict == "BULLISH" else (bullish_signals if final_verdict == "BEARISH" else bearish_signals[:2]),
                "strongest_indicator": "EMA 7/21 Crossover" if (ema_intel.get("fresh_bullish_alert") or ema_intel.get("fresh_bearish_alert")) else ("SuperTrend" if st_flip else "Ichimoku Cloud"),
                "entry_suitability": entry_suitability,
                "vwap_distance_percent": vwap_dist_pct
            },
            "momentum": {
                "status": momentum_status,
                "rsi_14": latest_rsi,
                "macd": {
                    "line": safe_float(macd_line.iloc[last_idx]),
                    "signal": safe_float(signal_line.iloc[last_idx]),
                    "histogram": safe_float(macd_histogram.iloc[last_idx])
                },
                "stoch_rsi": {
                    "k": safe_float(stoch_rsi_k.iloc[last_idx]),
                    "d": safe_float(stoch_rsi_d.iloc[last_idx])
                },
                "cci_20": safe_float(cci_20.iloc[last_idx]),
                "roc_9": safe_float(roc_9.iloc[last_idx])
            },
            "volatility": {
                "atr_14": safe_float(atr_14.iloc[last_idx]),
                "bollinger": {
                    "upper": safe_float(boll_upper.iloc[last_idx]),
                    "middle": safe_float(boll_mid.iloc[last_idx]),
                    "lower": safe_float(boll_lower.iloc[last_idx]),
                    "bandwidth": safe_float(boll_width.iloc[last_idx])
                },
                "keltner": {
                    "upper": safe_float(kc_upper.iloc[last_idx]),
                    "middle": safe_float(kc_mid.iloc[last_idx]),
                    "lower": safe_float(kc_lower.iloc[last_idx])
                }
            },
            "volume": {
                "volume_24h": safe_float(volume.iloc[-24:].sum()) if len(volume) >= 24 else safe_float(volume.sum()),
                "volume_sma_20": safe_float(volume_sma_20.iloc[last_idx]),
                "rvol": safe_float(rvol.iloc[last_idx]),
                "obv": safe_float(obv.iloc[last_idx]),
                "cvd": safe_float(cvd.iloc[last_idx]),
                "taker_buy_sell_ratio": safe_float(taker_ratio.iloc[last_idx])
            }
        }
