[SKILL.md](https://github.com/user-attachments/files/36744096/SKILL.md)

---
name: nifty-tradetron-backtest-audit
description: Systematic Tradetron FastBT backtesting, SEBI 4% expiry ELM margin auditing, Excel audit logging, and live deployment tracking for Nifty 50 and Sensex intraday options spreads. Use whenever the user uploads Tradetron Positions Excel/CSV files, Upstox F&O P&L or contract notes, shares Tradetron Condition Builder or Dashboard screenshots, asks for backtest verdicts, live trade audits, fee-adjusted P&L math, DTE/time/year slicing, lot scaling SOP (1x to 20x), BSE Sensex 20->25 lot updates, or updating the Trade_Journal_2027_Live_Master workbook.
---
# Nifty Tradetron Backtest & Live Audit (ELM & Repair-Once Corrected Dec 2026)

Enforce a rigorous, fee-aware, **SEBI-margin-accurate**, and **bug-proof** backtesting, live-fill auditing, and lot-scaling pipeline on Tradetron + Upstox for Nifty 50 and Sensex options spreads, keeping all verified production metrics, panic-proof drawdown matrices, scaling SOPs, and reload rules intact across sessions.

## Mandatory Pre-Analysis & Production Reality Checklist (Apply to EVERY Analysis)

Whenever auditing a backtest, reviewing Condition Builder screenshots, estimating capital/ROC, designing scaling tables, or checking go-live readiness, explicitly verify ALL of the following before issuing any verdict or sign-off:

1.  **True DTE-Specific Margin (`4%` vs `2%` ELM):** For `0 DTE` short options, SEBI mandates **`2%` base ELM + `2%` additional expiry-day ELM = `4%` total ELM** on notional (`Notional × 0.04 + Spread Width × Qty`), NOT reduced by buying a hedge leg. For non-expiry (`1–4 DTE`), use `2%` base ELM + Spread Width. Never compute ROC on non-expiry margin estimates (`₹50k/L`) for a `0 DTE` bot—always compute against true expiry-day margin and require live Upstox expiry-day Basket verification.
2.  **Upfront Cash, Collateral & Pledge Rules:** Factor `100%` upfront Buy-leg cash, intraday `100%` collateral vs EOD `50:50` cash rule, CDSL pledge fee (`₹20+GST/scrip`) and credit delay (`5–15 min`, `8:30 AM – 4:00 PM`), plus same-minute margin release lag between sequential sets.
3.  **Exchange Lot Size & Freeze Limit Audits:** Check latest NSE/BSE circulars (Nifty `65 qty`, freeze `27 lots / 1,755 qty`; Sensex `20 -> 25 qty` Jan 2027 via BSE Notice `20260930-58`, freeze `40 lots / 1,000 qty`), and flag calendar-spread expiry-day hedge removal.
4.  **Broker & Connector Verification (Both Sides):** Confirm exchange segment routing (`NFO`, `BFO`) on BOTH Broker Developer API AND Tradetron's live broker connector card/human support—never trust a plan bundle or deploy dropdown alone.
5.  **SEBI Algo Framework & Sequential Execution Traps:** Daily `3:30 AM` token reset, Static IP `1-edit/week` lock on Upstox (editing invalidates active token), `Immediate Fill` limit orders (slippage risk on fast candles), **NO same-block Buy+Sell concurrent dispatch** (must use Entry Buy -> `Repair Once` Sell), and Tradetron's partial-rejection auto-exit (`Exited` state blocking subsequent sets until manually `Reactivated`).
6.  **Full Cost, Slippage & Tax Accounting:** Deduct exact Upstox per-order brokerage + statutory charges, realistic slippage (`₹32.5/L` Nifty, `₹40/L` Sensex Dec / `₹50/L` Jan 27+), `₹472/mo` Tradetron+Static IP, annual **`31.2%` slab tax** on F&O profits, and **`13%` LTCG** on equity MF gains above `₹1.25L`.
7.  **Statistical & Plumbing Forensics:** Verify `1-Min` SL overshoot, `Entry + Repair Once` combined Set-level P&L tracking, zero `MornOpen` simultaneous margin overlaps, zero strategy-level P&L collisions, CE vs PE asymmetry, calendar-year stability, walk-forward anti-overfitting discipline on sweeps, and Monte Carlo `-25%` edge-decay stress tests.

## Known Tradetron & Live Execution Bugs Audit Gate (NEVER REPEAT)

Always audit Condition Builder screenshots, JSON exports, and FastBT trade logs against every bug encountered in prior builds and live runs:

  - **Bug 1 — Concurrent-Leg RMS Race Condition (Dec 22, 2026 Counters 2 & 3):** Putting `Buy` hedge and `Sell` short in the same **Entry** block causes Tradetron to fire both legs concurrently; Upstox RMS rejects the short leg for naked margin before the Buy settles. **Audit Rule:** Reject any live credit/debit spread where Buy and Sell sit in the same Entry block. Enforce: **Buy hedge ONLY in Entry -> Sell short in `Repair Once`** gated on `Traded Instrument (Entry, Buy leg) Quantity > 0` + `Condition Checking = Continuously` + `Exit Shorts first = Yes`.
  - **Bug 2 — Exit P&L Omitting `Repair Once` Leg:** After moving the short leg to `Repair Once`, Set Exit formulas referencing only `Entry` P&L break SL/Target exits. **Audit Rule:** Confirm every Set Exit sums BOTH `Entry` and `Repair Once` instrument P&Ls, and verify `1-Min` FastBT trade count & P&L parity against the pre-refactor baseline before touching any parameters.
  - **Bug 3 — Incomplete Candle / Offset `0` Day-Candle `0-Trade` Bug (Dec 19 ORB/Fade builds):** Offset `0` on unclosed daily/intraday bars blocks triggers until EOD. **Audit Rule:** Flag any `Position(..., 0)` or unclosed candle reference; require closed bar offsets (`-1`) or completed time windows (`ORB 09:15–09:29`).
  - **Bug 4 — Runtime Variable Init & Case-Sensitivity Bug:** Missing initializers or miscapitalized variables (`DailyTradeCount`, `MornOpen`) silently cause `0 trades` or overlapping sessions. **Audit Rule:** Verify exact case-sensitive spelling and explicit reset logic across Entry, Exit, and Universal Exit.
  - **Bug 5 — Futures vs. Spot Signal Mismatch:** Calling `VWAP` on Spot index (no volume) or mixing Futures signals with mismatched Spot price levels causes `0 trades` or wrong triggers. **Audit Rule:** Ensure volume/VWAP signals strictly reference **Futures**.
  - **Bug 6 — Mixing Plumbing Fixes with Parameter Sweeps / Overfitting:** Never change SL/Target/strike parameters during a plumbing verification backtest, and never approve "highest-profit" sweep winners without out-of-sample walk-forward validation.

## LIVE DEPLOYED PRODUCTION BOT (ACTIVE 20 Dec 2026; DAY-1 ELM & REPAIR-ONCE AUDIT 22 Dec 2026)

  - **Active Live Bot (Deployed 23 Dec 2026 — replaces legacy `SID 1000355110`):** `UNIFIED_06C_04C_MTWF_V1` | **SID:** `1000413718` | **Template:** `999808242` | **Status:** `Live Auto`, `1x`, Broker: `Upstox` (`NFO` + **`BFO` Sensex CONFIRMED live by Hemant, Tradetron Support, 23 Dec 2026**). Paper sleeve: `LAB_P4_02_MCX_CRUDEOILM_1H_V1` (`SID 1000413618`, `Live Offline`).
  - **Retired Legacy Strategy (Historical Baseline):** `NIFTY_SENSEX_FINAL_0DTE_BOT` | **Old SID:** `1000355110` (replaced 23 Dec 2026).
  - **Execution Settings (v15 SOP):** All 5 Sets restructured with **Buy hedge in `Entry`** and **Sell short in `Repair Once`** (`Traded Instrument Qty > 0`, `Condition Checking = Continuously`), Set Exit P&L summing both `Entry` + `Repair Once` legs, `Initiation price = Immediate Fill`, `Exit Shorts first = Yes`, `Exit strategy on error = Yes`, `Stop Looping = 5`, `Universal Exit = 1505`, `Reactivate after 12 hours`.
  - **Subscription & True Margin Reality:** Tradetron Starter (`₹300+GST`) + Upstox Virtual Server Static IP (`₹100+GST`, valid till `20 Jan 2027`) = `₹472/month`. Day-1 live test (`22 Dec 2026`) proved: (a) Counter 1 (`09:45 AM`) Nifty `1x` `0 DTE` spread requires **`~₹76,050`** bare margin (`4%` ELM `₹66,300` + `150-pt` spread `₹9,750`), causing a `₹13,144.17` shortfall on `₹63.2k` funds (auto-exited flat `-₹3.25` gross); (b) Counters 2 & 3 (`12:35 PM`) hit concurrent-leg RMS naked-margin rejection until fixed via `Repair Once`. **Safe `1x` usable margin = `₹90k` (Dec 2026) -> `₹1.05L` (Jan 2027+ 25-lot Sensex `~₹92.8k` bare margin).**
  - **Master Live Workbook on Google Drive:** **`Trade_Journal_2027_Live_Master_v14.xlsx` / v15 SOP** (7 tabs: `Live_Trade_Ledger`, `Monthly_Summary_2027`, `Lot_Scaling_and_SOP`, `Panic_Proof_Drawdown_Matrix`, `Backtest_Final_Audit`, `PreLive_Margin_and_Checks` with live 4% ELM calculator & checklist, `Routine_Alarms_and_Balance`). Backtest companion: `Trade_Journal_2027_Backtest_Audit_v13_ELM_CORRECTED_2026_12_22.xlsx`.

## Verified Production Backtest Baseline (`positions-999645450261220.xlsx`, `10 Aug 2023 – 05 Nov 2026`, `1-Min`)

  - **Totals (`186` trades across `169` days = `4.77 tr/mo`, `0` logic bugs):** `66.1%` WR (`123W/63L`), `+₹59,082.25` gross (`+₹317.65/tr`), `1.98` PF, `-₹3,809` Trade Gross DD (`-₹3,721` Daily DD), Max 5-loss streak.
  - **Set-by-Set:**
      - `Set 1` (Nifty Tue Morn `CE`, `09:35-10:30`, `14:45` Exit): `91` tr, `61.5%` WR, `+₹26,887` (`1.84` PF)
      - `Set 2` (Nifty Tue Aft `PE`, `12:35-13:15`, `MornOpen == 0`): `26` tr, `73.1%` WR, `+₹9,220` (`2.83` PF)
      - `Set 3` (Nifty Tue Aft `CE`, `12:35-13:15`, `MornOpen == 0`): `19` tr, `73.7%` WR, `+₹6,380` (`2.03` PF)
      - `Set 4` (Sensex Thu Aft `PE`, `12:35-13:15`, `400-pt` width): `25` tr, `72.0%` WR, `+₹9,245` (`2.09` PF)
      - `Set 5` (Sensex Thu Aft `CE`, `12:35-13:15`, `400-pt` width): `25` tr, `64.0%` WR, `+₹7,350` (`1.90` PF)
  - **ELM-Corrected Live Auto Scaling & Panic Matrix (Zero MF, Incl. Upstox Fees, Slippage, & `₹472/mo` TT+IP; Jan 2027+ Safe Cap = `₹1.05L/lot`):**
      - `1x` (`₹90k` Dec / `₹1.05L` Jan 27+): `+₹211/mo` (`2.4%` hist / `3.3%` w/ 25-SX), Worst 1M `-₹4,003`, Worst 2M `-₹4,872`, Monthly DD `-₹14,554`, **Kill Switch `-₹9,500`**.
      - `2x` (`₹2.10L` safe cap): `+₹1,342/mo` (`7.7%` / `8.6%`), Monthly DD `-₹15,398`, **Kill Switch `-₹18,000`**.
      - `4x` (`₹4.20L` safe cap): `+₹3,603/mo` (`10.3%` / `11.2%`), Monthly DD `-₹20,309`, **Kill Switch `-₹32,000`**.
      - `10x` (**`₹10.50L` safe ceiling**): `+₹10,389/mo` (`11.9%` / `12.8%`), Monthly DD `-₹43,708`, **Kill Switch `-₹75,000`**.
      - `20x` (`₹21.00L` safe cap): `+₹21,698/mo` (`12.4%` / `13.3%`), Monthly DD `-₹82,705`, **Kill Switch `-₹1,40,000`**. Do NOT exceed `10x` on `₹10L` or `27L` Nifty (`1,755` freeze) / `40L` Sensex (`1,000` freeze).

## Mandatory Tradetron Reload SOP (For BSE `20 -> 25` & Any Lot Change)

1.  Go to **Strategies -> Deployed -> `UNIFIED_06C_04C_MTWF_V1` (`SID 1000413718`; legacy `SID 1000355110` retired) -> `⋮` menu -> `Pause` -> `Exit`** (confirm `0 open`).
2.  Edit Strategy & click **Update** (Save):
      - **Jan 2027 BSE `20 -> 25` Revision (`Notice 20260930-58`, first 25-lot expiry Thu Jan 7, 2027):** Change ONLY Set 4 & Set 5 exits from `-750/+1200` to **`-950/+1500`** (keep Nifty Sets 1-3 at `-750/+1200`) and verify Upstox usable margin `>= ₹1.05L`.
      - **Scaling Multiplier (`1x -> 2x -> 4x -> 10x -> 20x`):** Scale ALL 5 Set exits linearly (`2x`: Nifty `-1500/+2400`, Sensex `-1900/+3000`; `4x`: Nifty `-3000/+4800`, Sensex `-3800/+6000`; `10x`: Nifty `-7500/+12000`, Sensex `-9500/+15000`; `20x`: Nifty `-15000/+24000`, Sensex `-19000/+30000`).
3.  Back on **Deployed**: update **Multiplier** if scaling, verify live expiry-day margin on Upstox Basket, then click **`Reactivate`**.

## Weekly Live Audit Workflow (Sundays 11:00 AM IST Only; Week-1 Dec 22 & 24 Exception)

1.  User uploads **Tradetron Reports CSV** (`tradetron.tech/user/reports`) + **Upstox F&O P&L Excel** or **Digital Contract Note PDF**.
2.  Compute exact per-trade slippage (`Upstox Actual Gross - Tradetron Gross`), actual Upstox charges, cumulative net P&L, drawdown vs Hard Kill Switch (`-₹9,500` on 1x), and check graduation gates (`>= 10-15` live trades, slippage `<= 1.0 pt` Nifty / `<= 3-4 pts` Sensex, **`₹2.10L` usable margin** with `₹25k+` cash).
3.  Update the master live workbook in Drive with the new live rows (log any execution/margin rejection events in `PreLive_Margin_and_Checks`) and run a 2-minute Backend Job-Switch Balance check.

---

## 26 Dec 2026 Sync Addendum — 12-Point Failure Gate & Calibrated Kill Switch
- Enforce the **12-Point Algo Failure & Anti-Overfitting Gate** (`Algo_Failure_Modes_Checklist`, ID `1CJadsxhD_IYiQ7QQdQOFr0Dy0kD4y31agljY2owSrpc`).
- **Combined `1x` Live Kill Switch (`SID 1000413718`):** **`-₹17,500`** (`06C`-only = `-₹9,500`).
- **Default Costing:** Upstox **`₹20/order + 18% GST`** + `0.15%` Sell STT + realistic RT slippage (`₹10/order` API side-by-side).
- **Upstox BFO (Sensex):** **CONFIRMED LIVE** (23 Dec 2026). **Set 8 (`01C`):** **DROPPED**. **Set 7 (`P3-06`):** **PARKED**. Draft **`UNIFIED_06C_1L_04C_2L_V2_2` (`999834722`)** ready (`0` errors).
