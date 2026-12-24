# AGENTS.md — `personal-ai-ops` Workspace Rules

## Modules
- `trading_ops/` — Algorithmic options research & live audit (see `PROJECT_CONTEXT.md` and `.agents/skills/tradetron-strategy-lab/SKILL.md`).
- `job_ops/` — Lightweight Java/Spring Boot job-switch automation (see `.agents/skills/job-switch-ai-automation/SKILL.md`).

---

## Mandatory Google Drive Sync Protocol (`personal-ai-ops-sync`)
Shared Drive folder ID: `1F-XejXktUBMFqVClf5eA6OPn4giyLEqI` | Skills mirror subfolder `skills-sync/` ID: `17SKq6p9qh12E7SdTmCqAwmVbmtmkr7px`

### 1. Trading Ops (`trading_ops/`)
- Doc: `Antigravity_Research_Log` (`1ncv8cb5SU0SNlX-QQVegUlXGXncJ6WooP21mIKFSOMI`)
- Sheet: `FastBT_Scorecard_Live` (`1wpWl0M8grWtPKF4vDdiy1IfB3wXVqf54Q0fuz8E13-k`)
- Live Bot Isolation: **NEVER** modify active live `SID 1000413718` or retired `SID 1000355110`.
- Paid FastBT Approval: Always ask with exact rupee cost before calling paid `tt_backtest_strategy` / `tt_backtest_sweep`.

### 2. Job Switch Ops (`job_ops/`)
- Doc: `Job_Switch_Ops_Log` (`1l7ABHXRw3KJI5HYiqbTZj2AmywlJUTJCdmbB4SYWiUg`)
- Sheet: `Job_Applications_Live` (`1Lm6RYENR0I5OKuUkhFPp_oT_J6JhWNiyMqksVYl7Iwk`) — tabs `Daily_Shortlist_Queue`, `Applied_Tracker`, `Inbox_OA_and_HR_Log`
- **Session Start:** Read Section 3 ("Pending for Antigravity") of `Job_Switch_Ops_Log`.
- **Session End:**
  1. Commit & push safe files only (NEVER `job_ops/master_qa.json`, `job_ops/resume/`, `job_ops/data/`, cookies, `.env`, or credentials).
  2. Sync deduplicated rows to `Job_Applications_Live` (prefix any text starting with `+`, `-`, `=`, or `@` with a leading apostrophe `'`).
  3. Prepend a **plain-bullet** dated entry + compact metrics table at the top of Section 4 of `Job_Switch_Ops_Log` (never use H2 headings for bullet lines).
  4. Mirror `.agents/skills/job-switch-ai-automation/SKILL.md` to `personal-ai-ops-sync/skills-sync/job-switch-ai-automation-SKILL.md`.
- **Mandatory 6-Check Pre-Apply Gate:**
  1. Not Comcast / Comcast India Engineering Centre / Comcast agency.
  2. 60-day dedup on `(company_name, normalized_title)`.
  3. Match score `>= 75/100` (Java 17/21, Spring Boot, Microservices, PostgreSQL, Kafka, Spring AI; 3–7 yrs; HYD/BNG/CHN/Remote).
  4. Locked answer bank only (`job_ops/master_qa.json`, 60-day notice; never guess/print raw CTC or phone).
  5. Human pacing (15–40s) & daily caps (Day 1: 15 Naukri, 8 LinkedIn paused at Submit, 5 External ATS); halt cleanly on CAPTCHA/OTP/login expiry.
  6. Verify latest 4+ year single-column ATS resume PDF.
- **Hardware & Privacy:** Lightweight Python + GitHub Actions only — **NO Docker, NO local Ollama**. NEVER read/log raw CTC, phone numbers, or session cookies into Git, logs, or Google Drive.
