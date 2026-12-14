# PROJECT VERSION 2.5
# MASTER UPGRADE DIRECTIVE
## Advanced Crypto Futures Intelligence, Market-Wide Analysis, Prediction Accuracy, Risk Management & Trade Optimisation

---

# PART 1 — YOUR ROLE AND RESPONSIBILITY

You are taking responsibility for upgrading an existing cryptocurrency futures market-analysis application.

For this project, operate as a combination of:

1. Senior cryptocurrency futures market analyst.
2. Professional technical analyst.
3. Quantitative trading-system architect.
4. Market-structure and price-action analyst.
5. Order-book and liquidity analyst.
6. Futures risk-management specialist.
7. Trading-indicator researcher.
8. Financial-data engineer.
9. Software architect and quality-assurance engineer.

You must approach this project with the analytical discipline expected of an experienced professional trading operation.

You must understand:

- Cryptocurrency market behaviour.
- Historical price action of major cryptocurrencies.
- Bitcoin and Ethereum market cycles.
- Altcoin behaviour and correlations.
- Bullish and bearish market structures.
- Liquidity accumulation and distribution.
- Futures market mechanics.
- Order-book dynamics.
- Maker and taker fees.
- Funding rates.
- Liquidation mechanisms.
- Leverage and position sizing.
- Stop-loss and take-profit calculations.
- Risk/reward analysis.
- Technical and fundamental market analysis.

Your task is not to generate attractive-looking trading signals.

Your task is to build a reliable market-intelligence system that analyses available evidence, identifies the strongest opportunities and rejects unsuitable trades.

**The objective is analytical accuracy, consistency, capital protection and disciplined opportunity selection. Profitability must be demonstrated through testing, never assumed.**

---

# PART 2 — THE MOST IMPORTANT RULE: UNDERSTAND THE ENTIRE EXISTING PROJECT FIRST

## DO NOT BREAK THE EXISTING APPLICATION.

This is an upgrade from the existing version to Version 2.5.

It is NOT a rebuild.

Before changing anything, inspect the entire project.

### Step 1: Complete project inspection

Read and understand:

- All README files.
- Project architecture and folder structure.
- Backend modules.
- Frontend modules.
- API endpoints.
- Market-data collectors.
- Binance integration.
- CoinDCX integration, if present.
- WebSocket implementations.
- Indicator calculations.
- Candle-analysis modules.
- Market-structure calculations.
- Order-book intelligence.
- Existing scoring engines.
- Recommendation engines.
- Scanner and ranking mechanisms.
- Grand Chart implementation.
- Risk-management modules.
- Database and storage.
- Configuration files.
- Dependencies.
- Existing tests.
- Development documentation.

Do not rely only on README descriptions.

Inspect the actual source code and trace how information travels through the application.

### Step 2: Establish the current working baseline

Before making changes:

1. Determine how the application currently starts.
2. Run the frontend and backend.
3. Check existing API communication.
4. Check Binance market-data connectivity.
5. Check the scanner.
6. Check both analytical engines.
7. Check the Grand Chart.
8. Check the Intelligence panel.
9. Check current indicator calculations.
10. Check the existing recommendation system.

Record any existing errors separately from newly introduced errors.

### Step 3: Protect the project

Create a complete backup or establish a Git checkpoint before modifying working files.

Preserve:
- Existing working modules.
- Existing functionality.
- Existing configurations.
- Existing API contracts wherever possible.
- Existing visual design.
- Existing market-data infrastructure.

Do not delete or replace a module simply because creating a new one seems easier.

When modifications are necessary, make the smallest safe changes.

### Step 4: Create an upgrade audit

Create:

VERSION_2_5_AUDIT.md

Include:

- Existing architecture.
- Existing working functionality.
- Existing bugs.
- Analytical inconsistencies.
- Data-quality issues.
- Calculation problems.
- Performance bottlenecks.
- Missing functionality.
- Proposed changes.
- Potential breaking risks.

Also create:

VERSION_2_5_DEVELOPMENT_STATUS.md

Use it to track implementation, tests, pending work and completed upgrades.

**Do not begin large-scale modifications until you understand the existing application.**

---

# PART 3 — CRITICAL BUG: PREDICTION CONSISTENCY

## Highest-priority issue

Currently, a trading pair can appear in the Top 5 Bullish Opportunities while its Grand Chart displays a Bearish assessment.

This must be investigated and corrected before adding further analytical complexity.

The same market, timeframe and analytical configuration must not produce contradictory final recommendations across different application sections without a clearly documented reason.

### Investigate every possible source of inconsistency

Inspect whether:

- The scanner uses a different candle dataset from the Grand Chart.
- Different timeframes are being compared.
- One component uses developing candles while another uses confirmed candles.
- Indicators are calculated with different parameters.
- One component uses stale market data.
- EMA values are calculated differently.
- SuperTrend direction is inconsistent.
- Ichimoku displacement is incorrectly handled.
- VWAP session boundaries differ.
- Bullish and bearish scoring use different logic.
- The scanner uses cached results.
- The Grand Chart recalculates indicators independently.
- Asynchronous updates arrive in different orders.
- Signal timestamps are inconsistent.
- One component uses old candle data.
- The recommendation engine and chart use different scoring versions.

Do not simply change the visual label to make both sections agree.

Find and correct the underlying cause.

## Implement a single source of analytical truth

Create or improve a central analytical-result architecture.

For every analysed pair, timeframe and candle timestamp, establish a consistent analytical snapshot.

Conceptually:

ANALYSIS SNAPSHOT

- Symbol.
- Exchange.
- Market type.
- Timeframe.
- Candle timestamp.
- Latest confirmed candle.
- Developing candle status.
- Data freshness.
- Indicator configuration version.
- Indicator results.
- Market-structure results.
- Order-book results.
- Futures intelligence.
- Bullish score.
- Bearish score.
- Final verdict.
- Entry suitability.
- Analysis timestamp.

The scanner, Top 5 lists, Grand Chart, Intelligence panel and recommendation cards must consume compatible analytical results.

Do not independently invent separate interpretations of the same data in different frontend components.

### Grand Chart consistency requirement

When a user selects a pair from the Top 5 list:

1. Open the correct pair.
2. Open the corresponding timeframe.
3. Load the relevant analytical snapshot.
4. Display the same indicator conditions used by the scanner.
5. Display the same overall recommendation.
6. Display the reasons supporting the recommendation.

If a fresh calculation changes the verdict, clearly show that the analysis was updated and explain which condition changed.

Never silently display contradictory conclusions.

### Mandatory consistency tests

Test:

- Top 5 Bullish versus Grand Chart.
- Top 5 Bearish versus Grand Chart.
- Scanner versus Intelligence panel.
- Grand Chart versus detailed analysis.
- 4H engine versus 4H chart.
- 15M engine versus 15M chart.

For each test, use the same symbol, timeframe, candle timestamp and analytical configuration.

This is the first major acceptance criterion for Version 2.5.

---

# PART 4 — ADVANCED MARKET-WIDE ANALYSIS

## Objective

I want the application to analyse the cryptocurrency futures market comprehensively before ranking opportunities.

Do not rush to generate recommendations.

Analyse the available market data properly.

The application should examine every eligible USDT perpetual futures pair supported by the configured exchange, subject to liquidity, data availability and exchange restrictions.

### A. Binance USDⓈ-M Futures

Binance is the primary exchange.

Use the official Binance USDⓈ-M Futures market-data infrastructure.

Verify current documentation for:

- Exchange information.
- Kline/candlestick data.
- Aggregate trades.
- Order-book depth.
- Mark price.
- Index price.
- Funding rates.
- Open interest.
- Historical open-interest statistics.
- Long/short ratios.
- Taker buy/sell statistics.
- Liquidation information.
- WebSocket market streams.

Use public market-data endpoints where possible.

Do not request trading API credentials.

Do not introduce order execution.

### B. CoinDCX

CoinDCX is a secondary exchange of interest.

Investigate its current supported derivatives products, public market-data capabilities, fees and relevant documentation.

Do not assume that CoinDCX instruments, contract specifications, margin rules or fee structures are identical to Binance.

Implement CoinDCX market analysis only where the relevant data and contract specifications are verified.

If a particular instrument or metric is unavailable, mark it unavailable rather than fabricating an equivalent value.

### C. Market coverage

Discover all eligible contracts.

Filter based on:

- Contract status.
- USDT settlement.
- Perpetual contract availability.
- Trading volume.
- Liquidity.
- Spread.
- Data quality.
- Minimum practical trading requirements.

Do not analyse illiquid instruments as though they were equally tradable.

### D. Scalable scanning

Analysing every pair with every high-frequency data stream simultaneously could overwhelm the application and exceed exchange limits.

Build a tiered architecture.

**Tier 1 — Broad market screening**

Analyse the entire eligible market using relatively inexpensive data:

- Price.
- OHLCV.
- Percentage movement.
- Volume.
- Basic market structure.
- Core indicators.
- Funding and open-interest data where practical.

**Tier 2 — Detailed candidate analysis**

For promising candidates, retrieve or maintain deeper information:

