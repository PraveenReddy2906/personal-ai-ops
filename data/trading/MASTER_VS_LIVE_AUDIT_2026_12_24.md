# Master V2 vs Live Production Bot — Deep Comparison & Bug Audit (24 Dec 2026)

- **Live Bot (READ-ONLY — UNTOUCHED):** `UNIFIED_06C_04C_MTWF_V1` | SID `1000413718` | Template `999808242`
- **Master V2 Draft:** `MASTER_PORTFOLIO_V2_DRAFT` | Template `999815322` | BT `999680830261224` (`2023-08-07` → `2026-11-19`, `positional`, `high_low`, `1m`, `Open`)
- **Report URL:** `https://tradetron.tech/bt/view/72aca01adeb63d0a8d4a2cc528302be7`

---

## 1. Verdict: **0 Logic Bugs in Either Strategy**

Both Live (`999808242`) and Master V2 (`999815322`) passed structural, runtime-variable, leg-sequencing (`Entry` BUY → `Repair Once` SELL), and `Fx` strike/expiry anchor checks with **0 errors**.

| Area | Live `999808242` (Sets 1–6) | Master V2 `999815322` (Sets 1–8) | Bug? |
|---|---|---|---|
| Sets 1–6 Entry & Repair Once | Identical (`tt_lots(1)`, `Fx` strike/expiry) | Identical except Set 6 = `tt_lots(2)` | **None** |
| Sets 2–5 (`06C`) Exit | Relies on daily `Universal Exit (15:05)` | Explicit `or Time >= 1505` inside each Set Exit | **Intentional** |
| Set 6 (`04C`) Sizing & SL | `1 lot`, `-₹900` SL | `2 lots`, `-₹1,800` SL (properly doubled) | **Intentional** |
| Sets 7 & 8 | Not present | Set 7: `P3-06` overnight (`1L`, Set `7` anchored); Set 8: `01C` SX CE (`1L`, Set `8` trail anchored) | **Intentional** |
| Universal Exit | Daily `Time >= 1505` (bumps `run_counter` daily) | `Week Day == 5 and Time >= 1525` (Fri weekly reset) | **Intentional** |
| Runtime Var Daily Reset | Handled by daily `15:05` UE | Explicit `python_code` reset off `last_day` (`NiftyMornCount`, `MornOpen`, `NiftyAftCount`, `SensexAftCount`, `MwfCount`) | **Verified working in BT!** |

---

## 2. Empirical Proof from Master V2 Fills (`2,114` fills = `1,057` leg round trips)

- **Zero cooldown collision on Monday `15:05 → 15:15`:**
  - `2023-08-14 12:15`: Set 6 (`04C` `2L = 130 qty`) `B 19050 PE → S 19350 PE`, exits **`15:05`**.
  - `2023-08-14 15:15`: Set 7 (`P3-06` `1L = 65 qty`) `B 19050 PE → S 19350 PE`, carries cleanly overnight to **`2023-08-16 09:16`** (Aug 15 holiday).
- **Zero stuck-counter bug across the week (`rc=2`):**
  - `2023-08-17 10:00` (Thu): `06C` fired cleanly inside the same `rc=2` week — proving `python_code` `last_day` reset worked inside Tradetron's engine.
- **Note on `total_trades: 1,057`:** `1,057` is **leg** round trips (`2,114` fills), NOT spreads (`~552` actual spreads/option trades).

---

## 3. Master V2 Key Metrics (`2023-08-07` → `2026-11-19`, `3.285` yrs)

