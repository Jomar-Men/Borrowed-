"""Borrowed: 12-month launch model used by the investor deck and dashboard.

All inputs below are assumptions (not results) and are labeled as such in the deck.
Catalog (site/app.js): 54 designer/streetwear pieces avg $1,539 retail / $57.80 rent; 25 watches avg $34,916 / $315. The model assumes slightly more conservative figures.
Run: python3 docs/investor/model.py  -> writes docs/investor/model.json
"""
import json, pathlib

A = {
    # --- the raise
    "raise": 60000, "equity_pct": 12,
    "use_of_funds": {"Launch inventory (45 pre-owned pieces)": 43500, "Creator Reels & paid social": 9000,
                      "Authentication, cleaning & packaging setup": 3500, "Insurance, legal & LLC": 2500, "Cash buffer": 1500},
    # --- streetwear (owned inventory)
    "sw_pieces": 45, "sw_avg_retail": 1483, "sw_buy_pct": 0.65, "sw_avg_rent": 56,
    "sw_cost_per_rental": {"Cleaning": 7, "Delivery & return": 10, "Packaging": 2, "Card fees (3%)": 1.7, "Damage & loss reserve (10%)": 5.6},
    "cycle_days": 6,  # 4-day rental + 2 days clean/turnaround -> max 5 rentals/month
    "utilization": [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.48, 0.50, 0.53, 0.55, 0.58, 0.60],
    # --- watches (consigned from owners: no capital, revenue share)
    "w_avg_rent": 318, "w_take": 0.40, "w_cost_per_rental": 25,
    "w_rentals": [3, 4, 6, 7, 9, 10, 12, 13, 15, 16, 18, 20],
    # --- fixed monthly
    "fixed": {"Creator content & ads": 1500, "Insurance": 250, "Software & hosting": 100, "Supplies & misc": 150},
    "resale_value_pct": 0.50,  # what a piece resells for after its rental life
}

def run(a=A):
    max_r = 30 / a["cycle_days"]
    sw_var = sum(a["sw_cost_per_rental"].values())
    sw_contrib = a["sw_avg_rent"] - sw_var
    w_rev = a["w_avg_rent"] * a["w_take"]
    w_contrib = w_rev - a["w_cost_per_rental"]
    fixed = sum(a["fixed"].values())
    cash = a["raise"] - sum(a["use_of_funds"].values()) + a["use_of_funds"]["Cash buffer"]
    months, cum_profit, breakeven = [], 0, None
    for i, (u, wr) in enumerate(zip(a["utilization"], a["w_rentals"]), 1):
        swr = round(a["sw_pieces"] * max_r * u)
        rev = swr * a["sw_avg_rent"] + wr * w_rev
        gmv = swr * a["sw_avg_rent"] + wr * a["w_avg_rent"]
        contrib = swr * sw_contrib + wr * w_contrib
        profit = contrib - fixed
        cum_profit += profit; cash += profit
        if breakeven is None and profit > 0: breakeven = i
        months.append({"month": i, "streetwear_rentals": swr, "watch_rentals": wr, "rentals": swr + wr,
                       "gmv": round(gmv), "revenue": round(rev), "contribution": round(contrib),
                       "fixed": fixed, "profit": round(profit), "cash": round(cash)})
    piece_cost = a["sw_avg_retail"] * a["sw_buy_pct"]
    unit = {
        "piece_cost": round(piece_cost), "avg_rent": a["sw_avg_rent"], "var_cost": round(sw_var, 1),
        "contribution": round(sw_contrib, 1), "contribution_margin": round(sw_contrib / a["sw_avg_rent"], 3),
        "rentals_to_payback": round(piece_cost / sw_contrib, 1),
        "rentals_to_payback_with_resale": round((piece_cost - a["sw_avg_retail"] * a["resale_value_pct"]) / sw_contrib, 1),
        "resale_value": round(a["sw_avg_retail"] * a["resale_value_pct"]),
        "watch_take": round(w_rev), "watch_contribution": round(w_contrib),
        "rent_pct_of_retail": round(a["sw_avg_rent"] / a["sw_avg_retail"], 3),
    }
    y = {k: sum(m[k] for m in months) for k in ("rentals", "gmv", "revenue", "contribution", "profit")}
    y["breakeven_month"] = breakeven; y["month12_revenue"] = months[-1]["revenue"]; y["month12_profit"] = months[-1]["profit"]
    y["end_cash"] = months[-1]["cash"]; y["min_cash"] = min(m["cash"] for m in months)
    y["inventory_resale_value"] = round(a["sw_pieces"] * a["sw_avg_retail"] * a["resale_value_pct"])
    return {"assumptions": a, "unit": unit, "months": months, "year1": y,
            "post_money": round(a["raise"] / (a["equity_pct"] / 100))}

if __name__ == "__main__":
    out = run()
    p = pathlib.Path(__file__).with_name("model.json"); p.write_text(json.dumps(out, indent=1))
    print(json.dumps({"unit": out["unit"], "year1": out["year1"], "post": out["post_money"]}, indent=1))
    for m in out["months"]: print(m)