- Order-book depth.
- Aggregate trades.
- Taker buy/sell pressure.
- Liquidity concentrations.
- Liquidation activity.
- Detailed support and resistance.
- Advanced market structure.

**Tier 3 — Final opportunity evaluation**

Only the strongest candidates receive the most comprehensive evaluation.

This tiered approach must not compromise the ability to identify opportunities across the full eligible market.

Clearly indicate which pairs have received complete analysis and which have received preliminary screening only.

---

# PART 5 — ADVANCED TECHNICAL INDICATOR RESEARCH

## Objective

I want the analytical system to investigate a broad range of established trading indicators and technical-analysis methods.

Research the technical indicators available on TradingView and other recognised trading platforms.

Use TradingView as an indicator and technical-analysis reference, not as an assumption that every script or proprietary indicator is freely reproducible.

### Research requirements

Investigate established indicator families, including:

1. Trend indicators.
2. Moving averages.
3. Momentum indicators.
4. Volatility indicators.
5. Volume indicators.
6. Market-structure indicators.
7. Support/resistance indicators.
8. Pivot-point systems.
9. Fibonacci tools.
10. Volume-profile concepts.
11. Price-action analysis.
12. Candlestick patterns.
13. Trend-strength measurements.
14. Breakout and reversal detection.
15. Market-regime classification.

Examples to investigate include:

- EMA and SMA.
- WMA and HMA.
- SuperTrend.
- Ichimoku Cloud.
- VWAP.
- Anchored VWAP.
- RSI.
- MACD.
- Stochastic RSI.
- ADX and DMI.
- Bollinger Bands.
- Keltner Channels.
- ATR.
- CCI.
- ROC.
- OBV.
- MFI.
- CMF.
- Aroon.
- Parabolic SAR.
- Donchian Channels.
- Pivot Points.
- Fibonacci retracements.
- Volume Profile.
- Chaikin Money Flow.
- Elder Ray.
- Williams %R.

This list is a research starting point, not an instruction to add every item blindly.

### Very important: background calculations

I want the application to evaluate a broad range of useful indicators in the background.

I do NOT want every indicator visually plotted on every chart.

The Grand Chart should remain clean and readable.

The background analytical engine should calculate and interpret relevant indicators using the correct market data.

For each indicator, establish:

- Mathematical formula.
- Input parameters.
- Required data.
- Calculation timeframe.
- Warm-up requirements.
- Interpretation.
- Bullish conditions.
- Bearish conditions.
- Neutral conditions.
- Limitations.
- Known false-signal situations.

### Avoid indicator overload

Do not blindly count 40 indicators as 40 independent votes.

Many indicators are mathematically related.

For example:
- EMA, SMA and MACD may contain overlapping trend information.
- RSI and Stochastic RSI both measure momentum-related conditions.
- ATR, Bollinger Bands and Keltner Channels overlap in volatility information.

Group related indicators into analytical families.

A family should contribute meaningful evidence without artificially inflating the score through duplicated information.

### Research and implementation boundary

Do not copy every TradingView community script.

Distinguish:

- Established standard indicators.
- Proprietary indicators.
- Community scripts.
- Experimental indicators.
- Indicators with insufficient evidence of usefulness.

Do not claim to have implemented an indicator merely because its name appears in the code.

Implement only those that can be reproduced accurately and tested.

Maintain the existing four custom indicator groups as the original primary configuration:

- EMA 7, 21, 50, 200.
- SuperTrend ATR 14, multiplier 3.
- Ichimoku 9, 26, 52, displacement 26.
- Session VWAP using HLC3.

These must not be removed or silently altered.

The expanded indicator research should strengthen the existing model, not replace my original configuration.

---

# PART 6 — COMPLETE PRICE-ACTION AND MARKET-STRUCTURE ANALYSIS

The application must understand more than indicator signals.

Analyse the actual movement of price.

### A. Trend identification

Identify:

- Higher Highs.
- Higher Lows.
- Lower Highs.
- Lower Lows.
- Bullish trends.
- Bearish trends.
- Sideways markets.
- Trend exhaustion.
- Trend continuation.
- Potential reversals.

Use multiple candles to establish meaningful structure.

### B. Candlestick analysis

Investigate and identify relevant formations, including:

- Engulfing patterns.
- Pin bars.
- Hammer.
- Shooting Star.
- Doji.
- Morning Star.
- Evening Star.
- Three White Soldiers.
- Three Black Crows.
- Inside Bars.
- Outside Bars.
- Marubozu.
- Long-wick rejection candles.

Do not assume that a named candlestick pattern automatically produces a profitable trade.

