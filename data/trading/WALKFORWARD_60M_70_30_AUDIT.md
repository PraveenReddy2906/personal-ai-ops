# 60-Month Bear/Crash & Walk-Forward Audit (2021-11-19 → 2026-11-19)

**Date:** 2026-12-26 IST | **Live Bot `SID 1000413718`:** UNTOUCHED | **Wallet Spent:** `₹80` (`₹460 → ₹380` remaining)

## 1. Phase 1 (₹0) — Monte Carlo & Robustness Summary
- Full report: `MC_ROBUSTNESS_AUDIT_2026_12_26.md` (Drive ID `1mMv37wkvEsSqjq8i_5NPUgNCbBd44A1A`, GitHub commit `e14024b`).
- **Set 8 (`01C` Sensex 0 DTE CE Buyer):** **`DROP`** (`R² = 0.187 < 0.50`, `Ex-Top-3 = -₹4,446`, `68.4%` 12m loss probability post-Starter). Excluded from `MASTER_PORTFOLIO_V2_2_DRAFT`.
- **`MASTER-V2` Stress Test (₹20/ord + 0.15% Sell STT):** Stays net positive even at `2.0x` slippage + `-40%` gross edge decay (`+₹29,347` net over 3.29y, `+₹3,268/yr` post-Starter).

## 2. Phase 2 — 60-Month Nifty-Only Backtests (`2021-11-19 → 2026-11-19`, `high_low`, `Open`, `1m`)

| Strategy / Variant | Template ID | BT Job ID | Gross ₹ | TT Net ₹ | WR % | Gross DD ₹ | Net DD ₹ | Fills | Calendar Years | Verdict |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| **`04C` Mon/Fri NF 300W PE** | `999807454` | `ttbt-999699458261226` | +₹44,801 | +₹37,727 | 49.49% | -₹10,361 | -₹12,493 | 586 | `21:-231 \| 22:-3,029 \| 23:+10,881 \| 24:+8,798 \| 25:+15,216 \| 26:+13,166` | **PASS** (4/5 full yrs green; mild 2022 bear drag) |
| **`P3-06` 15:15 Overnight** | `999807622` | `ttbt-999699462261226` | +₹39,468 | +₹37,048 | 65.28% | -₹9,071 | -₹9,197 | 388 | `22:+1,232 \| 23:+14,004 \| 24:+12,555 \| 25:+2,831 \| 26:+8,846` | **PASS** (5/5 green yrs incl. 2022!) |

- `04C` 60M Report: https://tradetron.tech/bt/view/6005820649bfbbc9813bba3a3da9e287
- `P3-06` 15:15 60M Report: https://tradetron.tech/bt/view/6770970772a61e4879b75d1c8955e27a

## 3. Phase 3 — Sweep C (`P3-06` Mon→Tue Overnight Entry Timing, 60M `2021-11-19 → 2026-11-19`)

| Entry Time | Template ID | BT Job ID | Gross ₹ | TT Net ₹ | WR % | Gross DD ₹ | Net DD ₹ | Green Yrs | Report |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`15:10`** | `999832598` | `ttbt-999699542261226` | +₹31,418 | +₹28,958 | 64.95% | -₹10,982 | -₹11,112 | 3/5 (`22:-786, 25:-406`) | https://tradetron.tech/bt/view/48eb49f80b2964830d98c3418e83910f |
| **`15:15`** *(Baseline)* | `999807622` | `ttbt-999699462261226` | **+₹39,468** | **+₹37,048** | **65.28%** | **-₹9,071** | **-₹9,197** | **5/5** | https://tradetron.tech/bt/view/6770970772a61e4879b75d1c8955e27a |
| **`15:20`** | `999832602` | `ttbt-999699546261226` | **+₹40,450** | **+₹38,050** | **66.32%** | **-₹8,723** | **-₹9,130** | **5/5** | https://tradetron.tech/bt/view/ff3b4e1c0521cb640d0f1ba58d74e52c |

- **Sweep C Verdict: `PASS — HOLDING UP PLATEAU`**
  - All 3 adjacent timestamps are profitable (`64.9%–66.3%` WR).
  - `15:15` and `15:20` both achieved **5/5 green calendar years** including 2022 bear/chop.
  - **Action:** **KEEP Set 7 (`P3-06`) at `15:15`** in `MASTER_PORTFOLIO_V2_2_DRAFT`.

## 4. Final Decisions for `MASTER_PORTFOLIO_V2_2_DRAFT`
- **KEEP:** `06C` (Sets 1–5), `04C` (Set 6, `2L`), `P3-06` (Set 7, **`15:15`**).
- **DROP:** Set 8 (`01C` Sensex 0 DTE CE Buyer — failed Phase 1 MC Early Gate).
- **Mandatory Holiday Fix:** Change Universal Exit from `Week Day == 5 and Time >= 1525` to **`Week Day != 1 and Time >= 1525`**.
- **Next Optional Sweeps (Wallet ₹380 left):** Sweep A (`06C` SL/Width, ₹120) and Sweep B (`04C` ST/ADX, ₹80–₹120), plus final `₹20` `MASTER_PORTFOLIO_V2_2_DRAFT` 1-Min FastBT & `Live Offline` paper deploy.
