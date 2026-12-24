---
name: job-switch-ai-automation
description: Lightweight job-switch automation for Java/Spring Boot backend roles (4+ yrs, HYD/BNG/CHN/Remote) via Naukri, LinkedIn, Gmail IMAP triage, and external ATS portals, synced with Google Drive personal-ai-ops-sync (`Job_Switch_Ops_Log`, `Job_Applications_Live`, `skills-sync/`). Enforces the 6-Check Pre-Apply Gate, strict PII/Comcast isolation, and zero Docker/Ollama dependencies.
---

# Job Switch AI Automation (`job_ops/`)

## 1. Mission & Target Profile
- **Target Role:** Mid-to-Senior Backend Software Engineer (DE II / SDE-2, 4+ years experience)
- **Core Stack:** Java 17/21, Spring Boot, Microservices, PostgreSQL (Oracle-to-PostgreSQL migrations), Apache Kafka, Redis, Docker/Kubernetes, Spring AI
- **Target Locations:** Hyderabad (`HYD`), Bengaluru (`BNG`), Chennai (`CHN`), and Remote
- **Notice Period:** 60 days (keep exact CTC, phone, email, and personal identifiers strictly in gitignored `job_ops/master_qa.json` — NEVER print or commit to Git or Drive)
- **Excluded Employers:** **Comcast** and **Comcast India Engineering Centre** (and staffing agencies hiring for Comcast)
- **Hardware Constraint:** Personal HP laptop (Core i3 / 12 GB RAM / 256 GB SSD). **NO Docker, NO local Ollama.** Offload scheduled jobs (`gmail_triage.yml`, `naukri_resdex_refresh.yml`) to GitHub Actions.
- **Employer Hygiene:** Zero job-hunt activity on corporate laptop or office Wi-Fi. LinkedIn Open-to-Work strictly Recruiters only.

---

## 2. Google Drive Sync Architecture (`personal-ai-ops-sync`)
Mirror the exact `trading_ops/` Drive/Docs/Sheets bridge:
- **Folder:** `personal-ai-ops-sync` (ID: `1F-XejXktUBMFqVClf5eA6OPn4giyLEqI`)
- **Google Doc:** `Job_Switch_Ops_Log` (ID: `1l7ABHXRw3KJI5HYiqbTZj2AmywlJUTJCdmbB4SYWiUg`)
- **Google Sheet:** `Job_Applications_Live` (ID: `1Lm6RYENR0I5OKuUkhFPp_oT_J6JhWNiyMqksVYl7Iwk`)
  - Tabs: `Daily_Shortlist_Queue`, `Applied_Tracker`, `Inbox_OA_and_HR_Log`
- **Skill Mirror Subfolder:** `skills-sync/` (ID: `17SKq6p9qh12E7SdTmCqAwmVbmtmkr7px`)
  - Mirror file: `job-switch-ai-automation-SKILL.md`

### Mandatory Handoff Protocol (Every Session)
0. **Step 0 (Local Daily Apply Batch — 5-Second Naukri Recency Touch):** Because Naukri's WAF blocks GitHub Actions datacenter IPs (`Access Denied`), open `https://www.naukri.com/mnjuser/profile` locally in your signed-in browser (residential IP), click Edit on **Resume Headline**, make a harmless toggle (trailing space save → restore), and save to refresh Resdex recency.
1. **Session Start:** Read Section 3 ("Pending for Antigravity") of `Job_Switch_Ops_Log` (via `python job_ops/scripts/sync_job_ops_drive.py --read-directives` or `gdocs readonly read`).
2. **During Execution:**
   - Prefix any Google Sheets cell value starting with `+`, `-`, `=`, or `@` with a leading apostrophe `'` so Sheets never renders `#ERROR!`.
   - Deduplicate `(company_name, normalized_title)` over a rolling 60-day window.