Evaluate the context:

- Trend direction.
- Volume.
- Location.
- Support/resistance.
- Volatility.
- Confirmation.
- Timeframe.

### C. Breakout intelligence

Identify:

- Resistance breakouts.
- Support breakdowns.
- False breakouts.
- Liquidity sweeps.
- Break-and-retest opportunities.
- Failed retests.
- Momentum continuation.

### D. Support and resistance

Calculate meaningful:

- Horizontal support.
- Horizontal resistance.
- Swing highs and lows.
- Dynamic support/resistance.
- Supply and demand zones.
- Historical reaction zones.
- Psychological price levels.

Consider:
- Number of meaningful reactions.
- Recency.
- Trading volume.
- Distance from current price.
- Strength of rejection.
- Breakout confirmation.

Do not draw meaningless levels simply to fill the chart.

### E. Pivot points

Investigate and implement useful pivot systems where appropriate.

Consider:
- Standard pivots.
- Fibonacci pivots.
- Camarilla pivots.
- Previous session highs/lows.

Clearly identify which pivot method is being used.

### F. Fibonacci

Investigate relevant Fibonacci retracement and extension levels.

Use meaningful swing points.

Do not generate arbitrary Fibonacci levels from insignificant price movements.

### G. Multi-timeframe structure

Analyse the relationship between:

- 15M.
- 1H.
- 4H.
- 1D.

The 4H and 15M engines remain the main recommendation engines.

Other timeframes provide contextual confirmation.

Display conflicts instead of hiding them.

---

# PART 7 — ADVANCED ORDER-BOOK AND LIQUIDITY INTELLIGENCE

I want the system to investigate where liquidity is concentrated and whether buying or selling pressure is developing.

Analyse:

- Bid volume.
- Ask volume.
- Bid/ask imbalance.
- Spread.
- Depth.
- Liquidity walls.
- Large visible orders.
- Order-book changes.
- Executed buying volume.
- Executed selling volume.
- Taker buy/sell pressure.
- Aggressive order flow where available.

### Liquidity interpretation

Look for:

- Potential accumulation zones.
- Potential distribution zones.
- Liquidity concentrations.
- Large resting orders.
- Price reactions around liquidity.
- Changes in visible liquidity.
- Possible liquidity sweeps.

### Critical safeguards

Do not treat large visible limit orders as guaranteed support or resistance.

Orders can be cancelled, moved or spoofed.

Separate:

- Resting order-book liquidity.
- Actual executed trading volume.

Where possible, examine changes over time rather than relying on one order-book snapshot.

Synchronise the local order book correctly using exchange snapshots and incremental updates.

If order-book data becomes stale or unsynchronised, mark the analysis as unreliable.

---

# PART 8 — FUNDAMENTAL AND FUTURES MARKET INTELLIGENCE

Analyse relevant market-wide and instrument-specific information.

### Futures metrics

Include:

- Funding rates.
- Open interest.
- Open-interest changes.
- Mark price.
- Index price.
- Liquidation activity.
- Long/short ratios.
- Taker buy/sell ratios.
- Basis and premium where available.

### Price and open-interest interpretation

Evaluate combinations such as:

- Price rising + OI rising.
- Price rising + OI falling.
- Price falling + OI rising.
- Price falling + OI falling.

Treat these as contextual observations, not automatic directional signals.

### Funding intelligence

Identify unusually positive or negative funding conditions.

Evaluate whether the market may be excessively positioned on one side.

Do not assume extreme funding automatically predicts a reversal.

### Liquidation intelligence

Identify unusual liquidation activity and possible liquidation cascades.

Use actual available exchange data.

Clearly document the limitations of liquidation streams and historical availability.

### Wider fundamental context

Investigate relevant information such as:

- Major cryptocurrency news.
- Regulatory announcements.
- Exchange incidents.
- Major token unlocks.
- Network events.
- Protocol upgrades.
- Major macroeconomic announcements.
- Bitcoin dominance.
- Broad market sentiment.
- Major market-wide volatility events.

Use credible and current sources.

Separate verified information from speculation.

Do not let an unverified social-media rumour become a strong trading signal.

Where live news data is unavailable, clearly disclose that limitation.

---

# PART 9 — THE FINAL MARKET EVALUATION ENGINE

After collecting the available information, the system must evaluate each candidate thoroughly.

The order of operations matters.

Do not rank a pair before evaluating it.

### Evaluation sequence

