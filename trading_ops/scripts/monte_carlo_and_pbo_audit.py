"""
Phase 1 (₹0) — Monte Carlo, Slippage Stress & Multiple-Testing Robustness Audit
Pure Python stdlib (zero external dependencies — runs anywhere).

Cost Model (Conservative Default):
  - Upstox ₹20/order + 18% GST = ₹23.60/order (₹10/order + 18% GST = ₹11.80/order reported side-by-side)
  - FY 2026-27 Sell STT = 0.15% on sell turnover
  - Realistic RT Slippage = ₹32.50 per 4-order NF spread (₹8.125/ord) | ₹45.00 per 4-order SX spread (₹11.25/ord)
  - Platform Fee = ₹472/mo (₹5,664/yr) Tradetron Starter + Static IP
"""

import csv
import math
import os
import random
import statistics
from collections import defaultdict
from datetime import datetime

SEED = 42
N_SIMS = 10000
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "trading")
OUT_MD = os.path.join(DATA_DIR, "MC_ROBUSTNESS_AUDIT_2026_12_26.md")


def load_csv_fills(filename: str) -> list[dict]:
    path = os.path.join(DATA_DIR, filename)
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            dstr = (r.get("entry_date") or "").strip()[:10]
            if not dstr:
                continue
            price = float(r.get("price") or 0.0)
            qty = abs(float(r.get("quantity") or 0.0))
            txn = (r.get("txn_type") or "").strip().upper()
            und = (r.get("underlying") or "").strip().upper()
            rows.append({
                "date": dstr,
                "price": price,
                "qty": qty,
                "txn": txn,
                "und": und,
            })
    return rows


def aggregate_daily(rows: list[dict], brok_per_ord: float = 20.0, slip_mult: float = 1.0) -> list[dict]:
    buckets = defaultdict(lambda: {"gross": 0.0, "stt": 0.0, "brok_gst": 0.0, "slip": 0.0, "orders": 0})
    for r in rows:
        b = buckets[r["date"]]
        if r["txn"] == "S":
            val = r["price"] * r["qty"]
            b["gross"] += val
            b["stt"] += val * 0.0015
        else:
            b["gross"] -= r["price"] * r["qty"]
        b["brok_gst"] += brok_per_ord * 1.18
        b["slip"] += (11.25 if "SENSEX" in r["und"] else 8.125) * slip_mult
        b["orders"] += 1

    out = []
    for d in sorted(buckets.keys()):
        b = buckets[d]
        net = b["gross"] - b["stt"] - b["brok_gst"] - b["slip"]
        out.append({"date": d, "gross": b["gross"], "stt": b["stt"], "brok_gst": b["brok_gst"], "slip": b["slip"], "orders": b["orders"], "net": net})
    return out


def percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def max_dd_and_uw(pnl: list[float]) -> tuple[float, int]:
    eq = 0.0
    peak = 0.0
    max_dd = 0.0
    uw = 0
    max_uw = 0
    for x in pnl:
        eq += x
        if eq >= peak:
            peak = eq
            uw = 0
        else:
            dd = eq - peak
            if dd < max_dd:
                max_dd = dd
            uw += 1
            if uw > max_uw:
                max_uw = uw
    return max_dd, max_uw


def equity_r2(pnl: list[float]) -> float:
    n = len(pnl)
    if n < 3:
        return 0.0
    eq = []
    s = 0.0
    for x in pnl:
        s += x
        eq.append(s)
    mx = (n - 1) / 2.0
    my = sum(eq) / n
    num = sum((i - mx) * (y - my) for i, y in enumerate(eq))
    denx = sum((i - mx) ** 2 for i in range(n))
    deny = sum((y - my) ** 2 for y in eq)
    if denx <= 0 or deny <= 0:
        return 0.0
    r = num / math.sqrt(denx * deny)
    return r * r


def inv_norm(p: float) -> float:
    t = math.sqrt(-2.0 * math.log(1.0 - p))
    return t - (2.30753 + 0.27061 * t) / (1.0 + 0.99229 * t + 0.04481 * t * t)


def deflated_sharpe(pnl: list[float], days_per_yr: float, n_trials: int) -> tuple[float, float, float]:
    n = len(pnl)
    if n < 5:
        return 0.0, 0.0, 0.0
    std = statistics.stdev(pnl)
    if std == 0:
        return 0.0, 0.0, 0.0
    sr_daily = statistics.mean(pnl) / std
    sr_ann = sr_daily * math.sqrt(days_per_yr)
    gamma = 0.5772156649
    z1 = inv_norm(1.0 - 1.0 / n_trials)
    z2 = inv_norm(1.0 - 1.0 / (n_trials * math.e))
    sr_star = ((1.0 - gamma) * z1 + gamma * z2) / math.sqrt(n)
    z = (sr_daily - sr_star) * math.sqrt(max(n - 1, 1))
    dsr_prob = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0))) * 100.0
    haircut_sr = max(0.0, (sr_daily - sr_star) * math.sqrt(days_per_yr))
    return sr_ann, dsr_prob, haircut_sr


