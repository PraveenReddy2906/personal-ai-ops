# Phase 1 (₹0) — Monte Carlo & PBO Robustness Audit (2026-12-26 14:07 IST)

## 1. Summary Table (MC-1 Daily Reshuffle, MC-2 1Y Bootstrap, Haircut Sharpe)

| Portfolio | Span | Days | Total Net ₹ | Ann Net post-Starter ₹ | Hist DD ₹ | MC-1 95% DD ₹ | MC-1 99% DD ₹ | MC-2 Med 1Y ₹ | MC-2 P5 1Y ₹ | P(12m Loss) | P(Kill) | R² | Ex-Top-3 ₹ | Ann SR | DSR (35/14) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Live Proxy (06E + 04C, ₹20/ord) | 3.27y | 351 | ₹72,223 | ₹16,429 | ₹-11,925 | ₹-22,578 | ₹-27,115 | ₹16,166 | ₹-8,165 | 14.1% | 50.6% | 0.930 | ₹58,569 | 1.48 | 70.4% / 82.5% |
| Live Proxy (06E + 04C, ₹10 API) | 3.27y | 351 | ₹89,781 | ₹21,801 | ₹-11,157 | ₹-19,966 | ₹-23,883 | ₹21,530 | ₹-2,836 | 7.4% | 40.6% | 0.953 | ₹75,939 | 1.84 | 88.2% / 94.3% |
| MASTER-V2 (All 8 Sets, ₹20/ord) | 3.29y | 511 | ₹128,401 | ₹33,418 | ₹-19,537 | ₹-64,199 | ₹-76,844 | ₹33,916 | ₹-27,550 | 18.0% | 77.3% | 0.966 | ₹101,094 | 1.07 | 42.0% / 57.8% |
| MASTER-V2 (All 8 Sets, ₹10 API) | 3.29y | 511 | ₹153,346 | ₹41,011 | ₹-18,215 | ₹-59,249 | ₹-71,127 | ₹41,473 | ₹-19,999 | 13.5% | 72.8% | 0.976 | ₹125,850 | 1.27 | 56.8% / 71.5% |
| MC-4 Style Bucket: Buyer Only (01C SX CE, ₹20) | 3.27y | 48 | ₹9,926 | ₹-2,633 | ₹-7,882 | ₹-10,339 | ₹-12,104 | ₹-3,015 | ₹-11,701 | 68.4% | 1.4% | 0.187 | ₹-4,446 | 0.50 | 11.0% / 20.3% |

## 2. MC-3 Block Bootstrap (Preserving Multi-Week Loss Clusters)

| Portfolio | Block = 5d (Med 1Y / P95 DD / P(Loss) / P(Kill)) | Block = 10d (Med 1Y / P95 DD / P(Loss) / P(Kill)) |
|---|---|---|
| Live Proxy (06E + 04C, ₹20/ord) | ₹15,198 / ₹-18,254 / 13.8% / 46.3% | ₹15,387 / ₹-17,345 / 13.9% / 43.1% |
| Live Proxy (06E + 04C, ₹10 API) | ₹20,559 / ₹-16,223 / 7.3% / 37.3% | ₹20,721 / ₹-15,281 / 7.0% / 34.2% |
| MASTER-V2 (All 8 Sets, ₹20/ord) | ₹32,586 / ₹-34,387 / 11.0% / 42.7% | ₹31,163 / ₹-31,205 / 9.6% / 34.6% |
| MASTER-V2 (All 8 Sets, ₹10 API) | ₹40,154 / ₹-31,467 / 6.2% / 34.0% | ₹38,796 / ₹-28,075 / 5.3% / 25.8% |
| MC-4 Style Bucket: Buyer Only (01C SX CE, ₹20) | ₹-4,241 / ₹-8,678 / 80.2% / 2.9% | ₹-4,059 / ₹-8,867 / 81.8% / 4.1% |

## 3. MC-5 Slippage & Edge-Decay Stress Matrix (MASTER-V2, ₹20/order + 0.15% Sell STT)

| Slippage Mult | Gross Edge Decay | 3.29Y Net ₹ | Ann Net post-Starter ₹ |
|---:|---:|---:|---:|
| 1.0x | -0% | ₹128,401 | ₹33,418 |
| 1.0x | -25% | ₹77,720 | ₹17,992 |
| 1.0x | -40% | ₹47,311 | ₹8,736 |
| 1.5x | -0% | ₹119,419 | ₹30,684 |
| 1.5x | -25% | ₹68,738 | ₹15,258 |
| 1.5x | -40% | ₹38,329 | ₹6,002 |
| 2.0x | -0% | ₹110,437 | ₹27,950 |
| 2.0x | -25% | ₹59,756 | ₹12,524 |
| 2.0x | -40% | ₹29,347 | ₹3,268 |

## 4. Early Gate Check — Set 8 (`01C` Sensex 0 DTE CE Buyer)
- **R²:** `0.187` | **Ex-Top-3 Days Net:** `₹-4,446` | **Ex-Top-5 Days Net:** `₹-9,227`
- **Verdict:** **`DROP`** (Rule: DROP if R² < 0.50 or Ex-Top-3 turns negative).

## 5. Final 10,000-Sim Monte Carlo Verdict — Pure Intraday `V2.2` Winner (26 Dec 2026, 17:45 IST)

| Portfolio | Capital | Ann Net `₹20` (ROC) | Ann Net `₹10` (ROC) | Block-5d 95th DD (`₹20` / `₹10`) | Sharpe (`₹20` / `₹10`) | DSR N=35/14 (`₹20`) | Stress (2.0x slip + -40% decay) |
|---|---:|---:|---:|---:|---:|---:|---|
| **Exact Live Bot (`06C 1L + 04C 1L`)** | `₹1.15L` | `₹17,056` (`14.8%`) | `₹22,429` (`19.5%`) | `-₹15,091` / `-₹13,105` | `1.60` / `1.97` | `78.5%–88.5%` | Positive (`P(KS -₹17.5k) = 2.2% / 0.8%`) |
| **★ Pure Intraday (`06C 1L + 04C 2L`)** | `₹1.25L` | **`₹26,927` (`21.5%`)** | **`₹32,300` (`25.8%`)** | `-₹26,483` / `-₹24,243` | `1.41` / `1.65` | `67.3%–80.6%` | **`+₹507/yr`** *(Return/DD `1.02`)* |
| **V2.2 Full As-Is (`04C 2L + Set 7 @15:10`)** | `₹1.50L` | `₹28,091` (`18.7%`) | `₹35,512` (`23.7%`) | `-₹31,958` | `1.38` | — | **`-₹2,601/yr`** *(Return/DD `0.88`)* |
| **V2.2 (`04C 1L + Set 7 @15:10`)** | `₹1.45L` | `12.6%` ROC | — | `-₹21,658` | — | — | SKIP |

- **Set 8 (`01C`):** PERMANENTLY DROPPED (`R² = 0.187`, Ex-Top-3 `-₹4,446`).
- **Set 7 (`P3-06`):** PARKED / OPTIONAL FUTURE (`15:10` left un-reverted + `2026-04-29` holiday ITM `ExpirySettle`).
- **Calibrated Live Kill Switch (`1x` `06C + 04C`):** `-₹17,500` (vs `-₹9,500` for `06C`-only).
