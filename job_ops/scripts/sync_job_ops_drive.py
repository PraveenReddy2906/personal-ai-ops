#!/usr/bin/env python3
"""Sync bridge between personal-ai-ops/job_ops and Google Drive personal-ai-ops-sync.

Mirrors the exact Drive/Docs/Sheets architecture used by trading_ops/:
- Local Antigravity mode: uses pre-authenticated `gdrive`, `gdocs`, `gsheets` CLIs.
- Headless CI mode (GitHub Actions): falls back to Google Service Account JSON
  from `GOOGLE_SERVICE_ACCOUNT_JSON` (raw JSON string or file path) if CLIs are absent.

Never logs or reads raw CTC, phone numbers, or session cookies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable

# Exact Drive IDs verified in personal-ai-ops-sync
SYNC_FOLDER_ID = os.getenv("JOB_OPS_SYNC_FOLDER_ID", "1F-XejXktUBMFqVClf5eA6OPn4giyLEqI")
SKILLS_SYNC_FOLDER_ID = os.getenv("JOB_OPS_SKILLS_SYNC_FOLDER_ID", "17SKq6p9qh12E7SdTmCqAwmVbmtmkr7px")
OPS_LOG_DOC_ID = os.getenv("JOB_OPS_LOG_DOC_ID", "1l7ABHXRw3KJI5HYiqbTZj2AmywlJUTJCdmbB4SYWiUg")
APPLICATIONS_SHEET_ID = os.getenv("JOB_APPLICATIONS_SHEET_ID", "1Lm6RYENR0I5OKuUkhFPp_oT_J6JhWNiyMqksVYl7Iwk")

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SKILL_PATH = REPO_ROOT / ".agents" / "skills" / "job-switch-ai-automation" / "SKILL.md"
MIRROR_SKILL_NAME = "job-switch-ai-automation-SKILL.md"

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

TAB_HEADERS: dict[str, list[str]] = {
    "Daily_Shortlist_Queue": [
        "Date_IST",
        "Job_ID",
        "Source",
        "Company",
        "Role",
        "Location",
        "Match_Score",
        "Apply_Type",
        "URL",
        "Status",
        "Skip_Reason",
    ],
    "Applied_Tracker": [
        "Date_IST",
        "Company",
        "Role",
        "Source",
        "Location",
        "Match_Score",
        "Resume_Version",
        "Screening_Answers_Used",
        "Status",
        "Referral_Sent",
        "URL",
        "Notes",
    ],
    "Inbox_OA_and_HR_Log": [
        "Date_IST",
        "Bucket",
        "Sender",
        "Company",
        "Subject",
        "Deadline_IST",
        "Action_Taken",
        "Telegram_Sent",
    ],
}


def now_ist_str(fmt: str = "%Y-%m-%d %H:%M") -> str:
    return dt.datetime.now(IST).strftime(fmt)


def escape_sheet_cell(value: Any) -> str:
    """Prefix text starting with +, -, =, or @ with a leading apostrophe.

    Prevents Google Sheets from interpreting values as formulas (#ERROR!).
    """
    if value is None:
        return ""
    text = str(value).replace("\r\n", " ").replace("\n", " ").strip()
    if text and text[0] in {"+", "-", "=", "@"}:
        return "'" + text
    return text


def normalize_text(value: str) -> str:
    """Normalize company/title strings for deduplication."""
    cleaned = re.sub(r"[^a-z0-9]+", " ", (value or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_title(title: str) -> str:
    """Normalize job title, removing common seniority/punctuation noise."""
    cleaned = normalize_text(title)
    noise = [
        "urgent hiring",
        "immediate joiner",
        "walk in",
        "hiring",
    ]
    for token in noise:
        cleaned = cleaned.replace(token, " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def _parse_date_safe(date_str: str) -> dt.date | None:
    if not date_str:
        return None
    m = re.search(r"(\d{4}-\d{2}-\d{2})", str(date_str))
    if not m:
        return None
    try:
        return dt.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def _has_cli(name: str) -> bool:
    return shutil.which(name) is not None


def _run_cli(args: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"CLI command failed ({proc.returncode}): {' '.join(args[:4])}\n"
            f"stderr: {proc.stderr.strip()}"
        )
    return proc


def _get_service_account_credentials():
    raw = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    if not raw:
        cred_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
        if cred_file and "\n" not in cred_file and len(cred_file) < 260:
            cred_path = Path(cred_file)
            if cred_path.exists():
                raw = cred_path.read_text(encoding="utf-8").strip()
    if not raw:
        return None

    from google.oauth2 import service_account  # type: ignore

    try:
        if raw.startswith("{"):
            info = json.loads(raw)
        elif "\n" not in raw and len(raw) < 260 and Path(raw).exists():
            info = json.loads(Path(raw).read_text(encoding="utf-8"))
        else:
            info = json.loads(raw)
        if not isinstance(info, dict):
            raise ValueError("Service account JSON must be an object.")
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Failed to parse GOOGLE_SERVICE_ACCOUNT_JSON credentials ({type(exc).__name__})."
        ) from None

    scopes = [
        "https://www.googleapis.com/auth/drive",
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/documents",
    ]
    try:
        return service_account.Credentials.from_service_account_info(info, scopes=scopes)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Failed to construct Google service account credentials ({type(exc).__name__})."
        ) from None


def _backend_mode() -> str:
    if _has_cli("gdrive") and _has_cli("gdocs") and _has_cli("gsheets"):
        return "cli"
    if os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON") or os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        return "service_account"
    return "none"


def read_ops_log_text(doc_id: str = OPS_LOG_DOC_ID) -> str:
    mode = _backend_mode()
    if mode == "cli":
        proc = _run_cli(["gdocs", "readonly", "read", doc_id, "--comments=false"])
        return proc.stdout
    if mode == "service_account":
        from googleapiclient.discovery import build  # type: ignore

        creds = _get_service_account_credentials()
        docs = build("docs", "v1", credentials=creds, cache_discovery=False)
        doc = docs.documents().get(documentId=doc_id).execute()
        chunks: list[str] = []
        for elem in doc.get("body", {}).get("content", []):
            para = elem.get("paragraph")
            if not para:
                continue
            for run in para.get("elements", []):
                tr = run.get("textRun")
                if tr and tr.get("content"):
                    chunks.append(tr["content"])
        return "".join(chunks)
    raise RuntimeError(
        "No Google Drive backend available. Run inside Antigravity (gdrive/gdocs/gsheets CLIs) "
        "or set GOOGLE_SERVICE_ACCOUNT_JSON."
    )


def extract_section_3(doc_text: str) -> str:
    """Extract Section 3 ('Pending for Antigravity') from Job_Switch_Ops_Log."""
    lines = doc_text.splitlines()
    capture = False
    out: list[str] = []
    for line in lines:
        if re.match(r"^\s*(#{1,3}\s*)?Section\s*3\b", line, flags=re.IGNORECASE):
            capture = True
            out.append(line)
            continue
        if capture and re.match(r"^\s*(#{1,3}\s*)?Section\s*4\b", line, flags=re.IGNORECASE):
            break
        if capture:
            out.append(line)
    return "\n".join(out).strip()


def read_sheet_rows(tab_name: str, sheet_id: str = APPLICATIONS_SHEET_ID) -> list[list[str]]:
    if tab_name not in TAB_HEADERS:
        raise ValueError(f"Unknown tab: {tab_name}")
    mode = _backend_mode()
    if mode == "cli":
        proc = _run_cli(["gsheets", "readonly", "read", sheet_id, f"{tab_name}!A1:Z5000", "--json"])
        data = json.loads(proc.stdout or "[]")
        if isinstance(data, dict):
            return [[str(c) for c in row] for row in data.get("values", [])]
        if isinstance(data, list):
            return [[str(c) for c in row] for row in data]
        return []
    if mode == "service_account":
        from googleapiclient.discovery import build  # type: ignore

        creds = _get_service_account_credentials()
        sheets = build("sheets", "v4", credentials=creds, cache_discovery=False)
        resp = (
            sheets.spreadsheets()
            .values()
            .get(spreadsheetId=sheet_id, range=f"{tab_name}!A1:Z5000")
            .execute()
        )
        return [[str(c) for c in row] for row in resp.get("values", [])]
    return []


def _row_dedup_key(tab_name: str, row: list[str]) -> tuple[str, ...]:
    padded = row + [""] * max(0, len(TAB_HEADERS[tab_name]) - len(row))
    if tab_name == "Daily_Shortlist_Queue":
        return (normalize_text(padded[3]), normalize_title(padded[4]))
    if tab_name == "Applied_Tracker":
        return (normalize_text(padded[1]), normalize_title(padded[2]))
    if tab_name == "Inbox_OA_and_HR_Log":
        return (normalize_text(padded[2]), normalize_text(padded[3]), normalize_text(padded[4]))
    return tuple(normalize_text(c) for c in padded)


def _is_within_window(date_str: str, window_days: int) -> bool:
    parsed = _parse_date_safe(date_str)
    if parsed is None:
        return True
    today = dt.datetime.now(IST).date()
    return (today - parsed).days <= window_days


def deduplicate_rows(
    tab_name: str,
    existing_rows: list[list[str]],
    candidate_rows: Iterable[list[Any]],
    window_days: int = 60,
) -> list[list[str]]:
    """Filter candidate rows against existing rows within a rolling window."""
    seen: set[tuple[str, ...]] = set()
    # Skip header row if present
    start_idx = 1 if existing_rows and existing_rows[0][:1] == [TAB_HEADERS[tab_name][0]] else 0
    for row in existing_rows[start_idx:]:
        date_val = row[0] if row else ""
        if _is_within_window(date_val, window_days):
            seen.add(_row_dedup_key(tab_name, row))

    to_append: list[list[str]] = []
    for raw_row in candidate_rows:
        escaped = [escape_sheet_cell(cell) for cell in raw_row]
        key = _row_dedup_key(tab_name, escaped)
        if not any(key) or key in seen:
            continue
        seen.add(key)
        to_append.append(escaped)
    return to_append


def append_sheet_rows(
    tab_name: str,
    rows: list[list[Any]],
    *,
    sheet_id: str = APPLICATIONS_SHEET_ID,
    dedup_window_days: int = 60,
    dry_run: bool = False,
) -> int:
    """Deduplicate and append rows to Job_Applications_Live."""
    if not rows:
        return 0
    if tab_name not in TAB_HEADERS:
        raise ValueError(f"Unsupported tab: {tab_name}")

    mode = _backend_mode()
    if dry_run or mode == "none":
        escaped = [[escape_sheet_cell(c) for c in r] for r in rows]
        print(f"[DRY-RUN] Would append {len(escaped)} row(s) to {tab_name} (backend={mode})")
        for sample in escaped[:3]:
            print(f"  sample: {sample}")
        return len(escaped)

    existing = read_sheet_rows(tab_name, sheet_id=sheet_id)
    filtered = deduplicate_rows(tab_name, existing, rows, window_days=dedup_window_days)
    if not filtered:
        print(f"[SYNC] {tab_name}: 0 new rows after {dedup_window_days}-day dedup.")
        return 0

    if mode == "cli":
        batch_ops = [{"op": "append", "range": f"{tab_name}!A1", "data": filtered}]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(batch_ops, tmp, ensure_ascii=False)
            tmp_path = tmp.name
        try:
            _run_cli(["gsheets", "mutate", "batch", sheet_id, "-f", tmp_path])
        finally:
            Path(tmp_path).unlink(missing_ok=True)
    else:
        from googleapiclient.discovery import build  # type: ignore

        creds = _get_service_account_credentials()
        sheets = build("sheets", "v4", credentials=creds, cache_discovery=False)
        (
            sheets.spreadsheets()
            .values()
            .append(
                spreadsheetId=sheet_id,
                range=f"{tab_name}!A1",
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body={"values": filtered},
            )
            .execute()
        )

    print(f"[SYNC] {tab_name}: appended {len(filtered)} deduplicated row(s).")
    return len(filtered)


def format_section_4_entry(
    entry_title: str,
    run_type: str,
    git_ref: str,
    metrics: dict[str, dict[str, int]] | None = None,
    highlights: list[str] | None = None,
    urgent_items: str = "None",
    issues_fixed: str = "None",
    files_synced: str = "None",
    open_questions: str = "None",
) -> str:
    """Build a plain-bullet dated Section 4 entry + compact metrics table.

    Never uses H2 headings for bullet lines (per Job_Switch_Ops_Log convention).
    """
    ts = now_ist_str("%Y-%m-%d %H:%M IST")
    default_metrics = metrics or {
        "Naukri": {"scanned": 0, "shortlisted": 0, "applied": 0, "skipped": 0, "external": 0, "errors": 0},
        "LinkedIn": {"scanned": 0, "shortlisted": 0, "applied": 0, "skipped": 0, "external": 0, "errors": 0},
        "External ATS": {"scanned": 0, "shortlisted": 0, "applied": 0, "skipped": 0, "external": 0, "errors": 0},
        "Gmail Triage": {"scanned": 0, "shortlisted": 0, "applied": 0, "skipped": 0, "external": 0, "errors": 0},
    }
    lines = [
        f"Entry: {entry_title} ({ts})",
        f"- Date / Time (IST): {ts}",
        f"- Run Type: {run_type}",
        f"- Git Commit / Branch: {git_ref}",
        "- Run Metrics Table:",
        "",
        "| Portal / Channel | Scanned | Shortlisted (>=75) | Applied | Skipped (Dedup/Block/Low Fit) | External Top Picks | CAPTCHA / Errors |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for portal, m in default_metrics.items():
        lines.append(
            f"| {portal} | {m.get('scanned', 0)} | {m.get('shortlisted', 0)} | {m.get('applied', 0)} "
            f"| {m.get('skipped', 0)} | {m.get('external', 0)} | {m.get('errors', 0)} |"
        )
    lines.append("")
    if highlights:
        lines.append("- Highlights / Top Companies:")
        for item in highlights:
            lines.append(f"  - {item}")
    else:
        lines.append("- Highlights / Top Companies: None")
    lines.append(f"- Urgent HR Calls or Expiring Online Assessments Caught: {urgent_items}")
    lines.append(f"- Selector / Script Issues Caught & Fixes Applied: {issues_fixed}")
    lines.append(f"- Files & Skills Synced: {files_synced}")
    lines.append(f"- Open Questions for Gemini: {open_questions}")
    return "\n".join(lines)


def prepend_section_4_entry(entry_text: str, *, doc_id: str = OPS_LOG_DOC_ID, dry_run: bool = False) -> bool:
    """Prepend a plain-bullet dated entry right under the Section 4 anchor."""
    if dry_run:
        print("[DRY-RUN] Would prepend to Section 4 of Job_Switch_Ops_Log:")
        print(entry_text)
        return True

    mode = _backend_mode()
    if mode == "cli":
        anchor = "Open Questions for Gemini:"
        escaped = entry_text.replace("\\", "\\\\").replace("/", "\\/").replace("\n", "\\n")
        _run_cli(
            [
                "gdocs",
                "mutate",
                "sed",
                doc_id,
                "-e",
                f"s/({re.escape(anchor)})/\\1\\n\\n{escaped}/",
                "--first",
            ],
            check=True,
        )
        print("[SYNC] Prepended entry to Section 4 of Job_Switch_Ops_Log.")
        return True

    if mode == "service_account":
        from googleapiclient.discovery import build  # type: ignore

        creds = _get_service_account_credentials()
        docs = build("docs", "v1", credentials=creds, cache_discovery=False)
        doc = docs.documents().get(documentId=doc_id).execute()
        insert_idx = None
        for elem in doc.get("body", {}).get("content", []):
            para = elem.get("paragraph")
            if not para:
                continue
            text = "".join(r.get("textRun", {}).get("content", "") for r in para.get("elements", []))
            if "Open Questions for Gemini:" in text:
                insert_idx = elem.get("endIndex")
                break
        if insert_idx is None:
            print("[WARN] Could not locate Section 4 template anchor; skipping prepend.")
            return False
        docs.documents().batchUpdate(
            documentId=doc_id,
            body={
                "requests": [
                    {
                        "insertText": {
                            "location": {"index": insert_idx},
                            "text": "\n" + entry_text + "\n\n",
                        }
                    }
                ]
            },
        ).execute()
        print("[SYNC] Prepended entry to Section 4 via Google Docs API.")
        return True

    print("[WARN] No Drive backend available to update Job_Switch_Ops_Log.")
    return False


def mirror_skill_to_drive(
    skill_path: Path = DEFAULT_SKILL_PATH,
    *,
    folder_id: str = SKILLS_SYNC_FOLDER_ID,
    target_name: str = MIRROR_SKILL_NAME,
    dry_run: bool = False,
) -> bool:
    """Mirror local job-switch-ai-automation SKILL.md to personal-ai-ops-sync/skills-sync/."""
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill file not found: {skill_path}")
    if dry_run:
        print(f"[DRY-RUN] Would mirror {skill_path} -> skills-sync/{target_name}")
        return True

    mode = _backend_mode()
    if mode != "cli":
        print(f"[INFO] Skill mirror skipped (requires local gdrive CLI, backend={mode}).")
        return False

    proc = _run_cli(["gdrive", "readonly", "ls", folder_id, "--json"])
    items = json.loads(proc.stdout or "[]")
    existing_id = next((item["id"] for item in items if item.get("name") == target_name), None)

    with tempfile.TemporaryDirectory() as tmpdir:
        staged = Path(tmpdir) / target_name
        shutil.copy2(skill_path, staged)
        if existing_id:
            _run_cli(["gdrive", "mutate", "update", existing_id, str(staged), "--mime-type", "text/markdown"])
            print(f"[SYNC] Updated skills-sync/{target_name} (ID: {existing_id}).")
        else:
            _run_cli(
                [
                    "gdrive",
                    "mutate",
                    "upload",
                    str(staged),
                    "--parent",
                    folder_id,
                    "--mime-type",
                    "text/markdown",
                ]
            )
            print(f"[SYNC] Uploaded skills-sync/{target_name} to folder {folder_id}.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Job Switch Ops Google Drive Sync Helper")
    parser.add_argument("--read-directives", action="store_true", help="Print Section 3 of Job_Switch_Ops_Log")
    parser.add_argument("--sync-skill", action="store_true", help="Mirror SKILL.md to skills-sync/")
    parser.add_argument("--dry-run", action="store_true", help="Simulate actions without writing to Drive/Sheets")
    parser.add_argument(
        "--test-escape",
        action="store_true",
        help="Run built-in unit self-test for sheet escaping and 60-day dedup",
    )
    args = parser.parse_args()

    if args.test_escape:
        assert escape_sheet_cell("+91-99999") == "'+91-99999"
        assert escape_sheet_cell("-5 LPA") == "'-5 LPA"
        assert escape_sheet_cell("=SUM(A1:A2)") == "'=SUM(A1:A2)"
        assert escape_sheet_cell("Java 21") == "Java 21"
        today = now_ist_str("%Y-%m-%d")
        existing = [
            TAB_HEADERS["Applied_Tracker"],
            [today, "Acme Corp", "Senior Java Developer", "Naukri", "HYD", "85", "v1", "locked", "Applied", "No", "", ""],
        ]
        candidates = [
            [today, "acme corp", "senior java developer", "LinkedIn", "HYD", "88", "v1", "locked", "Queued", "No", "", ""],
            [today, "Beta Tech", "SDE-2 Backend", "Naukri", "BNG", "82", "v1", "locked", "Queued", "No", "", ""],
        ]
        deduped = deduplicate_rows("Applied_Tracker", existing, candidates, window_days=60)
        assert len(deduped) == 1 and deduped[0][1] == "Beta Tech"
        print("[OK] escape_sheet_cell and 60-day dedup self-tests passed.")
        return 0

    if args.read_directives:
        if args.dry_run and _backend_mode() == "none":
            print("[DRY-RUN] No Drive CLI/SA configured; skipping live Section 3 read.")
        else:
            print(extract_section_3(read_ops_log_text()))

    if args.sync_skill:
        mirror_skill_to_drive(dry_run=args.dry_run)

    if not (args.read_directives or args.sync_skill or args.test_escape):
        print(f"Backend mode: {_backend_mode()} | Dry-run supported via --dry-run")
        print(f"  SYNC_FOLDER_ID        = {SYNC_FOLDER_ID}")
        print(f"  SKILLS_SYNC_FOLDER_ID = {SKILLS_SYNC_FOLDER_ID}")
        print(f"  OPS_LOG_DOC_ID        = {OPS_LOG_DOC_ID}")
        print(f"  APPLICATIONS_SHEET_ID = {APPLICATIONS_SHEET_ID}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