- **Gross P&L:** `+₹2,02,725.75` (`PE`: `+₹1,51,473` across `781` legs | `CE`: `+₹51,253` across `276` legs)
- **TT Net (0-brok, 0.05% slip):** `+₹1,90,319.05`
- **Ex-slip statutory charges:** `₹8,194.35`
- **Upstox `₹10/ord + 18% GST` (`₹24,945.20` on `2,114` ord):** **`+₹1,65,373.85` net** (`+₹1,69,586.20` ex-slip) = **`~+₹50,342/yr` at `1x`**
- **Win Rate (day basis):** `59.69%` gross (`274W / 185L`) | `53.42%` net (`273W / 238L`)
- **Trade Stats (leg level):** `45.03%` WR, `1.34` PF, avg win `+₹1,665` / avg loss `-₹1,017` (`1.64` W/L), best `+₹15,775`, worst `-₹6,396`, streak `8W / 6L`
- **Max Drawdown:** `-₹14,957.25` gross (`-₹15,303.48` net; worst episode `2025-11-10 → 2026-01-05`, recovered `2026-02-03` = `85` days)
- **True `1x` ROC on `₹1.45L` capital:** `~34.7%/yr` pure F&O (`~30.8%/yr` after `₹472/mo` Starter; `~42.8%/yr` stacked with `12%` MF collateral)

## 4. Forensic Audit Findings (24 Dec 2026 — CSV `positions-999680830261224.csv`)
1. **Odd PE Leg Count (`781` PE legs = `391` Entry + `390` Repair Once + `779` Exit + `2` ExpirySettle):**
   - Exact unmatched Entry PE (no paired `Repair Once`): **`2026-05-04 15:15:00` (Mon)** — `NIFTY 50 23750 PE`, `qty=65`, `px=9.05`, `rc=131` (Set 7 `P3-06`).
2. **Missing `50%` of `Set 8` (`01C` Sensex CE: `24` legs in Master V2 vs `48` standalone):**
   - **`20 / 24` missed dates** were **BLOCKED by `Open positions('SENSEX') == 0` / `Positions Detail('Entry','All','All','quantity','SENSEX') == 0`** because **Sets 4/5 (`06C` Sensex `0 DTE` `12:35–13:15`)** already held an open Sensex position on the same day (e.g., `2023-08-18`, `2023-09-01`, `2023-09-29`, `2024-01-12`, `2024-03-28`).
   - Only **`4 / 24`** missed dates (`2024-04-05`, `2024-11-08`, `2024-11-22`, `2025-03-18`) had no Sensex trade at all.
   - *Fix for future V2.1 draft:* remove cross-set `SENSEX == 0` gate on Set 8 if you want `01C` to fire as an active convexity hedge alongside `06C`.
3. **`Set 3` (`20` legs):** Confirmed `20` legs = **`10` spreads** (`Set 1` Morning Bear Call = **`91` spreads**).
4. **Year-by-Year P&L, `WFE` & Realistic RT Slippage (`₹24,018.75`):**
   - `2023`: `+₹21,233.75` (`244` ord, slip `₹2,735`)
   - `2024`: `+₹65,924.26` (`678` ord, slip `₹7,815`)
   - `2025`: `+₹62,379.49` (`672` ord, slip `₹7,520`)
   - `2026`: `+₹53,188.25` (`520` ord, slip `₹5,949`)
   - **Total Gross:** `+₹2,02,725.74` (`4/4` green yrs) | **IS (`2023–24`) vs OOS (`2025–26`) `WFE`:** **`0.98`**
   - **Realistic Net w/ RT Slip (`₹24,019`) + Ex-slip (`₹8,194`) + `₹10` API+GST (`₹24,945`):** **`+₹1,45,567.44`** (`~+₹44,313/yr` at `1x`, **`~26.7%/yr` pure F&O post-Starter / `~38.7%/yr` stacked w/ 12% MF** on `₹1.45L`).

## 5. Minor Caveats for Gemini Review
1. `COVERAGE_PARTIAL`: `4` sessions absent, `5` skipped.
2. `SET_FLAG`: Thin sample on `Set 3` (`20` legs) and `Set 8` (`24` legs — `01C` Sensex CE).
3. Overnight `P3-06` (Set 7) still requires Upstox `50:50` EOD cash/collateral rule (`>= ₹45k` cash at `1x`) and `Tue 09:15–09:20` `4%` ELM check before any live promotion.
4. Keep `SID 1000413718` running in 1 Starter slot at current `₹87k–₹1.30L` capital; only promote `MASTER_PORTFOLIO_V2` live once capital reaches `₹1.35L–₹1.45L` + 2-week `Live Offline` check.