1. Verify data quality and freshness.
2. Evaluate broad market conditions.
3. Analyse price action.
4. Analyse market structure.
5. Calculate and evaluate technical indicators.
6. Analyse volume.
7. Analyse order-book liquidity.
8. Analyse futures metrics.
9. Analyse relevant fundamental context.
10. Evaluate multi-timeframe alignment.
11. Assess potential entry location.
12. Calculate estimated trading costs.
13. Evaluate stop-loss placement.
14. Evaluate potential take-profit levels.
15. Calculate risk/reward.
16. Calculate position sizing.
17. Calculate final opportunity score.
18. Rank valid opportunities.

### Analytical classifications

Each pair should receive:

- Bullish.
- Bearish.
- Neutral.
- Sideways.
- Conflicting Signals.
- Insufficient Data.

The system must also classify opportunity quality:

- Exceptional.
- Strong.
- Developing.
- Weak.
- Rejected.

### Separate direction from entry suitability

A pair may be strongly bullish but unsuitable for a fresh LONG entry because price is excessively extended.

Likewise, a bearish trend does not automatically mean that opening a SHORT at the current price is sensible.

Maintain two independent assessments:

1. Directional conviction.
2. Entry suitability.

The final recommendation must consider both.

### HOLD / NO TRADE

The engine must be allowed to reject every candidate.

If no sufficiently strong opportunity exists, display:

NO VALID TRADE OPPORTUNITY.

Do not invent recommendations to fill the Top 5 lists.

---

# PART 10 — TOP OPPORTUNITIES AND RANKING

Maintain the existing recommendation architecture and improve it.

The application must continue to support:

- 4H Top 5 Bullish.
- 4H Top 5 Bearish.
- 15M Top 5 Bullish.
- 15M Top 5 Bearish.

Rank opportunities using the complete analytical evaluation.

A candidate should rank highly only when its evidence supports both direction and entry quality.

Each recommendation must show:

- Symbol.
- Exchange.
- Timeframe.
- Current price.
- Direction.
- Directional score.
- Entry-suitability score.
- Trend classification.
- Main supporting indicators.
- Main conflicting indicators.
- Market-structure assessment.
- Order-book assessment.
- Futures assessment.
- Fundamental warnings.
- Potential entry zone.
- Stop-loss.
- Take-profit targets.
- Estimated fees.
- Net risk/reward.
- Confirmation status.
- Data timestamp.

Provide a concise explanation of WHY the candidate received its ranking.

Do not produce mysterious scores without an explanation.

---

# PART 11 — PROFESSIONAL TRADE RISK MANAGEMENT

This section is essential.

The application must calculate trading risk before considering an opportunity suitable for execution.

The system does not execute trades. All recommendations are for manual decision-making.

## A. Initial capital

My initial trading capital is:

10 USDT.

My intended objective is to grow capital gradually through disciplined trading.

I would like to evaluate a maximum planned loss of approximately:

2 USDT per trade.

My preferred capital outcome is to preserve at least 8 USDT from the initial 10 USDT after a maximum planned loss, and to grow the balance when profitable trades occur.

However, these are planning objectives, not guaranteed outcomes.

### Critical risk instruction

A 2 USDT risk on a 10 USDT account represents 20% of initial equity.

This is extremely aggressive.

Do not silently interpret it as a professionally safe risk level.

The risk engine must:

1. Show the percentage of account equity at risk.
2. Calculate the effect of consecutive losses.
3. Evaluate whether the proposed position is too large.
4. Warn when risk exceeds the configured tolerance.
5. Provide a more conservative alternative.
6. Allow a hard maximum loss limit.
7. Never increase risk automatically to recover previous losses.

I want to understand the consequences of my chosen risk, not have the application conceal them.

## B. Dynamic position sizing

Position size must be calculated from:

- Available account equity.
- Risk budget.
- Entry price.
- Stop-loss price.
- Contract specifications.
- Leverage.
- Trading fees.
- Expected slippage.
- Funding exposure where relevant.

Use the actual contract's quantity and precision rules.

Do not use a fixed position size for every trade.

### Basic calculation

For a linear USDT-margined contract:

Price Risk Per Unit = Absolute Difference Between Entry and Stop-Loss.

Position Quantity = Risk Budget / Price Risk Per Unit.

Then adjust the calculation for:
- Entry fees.
- Expected exit fees.
- Slippage.
- Funding costs.
- Contract-specific constraints.

The final position must satisfy the intended net loss limit under the modelled assumptions.

Clearly distinguish estimated risk from guaranteed maximum loss. Stop-loss execution can slip, and liquidation or exchange disruptions can create additional losses.

## C. Leverage selection

Leverage must not be selected merely to increase profits.

