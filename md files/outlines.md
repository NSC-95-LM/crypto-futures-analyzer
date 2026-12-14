# Crypto Futures Market Analyzer — Outlines & 360° Architecture Reference

> **Document Location:** `md files/outlines.md`  
> **Target Audience:** Engineering, Quantitative Analysts, Future System Upgraders  
> **System Nature:** Personal Single-User Terminal • Strictly Non-Custodial Decision Support • Zero Autonomous Execution  

---

## 1. System Philosophy & Non-Negotiable Boundaries

1. **Decision Support Exclusively:**
   - The application **never** places orders, stores private API keys, signs financial transactions, or interacts with user account balances.
   - All live market data is queried from public Binance USDⓈ-M Futures endpoints (`https://fapi.binance.com` and `wss://fstream.binance.com`).

2. **Strict Visual Consistency:**
   - High-contrast **Light Theme** (`bg-[#f8fafc]` slate canvas, `#ffffff` card surfaces, `border-slate-200` micro-borders, `#0f172a` typography).
   - Dynamic real-time ticking clock, live price updates, and responsive multi-timeframe TradingView charts.

3. **Markdown Documentation Rule:**
   - All new or updated markdown specification files are strictly kept inside the `md files/` directory.

---

## 2. Core High-Level Architecture

```
                    ┌────────────────────────────────────────────────────────┐
                    │            Binance USDⓈ-M Public Market Data           │
                    │   (FAPI REST: /fapi/v1/klines, /ticker/24hr, /depth)   │
                    │   (WebSocket: 500ms Aggregated /ws/stream Tickers)     │
                    └───────────────────────────┬────────────────────────────┘
                                                │
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                             BACKEND ENGINE (FastAPI / Python)                              │
│                                                                                             │
│  ┌────────────────────────┐  ┌────────────────────────┐  ┌───────────────────────────────┐  │
│  │   TechnicalAnalysis    │  │ MultiCoinScannerEngine │  │   DecisionPredictionEngine    │  │
│  │   - EMA (7,21,50,200)  │  │ - Engine A (4H Scan)   │  │   - 7 Factor Weight Matrix    │  │
│  │   - SuperTrend (14,3.0)│  │ - Engine B (15M Scan)  │  │   - MTF Confluence (15M,1H,4H)│  │
│  │   - Ichimoku (9,26,52) │  │ - Liquidity & Vol Gate │  │   - ATR Entry/SL/TP Setup     │  │
│  │   - Session VWAP (UTC) │  │ - Ranked 4 Top 5 Lists │  │   - LONG vs SHORT Score (0-100│  │
│  │   - Candle Intelligence│  └────────────────────────┘  └───────────────────────────────┘  │
│  └────────────────────────┘                                                                 │
└───────────────────────────────────────────────┬─────────────────────────────────────────────┘
                                                │ REST JSON & WebSocket Streams
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                            FRONTEND TERMINAL (React 19 / Vite)                              │
│                                                                                             │
│  ┌────────────────────────┐  ┌────────────────────────┐  ┌───────────────────────────────┐  │
│  │   Tickers & Pairs List │  │ Lightweight-Charts Pro │  │ Studio Right Intelligence     │  │
│  │ - 750+ USDT Perps      │  │ - Candlestick + Volume │  │ - Decision Engine (Scores)    │  │
│  │ - Instant Search & Sort│  │ - EMA 7/21/50/200 Lines│  │ - Custom Indicators Tab       │  │
│  │ - 500ms Live Ticking   │  │ - VWAP, SuperTrend     │  │ - Market Structure / Swings   │  │
│  │ - Live Clock Display   │  │ - Independent Toggles  │  │ - Historical Backtest WinRate │  │
│  └────────────────────────┘  └────────────────────────┘  └───────────────────────────────┘  │
│                                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                      Dedicated AI Recommendations & Dual Engines                      │  │
│  │  - Engine A (4H Day-Trading Engine): Top 5 Bullish & Top 5 Bearish                   │  │
│  │  - Engine B (15M Fast-Trading Engine): Top 5 Bullish & Top 5 Bearish                  │  │
│  │  - Full Multi-Coin Screening Matrix with 0-100 Long & Short Opportunity Scores        │  │
│  └───────────────────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Four Indicator Groups & Mathematical Specifications

### 1. Multiple Exponential Moving Averages (EMA 7, 21, 50, 200)
- **Lengths:** EMA 7, EMA 21, EMA 50, EMA 200 calculated on candle Close.
- **Visual Palette:**
  - EMA 7: Yellow (`#eab308`), Line Width 3.
  - EMA 21: Black (`#000000`), Line Width 3 (contrasting clearly against white chart canvas).
  - EMA 50: Orange (`#f97316`), Line Width 4.
  - EMA 200: Purple (`#a855f7`), Line Width 4.
