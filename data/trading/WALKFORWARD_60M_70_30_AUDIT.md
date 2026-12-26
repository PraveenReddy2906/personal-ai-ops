# 60-Month Bear/Crash & Walk-Forward Audit (2021-11-19 → 2026-11-19)

**Date:** 2026-12-26 IST | **Live Bot `SID 1000413718`:** UNTOUCHED | **Wallet Balance:** `₹160` remaining (`₹300` spent out of `₹460`; `₹0` spent in final pass)

## 1. Phase 1 (₹0) — Monte Carlo & Robustness Summary
- Full report: `MC_ROBUSTNESS_AUDIT_2026_12_26.md` (Drive ID `1mMv37wkvEsSqjq8i_5NPUgNCbBd44A1A`, GitHub commit `e14024b`).
- **Set 8 (`01C` Sensex 0 DTE CE Buyer):** **`DROPPED`** (`R² = 0.187 < 0.50`, `Ex-Top-3 = -₹4,446`, `68.4%` 12m loss probability post-Starter). Permanently excluded from V2.2.
- **Set 7 (`P3-06` Overnight):** **`PARKED / OPTIONAL FUTURE`** (2 bugs caught in `MASTER_PORTFOLIO_V2_2_DRAFT`: left at `15:10` instead of `15:15`, and `2026-04-27` carried `28APR2026 PE` into `2026-04-29` ITM `ExpirySettle` on a Tue holiday).
- **`MASTER-V2` Stress Test (₹20/ord + 0.15% Sell STT):** Stays net positive even at `2.0x` slippage + `-40%` gross edge decay (`+₹29,347` net over 3.29y, `+₹3,268/yr` post-Starter).

## 2. Phase 3 — Sweep A: `06C` Nifty-Only Sets 1–3 (`5/5` COMPLETE, 60M `2021-11-19 → 2026-11-19`, `1m`, `high_low`, `Open`)

| Variant | Template ID | BT Job ID | Gross ₹ | TT Net ₹ | True Net `₹20/ord` | True Net `₹10 API` | WR % | Gross DD ₹ | Fills | Full Green Yrs (`22–26`) | Calendar Years (`21..26`) | Report |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| **`SL -750 / 250W`** *(Live Core!)* | `999833010` | `ttbt-999699994261226` | **+₹64,214** | **+₹63,109** | **+₹44,135** | **+₹53,622** | 57.92% | **-₹6,256** | 402 | **5/5 (6/6)** | `21:+351 \| 22:+6,360 \| 23:+5,356 \| 24:+23,790 \| 25:+20,212 \| 26:+8,144` | https://tradetron.tech/bt/view/adf54a349623982ecda2d809ba7c167c |
| **`SL -950 / 250W`** | `999833042` | `ttbt-999700022261226` | +₹61,870 | — | +₹42,065 (ex-slip) | +₹51,505 (ex-slip) | 62.84% | -₹7,933 | 800 (200 sp) | **5/5** (`WFE 1.32`) | `21:-185 \| 22:+4,238 \| 23:+7,524 \| 24:+22,224 \| 25:+22,809 \| 26:+5,262` | https://tradetron.tech/backtest/list?bt_id=999700022261226 |
| **`SL -750 / 200W`** | `999833074` | `ttbt-999700058261226` | +₹60,837 | +₹59,690 | +₹40,716 | +₹50,203 | 59.02% | -₹5,899 | 402 | **5/5 (6/6)** | `21:+338 \| 22:+7,618 \| 23:+5,093 \| 24:+22,331 \| 25:+17,566 \| 26:+7,891` | https://tradetron.tech/bt/view/0d2513d61a65c363418a0177fa048e02 |
| **`SL -950 / 200W`** | `999833086` | `ttbt-999700078261226` | +₹56,589 | +₹55,444 | +₹36,564 | +₹46,004 | 62.30% | -₹7,790 | 400 | **5/5** | `21:-195 \| 22:+3,270 \| 23:+7,231 \| 24:+21,489 \| 25:+20,010 \| 26:+4,784` | https://tradetron.tech/bt/view/0c4460290714667a56e7f1d8b9280538 |
| **`SL -1150 / 250W`** | `999833046` | `ttbt-999700030261226` | +₹52,546 | +₹51,439 | +₹32,654 | +₹42,047 | 62.30% | -₹9,529 | 398 | **5/5** | `21:-663 \| 22:+2,658 \| 23:+5,821 \| 24:+19,640 \| 25:+23,371 \| 26:+1,719` | https://tradetron.tech/bt/view/a57388dade61d7792a06cd8e59e31c6c |

