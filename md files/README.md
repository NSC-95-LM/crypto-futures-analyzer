# Crypto Futures Market Analyzer — Terminal V2.0

> **Comprehensive Decision-Support Terminal for Binance USDⓈ-M Futures**  
> *Personal Single-User Tool • Real-Time Market Intelligence • Zero Trading Execution*

---

## 1. Project Overview

The **Crypto Futures Market Analyzer** is a personal decision-support terminal built for analyzing cryptocurrency perpetual contracts on Binance USDⓈ-M Futures. It combines multi-timeframe technical analysis, order book liquidity depth, funding rate intelligence, custom candle mechanics, and dual-engine scanning into an ultra-fast, local application.

### Important Principles
- **Decision Support Only:** This application **never** connects to private Binance accounts, places automated orders, stores API secrets, or manages user wallets. All trading decisions remain 100% human-directed.
- **Pure Public Data:** Real-time data is ingested directly from Binance Futures public endpoints (`fapi.binance.com` and `wss://fstream.binance.com`).
- **Professional Light Theme:** Clean, crisp UI (`bg-[#f8fafc]`, `#ffffff` cards, `border-slate-200`, `#0f172a` text) optimized for long-duration analysis sessions.
- **All Markdown Files Location:** In accordance with repository standards, all documentation and prompt specifications are maintained inside the `md files/` folder.

---

## 2. Key Features & Capabilities

### 1. Dual Independent Analytical Engines
- **Engine A (4H Day-Trading Engine):**
  - Evaluates 4-hour candles to identify broader intraday trends, sustained momentum waves, and confirmed crossovers.
  - Outputs **Top 5 Bullish Opportunities** and **Top 5 Bearish Opportunities**.
- **Engine B (15M Fast-Trading Engine):**
  - Evaluates 15-minute candles to detect rapid momentum bursts, developing crossovers, and early entry setups.
  - Outputs **Top 5 Bullish Opportunities** and **Top 5 Bearish Opportunities**.

### 2. Four Integrated Indicator Groups
- **Multiple EMAs (EMA 7, 21, 50, 200):**
  - **EMA 7 (Yellow, width 3):** Short-term momentum.
  - **EMA 21 (Black, width 3):** Trend direction and early crossover identification.
  - **EMA 50 (Orange, width 4):** Intermediate trend structure.
  - **EMA 200 (Purple, width 4):** Macro trend orientation (Golden / Death Cross).
  - *Crossover Intelligence:* Detects `DEVELOPING_CROSS`, `CONFIRMED_CROSS`, `CONFIRMED_CONTINUATION`, and `FAILED_CROSS`.
- **SuperTrend (ATR 14, Multiplier 3.0):**
  - Computes dynamic stop levels and direction flips with next-candle confirmation tracking.
- **Ichimoku Cloud Trading System (9, 26, 52):**
  - Conversion Line (9, Blue), Base Line (26, Orange), Lagging Span (26, Gray), Leading Span A (Dark Green), and Leading Span B (52, Dark Red).
  - Strict zero-lookahead evaluation.
- **Session VWAP (UTC Anchor):**
  - Resets daily at 00:00:00 UTC.
  - Calculates percentage distance from current price and flags **Entry Extension Warnings** when price is $> 2.5\%$ extended from VWAP.

### 3. Custom Candle-Based Trend Intelligence
- Analyzes raw OHLCV dynamics across consecutive bars.
- Classifies openings into **Strong Bullish/Bearish** (break of previous high/low) and **Weak Bullish/Bearish** (opening near previous low/high).
- Tracks 2 to 3 bar continuation patterns, flags sideways market consolidations ($> 65\%$ overlap), and warns against high-wick rejection bars ($> 50\%$ wick ratio).

### 4. Interactive Lightweight Charts Pro
- Candlestick and volume histogram with live 500ms WebSocket price tick patching.
- Independent toolbar toggle buttons to show/hide EMA 7, EMA 21, EMA 50, EMA 200, VWAP, SuperTrend, and Ichimoku without reloading the page.

### 5. Multi-Factor Decision & Prediction Engine
- Produces independent **LONG (0-100)** and **SHORT (0-100)** scores across 7 weighted modules:
  1. Trend Analysis (18%)
  2. Momentum (16%)
  3. Volume & Flow (14%)
  4. Market Structure & Swings (16%)
  5. Order Book Depth & Imbalance (12%)
  6. Futures Funding Rate & Squeeze Bias (10%)
  7. Custom Indicator Suite & Candle Intelligence (14%)
- Computes ATR-based Quantitative Setup Parameters: Entry Zone, Stop Loss, Target 1 (1.5R), Target 2 (2.5R), and Risk/Reward ratio.

---

## 3. Technology Stack

- **Backend:** Python 3.14+, FastAPI, Uvicorn, Pandas, NumPy, HTTPX, WebSockets.
- **Frontend:** React 19, Vite, Tailwind CSS, Lightweight-Charts, Lucide React.
- **Data Source:** Binance USDⓈ-M Futures Public REST API & WebSockets.

---

## 4. Quick Start & Setup

### Prerequisites
- Python 3.10+ (virtual environment located in `./venv`)
- Node.js 18+ and npm

### One-Click Launch (Windows)
Double-click `start.bat` in the project root:
```cmd
start.bat
```
This automatically boots:
- The FastAPI backend at `http://127.0.0.1:8001`
- The Vite React frontend at `http://localhost:5173`

### Manual Launch

#### 1. Start the Backend:
```powershell
$env:PYTHONPATH="backend"
./venv/Scripts/python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

#### 2. Start the Frontend:
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 5. Documentation Directory Map

All markdown specification documents are organized in the `md files/` directory:
- `md files/masterPrompt.md`: Master prompt detailing indicator configurations and custom rules.
- `md files/outlines.md`: Comprehensive 360° architectural outline and future maintenance guide.
- `md files/progressCompleted.md`: Verification log and feature completion record.
- `md files/README.md`: This comprehensive terminal documentation.

---

## 6. Disclaimer

*This software is intended strictly for personal analytical, educational, and decision-support purposes. It does not provide financial advice and does not execute trades automatically. Cryptocurrency futures trading involves substantial risk of loss.*
