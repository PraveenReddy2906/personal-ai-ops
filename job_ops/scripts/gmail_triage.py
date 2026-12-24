#!/usr/bin/env python3
"""Gmail Triage + Job Alert Scorer for personal-ai-ops/job_ops.

Lightweight pure-stdlib implementation (NO Docker, NO local Ollama):
- Connects via Gmail IMAP App Password (`GMAIL_USER`, `GMAIL_APP_PASSWORD`)
- Classifies emails via Gemini Flash-Lite (`GEMINI_API_KEY`) into:
  INTERVIEW_CALL, ONLINE_ASSESSMENT, RECRUITER_OUTREACH, JOB_ALERT_DIGEST, REJECTION_NOISE
- Extracts Naukri/LinkedIn job links and scores JDs 0-100 against:
  Java 17/21 + Spring Boot + Microservices + PostgreSQL + Kafka + Spring AI
  (4+ yrs, HYD/BNG/CHN/Remote, 60-day notice, excluding Comcast)
- Deduplicates (company, normalized_title) over 60 days
- Syncs to Google Sheet `Job_Applications_Live` via sync_job_ops_drive.py
- Sends instant Telegram alerts (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`)
  for INTERVIEW_CALL and ONLINE_ASSESSMENT.

Never logs raw CTC, phone numbers, credentials, or session cookies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import email
import html
import imaplib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from email.header import decode_header
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from sync_job_ops_drive import (  # noqa: E402
    IST,
    append_sheet_rows,
    normalize_text,
    normalize_title,
    now_ist_str,
)

SEEN_CACHE_PATH = REPO_ROOT / "job_ops" / "data" / "seen_jobs.json"
DEDUP_WINDOW_DAYS = 60
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_MODEL = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
GEMINI_FALLBACK_MODELS = [
    m
    for m in dict.fromkeys([GEMINI_MODEL, "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"])
    if m
]
_LOGGED_GEMINI_ERRORS: set[tuple[str, int]] = set()

VALID_BUCKETS = {
    "INTERVIEW_CALL",
    "ONLINE_ASSESSMENT",
    "RECRUITER_OUTREACH",
    "JOB_ALERT_DIGEST",
    "REJECTION_NOISE",
}

BLOCKED_EMPLOYERS = (
    "comcast",
    "comcast india",
    "comcast india engineering",
    "sky plc",  # Comcast subsidiary check kept informational only; primary block is Comcast
)

PREFERRED_LOCATIONS = ("hyderabad", "hyd", "bengaluru", "bangalore", "bng", "chennai", "chn", "remote", "wfh")

SKILL_WEIGHTS: list[tuple[tuple[str, ...], int]] = [
    (("java 21", "java 17", "java17", "java21", "core java", "java"), 24),
    (("spring boot", "springboot", "spring"), 20),
    (("microservices", "micro services", "distributed systems"), 15),
    (("postgresql", "postgres", "oracle"), 12),
    (("kafka", "apache kafka", "event driven"), 12),
    (("spring ai", "llm", "rag", "genai", "gen ai"), 7),
    (("redis", "docker", "kubernetes", "k8s", "aws"), 5),
    (("4+", "3-6", "3-7", "4-6", "4-7", "4-8", "sde 2", "sde-2", "de ii", "senior software"), 5),
]

JOB_URL_RE = re.compile(
    r"https?://(?:www\.)?(?:naukri\.com/job-listings[^\s\"'<>)]+|linkedin\.com/jobs/view/[^\s\"'<>)]+)",
    flags=re.IGNORECASE,
)


def decode_mime_header(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded: list[str] = []
    for chunk, charset in parts:
        if isinstance(chunk, bytes):
            decoded.append(chunk.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(str(chunk))
    return " ".join(decoded).strip()


def extract_email_body(msg: email.message.Message) -> str:
    plain_parts: list[str] = []
    html_parts: list[str] = []
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp = str(part.get("Content-Disposition") or "")
            if "attachment" in disp.lower():
                continue
            payload = part.get_payload(decode=True)
            if not payload:
                continue
            text = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
            if ctype == "text/plain":
                plain_parts.append(text)
            elif ctype == "text/html":
                html_parts.append(text)
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            text = payload.decode(msg.get_content_charset() or "utf-8", errors="replace")
            if msg.get_content_type() == "text/html":
                html_parts.append(text)
            else:
                plain_parts.append(text)

    if plain_parts:
        return "\n".join(plain_parts)
    if html_parts:
        raw_html = "\n".join(html_parts)
        stripped = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.I | re.S)
        stripped = re.sub(r"<[^>]+>", " ", stripped)
        return html.unescape(re.sub(r"\s+", " ", stripped))
    return ""


def is_blocked_employer(text: str) -> bool:
    low = (text or "").lower()
    return "comcast" in low


def extract_job_links(text: str) -> list[str]:
    seen: set[str] = set()
    links: list[str] = []
    for match in JOB_URL_RE.findall(text or ""):
        clean = match.rstrip(".,;)")
        norm = clean.split("?")[0].lower()
        if norm not in seen:
            seen.add(norm)
            links.append(clean)
    return links


def score_jd(title: str, company: str, location: str, body: str) -> tuple[int, str]:
    """Deterministic 0-100 scorer for backend Java/Spring Boot target profile."""
    combined = f"{title} {company} {location} {body}".lower()
    if is_blocked_employer(f"{company} {title} {body}"):
        return 0, "Employer blocked (Comcast)"

    score = 0
    for keywords, weight in SKILL_WEIGHTS:
        if any(kw in combined for kw in keywords):
            score += weight

    loc_low = (location or combined).lower()
    if any(loc in loc_low for loc in PREFERRED_LOCATIONS):
        score = min(100, score)
    else:
        score = max(0, score - 15)

    score = min(100, max(0, score))
    reason = "" if score >= 75 else f"Low fit score ({score}/100)"
    return score, reason


def load_seen_cache(path: Path = SEEN_CACHE_PATH) -> dict[str, str]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_seen_cache(cache: dict[str, str], path: Path = SEEN_CACHE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Prune entries older than 60 days
    cutoff = (dt.datetime.now(IST).date() - dt.timedelta(days=DEDUP_WINDOW_DAYS)).isoformat()
    pruned = {k: v for k, v in cache.items() if str(v)[:10] >= cutoff}
    path.write_text(json.dumps(pruned, indent=2, sort_keys=True), encoding="utf-8")


def job_dedup_key(company: str, title: str) -> str:
    return f"{normalize_text(company)}::{normalize_title(title)}"


IGNORE_NOISE_SENDERS = (
    "notifications@github.com",
    "noreply@github.com",
    "github actions",
    "bookmyshow",
    "tradetron",
    "drive-shares-dm-noreply@google.com",
    "comments-noreply@docs.google.com",
    "docs.google.com",
)


def is_ignored_noise_email(sender: str, subject: str) -> bool:
    """Fast pre-filter for non-job automated emails (GitHub, BookMyShow, Tradetron, Docs)."""
    combined = f"{sender} {subject}".lower()
    return any(token in combined for token in IGNORE_NOISE_SENDERS)


def classify_with_rules(subject: str, sender: str, body: str) -> dict[str, Any]:
    """Fallback deterministic classifier if Gemini API key is absent or fails."""
    text = f"{subject} {sender} {body[:1500]}".lower()
    if any(k in text for k in ("hackerrank", "codility", "online assessment", "coding test", "oa link", "assessment invite")):
        bucket = "ONLINE_ASSESSMENT"
    elif any(k in text for k in ("interview invite", "interview scheduled", "schedule an interview", "technical round", "zoom link", "teams meeting")):
        bucket = "INTERVIEW_CALL"
    elif any(k in text for k in ("job alert", "jobs matching", "recommended jobs", "new jobs for you", "naukri alerts", "linkedin job alerts")):
        bucket = "JOB_ALERT_DIGEST"
    elif any(k in text for k in ("unfortunately", "not moving forward", "regret to inform", "position has been filled")):
        bucket = "REJECTION_NOISE"
    elif any(k in text for k in ("recruiter", "opportunity", "opening for", "reaching out", "shortlisted", "share your resume")):
        bucket = "RECRUITER_OUTREACH"
    else:
        bucket = "REJECTION_NOISE"

    return {
        "bucket": bucket,
        "company": sender.split("<")[0].strip()[:60] or "Unknown",
        "deadline_ist": "",
        "summary": subject[:120],
    }


def classify_with_gemini(subject: str, sender: str, body: str, api_key: str) -> dict[str, Any]:
    """Classify email using Gemini Flash-Lite REST API with fallback models."""
    prompt = (
        "Classify this job-search email into EXACTLY ONE JSON object with keys: "
        'bucket (one of INTERVIEW_CALL, ONLINE_ASSESSMENT, RECRUITER_OUTREACH, JOB_ALERT_DIGEST, REJECTION_NOISE), '
        "company (short string), deadline_ist (YYYY-MM-DD HH:MM IST or empty string), "
        "summary (max 15 words, NO phone numbers or CTC).\n\n"
        f"From: {sender[:120]}\n"
        f"Subject: {subject[:200]}\n"
        f"Body:\n{body[:2000]}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    last_exc: Exception | None = None
    for model in GEMINI_FALLBACK_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)
            bucket = str(parsed.get("bucket", "REJECTION_NOISE")).upper().strip()
            if bucket not in VALID_BUCKETS:
                bucket = "REJECTION_NOISE"
            return {
                "bucket": bucket,
                "company": str(parsed.get("company", ""))[:80] or "Unknown",
                "deadline_ist": str(parsed.get("deadline_ist", ""))[:40],
                "summary": str(parsed.get("summary", subject[:120]))[:140],
            }
        except urllib.error.HTTPError as exc:
            last_exc = exc
            err_key = (model, exc.code)
            if err_key not in _LOGGED_GEMINI_ERRORS:
                _LOGGED_GEMINI_ERRORS.add(err_key)
                try:
                    snippet = exc.read().decode("utf-8", errors="replace").replace("\n", " ")[:240]
                except Exception:  # noqa: BLE001
                    snippet = ""
                print(f"[WARN] Gemini HTTP {exc.code} on model={model}: {snippet}")
            continue
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            continue
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("No Gemini models configured.")


def send_telegram_alert(message: str, *, dry_run: bool = False) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if dry_run:
        print(f"[DRY-RUN] Telegram alert: {message}")
        return True
    if not token or not chat_id:
        print("[WARN] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set; skipping alert.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode(
        {"chat_id": chat_id, "text": message[:3800], "disable_web_page_preview": "true"}
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return 200 <= resp.status < 300
    except urllib.error.URLError as exc:
        print(f"[WARN] Telegram alert failed: {exc}")
        return False


def get_gmail_accounts() -> list[tuple[str, str]]:
    """Return list of (user, app_password) tuples for all configured inboxes.

    Supports both primary (`GMAIL_USER`, `GMAIL_APP_PASSWORD`) and secondary
    (`GMAIL_USER_2`, `GMAIL_APP_PASSWORD_2`) accounts so Naukri and LinkedIn
    emails can both be monitored.
    """
    accounts: list[tuple[str, str]] = []
    u1 = os.getenv("GMAIL_USER", "").strip()
    p1 = os.getenv("GMAIL_APP_PASSWORD", "").strip()
    if u1 and p1:
        accounts.append((u1, p1))
    u2 = os.getenv("GMAIL_USER_2", "").strip()
    p2 = os.getenv("GMAIL_APP_PASSWORD_2", "").strip()
    if u2 and p2:
        accounts.append((u2, p2))
    return accounts


def fetch_recent_emails(
    max_messages: int = 30,
    lookback_days: int = 2,
    *,
    user: str | None = None,
    app_pw: str | None = None,
) -> list[dict[str, str]]:
    user = (user or os.getenv("GMAIL_USER", "")).strip()
    app_pw = (app_pw or os.getenv("GMAIL_APP_PASSWORD", "")).strip()
    if not user or not app_pw:
        raise RuntimeError("Missing Gmail IMAP credentials (GMAIL_USER / GMAIL_APP_PASSWORD).")

    since_date = (dt.datetime.now(IST) - dt.timedelta(days=lookback_days)).strftime("%d-%b-%Y")
    messages: list[dict[str, str]] = []
    with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
        imap.login(user, app_pw)
        imap.select("INBOX", readonly=True)
        status, data = imap.search(None, f'(SINCE "{since_date}")')
        if status != "OK" or not data or not data[0]:
            return []
        ids = data[0].split()[-max_messages:]
        for msg_id in reversed(ids):
            st, msg_data = imap.fetch(msg_id, "(RFC822)")
            if st != "OK" or not msg_data or not msg_data[0]:
                continue
            raw_bytes = msg_data[0][1]
            if not isinstance(raw_bytes, (bytes, bytearray)):
                continue
            parsed = email.message_from_bytes(raw_bytes)
            messages.append(
                {
                    "sender": decode_mime_header(parsed.get("From")),
                    "subject": decode_mime_header(parsed.get("Subject")),
                    "date": decode_mime_header(parsed.get("Date")),
                    "body": extract_email_body(parsed),
                }
            )
    return messages


def process_messages(messages: list[dict[str, str]], *, dry_run: bool = False) -> dict[str, int]:
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    seen = load_seen_cache()
    today_str = now_ist_str("%Y-%m-%d %H:%M")
    today_date = now_ist_str("%Y-%m-%d")

    inbox_rows: list[list[str]] = []
    shortlist_rows: list[list[str]] = []
    stats = {"scanned": len(messages), "alerts": 0, "shortlisted": 0, "skipped": 0}

    for msg in messages:
        sender = msg.get("sender", "")
        subject = msg.get("subject", "")
        body = msg.get("body", "")

        if is_ignored_noise_email(sender, subject):
            stats["skipped"] += 1
            continue

        if gemini_key:
            try:
                cls = classify_with_gemini(subject, sender, body, gemini_key)
            except Exception as exc:  # noqa: BLE001
                print(f"[WARN] Gemini classify failed ({exc}); using rule fallback.")
                cls = classify_with_rules(subject, sender, body)
        else:
            cls = classify_with_rules(subject, sender, body)

        bucket = cls["bucket"]
        company = cls["company"]
        deadline_ist = cls["deadline_ist"]

        telegram_sent = "No"
        action_taken = "Logged"
        if bucket in {"INTERVIEW_CALL", "ONLINE_ASSESSMENT"}:
            alert_text = (
                f"[{bucket}] {company}\n"
                f"Subject: {subject[:160]}\n"
                f"From: {sender[:100]}\n"
                f"Deadline: {deadline_ist or 'Check email'}"
            )
            ok = send_telegram_alert(alert_text, dry_run=dry_run)
            telegram_sent = "Yes" if ok else "Failed"
            action_taken = "Telegram alerted"
            stats["alerts"] += 1

        if bucket != "REJECTION_NOISE":
            inbox_rows.append(
                [today_str, bucket, sender[:100], company, subject[:180], deadline_ist, action_taken, telegram_sent]
            )

        if bucket in {"JOB_ALERT_DIGEST", "RECRUITER_OUTREACH"}:
            links = extract_job_links(f"{subject}\n{body}")
            for idx, link in enumerate(links, start=1):
                source = "LinkedIn" if "linkedin.com" in link.lower() else "Naukri"
                # Use link slug as a lightweight title hint when full JD isn't fetched
                slug = link.split("?")[0].rstrip("/").split("/")[-1]
                title_hint = re.sub(r"[-_]+", " ", slug)[:80] or subject[:80]
                key = job_dedup_key(company, title_hint)
                if key in seen:
                    stats["skipped"] += 1
                    continue
                score, skip_reason = score_jd(title_hint, company, "", f"{subject} {body[:2000]}")
                status_val = "SHORTLISTED" if score >= 75 else "SKIPPED"
                if status_val == "SHORTLISTED":
                    stats["shortlisted"] += 1
                else:
                    stats["skipped"] += 1
                seen[key] = today_date
                shortlist_rows.append(
                    [
                        today_str,
                        f"EML-{today_date.replace('-', '')}-{idx:03d}",
                        source,
                        company,
                        title_hint,
                        "HYD/BNG/CHN/Remote",
                        str(score),
                        "Email Link",
                        link,
                        status_val,
                        skip_reason,
                    ]
                )

    append_sheet_rows("Inbox_OA_and_HR_Log", inbox_rows, dry_run=dry_run)
    append_sheet_rows("Daily_Shortlist_Queue", shortlist_rows, dry_run=dry_run)
    if not dry_run:
        save_seen_cache(seen)

    print(
        f"[DONE] Scanned={stats['scanned']} | Alerts={stats['alerts']} "
        f"| Shortlisted={stats['shortlisted']} | Skipped={stats['skipped']}"
    )
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Gmail Triage & JD Scorer")
    parser.add_argument("--dry-run", action="store_true", help="Run with mock/no writes to Sheets or Telegram")
    parser.add_argument("--max-messages", type=int, default=30)
    parser.add_argument("--lookback-days", type=int, default=2)
    args = parser.parse_args()

    accounts = get_gmail_accounts()
    if args.dry_run and not accounts:
        print("[DRY-RUN] GMAIL credentials not set; running synthetic triage smoke test.")
        sample = [
            {
                "sender": "recruiter@example-tech.com",
                "subject": "Online Assessment Invite: Senior Java 21 Spring Boot Backend Engineer",
                "date": now_ist_str(),
                "body": "Please complete your HackerRank assessment for Hyderabad/Remote role. Microservices, Kafka, PostgreSQL.",
            },
            {
                "sender": "alerts@naukri.com",
                "subject": "New Java Spring Boot Microservices Jobs in Hyderabad & Bengaluru",
                "date": now_ist_str(),
                "body": "Apply: https://www.naukri.com/job-listings-java-21-spring-boot-kafka-microservices-hyderabad-123456",
            },
            {
                "sender": "hr@comcast.example",
                "subject": "Job Alert: Comcast Java Engineer",
                "date": now_ist_str(),
                "body": "https://www.naukri.com/job-listings-comcast-java-engineer-chennai-999999",
            },
        ]
        process_messages(sample, dry_run=True)
        return 0

    if not accounts:
        raise RuntimeError(
            "No Gmail accounts configured. Set GMAIL_USER/GMAIL_APP_PASSWORD "
            "(and optionally GMAIL_USER_2/GMAIL_APP_PASSWORD_2 for a second inbox)."
        )

    all_messages: list[dict[str, str]] = []
    for idx, (acct_user, acct_pw) in enumerate(accounts, start=1):
        print(f"[IMAP] Fetching recent emails from inbox #{idx} (address redacted)...")
        try:
            fetched = fetch_recent_emails(
                max_messages=args.max_messages,
                lookback_days=args.lookback_days,
                user=acct_user,
                app_pw=acct_pw,
            )
            print(f"[IMAP] Inbox #{idx}: fetched {len(fetched)} message(s).")
            all_messages.extend(fetched)
        except Exception as exc:  # noqa: BLE001
            print(f"[WARN] Inbox #{idx} fetch failed: {type(exc).__name__}: {exc}")

    process_messages(all_messages, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