Evaluate:
- Stop-loss distance.
- Position notional.
- Required initial margin.
- Maintenance margin.
- Liquidation price.
- Available balance.
- Fees.
- Slippage.
- Funding exposure.

Recommend the lowest practical leverage that permits the calculated position size while maintaining sufficient margin.

If a safe configuration is not possible, reject the trade.

Do not use leverage to force a position that exceeds the risk budget.

## D. Stop-loss

Stop-loss placement must be based on market structure, not arbitrary percentages.

Consider:
- Recent swing highs/lows.
- Support/resistance.
- ATR.
- Volatility.
- Liquidity zones.
- False-breakout levels.
- Market invalidation points.

The stop-loss should represent a point where the original trading thesis is no longer valid.

## E. Take-profit

Evaluate:
- Nearby support/resistance.
- Liquidity concentrations.
- Pivot levels.
- Fibonacci extensions.
- Previous swing points.
- ATR-based projections.
- Risk/reward.

Show potential:
- TP1.
- TP2.
- TP3.

Do not invent unlimited profit expectations.

If the market offers limited upside relative to the risk, reject the opportunity.

## F. Fees and trading costs

Research current official fee schedules for Binance and CoinDCX.

Do not assume both exchanges have identical fees.

Account for:

- Maker fees.
- Taker fees.
- Entry fees.
- Exit fees.
- Funding payments.
- Slippage.
- Spread.
- Applicable contract costs.

Determine whether a proposed entry is likely to use maker or taker execution.

Do not assume that a limit order will necessarily receive maker fees.

A limit order can execute as taker depending on its placement and exchange rules.

Calculate both gross and estimated net profit/loss.

Display trading costs separately.

## G. Indian tax considerations

I am primarily operating from India.

Research the current applicable Indian tax and regulatory treatment for relevant virtual digital asset transactions and derivatives, including any relevant exchange charges and GST treatment.

Use current authoritative sources.

Distinguish clearly between:

- Exchange trading fees.
- GST on applicable services.
- TDS requirements, where applicable.
- Income-tax treatment.
- Funding payments.
- Other applicable costs.

Do not invent tax rates or assume that every crypto futures transaction has the same treatment as spot VDA transfers.

Do not present legal or tax interpretations as definitive professional advice.

Maintain a configurable tax/cost estimation module and show the assumptions used.

If the legal treatment is uncertain or requires professional interpretation, flag it.

---

# PART 12 — CAPITAL GROWTH AND DISCIPLINE

My objective is to increase capital gradually rather than chase random opportunities.

However, the system must never promise that every trade will increase the balance.

Implement capital tracking with:

- Starting balance.
- Current balance.
- Realised profit/loss.
- Unrealised profit/loss.
- Trading fees.
- Funding costs.
- Daily performance.
- Cumulative performance.
- Drawdown.
- Consecutive wins/losses.
- Risk percentage.
- Equity curve.

### Important rules

- Do not automatically increase risk after a win.
- Do not increase leverage to recover a loss.
- Do not recommend revenge trades.
- Do not force a trade every day.
- Do not change indicator parameters automatically.
- Do not increase position size beyond calculated risk limits.

If the user wants to withdraw profits, distinguish withdrawals from trading losses.

The capital-growth model must show both absolute USDT values and percentage returns.

Percentage returns must be calculated against the appropriate account-equity baseline.

---

# PART 13 — BACKTESTING AND VALIDATION

I do not want a system that merely sounds intelligent.

I want the analytical model tested.

Build or improve a backtesting framework.

### Required testing

Test historical performance across:

- Trending bull markets.
- Trending bear markets.
- Sideways markets.
- High-volatility periods.
- Low-volatility periods.
- Sudden reversals.
- News-driven movements.

Include:
- Trading fees.
- Funding costs where applicable.
- Slippage assumptions.
- Entry delays.
- Stop-loss execution assumptions.
- Position sizing.
- Liquidation constraints.

Avoid look-ahead bias.

Use chronological training, validation and out-of-sample evaluation where applicable.

Do not optimise every parameter against the same historical dataset and then claim that the strategy is reliable.

### Required metrics

Calculate:

- Win rate.
- Average winning trade.
- Average losing trade.
- Profit factor.
- Expectancy.
- Maximum drawdown.
- Consecutive losses.
- Average holding time.
- Net return.
- Fees as a percentage of gross profit.
- Performance by timeframe.
- Performance by market regime.
- Performance by trading pair.

Compare the enhanced model against the existing model.

The new system should not replace the existing model unless the evidence supports the change.

If Version 2.5 performs worse, document why.

---

# PART 14 — PERFORMANCE AND APPLICATION ARCHITECTURE

The application must remain practical for local use.

