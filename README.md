# Crypto Futures Market Analyzer & Prediction Engine

A personal, locally operated cryptocurrency futures market-analysis and
decision-support application powered initially by Binance USDⓈ-M Futures
public market data.

> **Important:** This application is for market analysis and decision
> support only. It must not place trades, manage trading accounts, or
> execute orders. All trading decisions remain manual.

## 1. Project Overview

The objective is to build an application that retrieves live and
historical Binance Futures market data, analyses multiple cryptocurrency
futures trading pairs, calculates technical indicators, identifies
market structures, evaluates order-book behaviour, and ranks potential
LONG and SHORT opportunities.

The system should automate repetitive chart inspection and calculations
so that a trader can review market conditions quickly. It must remain
transparent about its calculations, data freshness, limitations, and
uncertainty.

Development should proceed incrementally, beginning with the Binance
data connection and charting infrastructure before implementing advanced
analysis and signal ranking.

This is a personal-use project, not a commercial product, public
platform, SaaS application, or multi-user service.

## 2. Technology Stack

### Frontend

-   Vite
-   React
-   JavaScript initially; use TypeScript only if there is a clear
    technical benefit
-   Tailwind CSS
-   HTML5
-   TradingView Lightweight Charts

### Backend

-   Python
-   FastAPI
-   Pandas
-   NumPy
-   TA-Lib or a suitable alternative technical-analysis library
-   WebSockets
-   Requests and/or aiohttp

### Storage

Start with lightweight local storage or SQLite where required. Do not
introduce PostgreSQL, Redis, Docker, microservices, or other
infrastructure unless a demonstrated technical requirement justifies it.

### Suggested project structure

``` text
crypto-analyzer/
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── charts/
│       ├── dashboard/
│       ├── scanner/
│       ├── analysis/
│       ├── services/
│       ├── hooks/
│       └── utils/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── binance/
│   │   ├── data/
│   │   ├── indicators/
│   │   ├── market_structure/
│   │   ├── orderbook/
│   │   ├── scanner/
│   │   ├── prediction/
│   │   ├── models/
│   │   └── utils/
│   ├── main.py
│   └── requirements.txt
├── data/
├── documentation/
└── README.md
```

This structure is a starting point, not a rigid requirement. Keep
responsibilities modular and avoid unnecessary abstraction.

## 3. Primary Market Data Source: Binance Futures

Use **Binance USDⓈ-M Futures** as the initial and primary data source.

### Official documentation

-   Binance Developer Portal: <https://developers.binance.com/>
-   USDⓈ-M Futures API:
    <https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/Introduction>
-   USDⓈ-M Futures Market Data:
    <https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/market-data/rest-api/Exchange-Information>
-   Futures WebSocket Market Streams:
    <https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/websocket-market-streams>

### Base URLs

-   REST: `https://fapi.binance.com`
-   WebSocket: `wss://fstream.binance.com`

Use public market-data endpoints wherever possible. Do not require API
keys, secret keys, trading permissions, or account authentication for
public market-data collection.

Do not implement order placement, withdrawals, deposits, or
trading-account functionality.

### 3.1 Required market data

  Data                                         Endpoint / stream
  -------------------------------------------- -------------------------------------
  Exchange information                         `/fapi/v1/exchangeInfo`
  Historical OHLCV                             `/fapi/v1/klines`
  Order-book snapshot                          `/fapi/v1/depth`
  Recent aggregate trades                      `/fapi/v1/aggTrades`
  Mark price and current funding information   `/fapi/v1/premiumIndex`
  Funding-rate history                         `/fapi/v1/fundingRate`
  Current open interest                        `/fapi/v1/openInterest`
  Historical open interest                     `/futures/data/openInterestHist`
  Taker buy/sell ratio                         `/futures/data/takerlongshortRatio`

Also investigate currently available endpoints for global and top-trader
long/short ratios. Verify endpoint availability, parameters, response
formats, permissions, and request weights against the current official
documentation before implementation.

### 3.2 Live WebSocket streams

Implement the appropriate streams for: - Kline/candlestick updates -
Aggregate trade updates - Order-book depth updates - Mark-price
updates - Liquidation events

Example stream names:

``` text
btcusdt@kline_1m
btcusdt@aggTrade
btcusdt@depth
btcusdt@markPrice@1s
btcusdt@forceOrder
```

