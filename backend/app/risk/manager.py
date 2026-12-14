import logging
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd

logger = logging.getLogger("risk_engine")

class ProfessionalRiskManager:
    """
    Module: Professional Trade Risk Management & Cost Calculator (Version 2.5).
    Designed specifically around:
      - Initial Capital: 10 USDT
      - User Planned Risk: 2 USDT per trade (20% of account - flagged with critical warnings)
      - Minimum preservation target: 8 USDT
      - Dynamic Position Sizing based on price distance to invalidation stop-loss
      - Lowest practical leverage calculation to avoid premature liquidation
      - Comprehensive transaction fees: Binance (0.02% maker, 0.05% taker) & CoinDCX
      - Estimated slippage & funding exposure
      - Detailed Indian Tax & Regulatory Breakdown (30% Sec 115BBH, 18% GST on fees)
    """

    # Exchange Fee Schedules
    FEE_SCHEDULES = {
        "BINANCE": {
            "maker": 0.0002,  # 0.02%
            "taker": 0.0005,  # 0.05%
            "slippage": 0.0002 # 0.02%
        },
        "COINDCX": {
            "maker": 0.0002,  # 0.02%
            "taker": 0.0005,  # 0.05%
            "slippage": 0.0003, # 0.03%
            "gst_rate": 0.18   # 18% GST on trading commission
        }
    }

    @classmethod
    def calculate_trade_risk(
        cls,
        account_equity: float = 10.0,
        risk_budget_usdt: float = 2.0,
        entry_price: float = 60000.0,
        stop_loss_price: float = 59000.0,
        take_profit_1: Optional[float] = None,
        take_profit_2: Optional[float] = None,
        direction: str = "LONG",
        exchange: str = "BINANCE",
        order_execution: str = "TAKER" # "MAKER" or "TAKER"
    ) -> Dict[str, Any]:
        """
        Calculates exact position quantity, notional value, required leverage,
        liquidation price estimate, and fee/tax breakdown.
        """
        account_equity = max(1.0, float(account_equity))
        risk_budget = min(account_equity, max(0.1, float(risk_budget_usdt)))
        risk_percent = (risk_budget / account_equity) * 100.0

        is_long = "LONG" in direction.upper()
        price_diff = abs(entry_price - stop_loss_price)
        if price_diff <= 0:
            price_diff = entry_price * 0.01  # fallback 1%

        # 1. Base Quantity = Risk Budget / Price Risk Per Unit
        # Price Risk Per Unit is distance from Entry to Stop Loss
        raw_quantity = risk_budget / price_diff
        notional_value = raw_quantity * entry_price

        # 2. Fee & Slippage Rate Selection
        sched = cls.FEE_SCHEDULES.get(exchange.upper(), cls.FEE_SCHEDULES["BINANCE"])
        fee_rate = sched["taker"] if order_execution.upper() == "TAKER" else sched["maker"]
        slippage_rate = sched.get("slippage", 0.0002)

        # Entry fee + Exit fee (modelled as taker for stop-loss emergency exit)
        exit_fee_rate = sched["taker"]
        est_entry_fee = notional_value * fee_rate
        est_exit_fee_sl = (raw_quantity * stop_loss_price) * exit_fee_rate
        est_slippage_loss = notional_value * slippage_rate
        total_costs_at_sl = est_entry_fee + est_exit_fee_sl + est_slippage_loss

        # Adjust quantity downward so that (Price Loss + Fees + Slippage) <= Risk Budget
        # Total Loss = Q * (price_diff + (entry_price * fee_rate) + (stop_loss * exit_fee_rate) + (entry_price * slippage_rate))
        unit_risk_with_costs = price_diff + (entry_price * (fee_rate + slippage_rate)) + (stop_loss_price * exit_fee_rate)
        adjusted_quantity = risk_budget / max(unit_risk_with_costs, 1e-6)
        adjusted_notional = adjusted_quantity * entry_price

        # Recalculate exact dollar costs on adjusted quantity
        entry_fee_actual = adjusted_notional * fee_rate
        exit_fee_actual_sl = (adjusted_quantity * stop_loss_price) * exit_fee_rate
        slippage_actual = adjusted_notional * slippage_rate
        net_risk_loss = (adjusted_quantity * price_diff) + entry_fee_actual + exit_fee_actual_sl + slippage_actual

        # 3. Minimum Practical Leverage Calculation
        # Initial Margin must not exceed account equity (we allocate max 50%-80% of account for initial margin)
        max_allowed_margin = account_equity * 0.80
        min_required_leverage = adjusted_notional / max_allowed_margin
        
        # Round up to clean integer leverage (e.g. 3x, 5x, 10x, 20x)
        recommended_leverage = max(2, min(50, int(np.ceil(min_required_leverage))))
        actual_margin_required = adjusted_notional / recommended_leverage

        # 4. Liquidation Price Estimation
        # Maintenance Margin Rate approx 0.5% (Binance Tier 1)
        mmr = 0.005
        if is_long:
            # Long Liq Price = Entry * (1 - (1/Lev) + mmr)
            liq_price = entry_price * (1.0 - (1.0 / recommended_leverage) + mmr)
            liq_safe = liq_price < stop_loss_price
        else:
            # Short Liq Price = Entry * (1 + (1/Lev) - mmr)
            liq_price = entry_price * (1.0 + (1.0 / recommended_leverage) - mmr)
            liq_safe = liq_price > stop_loss_price

        # 5. Take Profit Targets & Net Profit Estimation
        tp1_price = take_profit_1 or (entry_price + (1.5 * price_diff) if is_long else entry_price - (1.5 * price_diff))
        tp2_price = take_profit_2 or (entry_price + (2.5 * price_diff) if is_long else entry_price - (2.5 * price_diff))

        tp1_diff = abs(tp1_price - entry_price)
        gross_profit_tp1 = adjusted_quantity * tp1_diff
        exit_fee_tp1 = (adjusted_quantity * tp1_price) * fee_rate
        net_profit_tp1 = gross_profit_tp1 - entry_fee_actual - exit_fee_tp1

        tp2_diff = abs(tp2_price - entry_price)
        gross_profit_tp2 = adjusted_quantity * tp2_diff
        exit_fee_tp2 = (adjusted_quantity * tp2_price) * fee_rate
        net_profit_tp2 = gross_profit_tp2 - entry_fee_actual - exit_fee_tp2

        net_rr_ratio = round(net_profit_tp1 / net_risk_loss, 2) if net_risk_loss > 0 else 1.5

        # 6. Risk Warnings & Conservative Alternative
        warnings = []
        is_aggressive = risk_percent >= 15.0
        if is_aggressive:
            warnings.append(
                f"CRITICAL RISK WARNING: Planning {risk_budget:.2f} USDT risk on a {account_equity:.2f} USDT account "
                f"represents {risk_percent:.1f}% equity risk per trade. 3 consecutive losses will draw down 60% of capital!"
            )
        if not liq_safe:
            warnings.append(
                f"LIQUIDATION WARNING: Calculated liquidation price (${liq_price:,.2f}) occurs BEFORE or extremely close "
                f"to your stop-loss (${stop_loss_price:,.2f}). Lower leverage or tighten stop distance is mandatory!"
            )

        conservative_budget = account_equity * 0.03 # 3% conservative
        conservative_quantity = conservative_budget / max(unit_risk_with_costs, 1e-6)

        # 7. Indian Tax & Statutory Cost Estimates
        gst_on_trading_fees = (entry_fee_actual + exit_fee_tp1) * 0.18 if exchange.upper() == "COINDCX" else 0.0
        tax_30_percent_tp1 = max(0.0, net_profit_tp1 * 0.30)
        net_after_tax_tp1 = net_profit_tp1 - tax_30_percent_tp1

        return {
            "account_equity_usdt": account_equity,
            "risk_budget_usdt": risk_budget,
            "risk_percent_of_account": round(risk_percent, 2),
            "is_risk_aggressive": is_aggressive,
            "direction": "LONG" if is_long else "SHORT",
            "position_sizing": {
                "adjusted_quantity": round(adjusted_quantity, 4),
                "notional_value_usdt": round(adjusted_notional, 2),
                "required_initial_margin_usdt": round(actual_margin_required, 2),
                "recommended_leverage": f"{recommended_leverage}x",
                "estimated_liquidation_price": round(liq_price, 2),
                "is_liquidation_safe": liq_safe
            },
            "trade_levels": {
                "entry_price": round(entry_price, 2),
                "stop_loss_price": round(stop_loss_price, 2),
                "take_profit_1": round(tp1_price, 2),
                "take_profit_2": round(tp2_price, 2)
            },
            "pnl_and_costs": {
                "total_estimated_costs_at_stop": round(entry_fee_actual + exit_fee_actual_sl + slippage_actual, 4),
                "entry_fee_usdt": round(entry_fee_actual, 4),
                "exit_fee_sl_usdt": round(exit_fee_actual_sl, 4),
                "estimated_slippage_usdt": round(slippage_actual, 4),
                "maximum_planned_loss_usdt": round(net_risk_loss, 2),
                "remaining_equity_after_sl": round(max(0.0, account_equity - net_risk_loss), 2),
                "target_1_gross_profit": round(gross_profit_tp1, 2),
                "target_1_net_profit": round(net_profit_tp1, 2),
                "target_2_net_profit": round(net_profit_tp2, 2),
                "net_risk_reward_ratio": f"1 : {net_rr_ratio}"
            },
            "statutory_and_tax_estimates": {
                "exchange": exchange.upper(),
                "gst_on_commission_usdt": round(gst_on_trading_fees, 4),
                "india_vda_tax_tp1_30pct": round(tax_30_percent_tp1, 2),
                "net_profit_after_indian_vda_tax": round(net_after_tax_tp1, 2),
                "regulatory_notice": "Under Indian Income Tax Act Sec 115BBH, VDA transfer profits are taxed at 30% without loss set-off. Consult a qualified CA for derivatives specific categorization."
            },
            "conservative_alternative": {
                "recommended_risk_percent": "3.0%",
                "conservative_budget_usdt": round(conservative_budget, 2),
                "conservative_quantity": round(conservative_quantity, 4),
                "conservative_margin_usdt": round((conservative_quantity * entry_price) / recommended_leverage, 2)
            },
            "warnings": warnings
        }

risk_manager = ProfessionalRiskManager()