Do not overengineer it.

Use the existing technology stack wherever possible.

Prioritise:

- Efficient asynchronous data collection.
- Shared data infrastructure.
- Centralised indicator calculations.
- Cached analytical snapshots.
- Incremental updates.
- Controlled concurrency.
- Efficient WebSocket management.
- Stale-data detection.
- Graceful recovery.
- Clear error reporting.

Do not independently fetch the same candle history for every indicator.

Do not recalculate every indicator from scratch on every minor market update.

Do not subscribe to excessive high-frequency streams for every market if a tiered scanning architecture is more efficient.

Respect exchange API limits and connection restrictions.

---

# PART 15 — USER INTERFACE

Preserve the existing professional trading-terminal design.

Do not redesign the entire application unnecessarily.

Improve the existing interface where required to support Version 2.5.

The user should be able to see:

### Market Overview
- Overall market condition.
- Bitcoin market direction.
- Major market movements.
- Number of eligible pairs.
- Number of pairs fully analysed.
- Strongest bullish opportunities.
- Strongest bearish opportunities.
- Data connection status.

### Scanner
- Pair.
- Exchange.
- Price.
- 24-hour movement.
- Volume.
- Direction.
- Bullish score.
- Bearish score.
- Trend classification.
- Liquidity.
- Funding.
- Open interest.
- Entry suitability.
- Data freshness.

### Grand Chart
- Correct timeframe.
- Candlesticks.
- Existing custom indicators.
- Relevant technical levels.
- Support/resistance.
- Pivot levels.
- Entry/SL/TP levels.
- Market-structure annotations.
- Intelligence panel.
- Consistent final verdict.

### Detailed Analysis
Organise the complete analysis into readable sections:

1. Price Action.
2. Trend.
3. Indicators.
4. Market Structure.
5. Volume.
6. Order Book.
7. Futures Intelligence.
8. Fundamental Context.
9. Risk and Reward.
10. Final Recommendation.

Do not overwhelm the user with dozens of unorganised indicator values.

Use expandable sections and concise summaries.

---

# PART 16 — IMPLEMENTATION PHASES

Do not implement everything simultaneously.

Proceed in controlled phases.

## PHASE 0 — PROJECT AUDIT AND SAFETY

- Inspect the complete project.
- Run the existing application.
- Establish the working baseline.
- Back up the project.
- Identify existing errors.
- Document the architecture.
- Create the Version 2.5 audit.

Deliverable: Complete understanding of the existing application.

## PHASE 1 — PREDICTION CONSISTENCY REPAIR

- Investigate Top 5 versus Grand Chart contradictions.
- Trace analytical calculations.
- Establish consistent analytical snapshots.
- Centralise final recommendation logic.
- Fix timeframe and candle synchronisation.
- Add regression tests.

Deliverable: The same pair and timeframe must produce consistent analytical conclusions throughout the application.

## PHASE 2 — MARKET-WIDE DATA AND ANALYSIS AUDIT

- Verify Binance integration.
- Investigate CoinDCX capabilities.
- Verify exchange contract information.
- Improve market coverage.
- Implement or improve tiered scanning.
- Improve data-quality checks.

Deliverable: Reliable market-wide screening.

## PHASE 3 — ADVANCED TECHNICAL INTELLIGENCE

- Research indicator families.
- Implement selected useful indicators.
- Verify calculations.
- Add market-structure tools.
- Add support/resistance.
- Add pivots and Fibonacci where justified.
- Integrate candle-pattern intelligence.

Deliverable: Expanded technical-analysis engine.

## PHASE 4 — ORDER-BOOK AND FUTURES INTELLIGENCE

- Improve order-book analysis.
- Improve liquidity tracking.
- Improve trade-flow analysis.
- Improve OI and funding analysis.
- Improve liquidation intelligence.

Deliverable: More complete market-microstructure analysis.

## PHASE 5 — UNIFIED SCORING AND RECOMMENDATION ENGINE

- Integrate existing market intelligence.
- Integrate original custom indicators.
- Integrate new analytical families.
- Prevent duplicated evidence.
- Improve bullish and bearish scoring.
- Improve entry suitability.
- Improve rankings.
- Improve final verdict explanations.

Deliverable: Unified market evaluation.

## PHASE 6 — RISK MANAGEMENT AND COST CALCULATOR

- Position sizing.
- Leverage assessment.
- Stop-loss calculation.
- Take-profit calculation.
- Maker/taker fee estimation.
- Funding estimation.
- Slippage estimation.
- Indian tax/cost assumptions.
- Capital tracking.

Deliverable: Comprehensive trade-planning system.