- **Sweep A Verdict: `PASS — BROAD HOLDING-UP PLATEAU!`** Tighter **`SL -750 / 250W`** is the #1 peak on both net profit (`+₹44,135` ex-slip @ `₹20`) and lowest DD (`-₹6,256`), with **6/6 green calendar years including `2021` & `2022`**.

## 3. Phase 3 — Sweep B: COMPLETE 6/6 Grid (`04C` Mon/Fri NF 300W PE, 60M `2021-11-19 → 2026-11-19`, `1m`, `high_low`, `Open`)

| Variant | Template ID | BT Job ID | Gross ₹ | TT Net ₹ | True Net `₹20/ord` | True Net `₹10 API` | WR % | Gross DD ₹ | Fills | Full Green Yrs (`22–26`) | Calendar Years (`21..26`) | Report |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| **`ST(10,2) + ADX>18`** | `999832798` | `ttbt-999699738261226` | **+₹59,722** | **+₹52,465** | **+₹23,956** | **+₹38,210** | 50.66% | -₹8,369 | 604 | **5/5** | `21:-231 \| 22:+1,531 \| 23:+12,006 \| 24:+13,800 \| 25:+19,347 \| 26:+13,270` | https://tradetron.tech/bt/view/c5f622613d5de411179f8e8e5db83fab |
| **`ST(10,2) + ADX>20`** *(Live)* | `999807454` | `ttbt-999699458261226` | +₹44,801 | +₹37,727 | +₹10,067 | +₹23,897 | 49.49% | -₹10,361 | 586 | 4/5 | `21:-231 \| 22:-3,029 \| 23:+10,881 \| 24:+8,798 \| 25:+15,216 \| 26:+13,166` | https://tradetron.tech/bt/view/6005820649bfbbc9813bba3a3da9e287 |
| **`ST(10,2) + ADX>22`** | `999832802` | `ttbt-999699742261226` | +₹28,171 | +₹21,353 | **-₹4,985** | +₹8,184 | 48.03% | -₹12,990 | 558 | 4/5 | `21:-1,852 \| 22:-5,278 \| 23:+9,942 \| 24:+8,642 \| 25:+7,147 \| 26:+9,571` | https://tradetron.tech/bt/view/4035ab349b1fef09e997406f5921c2a8 |
| **`ST(10,3) + ADX>18`** | `999832874` | `ttbt-999699826261226` | **+₹52,566** | **+₹46,259** | **+₹21,338** | **+₹33,798** | **50.95%** | **-₹7,257** | 528 | **5/5** | `21:-2,476 \| 22:+5,574 \| 23:+10,949 \| 24:+8,564 \| 25:+17,927 \| 26:+12,028` | https://tradetron.tech/bt/view/b0f05be60019ce47b16e0c749c80fae1 |
| **`ST(10,3) + ADX>20`** | `999832878` | `ttbt-999699834261226` | +₹44,873 | +₹38,895 | +₹15,295 | +₹27,095 | 50.60% | -₹8,846 | 500 | 4/5 | `21:-2,476 \| 22:-2,239 \| 23:+9,799 \| 24:+8,668 \| 25:+19,055 \| 26:+12,067` | https://tradetron.tech/bt/view/dc848f2a2ebe52399a46023ace6d331e |
| **`ST(10,3) + ADX>22`** | `999832882` | `ttbt-999699842261226` | +₹26,471 | +₹20,737 | **-₹1,636** | +₹9,550 | 49.15% | -₹11,810 | 474 | 4/5 | `21:-2,476 \| 22:-5,372 \| 23:+8,710 \| 24:+7,546 \| 25:+10,039 \| 26:+8,024` | https://tradetron.tech/bt/view/0fa59ca048535f778ade57d38c2c8184 |

