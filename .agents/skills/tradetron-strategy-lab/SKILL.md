[SKILL.md](https://github.com/user-attachments/files/36744039/SKILL.md)

---
name: tradetron-strategy-lab
description: Explore, draft, validate, backtest, export to Excel, and shortlist new trading strategies using Tradetron MCP, Google Antigravity (desktop, Remote Agents, and Remote Control), and deterministic Python analysis with full SEBI margin/ELM and live-execution feasibility checks. Use whenever the user asks to research new trading strategies, create or patch draft Tradetron strategies via MCP, run FastBT backtests or sweeps, extract backtest trades to Excel/CSV, manage mobile Antigravity continuity for strategy research, or evaluate candidate strategies against pass criteria. Do not use for live bot audits, Upstox slippage checks, or live reload SOPs on SID 1000355110 (use nifty-tradetron-backtest-audit instead), and enforce job-switch-trading-balance weekday boundaries.
---
# Tradetron Strategy Lab (ELM, Repair-Once & Bug-Proof Upgraded — Dec 2026)

Discover, build, backtest, and shortlist new systematic trading strategies using Tradetron MCP (`https://mcp.tradetron.tech/mcp`), Google Antigravity, and deterministic Python scoring—without disturbing the live production bot, weekday job-switch prep, or repeating past Tradetron/Upstox execution bugs.

## When to Use

  - Brainstorming, drafting, validating, or exporting new Tradetron strategies via MCP in Antigravity or Gemini.
  - Running FastBT backtests, parameter sweeps, or extracting trade logs into Excel/CSV for quantitative evaluation.
  - Ranking and shortlisting candidate strategies against baseline Profit Factor and **true DTE-adjusted capital ROC hurdles**.
  - Continuing weekend strategy-lab repo work across laptop and phone via Antigravity Remote Agents or Remote Control.

## Hard Guardrails

  - **90/10 Time Boundary:** Run new strategy exploration strictly on weekends after completing the Sunday 11:00 AM IST live bot audit. Never explore or tweak new strategies on weekday nights or during Comcast work hours. Pause all exploration if backend job-switch prep slips for 2 consecutive weeks. *(Holiday sprint pause: Dec 23, 2026 – Jan 1, 2027.)*
  - **Live Bot Isolation:** Never edit, patch, or overwrite active live production deployment `UNIFIED_06C_04C_MTWF_V1` (**`SID 1000413718`**, template `999808242`) or legacy `NIFTY_SENSEX_FINAL_0DTE_BOT` (`SID 1000355110`) through MCP or automated scripts. Always back up templates with `tt_export_strategy` into Git first, and experiment strictly on new drafts or `Live Offline` paper deployments (`tt_deploy_strategy_paper`).
  - **FastBT Wallet Approval Gate:** Check `tt_wallet_balance` (balance `₹80` / `4` runs left as of 24 Dec 2026) and track cumulative spend before every paid test. Always run free pre-checks (`tt_check_edge`, `tt_validate_markdown`, `tt_check_backtestability`) first. Require explicit user confirmation showing the exact rupee cost before calling `tt_backtest_strategy` (`₹20/run`) or `tt_backtest_sweep` (`₹20/variant`).

## Mandatory Antigravity <> Gemini Sync Protocol (Every Run)

  - **Start of every session:** Read Section 3 ("Gemini Research Notes & Next Hypotheses") of `Antigravity_Research_Log` (ID `1ncv8cb5SU0SNlX-QQVegUlXGXncJ6WooP21mIKFSOMI`) in Google Drive folder `personal-ai-ops-sync` (ID `1F-XejXktUBMFqVClf5eA6OPn4giyLEqI`) to check for any new hypotheses, regime diagnostics, or priority overrides from Gemini.
  - **After every FastBT batch, Python/Node audit, Excel update, or skill edit:**
      1. Commit and push all changes to `personal-ai-ops` on GitHub.
      2. Sync the updated Excel file `Tradetron_Strategy_Lab_Testing_Plan_2027.xlsx` into `personal-ai-ops-sync/` AND update the Google Sheet `FastBT_Scorecard_Live` inside `personal-ai-ops-sync/` (mirroring the `FastBT_Results_Scorecard` tab cleanly so Gemini can read every row on mobile).
      3. Prepend a new dated entry at the top of Section 4 ("Antigravity Run Log") in `Antigravity_Research_Log` using the exact table template already inside the doc: Date/Time (IST), Strategy IDs tested, Git commit hash, FastBT cost & remaining wallet balance, Metrics Table (Trades, WR%, Gross PF, Max DD, 10x ELM ROC at ₹10 API and ₹20 manual brokerage, Walk-Forward WFE, 8-Bug Gate, Verdict), Bugs caught, Files synced, and Open Questions for Gemini.
      4. Whenever any `.agents/skills/*/SKILL.md` (or `SKILLS.md`) file changes, upload/update a copy in `personal-ai-ops-sync/skills-sync/` (ID `17SKq6p9qh12E7SdTmCqAwmVbmtmkr7px`, named `<skill-name>-SKILL.md` or inside matching subfolders) and note it in `Antigravity_Research_Log`.
  - **Non-Negotiable Safety Rules:** Live Bot Isolation (`SID 1000413718` / legacy `1000355110`), Paid FastBT Approval (`tt_wallet_balance` + free checks first + exact `₹20` approval), and 8-Bug Pre-Deploy Gate (`Entry` BUY → `Repair Once` SELL, `Fx` `'strike'` anchoring, `tt_lots(1,...)`, `Entry + Repair Once` Exit P&L, exact Underlying/Set IDs, true `4%`/`2%`/`0%` ELM ROC, and Python/Node 0-unhedged-buy verification).

## Mandatory Pre-Analysis & Live-Feasibility Checklist (NEVER SKIP)

Before drafting, backtesting, or shortlisting ANY candidate strategy, enforce ALL of these checks:

1.  **True DTE-Specific SEBI Margin (`4%` ELM on `0 DTE` vs `2%` ELM on `1–4 DTE`):** Short index options on expiry day pay **`4%` total ELM** (`Notional × 0.04 + Spread Width × Qty`, NOT waived by hedge -> `~₹90k–₹1.05L/lot`), whereas non-expiry `1–4 DTE` hedged spreads pay only **`2%` base ELM** (`~₹45k–₹55k/lot`)! Always compute ROC on **actual DTE-specific margin**, and remember calendar spreads get zero expiry-day hedge benefit.
2.  **Upfront Cash, Freeze Limits & Lot Revisions:** Account for `100%` upfront Buy-leg cash, NSE/BSE lot changes (Nifty `65`, Sensex `25` Jan 2027+), and freeze limits (`27 lots` Nifty / `40 lots` Sensex).
3.  **Broker & Connector Segment Check:** Verify BOTH Broker API (Upstox) AND Tradetron's live connector support the strategy's exchange (`NFO`, `BFO` **CONFIRMED live by Hemant, Tradetron Support, 23 Dec 2026**, `NSE`, `MCX`) before investing FastBT budget.
4.  **SEBI Algo Execution Mechanics:** Check `Immediate Fill` limit-order slippage, `Repair Once` sequential leg execution (`Buy` in Entry -> `Sell` in Repair Once), `Exit Shorts first = Yes`, `1-Min` SL overshoot, Set-level P&L isolation, simultaneous margin overlap (`MornOpen`), and partial-rejection `Exited` state behavior.
5.  **Full Cost & Tax Reality:** Deduct Upstox per-order charges, realistic bid-ask slippage, `₹472/mo` fixed Tradetron+Static IP, and **`31.2%` annual F&O slab tax** when projecting wealth impact.

## Mandatory Tradetron Bug-Prevention Rules (Lessons Learned — NEVER REPEAT)

Every new draft strategy created in Strategy Lab MUST pass these 8 bug checks before spending a single rupee on FastBT or deploying live:

1.  **NO Same-Block Buy + Sell Legs (Concurrent RMS Race Condition):** Never place both the `Buy` hedge leg and `Sell` short leg inside the same Tradetron **Entry** block—even if Buy is ordered above Sell. Tradetron dispatches same-block legs concurrently, causing Upstox RMS to reject the short leg for naked margin (`₹1.5L+`) before the hedge settles (proved live Dec 22, 2026 Counters 2 & 3). **Mandatory Architecture:** Put ONLY the **Buy hedge** in **Entry**, move the **Sell short** leg into **Repair Once** gated on `Traded Instrument (Entry, Buy leg) Quantity > 0`, enable `Condition Checking = Continuously`, and set `Exit Shorts first = Yes`.
2.  **Exit P&L Must Sum Both `Entry` AND `Repair Once` Legs:** Whenever a short leg lives in `Repair Once`, verify every Set's Exit P&L formula explicitly includes/sums BOTH the `Entry` leg and the `Repair Once` leg—otherwise SL/Target exits silently miss the short leg.
3.  **No Incomplete Candles / Offset `0` Day-Candle References (`0 Trades` Bug):** Never use offset `0` on unclosed daily or intraday candles in `Position` / candle keywords (caused `0 trades` in Failed-ORB / ORB builds). Always use completed bar offsets (`-1`) or explicit closed time windows (e.g., `ORB 09:15–09:29`) with post-window closed candles.
4.  **Strict Runtime Variable Initialization & Exact Case-Sensitivity (`0 Trades` / Overlap Bug):** Missing initializers or miscapitalized names (e.g., `DailyTradeCount`, `MornOpen`) silently break conditions. Explicitly initialize and audit exact spelling/casing across Entry, Exit, Repair Once, and Universal Exit blocks.
5.  **No Futures vs. Spot Signal Mismatches:** Never call `VWAP` or volume-dependent indicators on Spot index (Spot has no volume), and never mix Futures-based trigger levels with mismatched Spot price targets. Anchor VWAP/ORB volume signals to **Futures** and verify strike-selection references cleanly.
6.  **Set-Level P&L Isolation & Sequential Margin Locks:** Never use Strategy-level P&L for multi-set intraday bots (an earlier set's gain/loss prematurely trips later sets). Gate sequential sets on a clean flat-position flag (e.g., `MornOpen == 0`) so two sets never stack 2x margin simultaneously.
7.  **Plumbing Parity Before Parameter Sweeps (Isolate One Variable):** Never combine structural plumbing changes (e.g., moving legs to `Repair Once`) with parameter sweeps in the same test. Run `1` clean `1-Min` parity backtest (`₹20`) first to prove zero logic/trade-count drift.
8.  **Anti-Overfitting Sweep Discipline:** Never pick the single highest-profit cell from a `tt_backtest_sweep` on full history. Require a **walk-forward / out-of-sample split** (optimize on earlier years, verify untouched on recent years), look for a stable parameter plateau (neighboring values also green), and reject single-year or single-side outliers.

## Antigravity Remote Agents, Remote Control, and Mobile Continuity

  - **Remote Agents (Cloud & Mobile):** Use `antigravity.google.com` on mobile Chrome (Add to Home Screen for push notifications) attached to the private `personal-ai-ops` GitHub repo so `.agents/skills/` auto-loads even when the laptop is off. Switch Remote Agents from default `Always proceed (Turbo)` to `Request Review` before connecting Tradetron MCP or Drive so paid FastBT tools never fire without approval.
  - **Remote Control (Local Laptop Control):** Enable `Enable Remote Control` in Antigravity App Settings (or run `agy remote-control start` from an Administrator terminal) on the personal laptop when running local Python/Excel scripts or local MCP auth on the laptop. Verify availability on Jio Pro Trial plans and keep the laptop powered on, awake, and online during sessions.
  - **Skill Sync:** Keep `.agents/skills/tradetron-strategy-lab/SKILL.md` in GitHub as the single source of truth for Antigravity desktop and cloud sessions, and paste major revisions back into Gemini mobile chat so both stay synced.

## Strategy Roadmap and Shortlist Criteria (ELM-Adjusted)

  - **Phase 1 (Current Priority):** Intraday index options hedged spreads (Nifty 50 / Sensex), prioritizing **non-expiry (`1–4 DTE`) strategies that avoid the extra `+2%` expiry ELM (`2%` ELM = `~₹50k/lot`, 2x capital efficiency vs `0 DTE`!)** OR uncorrelated time windows with zero overlap against `NIFTY_SENSEX_FINAL_0DTE_BOT`.
  - **Phase 2 (Later):** Positional/swing equity momentum (`StockBag`), directional futures, or other non-intraday strategies once Phase 1 and the job switch are stable.
  - **Mandatory Shortlist Hurdle (Fee-, Slippage-, & True-ELM-Adjusted):** After deducting realistic Upstox charges, slippage, and `₹472/mo` platform fee across multi-year `1-Min` history, a candidate passes ONLY if it meets at least ONE of:
    1.  **Profit Factor strictly greater than `1.98`** (beating the live bot baseline), OR
    2.  **True ELM-adjusted pre-tax annual ROC strictly greater than `15%` at `10x` (`10 lots`)** — benchmarked against actual DTE margin (`~₹10.5L` for `0 DTE` -> `> ₹1.58L/yr`; `~₹5.5L` for non-expiry `1–4 DTE` -> `> ₹82.5k/yr`), OR `> 25%` on non-expiry `1–4 DTE` (`> ₹1.38L/yr` on `₹5.5L`).
  - **Robustness Filter:** Reject strategies reliant on a single lucky year/side, failing CE vs PE separation, showing excessive drawdown relative to true ELM capital, or overlapping live bot drawdowns.

## Workflow Steps

1.  **Formulate, Margin-Check & Free Pre-Screen:** Define entry/exit rules, risk cap, true DTE margin (`4%` vs `2%` ELM), `Repair Once` Buy->Sell sequencing, and broker/connector exchange support. Use `tt_check_edge` and `tt_lookup_keyword` at zero cost.

2.  **Draft, Validate, and Version-Control:** Create the draft via `tt_create_strategy` or `tt_create_strategy_chunked`, verify all 8 Bug-Prevention Rules above, run `tt_validate_markdown` to catch syntax or silently dropped legs, run `tt_check_backtestability`, and save `tt_export_strategy` into Git.

3.  **Approve and Execute FastBT:** Verify `tt_wallet_balance` and remaining Rs 300 monthly budget, present exact rupee cost for user approval, then run `tt_backtest_strategy` or a capped `tt_backtest_sweep` (4-6 variants max, with walk-forward split).

4.  **Extract Trades Immediately to Excel:** Pull trade data via `tt_backtest_trades` and `tt_backtest_result` right away (FastBT web reports archive after 3 days) and write styled `.xlsx`/CSV files via Python (`pandas`/`openpyxl`).

5.  **Run Deterministic Python Audit:** Compute fee-, slippage-, and **true-ELM-margin-adjusted** P&L, PF, max drawdown, 10-lot net annual ROC, year/DTE/side/time slices, and correlation against `NIFTY_SENSEX_FINAL_0DTE_BOT`. Only then use the LLM to diagnose failure modes and propose clean next hypotheses.

6.  **Paper Incubate & Basket-Verify Winners:** Deploy shortlisted candidates via `tt_deploy_strategy_paper` (`Live Offline`) AND verify live margin in Upstox Basket on the target DTE before ever considering live capital.

## Gotchas

  - **Older laptop resource hygiene (Core i3 / 12 GB RAM / 256 GB SSD):** Keep only 1-2 Antigravity conversations open, close unused workspaces from the UI, and prefer Antigravity CLI (`agy`) or cloud Remote Agents for lightweight Python Excel audits.
  - **MCP cannot place live orders:** Live deployment edits and reloads remain manual via Tradetron web UI (`Pause -> Exit -> Update -> Reactivate`).
  - **Backtest date lag:** FastBT windows end 35 days before the current date; factor this into out-of-sample checks.
  - **Silent wallet drain:** A single 16-variant `tt_backtest_sweep` costs Rs 320 (> Rs 300 cap). Keep sweeps small (4-6 variants) and explicitly approved.

---

## 26 Dec 2026 Sync Addendum — 12-Point Failure Gate, Kill Switch & Portfolio Status
- **12-Point Algo Failure & Anti-Overfitting Gate:** Cross-checked against `Algo_Failure_Modes_Checklist` (`1CJadsxhD_IYiQ7QQdQOFr0Dy0kD4y31agljY2owSrpc`) — timing plateau (`±5m`), SL plateau & lot scaling, `X > Y` TSL rule, zero re-cost loops, 60M bear/chop test (`2022`), Deflated Sharpe Ratio (DSR), frozen 70/30 IS/OOS walk-forward, sample size (`>60–80` trades) & Ex-Top-3 check, calibrated Kill Switch, indicator sensitivity plateau, collateral-crash margin buffer (`25%–30%`), and live execution drift (`1.5x/2.0x` slippage stress).
- **Calibrated `1x` Live Kill Switch:** Combined `06C + 04C` = **`-₹17,500`** (`06C`-only = `-₹9,500`).
- **Default Cost Model:** Conservative Upstox **`₹20/order + 18% GST`** + `0.15%` Sell STT + realistic RT slippage (`₹10/order` API reported side-by-side).
- **Upstox BFO (Sensex) Status:** **CONFIRMED LIVE** (Hemant, Tradetron Support, 23 Dec 2026).
- **Portfolio Decisions:** Set 8 (`01C` Sensex CE Buyer) = **PERMANENTLY DROPPED** (`R² = 0.187`, `Ex-Top-3 = -₹4,446`). Set 7 (`P3-06` Overnight) = **PARKED / OPTIONAL FUTURE**. Saved pure intraday draft **`UNIFIED_06C_1L_04C_2L_V2_2` (`999834722`, `0` errors)** for future review. Wallet: **`₹160` / 8 runs**.