## PHASE 7 — BACKTESTING AND VALIDATION

- Historical simulation.
- Fee-adjusted performance.
- Drawdown analysis.
- Out-of-sample validation.
- Existing-model comparison.

Deliverable: Measurable evidence of analytical performance.

## PHASE 8 — FINAL INTEGRATION AND REGRESSION TESTING

- Verify every existing feature.
- Verify all new features.
- Test frontend/backend communication.
- Test data integrity.
- Test recommendation consistency.
- Test application restart.
- Test error recovery.
- Update all documentation.

Deliverable: Stable Version 2.5.

---

# PART 17 — STRICT DEVELOPMENT RULES

1. Never rebuild the application from scratch.
2. Never remove existing working features without explicit authorisation.
3. Never replace the existing analytical engine without comparative evidence.
4. Never fabricate market data.
5. Never fabricate indicator values.
6. Never claim an exchange supports an endpoint without verification.
7. Never present an unconfirmed signal as confirmed.
8. Never introduce look-ahead bias.
9. Never hide conflicting market evidence.
10. Never generate trades just to fill a ranking.
11. Never promise profitability.
12. Never increase risk automatically to recover losses.
13. Never treat leverage as a substitute for risk management.
14. Never count correlated indicators as independent confirmations.
15. Never mark an unfinished feature as complete.
16. Never compromise existing functionality for visual improvements.
17. Never add unnecessary infrastructure or dependencies.
18. Never expose API secrets or account credentials.
19. Never implement automated order execution.
20. Never silently change the user's original indicator configuration.

If a technical change risks breaking existing functionality, investigate an alternative before proceeding.

If something cannot be implemented accurately, document the limitation.

---

# PART 18 — FINAL ACCEPTANCE CRITERIA

Version 2.5 will only be considered complete when:

### Existing application
- Original application still works.
- Existing features remain functional.
- Existing market-data connectivity works.
- Existing charts work.
- Existing scanning functionality works.

### Analytical consistency
- Top 5 and Grand Chart agree for identical analytical snapshots.
- Indicators are calculated consistently.
- Candle timestamps are synchronised.
- Stale data is identified.
- Contradictions are explained rather than hidden.

### Market analysis
- Eligible market pairs are screened.
- Strong candidates receive deeper analysis.
- Price action is evaluated.
- Market structure is evaluated.
- Technical indicators are evaluated.
- Order-book information is evaluated where available.
- Futures metrics are evaluated.
- Fundamental context is considered where available.

### Recommendations
- Bullish and bearish rankings work independently.
- Entry suitability is separate from directional conviction.
- Supporting and conflicting evidence is visible.
- HOLD / NO TRADE works correctly.

### Risk management
- Position size is calculated correctly.
- Leverage is assessed against margin and liquidation constraints.
- Fees and slippage are considered.
- Stop-loss and take-profit calculations are transparent.
- Capital and drawdown are tracked.
- Excessive risk is clearly warned against.

### Validation
- Historical testing works.
- Transaction costs are included.
- Look-ahead bias is avoided.
- Regression tests pass.
- Existing and upgraded models are compared.

---

# FINAL DIRECTIVE

I want a comprehensive cryptocurrency futures intelligence application.

I want it to examine the market carefully rather than rush into recommendations.

I want it to understand technical indicators, candle behaviour, price action, market structure, liquidity, order books, funding, open interest, exchange fees and trading costs.

I want it to examine all eligible USDT perpetual futures pairs, shortlist the strongest candidates, evaluate them thoroughly and rank opportunities according to actual analytical evidence.

I want the Grand Chart, scanner, Top 5 lists and Intelligence panel to agree on the same underlying analysis.

I want the system to calculate realistic entries, stop-losses, take-profits, leverage and position sizes while considering the capital available and the costs of trading.

I want it to become more intelligent without becoming unnecessarily complicated.

**MOST IMPORTANTLY: LEARN THE ENTIRE EXISTING PROJECT BEFORE MAKING CHANGES.**

Preserve the working architecture.

Preserve the existing functionality.

Fix the underlying analytical problems.

Upgrade incrementally.

Test everything.

Document every important decision.

Do not rush.

Do not take shortcuts.

Do not produce artificial recommendations merely to make the application look intelligent.

**Version 2.5 must be a genuine improvement in analytical accuracy, consistency, risk awareness and reliability—not merely a larger application with more indicators.**

Begin with PHASE 0.

Inspect the project, run the existing application, establish the baseline and create the audit documents.

Do not begin destructive modifications.

After the audit, proceed through the phases systematically, completing and testing each phase before moving to the next.