- **Crossover Classifications:**
  - `EMA 7 / 21`: Early momentum cross.
  - `EMA 7 / 50` & `EMA 21 / 50`: Intermediate trend development.
  - `EMA 50 / 200`: Golden / Death cross regime shift.
  - States: `DEVELOPING_CROSS`, `CONFIRMED_CROSS` (1 closed bar), `CONFIRMED_CONTINUATION` (2-3 bars), `FAILED_CROSS`.

### 2. SuperTrend (ATR 14, Multiplier 3.0)
- **ATR:** 14-period Wilder smoothing RMA of True Range: $\text{TR} = \max(H-L, |H-C_{-1}|, |L-C_{-1}|)$.
- **Upper / Lower Bands:** $(H+L)/2 \pm 3.0 \times \text{ATR}_{14}$.
- **States:** Bullish ($+1$), Bearish ($-1$), with direction-change flip alerts and next-candle continuation tracking.

### 3. Ichimoku Cloud Trading System (9, 26, 52)
- **Tenkan-sen (Conversion Line, 9 periods):** $(\max(H_9) + \min(L_9)) / 2$, Blue (`#2563eb`), width 1.
- **Kijun-sen (Base Line, 26 periods):** $(\max(H_{26}) + \min(L_{26})) / 2$, Orange (`#f97316`), width 1.
- **Senkou Span A (Leading Span A, 26 displaced):** $(\text{Tenkan} + \text{Kijun}) / 2$, Dark Green (`#16a34a`), width 2.
- **Senkou Span B (Leading Span B, 52 periods, 26 displaced):** $(\max(H_{52}) + \min(L_{52})) / 2$, Dark Red (`#dc2626`), width 2.
- **Chikou Span (Lagging Span, 26 shifted back):** Close shifted 26 periods back vs historical price.
- **Zero Lookahead Bias:** Historical displaced cloud values are strictly referenced at their genuine historical indices.

### 4. Session VWAP (Volume-Weighted Average Price)
- **Typical Price:** $(H + L + C) / 3$.
- **Session Anchor:** UTC Daily reset at 00:00:00 UTC.
- **Visual:** Dark Blue (`#1d4ed8`), Line Width 3.
- **Entry-Distance Intelligence:**
  $$\text{VWAP Distance (\%)} = \left(\frac{\text{Current Price} - \text{VWAP}}{\text{VWAP}}\right) \times 100$$
  - $|\Delta\%| \ge 2.5\%$: Extension risk warning flagged (lowers entry suitability to prevent chasing).
  - $|\Delta\%| < 1.2\%$: Favorable entry proximity.

---

## 4. Custom Candle-Based Trend Intelligence

Evaluates raw price action mechanics independently of lagging indicators:
1. **Opening Classification:**
   - **Strong Bullish Open:** Opens breaking above or within the top 15% of the previous candle's high.
   - **Strong Bearish Open:** Opens breaking below or within bottom 15% of the previous candle's low.
   - **Weak Bullish Open:** Opens near previous candle's low or open.
   - **Weak Bearish Open:** Opens near previous candle's high or open.
2. **Candle Body & Wick Analysis:**
   - Body-to-range ratio $\ge 55\%$ with close outside previous range classifies as **Strong Bullish / Strong Bearish**.
   - Upper wick $\ge 50\%$ on bullish bar triggers **Bearish Rejection Wick** warning.
   - Lower wick $\ge 50\%$ on bearish bar triggers **Bullish Absorption Wick** warning.
3. **Multi-Candle Progression (2-3 Bars):**
   - Higher Highs + Higher Lows $\rightarrow$ **Bullish Continuation**.
   - Lower Highs + Lower Lows $\rightarrow$ **Bearish Continuation**.
   - Overlap $> 65\%$ without directional breaks $\rightarrow$ **Sideways Market**.

---

## 5. Dual Analytical Engines (Engine A & Engine B)