Use combined streams where appropriate when monitoring multiple pairs.

### 3.3 Data reliability requirements

1.  Automatically reconnect disconnected WebSocket connections.
2.  Handle interruptions gracefully.
3.  Synchronise order-book snapshots and incremental updates using
    Binance's documented update-ID procedure.
4.  Respect API request-weight and WebSocket limits.
5.  Avoid unnecessary repeated REST requests.
6.  Detect stale, missing, malformed, or incomplete data.
7.  Distinguish live, historical, developing, confirmed, and unavailable
    data.
8.  Handle WebSocket connection lifetime and subscription limits.
9.  Never fabricate missing market data.

Historical OHLCV and historical open-interest data are not equivalent to
historical order-book data. Maintain local order-book observations if
historical order-book analysis is required.

Use official Binance documentation as the authoritative reference. Do
not assume an endpoint or stream works without checking its current
documentation.

## 4. Module One: Market Data Collector

Build a reliable collector that: - Retrieves available USDⓈ-M futures
trading pairs. - Identifies active USDT-margined perpetual contracts. -
Retrieves historical candles. - Maintains continuously updated live
candles. - Collects trading volume. - Collects order-book information. -
Collects aggregate trades. - Collects funding rates. - Collects mark
prices. - Collects open interest. - Collects liquidation events.

Support these chart timeframes: - 1m - 3m - 5m - 15m - 30m - 1h - 2h -
4h - 6h - 8h - 12h - 1d - 3d - 1w - 1M

Retrieve enough historical candles to calculate long-period indicators
such as EMA 200 and Ichimoku. Do not limit the calculation history to
the candles currently visible on the chart.

Maintain a consistent internal data format so all other modules consume
the same market data.

## 5. Module Two: Live Charting System