def run_suite(name: str, daily: list[dict], kill_switch: float) -> dict:
    rng = random.Random(SEED)
    pnl = [d["net"] for d in daily]
    gross = [d["gross"] for d in daily]
    n_days = len(pnl)
    d0 = datetime.strptime(daily[0]["date"], "%Y-%m-%d")
    d1 = datetime.strptime(daily[-1]["date"], "%Y-%m-%d")
    span_yrs = max((d1 - d0).days / 365.25, 0.25)
    days_per_yr = n_days / span_yrs
    n_fwd = max(1, int(round(days_per_yr)))

    hist_dd, hist_uw = max_dd_and_uw(pnl)
    r2 = equity_r2(pnl)
    sp = sorted(pnl, reverse=True)
    ex_top3 = sum(pnl) - sum(sp[:3]) if n_days > 3 else 0.0
    ex_top5 = sum(pnl) - sum(sp[:5]) if n_days > 5 else 0.0
    sr_ann, dsr35, hsr35 = deflated_sharpe(pnl, days_per_yr, 35)
    _, dsr14, hsr14 = deflated_sharpe(pnl, days_per_yr, 14)

    # MC-1: Daily Reshuffle
    mc1_dd = []
    mc1_uw = []
    base = list(pnl)
    for _ in range(N_SIMS):
        rng.shuffle(base)
        dd, uw = max_dd_and_uw(base)
        mc1_dd.append(dd)
        mc1_uw.append(uw)
    mc1_dd.sort()
    mc1_uw.sort()

    # MC-2: Standard Bootstrap 1-Yr Forward
    mc2_pnl = []
    mc2_dd = []
    for _ in range(N_SIMS):
        samp = rng.choices(pnl, k=n_fwd)
        mc2_pnl.append(sum(samp) - 5664.0)
        dd, _ = max_dd_and_uw(samp)
        mc2_dd.append(dd)
    mc2_pnl.sort()
    mc2_dd.sort()

    # MC-3: Block Bootstrap (5 & 10 active days)
    mc3 = {}
    for blk in (5, 10):
        b_pnl = []
        b_dd = []
        n_blocks = int(math.ceil(n_fwd / blk))
        max_start = max(n_days - blk, 1)
        for _ in range(N_SIMS):
            samp = []
            for _ in range(n_blocks):
                s = rng.randrange(0, max_start)
                samp.extend(pnl[s : s + blk])
            samp = samp[:n_fwd]
            b_pnl.append(sum(samp) - 5664.0)
            dd, _ = max_dd_and_uw(samp)
            b_dd.append(dd)
        b_pnl.sort()
        b_dd.sort()
        mc3[blk] = {
            "med": percentile(b_pnl, 50),
            "p95_dd": percentile(b_dd, 5),
            "p_loss": sum(1 for x in b_pnl if x < 0) / N_SIMS * 100.0,
            "p_kill": sum(1 for x in b_dd if x <= kill_switch) / N_SIMS * 100.0,
        }

    return {
        "name": name,
        "span_yrs": span_yrs,
        "n_days": n_days,
        "total_gross": sum(gross),
        "total_net": sum(pnl),
        "ann_net": sum(pnl) / span_yrs - 5664.0,
        "hist_dd": hist_dd,
        "hist_uw": hist_uw,
        "mc1_med_dd": percentile(mc1_dd, 50),
        "mc1_p95_dd": percentile(mc1_dd, 5),
        "mc1_p99_dd": percentile(mc1_dd, 1),
        "mc1_p95_uw": percentile(mc1_uw, 95),
        "mc2_med": percentile(mc2_pnl, 50),
        "mc2_p5": percentile(mc2_pnl, 5),
        "mc2_p_loss": sum(1 for x in mc2_pnl if x < 0) / N_SIMS * 100.0,
        "mc2_p_kill": sum(1 for x in mc2_dd if x <= kill_switch) / N_SIMS * 100.0,
        "r2": r2,
        "ex_top3": ex_top3,
        "ex_top5": ex_top5,
        "sr_ann": sr_ann,
        "dsr35": dsr35,
        "hsr35": hsr35,
        "dsr14": dsr14,
        "mc3": mc3,
    }