- **Engine A (4H Day-Trading Engine):**
  - Timeframe: **4-Hour (4H)**.
  - Objective: Capture broader intraday multi-hour trend waves, verified EMA crossovers, and institutional volume continuation.
  - Outputs: Top 5 Bullish Opportunities & Top 5 Bearish Opportunities.
- **Engine B (15M Fast-Trading Engine):**
  - Timeframe: **15-Minute (15M)**.
  - Objective: Fast scalping and intraday momentum bursts, early developing crossovers, and quick next-candle confirmation.
  - Outputs: Top 5 Bullish Opportunities & Top 5 Bearish Opportunities.

---

## 6. Decision Engine Scoring Matrix

The decision engine combines seven independent pillars into definitive scores (0-100) for LONG and SHORT:

| Pillar | Weight | Description |
|---|---:|---|
| **Trend Analysis** | 18% | EMA 20/50/200 orientation, price position, ADX trend strength |
| **Momentum** | 16% | RSI 14 bands, MACD histogram expansion, Stochastic RSI |
| **Volume & Flow** | 14% | RVOL relative volume, Taker buy/sell flow pressure |
| **Market Structure** | 16% | Swing Highs/Lows, BOS breakouts, proximity to S/R levels |
| **Order Book** | 12% | Depth bid/ask imbalance, depth walls, bid weight % |
| **Futures Intelligence** | 10% | Funding rate skew, short/long squeeze risk bias |
| **Custom Indicator Suite** | 14% | EMA 7/21/50/200 cross, SuperTrend, Ichimoku, VWAP & Candle Intel |
| **Total** | **100%** | Multi-timeframe confluence multiplier applied (15m + 1h + 4h) |

---

## 7. Directory & Module Map

```
crypto-futures-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── market.py              # REST & WS endpoints (/scanner, /dual-scanner, /decision)
│   │   ├── binance/
│   │   │   ├── client.py              # High-performance httpx Binance Futures client
│   │   │   └── websocket.py           # Real-time WebSocket manager
│   │   ├── decision/
│   │   │   └── engine.py              # 7-factor weighted scoring & trade setup generator
│   │   ├── indicators/
│   │   │   └── engine.py              # Complete TA calculations (EMAs, SuperTrend, Ichimoku, VWAP, Candles)
│   │   ├── market_structure/          # Swing points, Support/Resistance & BOS engine
│   │   ├── orderbook/                 # Depth & bid/ask pressure engine
│   │   └── scanner/
│   │       └── engine.py              # MultiCoinScannerEngine with dual 4H & 15M scanning
│   ├── main.py                        # FastAPI application entrypoint (port 8000/8001)
│   └── tests/                         # Integration test suites
├── frontend/
│   ├── src/
│   │   ├── charts/
│   │   │   └── CandlestickChart.jsx   # Lightweight Charts with live WS tick & 7 indicator toggles
│   │   ├── services/
│   │   │   └── api.js                 # Frontend API client
│   │   ├── App.jsx                    # Main terminal application & Dual Engine recommendation view
│   │   └── index.css                  # Light-theme Tailwind typography & styles
│   └── package.json                   # React 19, Vite, Lightweight Charts
├── md files/
│   ├── masterPrompt.md                # Master prompt specification
│   ├── outlines.md                    # This architecture and overview reference
│   ├── progressCompleted.md           # Implementation log and verification records
│   └── README.md                      # Comprehensive project documentation
└── start.bat                          # One-click start script for backend & frontend
```

---

## 8. Maintenance & Upgrade Guidelines

1. **Adding a New Technical Indicator:**
   - Implement the mathematical formula as a pure function in `backend/app/indicators/engine.py`.
   - Add its visual series and toggle switch in `frontend/src/charts/CandlestickChart.jsx`.
   - Incorporate its score contribution into `evaluate_custom_indicators()` in `backend/app/decision/engine.py`.
   - Add UI presentation card in the Indicators tab of `frontend/src/App.jsx`.
2. **Preserving Light Theme:**
   - Always retain the light palette (`bg-white`, `border-slate-200`, `text-slate-900`).
   - EMA 21 must remain Black with sufficient contrast against chart candles.
3. **Maintaining Zero Order Execution:**
   - Never import private exchange trading keys (`fapiPrivatePostOrder`, etc.). Keep the platform purely analytical.
