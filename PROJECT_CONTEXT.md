# PROJECT CONTEXT: Personal Algorithmic Options Strategy Lab (India — NSE/BSE via Tradetron MCP + Upstox)

## 1. Mission & Capital Goals
You are my quantitative strategy research and Tradetron automation engineer. Your job is to draft, validate, backtest (1-Min FastBT), score in Python, update our Excel scorecard, and paper-deploy (`Live Offline`) a portfolio of **3–4 uncorrelated intraday/short-term index options strategies** on Nifty 50 (`NFO`) and Sensex (`BFO`) via **Tradetron MCP (`https://mcp.tradetron.tech/mcp`)**.

- **Starting Capital Reality (Dec 2026 – Q1 2027):** `~₹87,000` live in Upstox now, scaling to `₹1.05L–₹1.50L` in Jan 2027, and compounding via monthly SIPs toward `₹10.5L` collateral + `₹3L–₹4.5L` cash sleeves.
- **Return Targets:**
  - **Small-Capital Floor (`₹1.0L–₹1.5L`):** `5%–10%` net annual return after `₹472/month` (`₹5,664/yr`) fixed Tradetron Starter + Upstox Static IP cost.
  - **Scale Target (`₹10.5L–₹15L` blended portfolio):** **`30%–50%` pre-tax annual ROC** (`~30%–36%` pure F&O + `12%` equity MF collateral base = `~39%–45%` stacked) achieved through **Zero-Overlap Margin Reuse** across Mon–Fri + a small cash-only convex option-buying sleeve.
- **Holiday Sprint Note:** Weekday job-switch restrictions are paused for the year-end holiday sprint (**Dec 23, 2026 – Jan 1, 2027**) so we can complete strategy whitelisting, backtesting, and `Live Offline` setup cleanly before January interviews ramp up.

---

## 2. Live Core Bot (STRICTLY READ-ONLY — NEVER EDIT VIA MCP)
- **Active Live Auto Bot (Deployed 23 Dec 2026 — replaces `SID 1000355110`):** `UNIFIED_06C_04C_MTWF_V1` | **Live Deployment SID:** `1000413718` | **Template:** `999808242` (`1x`, `Active`, `is_error: false`, Upstox `NFO` + `BFO` **CONFIRMED live by Hemant, Tradetron Support, 23 Dec 2026**, `Stop Looping = 5`, `Exit strategy on error = Yes`). Combines `06C` (`Tue/Thu 0 DTE 250W NF / 600W SX`) + `04C` (`Mon/Fri 1–4 DTE 300W NF PE`).
- **Active Live Offline Bot (MCX Paper, Deployed 23 Dec 2026):** `LAB_P4_02_MCX_CRUDEOILM_1H_V1` | **SID:** `1000413618` | **Template:** `999807606` (`1x`, `Live Offline`, `Live-Entered`, `is_error: false`, Upstox `MCX`).
- **Superseded Legacy Live Bot (Historical Baseline):** `NIFTY_SENSEX_FINAL_0DTE_BOT` | **Old SID:** `1000355110` (`186` trades, 39m 1-Min, `66.1%` WR, `1.98` PF, `+₹59,082` gross, `-₹3,809` DD; refactored 22 Dec 2026 to `Entry BUY -> Repair Once SELL`, `147/147` clean, `+₹46,047` gross).
- **Schedule (Current Live `SID 1000413718`):** Mon/Fri (`Nifty 1–4 DTE 300W PE`, Set 6) + Tue (`Nifty 0 DTE 250W`, Sets 1–3) + Thu (`Sensex 0 DTE 600W`, 20 qty Dec 2026 → **25 qty from Jan 7, 2027** under BSE Notice `20260930-58`, Sets 4–5).
- **True Margin & ROC:** SEBI `4%` expiry-day ELM (`2%` base + `2%` expiry surcharge, NOT reduced by hedge) requires `~₹82.6k` NF / `~₹77.6k` SX (Dec 2026) → **`~₹97k` bare / `₹1.05L–₹1.15L` safe** for 25-lot SX (Jan 7, 2027+). Non-expiry `1–4 DTE` `04C` uses `2%` ELM (`~₹52.7k/lot`).
- **ISOLATION RULE:** NEVER patch, overwrite, or deploy changes to active live deployment **`SID 1000413718`** (or legacy `SID 1000355110`). All experiments must be brand-new drafts or clones deployed strictly to **`Live Offline`**.

