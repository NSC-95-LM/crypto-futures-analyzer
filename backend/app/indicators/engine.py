import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional

class TechnicalAnalysisEngine:
    """
    Centralized technical analysis calculation engine using pandas and numpy.
    Calculates moving averages, momentum, volatility, volume indicators, and Ichimoku Cloud.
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
        ema_9 = close.ewm(span=9, adjust=False).mean()
        ema_20 = close.ewm(span=20, adjust=False).mean()
        ema_50 = close.ewm(span=50, adjust=False).mean()
        ema_100 = close.ewm(span=100, adjust=False).mean() if len(df) >= 100 else pd.Series([np.nan]*len(df))
        ema_200 = close.ewm(span=200, adjust=False).mean() if len(df) >= 200 else pd.Series([np.nan]*len(df))
        sma_20 = close.rolling(window=20).mean()

        # VWAP (Volume-Weighted Average Price)
        typical_price = (high + low + close) / 3.0
        vwap = (typical_price * volume).cumsum() / volume.cumsum()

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

        # Ichimoku Cloud (Tenkan 9, Kijun 26, Senkou Span B 52)
        tenkan_sen = (high.rolling(9).max() + low.rolling(9).min()) / 2.0
        kijun_sen = (high.rolling(26).max() + low.rolling(26).min()) / 2.0
        senkou_span_a = (tenkan_sen + kijun_sen) / 2.0
        senkou_span_b = (high.rolling(52).max() + low.rolling(52).min()) / 2.0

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

        # Trend bias assessment
        trend_score = 0
        if current_price > (safe_float(ema_20.iloc[last_idx]) or current_price): trend_score += 1
        if current_price > (safe_float(ema_50.iloc[last_idx]) or current_price): trend_score += 1
        if (safe_float(ema_20.iloc[last_idx]) or 0) > (safe_float(ema_50.iloc[last_idx]) or 0): trend_score += 1
        trend_status = "BULLISH" if trend_score >= 2 else ("BEARISH" if trend_score == 0 else "NEUTRAL")

        # Momentum assessment
        latest_rsi = safe_float(rsi_14.iloc[last_idx])
        momentum_status = "OVERBOUGHT" if (latest_rsi and latest_rsi > 70) else ("OVERSOLD" if (latest_rsi and latest_rsi < 30) else "NEUTRAL")

        return {
            "symbol": candles[0].get("symbol", "UNKNOWN"),
            "candle_count": len(df),
            "current_price": current_price,
            "trend": {
                "status": trend_status,
                "ema_9": safe_float(ema_9.iloc[last_idx]),
                "ema_20": safe_float(ema_20.iloc[last_idx]),
                "ema_50": safe_float(ema_50.iloc[last_idx]),
                "ema_100": safe_float(ema_100.iloc[last_idx]),
                "ema_200": safe_float(ema_200.iloc[last_idx]),
                "sma_20": safe_float(sma_20.iloc[last_idx]),
                "vwap": safe_float(vwap.iloc[last_idx]),
                "adx_14": safe_float(adx_14.iloc[last_idx]),
                "ichimoku": {
                    "tenkan_sen": safe_float(tenkan_sen.iloc[last_idx]),
                    "kijun_sen": safe_float(kijun_sen.iloc[last_idx]),
                    "senkou_span_a": safe_float(senkou_span_a.iloc[last_idx]),
                    "senkou_span_b": safe_float(senkou_span_b.iloc[last_idx]),
                }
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