- **Sweep B Verdict: `PASS — BROAD HOLDING-UP PLATEAU at ADX > 18`** (recommended `ST(10,3) + ADX > 18` for V2.2: lowest DD `-₹7,257`, strongest `2022: +₹5,574`, `13%` fewer orders).

## 4. Phase 3 — Sweep C: COMPLETE 3/3 Grid (`P3-06` Mon→Tue Overnight, 60M `2021-11-19 → 2026-11-19`)

| Entry Time | Template ID | BT Job ID | Gross ₹ | TT Net ₹ | WR % | Gross DD ₹ | Net DD ₹ | Green Yrs | Report |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **`15:10`** | `999832598` | `ttbt-999699542261226` | +₹31,418 | +₹28,958 | 64.95% | -₹10,982 | -₹11,112 | 3/5 (`22:-786, 25:-406`) | https://tradetron.tech/bt/view/48eb49f80b2964830d98c3418e83910f |
| **`15:15`** *(Baseline)* | `999807622` | `ttbt-999699462261226` | **+₹39,468** | **+₹37,048** | **65.28%** | **-₹9,071** | **-₹9,197** | **5/5** | https://tradetron.tech/bt/view/6770970772a61e4879b75d1c8955e27a |
| **`15:20`** | `999832602` | `ttbt-999699546261226` | **+₹40,450** | **+₹38,050** | **66.32%** | **-₹8,723** | **-₹9,130** | **5/5** | https://tradetron.tech/bt/view/ff3b4e1c0521cb640d0f1ba58d74e52c |

## 5. Final 10,000-Sim Monte Carlo Verdict (`₹20/ord` Conservative | `₹10 API`, post-`₹472/mo` Starter)

| Portfolio | Capital | Ann Net `₹20` (ROC) | Ann Net `₹10` (ROC) | Block-5d 95th DD (`₹20` / `₹10`) | Sharpe (`₹20` / `₹10`) | DSR N=35/14 (`₹20`) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| **Exact Live Bot (`06C 1L + 04C 1L`)** | `₹1.15L` | `₹17,056` (`14.8%`) | `₹22,429` (`19.5%`) | `-₹15,091` / `-₹13,105` | `1.60` / `1.97` | `78.5%–88.5%` | **LIVE CORE (READ-ONLY)** |
| **★ Winner Pure Intraday (`06C 1L + 04C 2L`, NO Set 7/8)** | `₹1.25L` | **`₹26,927` (`21.5%`)** | **`₹32,300` (`25.8%`)** | `-₹26,483` / `-₹24,243` | `1.41` / `1.65` | `67.3%–80.6%` | **★ V2.2 PAPER DEPLOY** *(+₹507/yr @ 2.0x slip + -40% decay)* |
| **V2.2 Full As-Is (`04C 2L + Set 7 @15:10`)** | `₹1.50L` | `₹28,091` (`18.7%`) | `₹35,512` (`23.7%`) | `-₹31,958` | `1.38` | — | Turns `-₹2,601/yr` @ 2.0x slip + -40% decay |
| **V2.2 (`04C 1L + Set 7 @15:10`)** | `₹1.45L` | `12.6%` ROC | — | `-₹21,658` | — | — | **SKIP** |

## 6. Pending Reconnect Action (Tradetron MCP Currently Disconnected)
- Once Tradetron MCP reconnects, clone template `999808242` into `UNIFIED_06C_1L_04C_2L_V2_2`, apply Sets 4–5 SL `-₹950`, scale Set 6 `04C` to `tt_lots(2)` / `-₹1,800` SL / `ST(10,3) + ADX > 18`, keep daily `15:05` UE (no Set 7/8), export JSON to Git, and deploy to `Live Offline` paper incubation at `1x`.