Use [TradingView Lightweight
Charts](https://www.tradingview.com/lightweight-charts/) to build our
own chart interface using Binance data. Do not embed Binance's website
or simply display an existing exchange chart.

The chart should support: - Live and historical candlesticks - OHLCV
information - Volume histogram - Timeframe selection - Trading-pair
selection - Zooming and scrolling - Crosshair - Price and time scales -
Indicator overlays - Custom horizontal levels - Support and resistance
markings - Entry, stop-loss, and target markers

Update the chart continuously without refreshing the entire page.

Display the selected trading pair, current price, percentage movement,
and data-connection status. Allow switching between trading pairs
without rebuilding the application.

## 6. Module Three: Technical Analysis Engine

Develop a centralised technical-analysis engine. Calculate multiple
indicators from the same underlying candle dataset; do not create
separate data-fetching processes for every indicator.

### A. Moving averages and trend

-   EMA 9
-   EMA 20
-   EMA 50
-   EMA 100
-   EMA 200
-   SMA
-   VWAP
-   ADX
-   Ichimoku Cloud

### B. Momentum

-   RSI
-   MACD
-   Stochastic RSI
-   CCI
-   Rate of Change
-   Momentum

### C. Volatility

-   Bollinger Bands
-   ATR
-   Keltner Channels
-   Bollinger Band Width

### D. Volume

-   Volume SMA
-   Relative Volume (RVOL)
-   On-Balance Volume (OBV)
-   Volume Delta
-   Cumulative Volume Delta (CVD)
-   Taker Buy/Sell Ratio

### E. Additional calculations

Investigate additional indicators only when they provide useful,
non-redundant information.

Every indicator must use a mathematically correct formula. Handle
incomplete candles appropriately and distinguish developing-candle
values from confirmed candle-close values.

Document each indicator's formula, parameters, input data, and warm-up
requirements.

## 7. Module Four: Market Structure Analysis

Identify chart structures that a human trader would normally recognise
through visual inspection.

### Trend structure

-   Higher Highs (HH)
-   Higher Lows (HL)
-   Lower Highs (LH)
-   Lower Lows (LL)
-   Bullish trends
-   Bearish trends
-   Sideways markets

### Structural events

-   Break of Structure (BOS)
-   Change of Character (CHoCH)
-   Swing highs and swing lows
-   Breakouts
-   False breakouts
-   Potential reversals

### Support and resistance

-   Dynamic support and resistance
-   Historical support and resistance
-   Repeated price-rejection zones
-   Supply and demand zones
-   Pivot points
-   Fibonacci retracement levels

Identify relevant price zones rather than generating hundreds of
meaningless lines. Each detected level should include supporting
information such as historical reactions, touch count, and recency.

## 8. Module Five: Order Book Intelligence

Analyse Binance's live order-book data.

Required calculations: - Bid/ask volume - Bid/ask imbalance - Order-book
depth - Liquidity concentrations - Large visible orders - Spread -
Changes in liquidity - Order-book pressure - Potential liquidity walls

Analyse multiple price levels around the current market price. Track
liquidity changes over time where practical.

Do not interpret large limit orders as guaranteed support or resistance.
Account for cancellations, moving liquidity, and potentially misleading
displayed orders. Distinguish executed trading volume from resting
limit-order liquidity.

## 9. Module Six: Futures Market Intelligence

Collect and analyse: - Funding rates - Open interest - Open-interest
changes - Mark price - Index price - Liquidation events - Long/short
ratios - Taker buy/sell volume

Investigate combinations such as: - Price rising while open interest
rises - Price rising while open interest falls - Price falling while
open interest rises - Price falling while open interest falls - Extreme
funding rates - Sudden liquidation activity - Unusual buying or selling
pressure

Treat these as analytical observations, not automatic assumptions about
market direction.

## 10. Module Seven: Multi-Coin Market Scanner

The application must analyse multiple Binance USDⓈ-M USDT perpetual
trading pairs simultaneously. Do not restrict it to BTCUSDT.

### 10.1 Trading-pair discovery

Retrieve available contracts programmatically using Binance exchange
information.

Filter out: - Inactive contracts - Non-USDT contracts - Non-perpetual
contracts - Contracts failing minimum liquidity requirements - Contracts
with insufficient trading activity

Allow configurable minimum volume and liquidity filters.

### 10.2 Simultaneous analysis

For each eligible pair: 1. Retrieve the required historical candles. 2.
Maintain live market data. 3. Calculate technical indicators. 4. Analyse
trends. 5. Identify market structures. 6. Analyse trading volume. 7.
Evaluate order-book conditions. 8. Analyse futures-specific information.
9. Calculate LONG and SHORT scores.

Use efficient combined streams and controlled concurrency. Avoid
unnecessary independent connections for every trading pair.

### 10.3 Signal ranking

Give every pair two independent scores: - LONG Signal Score: 0--100 -
SHORT Signal Score: 0--100

Rank LONG and SHORT opportunities independently.

Illustrative output only:

**LONG candidates**

  Rank   Pair        Score
  ------ --------- -------
  1      BTCUSDT        94
  2      SOLUSDT        89
  3      ETHUSDT        85

**SHORT candidates**

  Rank   Pair         Score
  ------ ---------- -------
  1      DOGEUSDT        93
  2      ADAUSDT         88
  3      XRPUSDT         82

The application must calculate actual scores from collected data; never
hardcode illustrative values.

### 10.4 Signal categories

Use configurable provisional classifications:

  Score      Classification
  ---------- ----------------
  90--100    Exceptional
  80--89     Strong
  70--79     Developing
  Below 70   Weak

Evaluate these thresholds through historical backtesting. A signal score
must not be represented as a probability of winning.

### 10.5 Opportunity forwarding

Forward the strongest LONG and SHORT opportunities to a priority
dashboard.

Include: - Configurable minimum signal score - Configurable number of
displayed opportunities - Independent LONG and SHORT rankings - Sorting
by signal strength - Duplicate-signal prevention - Signal timestamps -
Signal status - Refresh controls

Do not discard a strong opportunity merely because another opportunity
ranks slightly higher. Provide configurable thresholds and display
limits.

## 11. Module Eight: Decision and Prediction Engine

Combine findings from the preceding modules to determine whether
conditions favour: - LONG - SHORT - HOLD / NO TRADE

Initial proposed scoring weights:

  Category                 Initial weight
  ---------------------- ----------------
  Trend Analysis                      20%
  Momentum                            20%
  Volume                              15%
  Market Structure                    20%
  Order Book                          15%
  Futures Intelligence                10%
  **Total**                      **100%**

These weights are initial configurable hypotheses, not scientifically
established values. LONG and SHORT calculations should be independent.
Avoid double-counting highly correlated indicators.

Consider: - Multi-timeframe confirmation - Conflicting signals - Market
volatility - Data freshness - Available liquidity - Risk/reward - Nearby
support and resistance - Possible false breakouts

Example output (illustrative format; all values must be calculated from
actual data):

``` text
PAIR: BTCUSDT

DIRECTION: LONG

LONG SCORE: 87/100
SHORT SCORE: 28/100

TREND: BULLISH
MOMENTUM: POSITIVE
VOLUME: ABOVE AVERAGE
MARKET STRUCTURE: BULLISH
ORDER BOOK: BUY-SIDE IMBALANCE

ENTRY ZONE: Calculated
STOP LOSS: Calculated
TARGET 1: Calculated
TARGET 2: Calculated

RISK/REWARD: Calculated

STATUS: WAIT FOR CONFIRMATION
```

If information is insufficient, display an unavailable or uncertain
status rather than inventing a result. The system must be allowed to
conclude that there is no worthwhile opportunity.

## 12. Multi-Timeframe Analysis

Initially implement:

  Timeframe   Purpose
  ----------- ---------------------
  1m          Entry timing
  5m          Short-term momentum
  15m         Intraday structure
  1h          Broader trend
  4h          Major trend

Compare results across timeframes. A 5-minute bullish signal should
receive context from the 15-minute and 1-hour trends.

Report conflicting timeframes explicitly. Do not automatically reject
every countertrend opportunity, but apply appropriate caution.

## 13. User Interface and Design Direction

This is a personal-use application, but it should have a polished,
modern and visually impressive interface. It should resemble a
sophisticated professional trading terminal, not a generic admin
dashboard.

### Design characteristics

-   Dark-first interface
-   Deep charcoal and near-black backgrounds
-   Subtle borders
-   Restrained green and red market colours
-   Clean typography
-   Strong spacing and visual hierarchy
-   Compact but readable information panels
-   Smooth transitions
-   Subtle animations
-   Professional chart presentation

Use Tailwind CSS.

### Visual effects

Use selectively: - Subtle background gradients - Glass-like panels where
appropriate - Smooth hover transitions - Animated loading indicators -
Live connection indicators - Subtle highlighting when prices update -
Signal-strength visualisation - Animated notification indicators -
Smooth panel transitions

Avoid excessive animations, distracting gradients, unnecessary glowing
effects, and oversized dashboard cards. Prioritise information density,
readability, and speed.

### Main navigation

1.  Overview
2.  Market Scanner
3.  Live Charts
4.  Detailed Analysis
5.  Settings

### Overview dashboard

Display: - Market status - Number of monitored trading pairs - Highest
LONG opportunities - Highest SHORT opportunities - Strongest current
signals - Major market movements - Data connection status

### Market Scanner

Provide a sortable table containing: - Trading pair - Current price -
24-hour change - 24-hour volume - LONG score - SHORT score - Trend -
RSI - Relative volume - Funding rate - Open interest - Signal
classification

Allow filtering, searching, and sorting.

### Live Charts

Display: - Selected trading pair - Candlestick chart - Volume -
Indicators - Timeframe selection - Market structure - Support and
resistance - Order-book information

### Detailed Analysis

Display the complete analytical output for a selected pair. Organise
findings into clear sections rather than overwhelming the screen with
every indicator simultaneously.

## 14. Performance and Reliability Requirements

Performance matters because the application is intended to identify
opportunities quickly.

Implement: - Efficient asynchronous data retrieval - WebSocket-based
live updates - Incremental indicator calculations where appropriate -
Controlled API concurrency - Local caching - Data validation - Automatic
reconnection - Error handling - Stale-data detection - Efficient
multi-pair scanning

Do not repeatedly download historical candles when only the latest
candle has changed. Do not recalculate all indicators on every minor
order-book update. Separate candle-based calculations from
high-frequency order-book processing.

Avoid overwhelming Binance API limits or the local machine.

## 15. Risk and Accuracy Requirements

This application may inform real futures-trading decisions, potentially
involving leverage. Accuracy and transparency matter more than
impressive-looking signals.

Mandatory requirements: 1. Never fabricate market data. 2. Never invent
indicator values. 3. Clearly distinguish developing candles from
confirmed candles. 4. Account for data latency. 5. Avoid look-ahead
bias. 6. Avoid repainting confirmed historical signals. 7. Never present
an indicator as a guaranteed prediction. 8. Display conflicting
analytical observations. 9. Include HOLD / NO TRADE as a valid outcome.
10. Make scoring calculations transparent and explainable.

Eventually implement historical backtesting, transaction-fee
assumptions, slippage assumptions, and out-of-sample evaluation.

Do not claim profitability or predictive accuracy without supporting
evidence. No automated trading functionality may be implemented.

## 16. Development Roadmap

Do not attempt to implement the entire project in one operation. Build
and verify it in phases.

### Phase 1 --- Project Foundation

-   Initialise Vite.
-   Configure React.
-   Install and configure Tailwind CSS.
-   Set up the Python FastAPI backend.
-   Establish frontend/backend communication.
-   Create the initial application layout.
-   Establish the Binance API connection.

**Deliverable:** A functioning application shell connected to Binance.

### Phase 2 --- Binance Data Collection

-   Retrieve exchange information.
-   Identify eligible USDT perpetual pairs.
-   Retrieve historical OHLCV candles.
-   Connect to live Kline streams.
-   Retrieve order-book snapshots.
-   Retrieve aggregate trades.
-   Retrieve funding and mark-price information.
-   Retrieve open interest.

**Deliverable:** Reliable historical and live market-data collection.

### Phase 3 --- Charting

-   Integrate Lightweight Charts.
-   Display historical candlesticks.
-   Implement live candle updates.
-   Add timeframe selection.
-   Add volume histograms.
-   Add basic chart indicators.

**Deliverable:** A functional live Binance Futures chart.

### Phase 4 --- Technical Analysis

-   Implement moving averages.
-   Implement momentum indicators.
-   Implement volatility indicators.
-   Implement volume indicators.
-   Implement Ichimoku.
-   Create a centralised calculation engine.

**Deliverable:** Complete technical-analysis output for selected trading
pairs.

### Phase 5 --- Market Intelligence

-   Implement order-book analysis.
-   Implement volume analysis.
-   Implement futures intelligence.
-   Implement support and resistance.
-   Implement market structure recognition.

**Deliverable:** Comprehensive analysis for an individual trading pair.

### Phase 6 --- Multi-Coin Scanner

-   Discover eligible contracts.
-   Implement liquidity filters.
-   Analyse multiple pairs.
-   Calculate independent LONG and SHORT scores.
-   Rank opportunities.
-   Forward the strongest candidates.

**Deliverable:** A functioning multi-coin futures scanner.

### Phase 7 --- Decision Engine

-   Combine analytical outputs.
-   Implement scoring.
-   Implement multi-timeframe confirmation.
-   Calculate possible entry, stop-loss, and targets.
-   Generate LONG, SHORT, and HOLD assessments.

**Deliverable:** A complete decision-support engine.

### Phase 8 --- Final Interface and Optimisation

-   Complete dashboard.
-   Add signal notifications.
-   Improve interface animations.
-   Optimise performance.
-   Test reconnection and data integrity.
-   Validate calculations.
-   Add backtesting infrastructure.

**Deliverable:** A complete personal crypto futures market analyser.

## 17. Instructions for Antigravity

Before writing substantial amounts of code:

1.  Examine the existing project directory.
2.  Determine whether an application already exists.
3.  Do not overwrite existing working files without inspection.
4.  Review current Binance API documentation.
5.  Confirm the availability and correct usage of every endpoint.
6.  Establish the application architecture.
7.  Create a development checklist.
8.  Begin implementation with Phase 1.

Maintain project documentation recording: - Implemented features -
Pending features - Technical decisions - API endpoints used - Known
limitations - Outstanding bugs - Testing results - Current development
phase

Update this documentation as development progresses.

Do not claim a feature is complete merely because its interface exists.
A feature is complete only when its underlying functionality works and
has been tested.

Do not introduce unnecessary features outside the defined scope. Do not
spend excessive time building elaborate visual components before
establishing reliable market-data collection.

**Build a working application incrementally.** Do not generate
disconnected components or placeholder interfaces and call the project
complete.

Start with the project foundation and Binance Futures data connection.
Verify that actual Binance market data can be retrieved before
proceeding to charting.

The final objective is a lightweight, fast, reliable, and visually
polished personal tool that continuously analyses Binance USDT perpetual
futures markets and helps identify the strongest potential LONG and
SHORT opportunities.
