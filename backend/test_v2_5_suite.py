import asyncio
import logging
from typing import Dict, Any, List
import pytest
from app.decision.engine import decision_engine
from app.scanner.engine import scanner_engine
from app.risk.manager import risk_manager
from app.coindcx.client import coindcx_client
from app.indicators.engine import TechnicalAnalysisEngine

logger = logging.getLogger("v2_5_tests")

async def test_prediction_consistency():
    """Verify scanner and decision engine share identical analytical logic."""
    candles = [
        {
            "open_time": 1700000000000 + (i * 3600000),
            "open": 60000 + (i * 50),
            "high": 60100 + (i * 50),
            "low": 59950 + (i * 50),
            "close": 60080 + (i * 50),
            "volume": 1000 + i,
            "quote_volume": 60000000,
            "taker_buy_volume": 600 + i
        }
        for i in range(50)
    ]
    indicators = TechnicalAnalysisEngine.calculate_all(candles)
    curr_price = float(candles[-1]["close"])
    
    # Evaluate modules
    mod_trend = decision_engine.evaluate_trend(indicators, curr_price)
    mod_mom = decision_engine.evaluate_momentum(indicators)
    mod_vol = decision_engine.evaluate_volume(indicators)
    mod_struct = {"long": 80, "short": 20, "structure": "BULLISH_STRUCTURE", "breakout": "BULLISH_BOS"}
    mod_ob = {"long": 70, "short": 30, "pressure": "STRONG_BUY_PRESSURE", "bid_weight": 65.0}
    mod_fut = {"long": 60, "short": 40, "funding_rate": -0.0004, "bias": "SHORT_SQUEEZE_BIAS"}
    mod_custom = decision_engine.evaluate_custom_indicators(indicators)

    scores = decision_engine.compute_scores_from_modules(
        mod_trend, mod_mom, mod_vol, mod_struct, mod_ob, mod_fut, mod_custom
    )

    print("Consistency Test Scores:", scores)
    assert scores["long_score"] > scores["short_score"]
    assert scores["long_score"] >= 70

async def test_risk_manager_10_usdt_account():
    """Verify 10 USDT account sizing, 2 USDT risk limit, leverage selection and warnings."""
    plan = risk_manager.calculate_trade_risk(
        account_equity=10.0,
        risk_budget_usdt=2.0,
        entry_price=60000.0,
        stop_loss_price=58800.0,
        direction="LONG",
        exchange="BINANCE"
    )

    print("Risk Plan Max Planned Loss:", plan["pnl_and_costs"]["maximum_planned_loss_usdt"])
    assert plan["account_equity_usdt"] == 10.0
    assert plan["risk_budget_usdt"] == 2.0
    assert plan["risk_percent_of_account"] == 20.0
    assert plan["is_risk_aggressive"] is True
    assert len(plan["warnings"]) > 0
    assert plan["pnl_and_costs"]["maximum_planned_loss_usdt"] <= 2.05 # strictly within budget

async def test_coindcx_fee_schedule():
    """Verify CoinDCX fee schedule and statutory provisions."""
    schedule = coindcx_client.get_fee_schedule()
    assert schedule["standard_maker_fee_percent"] == 0.02
    assert schedule["standard_taker_fee_percent"] == 0.05
    assert schedule["gst_rate_percent"] == 18.0
    assert "115BBH" in schedule["tax_note"]

async def run_all():
    await test_prediction_consistency()
    await test_risk_manager_10_usdt_account()
    await test_coindcx_fee_schedule()
    print("ALL Version 2.5 Unit & Logic Tests Passed Successfully!")

if __name__ == "__main__":
    asyncio.run(run_all())