3. **Session End:**
   - Commit and push safe code changes to `personal-ai-ops` (verify `job_ops/master_qa.json`, `job_ops/resume/`, `job_ops/data/`, cookies, `.env`, and credentials are NOT staged).
   - Sync deduplicated rows to `Job_Applications_Live`.
   - Prepend a **plain-bullet** dated entry + compact metrics table at the top of Section 4 of `Job_Switch_Ops_Log` (**never use H2 headings for bullet lines**).
   - Mirror any changes to `.agents/skills/job-switch-ai-automation/SKILL.md` to `personal-ai-ops-sync/skills-sync/job-switch-ai-automation-SKILL.md`.

---

## 3. Mandatory 6-Check Pre-Apply Gate
Enforce all 6 checks before EVERY application:
1. **Check 1 — Employer Block:** Listing is NOT Comcast, Comcast India Engineering Centre, or a staffing agency hiring for Comcast.
2. **Check 2 — 60-Day Dedup:** `(company_name, normalized_title)` does NOT already exist in `Applied_Tracker` within the last 60 days.
3. **Check 3 — Match Score Floor (`>= 75/100`):** Core Java/Spring Boot backend fit, 3–7 years band, HYD/BNG/CHN/Remote location match.
4. **Check 4 — Locked Answer Bank Only:** Pull notice period (60 days), CTC (exact LPA vs annual INR), relocation, and skill years strictly from local gitignored `job_ops/master_qa.json`. Never guess or hallucinate knockout answers.
5. **Check 5 — Human Pacing & Clean Halt:** Randomized 15–40s delays between actions. Daily caps: max 30 Naukri internal/day, 10–15 LinkedIn Easy Apply/day (pause before final Submit), 5–10 curated External ATS/day. Day-1 ramp: 15 Naukri + 8 LinkedIn + 5 External ATS. Halt immediately and alert user on CAPTCHA, OTP, login expiry, or unknown screening questions.
6. **Check 6 — Latest Resume Verification:** Confirm default/uploaded resume is the latest 4+ year single-column ATS PDF in `job_ops/resume/`, never older 2025/early-2026 drafts.

---

## 4. Module Layout & Scripts
- `job_ops/scripts/sync_job_ops_drive.py` — Drive/Docs/Sheets sync bridge (uses local `gdrive`/`gdocs`/`gsheets` CLIs, or `GOOGLE_SERVICE_ACCOUNT_JSON` on GitHub Actions).
- `job_ops/scripts/gmail_triage.py` — Pure-stdlib IMAP + Gemini Flash-Lite email classifier (`INTERVIEW_CALL`, `ONLINE_ASSESSMENT`, `RECRUITER_OUTREACH`, `JOB_ALERT_DIGEST`, `REJECTION_NOISE`), JD scorer (`0–100`), 60-day dedup, Sheets sync, and instant Telegram alerts for `INTERVIEW_CALL` & `ONLINE_ASSESSMENT`.
- `job_ops/scripts/naukri_resdex.py` — Daily Playwright profile recency refresh using `NAUKRI_STORAGE_STATE_B64`; clean exit + Telegram warning on CAPTCHA/OTP/session expiry (no aggressive retries).
- `job_ops/scripts/export_naukri_state.py` — One-time local helper for exporting a signed-in Naukri Playwright session as Base64 for GitHub Secrets.
- `.github/workflows/gmail_triage.yml` — Runs every 2 hours (08:00–22:00 IST / `30 2,4,6,8,10,12,14,16 * * *` UTC).
- `.github/workflows/naukri_resdex_refresh.yml` — Runs daily at 08:45 AM IST (`15 3 * * *` UTC).

---

## 5. GitHub Secrets Checklist
- `GMAIL_USER` — Gmail address for triage
- `GMAIL_APP_PASSWORD` — Google App Password (16-char, 2FA required)
- `GEMINI_API_KEY` — Gemini Flash-Lite API key (use paid Tier-1 before processing private HR emails)
- `TELEGRAM_BOT_TOKEN` — Telegram bot token for instant alerts
- `TELEGRAM_CHAT_ID` — Target Telegram chat ID
- `NAUKRI_STORAGE_STATE_B64` — Base64 Playwright session from `export_naukri_state.py`
- `GOOGLE_SERVICE_ACCOUNT_JSON` — Optional for headless GitHub Actions sync to `Job_Applications_Live` (share sheet with the service account email as Editor)
