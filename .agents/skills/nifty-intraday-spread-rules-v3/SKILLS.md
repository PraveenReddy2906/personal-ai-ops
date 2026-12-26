[SKILL.md](https://github.com/user-attachments/files/36744292/SKILL.md)

---
name: nifty-intraday-spread-rules-v3
description: Enforce disciplined Nifty 50 and Sensex intraday hedged options spread rules, live automated 0 DTE bot management (NIFTY_SENSEX_FINAL_0DTE_BOT on Tradetron + Upstox), SEBI 4% expiry-day ELM margin checks, lot scaling SOP (1x to 20x), BSE Jan 2027 20->25 lot adjustments, panic-proof drawdown kill switches, and Excel journal tracking. Use whenever the user shares Nifty 50 or Sensex option positions, Upstox/Tradetron screenshots, live fill reviews, scaling plans, or asks for options trading guidance.
---
# Nifty & Sensex Intraday Spread Rules V3 (Live Auto Era — ELM & Repair-Once Corrected Dec 2026)

Keep all Nifty 50 and Sensex options trading guidance aligned with the user's **deployed, strictly intraday, defined-risk hedged credit spread bot (`NIFTY_SENSEX_FINAL_0DTE_BOT`, SID `1000355110`, `1x Live Auto` on Upstox)** alongside a full-time backend engineering job. Morning manual debit breakouts (`15m ORB`, `30m ORB`, `PDH/PDL`, `Failed-ORB`) are permanently retired after failing 30-to-60 month `1-Minute` FastBT audits.

## Mandatory Pre-Analysis & Pre-Deploy Reality Checklist (NEVER SKIP)

Before giving ANY margin estimate, ROC/wealth projection, scaling sign-off, or strategy review, proactively verify ALL 10 real-world possibilities:

1.  **SEBI `0 DTE` Expiry-Day Additional `+2%` ELM:** Short index options carry **`4%` total ELM** on expiry day (`2%` base + `2%` expiry surcharge, active since Nov 2024). Buying a hedge leg reduces SPAN, **NOT ELM**. Always calculate `4% × Notional + Spread Width × Qty` for `0 DTE` (`2%` ELM for non-expiry `1–4 DTE`) and verify on Upstox's live expiry-day Basket screen before deploying.
2.  **Upfront Cash & Collateral Mechanics:** Option buyers pay `100%` Buy-leg premium upfront in cash. Upstox allows `100%` intraday collateral interest-free (`50:50` cash rule applies EOD only). CDSL Native Pledge works `8:30 AM – 4:00 PM` (`5–15 min` credit, `₹20+GST/scrip`).
3.  **Scheduled Exchange Lot Revisions:** Check latest NSE/BSE circulars (Nifty `65 qty`; Sensex `20 -> 25 qty` from Jan 2027 under BSE Notice `20260930-58`). Fixed rupee Set exits MUST be scaled before the first revised expiry.
4.  **Freeze Limits & Slippage Reality:** Respect single-order freeze limits (NSE Nifty `27 lots` / `1,755 qty`; BSE Sensex `40 lots` / `1,000 qty` at 25-lot) and live bid-ask spreads (`<= 1.0 pt` Nifty, `<= 3–4 pts` Sensex).
5.  **Broker & Platform Segment Support (Both Sides):** Never assume a Tradetron plan bundle (`NSE/NFO/BFO`) or deploy dropdown means a broker's connector routes live orders. Verify BOTH broker API support AND Tradetron backend connector support (e.g., Upstox `BFO` confirmation required before Sensex live fills).
6.  **SEBI Retail Algo Framework (Apr 2026+):** Daily Upstox OAuth token expires at `3:30 AM IST`. Static IP changes on Upstox are locked to **once per week** and immediately invalidate active tokens. NEVER disconnect/edit Upstox broker config during market hours.
7.  **Mandatory `Repair Once` Leg Sequencing & Partial-Rejection Behavior (v15 Fix):** Never put `Buy` hedge and `Sell` short in the same Tradetron **Entry** block—Tradetron dispatches same-block legs concurrently, triggering Upstox RMS naked-margin rejections before the hedge settles (proved Dec 22, 2026 Counters 2 & 3). **Always** keep ONLY the **Buy hedge** in **Entry**, place the **Sell short** in **Repair Once** gated on `Traded Instrument (Entry, Buy leg) Quantity > 0` (`Condition Checking = Continuously`), sum **both** `Entry` + `Repair Once` legs in Set Exit P&L, and set `Exit Shorts first = Yes` + `Immediate Fill`. If a leg rejects, Tradetron auto-exits the hedge and sets status to **`Exited`** (blocking all later sets until fixed and manually **`Reactivated`**).
8.  **Backtest vs. Live Plumbing Traps:** Audit on `1-Min` data (SL overshoot), forbid offset `0` incomplete candles (`-1` or closed windows only), enforce exact case-sensitive runtime variable initialization (`MornOpen`, `DailyTradeCount`), keep VWAP strictly on **Futures** (never Spot), isolate Set-level P&L, and guard sequential margin release lag.
9.  **Calendar Spread & Regime Rules:** Expiry-day calendar spreads get zero margin offset; test CE vs. PE sides and calendar years independently, and require walk-forward validation on any parameter sweep.
10. **True Fees & Indian Taxes:** Always deduct brokerage, statutory charges, slippage, `₹472/mo` Tradetron+Static IP, annual **`31.2%` slab tax** on F&O profits, and **`13%` (`12.5% + 4%` cess) LTCG** on equity MFs above `₹1.25L`.

## Active Live Production Bot (Deployed 20 Dec 2026; ELM & Repair-Once Corrected 22 Dec 2026)

  - **Active Live Bot (Deployed 23 Dec 2026 — replaces retired `SID 1000355110`):** `UNIFIED_06C_04C_MTWF_V1` (`SID 1000413718`, template `999808242`), `1x Live Auto` on Upstox (`NFO` + **`BFO` Sensex CONFIRMED live by Hemant, Tradetron Support, 23 Dec 2026**). Paper sleeve: `LAB_P4_02_MCX_CRUDEOILM_1H_V1` (`SID 1000413618`, `Live Offline`).
  - **Legacy Baseline:** `NIFTY_SENSEX_FINAL_0DTE_BOT` (`SID 1000355110`, retired 23 Dec 2026).
  - **Verified `0 DTE` Margin Reality (`4%` Total ELM + Spread Width):**
      - **Nifty `1x` (`65 qty` @ `~25,500`, `150-pt` spread):** `~₹76,050` bare margin -> **Safe `1x` usable margin: `₹85k–₹90k` (`₹15k` cash)**. *(Day-1 Dec 22 `09:45 AM` Counter 1 caught `₹13,144.17` shortfall on `₹63.2k` funds -> auto-exited flat `-₹3.25`; Counters 2 & 3 at `12:35 PM` exposed concurrent-leg RMS race -> fixed via v15 `Repair Once` architecture.)*
      - **Sensex `1x` Dec 2026 (`20 qty` @ `~82,800`, `400-pt`):** `~₹74,240` bare margin -> **Safe: `₹85k–₹90k`**.
      - **Sensex `1x` Jan 2027+ (`25 qty` @ `~82,800`, `400-pt`):** `~₹92,800` bare margin -> **Safe `1x` usable margin: `₹1.05L` (`₹15k` cash)**.
  - **Exact 5-Set Architecture (Strictly `0 DTE` `Current Week`, Buy Hedge in `Entry` -> Sell Short in `Repair Once` on `Traded Qty > 0`, `Condition Checking = Continuously`, `Exit Shorts first = Yes`, `Immediate Fill`):**
      - **Set 1 (Tue Morning Nifty `CE` Only):** `09:35–10:30`, `5m` Futures `< ORB Low (09:15–09:29)` & `< VWAP`, `150-pt` Bear Call (`Entry: Buy ATM+4 CE`, `Repair Once: Sell ATM+1 CE`), combined `Entry + Repair Once` Set PNL `-750 / +1200` OR `14:45` Time Exit, sets/resets `MornOpen`. *(Morning `PE` permanently killed.)*
      - **Sets 2 & 3 (Tue Afternoon Nifty `PE` & `CE`):** `12:35–13:15`, `ORB 09:15–12:29` + VWAP, requires `MornOpen == 0`, `150-pt` credit spread (`Entry: Buy`, `Repair Once: Sell`), combined Set PNL `-750 / +1200`, `15:05` Universal Exit.
      - **Sets 4 & 5 (Thu Afternoon Sensex `PE` & `CE`):** `12:35–13:15`, `ORB 09:15–12:29` + VWAP, `400-pt` credit spread (`Entry: Buy ATM±5`, `Repair Once: Sell ATM±1`), combined Set PNL `-750 / +1200` for Dec 2026 `20 qty` -> **update to `-950 / +1500` on Sat Jan 2, 2027** for BSE's `20 -> 25` Jan 2027 lot revision (`Notice 20260930-58`). *(Sensex Morning permanently killed.)*
  - **Verified 39-Month `1-Min` Benchmark (`186` trades, `4.77 tr/mo`):** `66.1%` WR, `+₹59,082` gross (`+₹317.7/tr`), `1.98` PF, `-₹3,809` Gross DD (`-₹3,721` Daily DD). Pure trading net (incl. Upstox fees, slippage, & `₹472/mo` TT+IP) against **true `₹1.05L/lot` Jan 2027+ ELM safe capital**:
      - `1x` (`₹90k` Dec / `₹1.05L` Jan 27+): `+₹211/mo` (`2.4%` hist / `3.3%` w/ 25-lot SX)
      - `2x` (`₹2.10L` safe cap): `+₹1,342/mo` (`7.7%` / `8.6%`)
      - `4x` (`₹4.20L` safe cap): `+₹3,603/mo` (`10.3%` / `11.2%`)
      - `10x` (**`₹10.50L` safe ceiling**): `+₹10,389/mo` (`11.9%` / `12.8%`)
      - `20x` (`₹21.00L` safe cap): `+₹21,698/mo` (`12.4%` / `13.3%`)

## Mandatory Live Rules & Guardrails

1.  **Intraday Only & Defined-Risk Spreads Only:** Never advise naked buying/selling, closing only the short leg, or carrying positions overnight.
2.  **Hands-Free Execution (Do NOT Meddle Mid-Trade):** Read-only checks on Upstox/Tradetron are safe, but NEVER manually square off during normal intraday swings unless an unhedged execution error occurred. If status flips to `Exited` after a rejection, fix the root cause (e.g. margin) first and tap `Reactivate` cleanly after the current window.
3.  **Panic-Proof Drawdown & Hard Kill Switches:**
      - **`1x` (`₹90k–₹1.05L` cap):** Normal variance up to `-₹5,500`. **Hard Pause Kill Switch: `-₹9,500`.**
      - **`2x` (`₹2.10L` cap):** Normal variance up to `-₹10,500`. **Hard Kill Switch: `-₹18,000`.**
      - **`4x` (`₹4.20L` cap):** **Hard Kill Switch: `-₹32,000`.**
      - **`10x` (`₹10.50L` safe ceiling):** **Hard Kill Switch: `-₹75,000`.**
      - **`20x` (`₹21.00L` cap):** **Hard Kill Switch: `-₹1,40,000`.**
4.  **Mandatory Tradetron Reload SOP (For BSE `20 -> 25` & Any Multiplier Change):**
      - Never edit while `Active` or holding open legs.
      - Weekend / flat sequence: **Deployed -> `⋮` menu -> `Pause` -> `Exit` -> Edit Strategy & Save (scale ALL fixed rupee Set exits linearly!) -> Change Multiplier -> `Reactivate`.**
      - Exact scaled fixed rupee exits:
          - `1x` (Jan 2027+): Nifty `-750/+1200` | Sensex (25-lot) `-950/+1500`
          - `2x`: Nifty `-1500/+2400` | Sensex `-1900/+3000`
          - `4x`: Nifty `-3000/+4800` | Sensex `-3800/+6000`
          - `10x`: Nifty `-7500/+12000` | Sensex `-9500/+15000`
          - `20x`: Nifty `-15000/+24000` | Sensex `-19000/+30000`
5.  **2-Lot Graduation Gates (Target Q2 2027):** Scale `1x -> 2x` ONLY when ALL 4 hold: (a) `>= 10–15` live trades completed with zero API/margin errors, (b) live slippage `<= 1.0 pt` Nifty / `<= 3–4 pts` Sensex and positive cumulative gross, (c) Upstox usable margin **`>= ₹2.10L`** (`>= ₹25k` cash) verified on an expiry day, (d) all 5 Set exits doubled via `Pause -> Exit -> Edit -> 2x -> Reactivate`.
6.  **Weekly Audit Cadence:** Log every Sunday at `11:00 AM` inside the master live workbook on Google Drive using Tradetron Reports CSV + Upstox F&O P&L / Contract Notes. Keep `₹30k+/mo` SIP feeding collateral base while backend job switch stays 90% priority.

---

## 26 Dec 2026 Sync Addendum — 12-Point Failure Gate & Pure Intraday V2.2
- Enforce the **12-Point Algo Failure & Anti-Overfitting Gate** (`Algo_Failure_Modes_Checklist`, ID `1CJadsxhD_IYiQ7QQdQOFr0Dy0kD4y31agljY2owSrpc`).
- **Combined `1x` Live Kill Switch:** **`-₹17,500`**. **Default Costing:** `₹20/order + 18% GST` + `0.15%` Sell STT.
- **Upstox BFO (Sensex):** **CONFIRMED LIVE**. **Set 8 (`01C`):** **DROPPED**. **Set 7 (`P3-06`):** **PARKED**. Draft **`UNIFIED_06C_1L_04C_2L_V2_2` (`999834722`)** saved (`0` errors, `ST(10,3)+ADX>18` on `04C 2L`, Sensex `-₹950` SL).