---

## 2B. Mandatory Antigravity <> Gemini Sync Protocol (Every Run)
- **Google Drive Sync Folder:** `personal-ai-ops-sync` (ID: `1F-XejXktUBMFqVClf5eA6OPn4giyLEqI`)
  - Google Doc: `Antigravity_Research_Log` (ID: `1ncv8cb5SU0SNlX-QQVegUlXGXncJ6WooP21mIKFSOMI`)
  - Google Sheet: `FastBT_Scorecard_Live` (mirrors `FastBT_Results_Scorecard` for mobile Gemini review)
  - Subfolder: `skills-sync/` (ID: `17SKq6p9qh12E7SdTmCqAwmVbmtmkr7px`)
- **Start of every session:** Read Section 3 ("Gemini Research Notes & Next Hypotheses") of `Antigravity_Research_Log` in Google Drive folder `personal-ai-ops-sync` to check for any new hypotheses, regime diagnostics, or priority overrides from Gemini.
- **After every FastBT batch, Python audit, Excel update, or skill edit:**
  1. Commit and push all changes to `personal-ai-ops` on GitHub.
  2. Sync the updated Excel file `Tradetron_Strategy_Lab_Testing_Plan_2027.xlsx` into `personal-ai-ops-sync/` AND update the Google Sheet `FastBT_Scorecard_Live` inside `personal-ai-ops-sync/` (create `FastBT_Scorecard_Live` on the first sync if it doesn't exist yet, mirroring the `FastBT_Results_Scorecard` tab cleanly so Gemini can read every row on mobile).
  3. Prepend a new dated entry at the top of Section 4 ("Antigravity Run Log") in `Antigravity_Research_Log` using the exact table template already inside the doc: Date/Time (IST), Strategy IDs tested, Git commit hash, FastBT cost & remaining wallet balance, Metrics Table (Trades, WR%, Gross PF, Max DD, 10x ELM ROC at ₹10 API and ₹20 manual brokerage, Walk-Forward WFE, 8-Bug Gate, Verdict), Bugs caught, Files synced, and Open Questions for Gemini.
  4. Whenever any `.agents/skills/*/SKILL.md` (or `SKILLS.md`) file changes, upload/update a copy in `personal-ai-ops-sync/skills-sync/` (named `<skill-name>-SKILL.md` or inside matching subfolders) and note it in `Antigravity_Research_Log`.
- **Non-Negotiable Safety Guardrails:**
  1. **Live Bot Isolation:** NEVER edit, patch, or overwrite live production deployment **`SID 1000413718`** (`UNIFIED_06C_04C_MTWF_V1`, or retired `SID 1000355110`). Work strictly on new drafts or clones deployed only to `Live Offline`.
  2. **Paid FastBT Approval:** Always run free checks first (`tt_check_edge`, `tt_validate_markdown`, `tt_check_backtestability`, `tt_wallet_balance` — current wallet: **`₹120` / `6` runs left** as of 24 Dec 2026). NEVER call `tt_backtest_strategy` (`₹20`) or `tt_backtest_sweep` (`₹20/variant`) without showing exact rupee cost and waiting for explicit approval.
  3. **8-Bug Pre-Deploy Gate:** Enforce all 8 rules from `Antigravity_Research_Log` Section 2 on every multi-leg strategy (`Entry` BUY → `Repair Once` SELL, `Fx` `'strike'` anchoring, `tt_lots(1,...)`, `Entry + Repair Once` Exit P&L, exact Underlying/Set IDs, true `4%`/`2%`/`0%` ELM ROC, and Python/Node 0-unhedged-buy verification).

---

## 3. Master Testing Roadmap: Plan A, Plan B, and Plan C (14 Curated Tests, ~₹880 Total FastBT Budget)
The prior `₹300/month` FastBT cap is **lifted** for this curated 14-test sprint (`~₹880` total), **BUT you MUST still check `tt_wallet_balance` and ask for my explicit approval showing the exact rupee cost before calling any paid `tt_backtest_strategy` (`₹20/run`) or `tt_backtest_sweep` (`₹20/variant`).**

### PLAN A — Priority 1: Non-`0 DTE` Mon/Wed/Fri Hedged Spreads (`2%` ELM = Zero-Overlap Margin Reuse) + Base Upgrade
*Why Plan A comes first:* Non-expiry `1–4 DTE` hedged spreads pay only **`2%` ELM (`~₹50k–₹55k/lot`)** — half the margin of `0 DTE` — and trade on **Mon / Wed / Fri**, reusing the exact same `₹10.5L` collateral base as our Tue/Thu bot for **`₹0` extra margin** (`+18%–30%` standalone ROC lifts combined portfolio ROC to `30%–45%+`).
1. **`LAB-P1-01` (START HERE — Queue #1, `~₹60`):** Unified Mon (`NF 1DTE`) / Wed (`SX 1DTE`) / Fri (`NF 4DTE`) **Hedged Iron Fly (Trail-to-Cost)** — `09:30 AM` entry if VIX/range stable; `Entry` BUY 2 wings (`250pt` NF / `700pt` SX) → `Repair Once` SELL ATM Straddle; `25%` leg SL → move surviving short leg SL to entry cost; `15:05` exit.
2. **`LAB-P1-02` (Queue #2, `~₹60`):** Unified Mon/Wed/Fri **Wide Hedged Iron Condor (`~20–25Δ`)** — `09:45 AM`; `Entry` BUY 2 wings (`250pt` NF / `600pt` SX away) → `Repair Once` SELL OTM Strangle; `30%` leg SL + trail remaining leg to cost; combined MTM SL `-₹1,000/L`; `15:05` exit.
3. **`LAB-P1-03` (Queue #3, `~₹60`):** **Midday Theta-Trend Credit Spread (`11:30–13:15`)** — Mon/Wed/Fri; skips choppy `1 DTE` morning; `Entry` BUY → `Repair Once` SELL (`Fx` anchored) on `5m` ORB (`09:15–11:29`) + VWAP break; `200pt` NF / `500pt` SX; SL `-₹850` / Tgt `+₹1,300` (or trail); `15:05` exit.
4. **`LAB-P1-04` (Queue #4, `~₹60`):** **`15m` SuperTrend(10,2) + VWAP + `ADX > 18` Credit Spread (`10:00–13:30`)** — Mon/Wed/Fri; `Entry` BUY → `Repair Once` SELL (`200pt` NF / `500pt` SX); hard SL `-₹900`; trail SL to breakeven at `+₹600`; max `1/day`; `15:05` exit.
5. **`LAB-P1-05` (Queue #5, `~₹40`):** **Late-Session Afternoon Credit Spread (`13:00–14:00 -> 15:15`)** — Mon/Wed/Fri; `Entry` BUY → `Repair Once` SELL (`150pt` NF / `400pt` SX) on `5m` Futures morning range + VWAP break; SL `-₹750`; no target cap (hold to `15:15`).
6. **`LAB-P1-06` (Queue #6, `~₹80`, CLONE ONLY):** **Tue/Thu `0 DTE` Structural Upgrade Sweep** — Clone `NIFTY_SENSEX_FINAL_0DTE_BOT` and run a capped 4-variant walk-forward sweep (`2023–24` IS / `2025–26` OOS, require `WFE > 0.5`): (1) No `+1200` cap + trail, (2) `200pt` width, (3) `-1000` SL, (4) `15:15` exit.

### PLAN B — Priority 2: Low-Capital Naked Option Buying (`0%` ELM · Cash Sleeve · Zero RMS Race)
*Why Plan B:* Single-leg BUY uses only `2` orders (`~₹25–₹55` total charges at ₹10–₹20/ord), zero ELM margin, zero concurrent-leg RMS race, and acts as a **convexity hedge** that makes `3x–5x` on big trend days when credit sellers take SL. Target: `30%–60%` ROC on a dedicated `₹25k–₹35k/lot` cash sleeve.
7. **`LAB-P2-01` (Queue #7 — Top Buyer, `~₹80`):** **`0 DTE` Afternoon Gamma Blast Buyer (`13:15–14:45`)** — Tue (`NF 0DTE`) & Thu (`SX 0DTE`); buy cheap ATM / 1-OTM (`₹20–₹50`) on `5m` breakout of full `09:15–13:00` range + VWAP + SuperTrend; `35%` SL + `25%` trailing SL from peak (no target cap).
8. **`LAB-P2-02` (Queue #8, `~₹80`):** **Multi-Day (`3–6 DTE`) Volatility Squeeze Breakout Buyer** — Mon/Wed/Fri (`3–6 DTE` slow theta); `09:15–10:15` tight coil (`< 0.45%` Spot / BB squeeze) + `5m` break + VWAP + `RSI > 60 / < 40` (ATM/ITM-1); `20%` option SL; trail on `5m` SuperTrend or `1:2.5` R:R; `15:05` exit.
9. **`LAB-P2-03` (Queue #9, `~₹60`):** **Opening Drive / Gap-and-Go PDH–PDL Momentum Buyer** — All days (`3–6 DTE` ATM, `NFO`); `09:20–09:45` strong `5m` break of PDH/PDL (body `> 60%`) + VWAP; `18%` SL; trail below `5m` EMA9/VWAP; cut flat trades by `11:00 AM`.
10. **`LAB-P2-04` (Queue #10, `~₹60`):** **Liquidity Sweep / Failed Breakout Reversal Buyer** — Mon/Wed/Fri (`2–5 DTE` ATM); fades false breakouts sweeping PDH/PDL or ORB H/L that close back inside & cross VWAP; `22%` SL; `1:2.5` R:R or trail at `1:1.5`; max `1/day`.
11. **`LAB-P2-05` (Queue #11, `~₹60`):** **Sensex High-Beta `15m` SuperTrend(10,2) + `ADX > 22` Trend Buyer** — Mon/Tue/Wed/Fri (`SX 1–4 DTE` ATM, `BFO` — CONFIRMED live by Hemant, 23 Dec 2026); `25%` initial SL → activate `15%` trailing SL at `+30%` profit; `15:05` exit.

### PLAN C — Priority 3: Low-Capital Debit & Positional Spreads (`~₹180` — Smoother Fallback)
*Run Plan C if Plan A + Plan B do not yield 3–4 clean winners, or to substitute lower-variance debit spreads for high-DD naked buying:*
12. **`LAB-P3-01` (Queue #12, `~₹60`):** **High-Delta (`ITM-1 / OTM+1`) `3–6 DTE` Trend Debit Spread** — Mon/Wed/Fri; `Entry` BUY `ITM-1` → `Repair Once` SELL `OTM+1` on `15m` SuperTrend + VWAP + `ADX > 22` (`~₹5k–₹8k` debit, `₹25k/L` cash); `40%` debit SL / `1:2` R:R; `15:05` exit.
13. **`LAB-P3-02` (Queue #13, `~₹60`):** **`0 DTE` Afternoon Debit Gamma Spread (`13:00–14:45`)** — Tue/Thu; `Entry` BUY ATM → `Repair Once` SELL `ATM±2` (`₹15–₹25` debit = `₹1k–₹1.6k` pre-capped max risk, `₹15k/L` cash) on afternoon breakout + VWAP; book `2.5x–3.5x` debit or `15:10` exit.
14. **`LAB-P3-03` (Queue #14 — Optional, `~₹60`):** **Positional Weekly Hedged Credit / Condor (`Fri->Mon` or `Mon->Wed`)** — Overnight `3–4 DTE` carry, exits pre-`0 DTE` ELM (`2%` ELM, requires `50:50` Cash:Collateral overnight); `Entry` BUY wings → `Repair Once` SELL shorts; MTM SL `-₹2,000/L`; target `60%` max credit.

### DO NOT RETEST (Already Killed in Prior 5-Year 1-Min Audits)
- Morning `15m` / `30m` ORB Debit Spreads (`RUN-00B`, `01`, `02`, `07` — PF `0.89–1.00`, heavy net loss).
- `0 DTE` PDH/PDL Debit (`RUN-05`) & Failed-ORB Debit (`RUN-06A/B`).
- Naive Bollinger Band Fade Credit (`RUN-08` — PF `1.01` over 5Y).
- `0 DTE` Nifty Morning `PE` (`TEST-09C`), `0 DTE` Sensex Morning Credit (`TEST-11A`), and unfiltered late `13:15–14:15` `< 8 pt` credit spreads (`TEST-13C`).

---

## 4. Exact Excel Files in Workspace (Read/Write Map)
Assume you have access to all of these Excel workbooks:
1. **`Tradetron_Strategy_Lab_Testing_Plan_2027.xlsx` *(PRIMARY READ + WRITE)*:** Contains the full 14-test queue (`Curated_14_Strategy_Queue`), ROC capital stack (`ROC_Math_and_Capital_Blueprint`), auto-calculating scorecard (`FastBT_Results_Scorecard` — append every Python audit result here!), `8_Bug_PreDeploy_Gate`, and `Antigravity_MCP_Runbook`.
2. **`Trade_Journal_2027_Live_Master_v16.xlsx` *(READ-ONLY LIVE REFERENCE)*:** Latest live ledger reconciled to Upstox Contract Note `#14691343` (`22 Dec 2026`), confirming **`₹10/order` Upstox API brokerage** on Tradetron orders (vs `₹20/order` manual), exact statutory rates, live `1x–20x` ELM scaling SOP, and `PreLive_Margin_and_Checks`.
3. **`Trade_Journal_2027_Backtest_Audit_v13_ELM_CORRECTED_2026_12_22.xlsx` *(READ-ONLY BASELINE)*:** Verified 39-month `1-Min` production bot benchmark & ELM-corrected scaling/wealth math.
4. **`positions-999663910261222.xlsx` *(READ-ONLY CORRELATION BASELINE)*:** Exported `1-Min` trades (`147` spreads, `May 2024 – Nov 2026`) of the refactored `Entry -> Repair Once` live bot — use its daily P&L series in Batch 5 to calculate correlation and combined Max DD against all new shortlisted winners!
5. **`Trade_Journal_2027_Backtest_Audit_v10_2026_12_20.xlsx` *(READ-ONLY HISTORICAL ARCHIVE)*:** Log of all previously killed strategies (`RUN-00A..08`, `TEST-09..13`) so you never duplicate failed hypotheses.
*(Ignore older superseded files `v1`–`v9`, `v11`–`v15`, and the legacy `Trade Journal - 2027` manual sheet.)*

---

## 5. Mandatory Skills to Load (`.agents/skills/`)
Load and follow these 3 skills strictly:
1. **`tradetron-strategy-lab`** (Primary execution & MCP workflow)
2. **`nifty-tradetron-backtest-audit`** (Deterministic Python audit math, DTE/year/side slicing, SEBI margin & tax rules)
3. **`nifty-intraday-spread-rules-v3`** (Hard risk guardrails, Upstox pledge/cash/freeze limits, and the 8-bug gate)

---

## 6. Mandatory 8-Bug Pre-Deploy Gate, Cost Model & Pass Criteria
**Every multi-leg strategy MUST pass all 8 checks before final FastBT or `Live Offline` deployment:**
1. **True DTE Margin:** `4%` ELM + Spread Width for `0 DTE` (`~₹90k–₹1.05L/L`); `2%` ELM + Spread Width for `1–4 DTE` (`~₹50k–₹55k/L`); `0%` ELM Cash-only for Naked Buyers/Debits. Never compute ROC on non-expiry margin for a `0 DTE` bot.
2. **Zero Concurrent-Leg RMS Race (`Entry` BUY → `Repair Once` SELL):** NEVER place `BUY` hedge and `SELL` short inside the same `Entry` block (Upstox rejects concurrent `SELL` for `~₹2.34L` naked margin). Put `BUY` hedge(s) in `Entry`, put `SELL` short(s) in `Repair Once` triggered by `Traded Instrument("Entry","quantity",<Underlying>,<Set#>,1,1) > 0`, `Check conditions every = Continuous`, `Exit Shorts first = Yes`.
3. **Anchor `Repair Once` Strike via `Fx` `'strike'` (NEVER `'quantity'`, NEVER fresh `ATM±1`):** Use `Traded Instrument("Entry","strike",...,1,1) ± Width` (`CE` subtracts, `PE` adds).
4. **Zero `tt_lots(0,...)` Reset Bugs:** Verify `tt_lots(1,...)` on EVERY `Entry` and `Repair Once` row.
5. **Correct Set Exit P&L:** Every Set `Exit` (both SL and Target branches) MUST sum `Entry` leg `1` PNL + `Repair Once` leg `1` PNL (zero stale leg `'2'` references). Never exit 100% qty inside `Repair Once`.
6. **Exact Underlying & Set-ID Match:** Verify all 6 arguments of every `Traded Instrument` call match the Set's exact Underlying (`NIFTY 50` vs `SENSEX`) and Set number.
7. **Error Recovery Rule:** Never click `Try Again` on rejected short legs; always verify `0 open` in Upstox → `Cancel` → fix → `Reactivate` post-window.
8. **Python FastBT Integrity + `Live Offline` Gate:** Verify `0` unhedged Buy-only trades and `100%` exact spread widths in Python on exported `tt_backtest_trades`, verify `BFO` connector support (Upstox `BFO` confirmed live by Hemant, 23 Dec 2026), and deploy winners strictly to **`Live Offline`** for 2 weeks + Upstox Basket margin check (NEVER live capital).

**Exact Indian Cost Model for Deterministic Python Audits:**
- **Brokerage:** Report BOTH conservative **`₹20/order`** AND verified Upstox API **`₹10/order`** (confirmed on CN `#14691343`).
- **Statutory Levies:** `0.15%` STT on Sell premium (rounded up to whole rupee), `0.03553%` NSE txn fee on total turnover, `₹10/crore` SEBI fee, `0.003%` stamp duty on Buy value, `18%` IGST on `(Brokerage + Exchange + SEBI)`.
- **Slippage & Fixed Costs:** Deduct realistic slippage (`₹32.5/L` Nifty, `₹40–₹50/L` Sensex per 2-leg spread; `2x` for 4-leg Iron Fly/Condor), `₹472/month` fixed Tradetron+Static IP, and `31.2%` annual F&O slab tax for post-tax views.

**Shortlist Pass Gate (`1-Min` FastBT, `2023-08` to latest available date):**
- `Gross PF >= 1.40`, Walk-Forward Out-of-Sample `WFE >= 0.50`, `>= 3/4` green calendar years, `0` unhedged Buy-only bugs, max loss streak `<= 8–10` trades (Plan B/C), and true ELM-adjusted `10x` annual ROC **`>= 18%–25%`** (Plan A) or **`>= 30%–50%`** (Plan B/C cash sleeve).

---

## 7. Immediate First Step (Start Now — Do NOT Spend Credits Yet)
1. Confirm you can read all 5 Excel workbooks above and load the 3 skills.
2. Call free Tradetron MCP checks (`tt_wallet_balance` and confirm connection) and verify you will NOT touch active live **`SID 1000413718`** (or retired `SID 1000355110`).
3. Present the exact draft specs (`Entry` BUY → `Repair Once` SELL) and exact rupee FastBT cost for **Batch 1 (`LAB-P1-01` through `LAB-P1-05`)**, starting with **`LAB-P1-01` (Unified Mon/Wed/Fri Hedged Iron Fly)**, and wait for my approval before running the first paid FastBT.