def main():
    f_06e = load_csv_fills("positions-999672926261223.csv")
    f_04c = load_csv_fills("positions-999673838261223.csv")
    f_live_proxy = f_06e + f_04c
    f_master_v2 = load_csv_fills("positions-999680830261224.csv")
    f_01c = load_csv_fills("positions-999679234261224.csv")

    suites = [
        ("Live Proxy (06E + 04C, ₹20/ord)", aggregate_daily(f_live_proxy, 20.0, 1.0), -9500.0),
        ("Live Proxy (06E + 04C, ₹10 API)", aggregate_daily(f_live_proxy, 10.0, 1.0), -9500.0),
        ("MASTER-V2 (All 8 Sets, ₹20/ord)", aggregate_daily(f_master_v2, 20.0, 1.0), -20000.0),
        ("MASTER-V2 (All 8 Sets, ₹10 API)", aggregate_daily(f_master_v2, 10.0, 1.0), -20000.0),
        ("MC-4 Style Bucket: Buyer Only (01C SX CE, ₹20)", aggregate_daily(f_01c, 20.0, 1.0), -9500.0),
    ]
    results = [run_suite(n, d, ks) for n, d, ks in suites]

    # MC-5 Stress Matrix on MASTER-V2 (₹20/ord)
    stress_rows = []
    for sm in (1.0, 1.5, 2.0):
        d = aggregate_daily(f_master_v2, 20.0, slip_mult=sm)
        d0 = datetime.strptime(d[0]["date"], "%Y-%m-%d")
        d1 = datetime.strptime(d[-1]["date"], "%Y-%m-%d")
        span = max((d1 - d0).days / 365.25, 0.25)
        tot_gross = sum(x["gross"] for x in d)
        tot_costs = sum(x["stt"] + x["brok_gst"] + x["slip"] for x in d)
        for decay in (0.0, 0.25, 0.40):
            net_tot = tot_gross * (1.0 - decay) - tot_costs
            stress_rows.append((sm, decay, net_tot, net_tot / span - 5664.0))

    lines = [
        f"# Phase 1 (₹0) — Monte Carlo & PBO Robustness Audit ({datetime.now().strftime('%Y-%m-%d %H:%M IST')})",
        "",
        "## 1. Summary Table (MC-1 Daily Reshuffle, MC-2 1Y Bootstrap, Haircut Sharpe)",
        "",
        "| Portfolio | Span | Days | Total Net ₹ | Ann Net post-Starter ₹ | Hist DD ₹ | MC-1 95% DD ₹ | MC-1 99% DD ₹ | MC-2 Med 1Y ₹ | MC-2 P5 1Y ₹ | P(12m Loss) | P(Kill) | R² | Ex-Top-3 ₹ | Ann SR | DSR (35/14) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r['name']} | {r['span_yrs']:.2f}y | {r['n_days']} | ₹{r['total_net']:,.0f} | ₹{r['ann_net']:,.0f} | "
            f"₹{r['hist_dd']:,.0f} | ₹{r['mc1_p95_dd']:,.0f} | ₹{r['mc1_p99_dd']:,.0f} | ₹{r['mc2_med']:,.0f} | ₹{r['mc2_p5']:,.0f} | "
            f"{r['mc2_p_loss']:.1f}% | {r['mc2_p_kill']:.1f}% | {r['r2']:.3f} | ₹{r['ex_top3']:,.0f} | {r['sr_ann']:.2f} | "
            f"{r['dsr35']:.1f}% / {r['dsr14']:.1f}% |"
        )

    lines.extend([
        "",
        "## 2. MC-3 Block Bootstrap (Preserving Multi-Week Loss Clusters)",
        "",
        "| Portfolio | Block = 5d (Med 1Y / P95 DD / P(Loss) / P(Kill)) | Block = 10d (Med 1Y / P95 DD / P(Loss) / P(Kill)) |",
        "|---|---|---|",
    ])
    for r in results:
        b5, b10 = r["mc3"][5], r["mc3"][10]
        lines.append(
            f"| {r['name']} | ₹{b5['med']:,.0f} / ₹{b5['p95_dd']:,.0f} / {b5['p_loss']:.1f}% / {b5['p_kill']:.1f}% | "
            f"₹{b10['med']:,.0f} / ₹{b10['p95_dd']:,.0f} / {b10['p_loss']:.1f}% / {b10['p_kill']:.1f}% |"
        )

    lines.extend([
        "",
        "## 3. MC-5 Slippage & Edge-Decay Stress Matrix (MASTER-V2, ₹20/order + 0.15% Sell STT)",
        "",
        "| Slippage Mult | Gross Edge Decay | 3.29Y Net ₹ | Ann Net post-Starter ₹ |",
        "|---:|---:|---:|---:|",
    ])
    for sm, decay, net_tot, ann_post in stress_rows:
        lines.append(f"| {sm:.1f}x | -{int(decay*100)}% | ₹{net_tot:,.0f} | ₹{ann_post:,.0f} |")

    r_01c = results[-1]
    set8_verdict = "PASS" if (r_01c["r2"] >= 0.50 and r_01c["ex_top3"] > 0) else "DROP"
    lines.extend([
        "",
        "## 4. Early Gate Check — Set 8 (`01C` Sensex 0 DTE CE Buyer)",
        f"- **R²:** `{r_01c['r2']:.3f}` | **Ex-Top-3 Days Net:** `₹{r_01c['ex_top3']:,.0f}` | **Ex-Top-5 Days Net:** `₹{r_01c['ex_top5']:,.0f}`",
        f"- **Verdict:** **`{set8_verdict}`** (Rule: DROP if R² < 0.50 or Ex-Top-3 turns negative).",
    ])

    report = "\n".join(lines) + "\n"
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print(f"Saved: {OUT_MD}")


if __name__ == "__main__":
    main()
