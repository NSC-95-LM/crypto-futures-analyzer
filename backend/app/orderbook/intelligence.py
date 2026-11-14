from typing import Dict, Any, List

class OrderBookIntelligenceEngine:
    """
    Analyzes live order-book depth, bid/ask liquidity clusters, 
    large resting walls, volume pressure, and spread.
    """

    @staticmethod
    def analyze_order_book(depth: Dict[str, Any]) -> Dict[str, Any]:
        bids = depth.get("bids", [])
        asks = depth.get("asks", [])

        if not bids or not asks:
            return {"error": "Incomplete depth data"}

        best_bid = float(bids[0][0])
        best_ask = float(asks[0][0])
        mid_price = (best_bid + best_ask) / 2.0
        spread = best_ask - best_bid
        spread_bps = (spread / mid_price) * 10000.0

        # Calculate volume across levels
        bid_vol_total = sum(float(q) for _, q in bids)
        ask_vol_total = sum(float(q) for _, q in asks)
        total_vol = bid_vol_total + ask_vol_total

        imbalance_ratio = bid_vol_total / (ask_vol_total if ask_vol_total > 0 else 1.0)
        bid_percent = (bid_vol_total / total_vol * 100.0) if total_vol > 0 else 50.0

        # Detect large resting limit orders ("Liquidity Walls")
        avg_bid_size = bid_vol_total / len(bids) if bids else 1.0
        avg_ask_size = ask_vol_total / len(asks) if asks else 1.0

        bid_walls = [
            {"price": float(p), "quantity": float(q), "ratio_to_avg": round(float(q) / avg_bid_size, 1)}
            for p, q in bids if float(q) > (avg_bid_size * 2.5)
        ]

        ask_walls = [
            {"price": float(p), "quantity": float(q), "ratio_to_avg": round(float(q) / avg_ask_size, 1)}
            for p, q in asks if float(q) > (avg_ask_size * 2.5)
        ]

        # Liquidity concentration (Top 5 levels vs deeper levels)
        top5_bid_vol = sum(float(q) for _, q in bids[:5])
        top5_ask_vol = sum(float(q) for _, q in asks[:5])
        immediate_imbalance = (top5_bid_vol / (top5_bid_vol + top5_ask_vol) * 100.0) if (top5_bid_vol + top5_ask_vol) > 0 else 50.0

        pressure = "STRONG_BUY_PRESSURE" if bid_percent > 65 else ("STRONG_SELL_PRESSURE" if bid_percent < 35 else "BALANCED_ORDER_BOOK")

        return {
            "mid_price": round(mid_price, 2),
            "spread": round(spread, 2),
            "spread_basis_points": round(spread_bps, 2),
            "pressure": pressure,
            "bid_total_volume": round(bid_vol_total, 3),
            "ask_total_volume": round(ask_vol_total, 3),
            "imbalance_percent_bid": round(bid_percent, 1),
            "immediate_5level_imbalance": round(immediate_imbalance, 1),
            "large_bid_walls": bid_walls[:3],
            "large_ask_walls": ask_walls[:3],
            "bids_depth_count": len(bids),
            "asks_depth_count": len(asks)
        }

