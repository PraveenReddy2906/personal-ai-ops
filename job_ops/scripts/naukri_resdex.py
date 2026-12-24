#!/usr/bin/env python3
"""Daily Naukri Resdex profile recency refresh using Playwright storage state.

Designed for GitHub Actions (`NAUKRI_STORAGE_STATE_B64`).
- Decodes Playwright session state into a temporary file (cleaned up immediately).
- Detects CAPTCHA, OTP, or login expiry and exits cleanly with a Telegram warning.
- Never retries aggressively on anti-bot checks.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import random
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PROFILE_URL = "https://www.naukri.com/mnjuser/profile"


def send_telegram_warning(message: str, *, dry_run: bool = False) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if dry_run:
        print(f"[DRY-RUN] Telegram warning: {message}")
        return True
    if not token or not chat_id:
        print(f"[WARN] Telegram not configured. Message was: {message}")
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
        print(f"[WARN] Telegram send failed: {exc}")
        return False


def decode_storage_state_b64(raw_b64: str) -> dict:
    decoded = base64.b64decode(raw_b64.strip()).decode("utf-8")
    data = json.loads(decoded)
    if not isinstance(data, dict) or ("cookies" not in data and "origins" not in data):
        raise ValueError("Decoded NAUKRI_STORAGE_STATE_B64 is not a valid Playwright storage_state JSON.")
    return data


def detect_block_or_expiry(url: str, page_text: str, page_title: str = "") -> str | None:
    low_url = (url or "").lower()
    low_text = (page_text or "").lower()
    low_title = (page_title or "").lower()
    if "access denied" in low_title or "access denied" in low_text:
        return "WAF / datacenter-IP block detected (Access Denied — not a cookie expiry)."
    if "nlogin" in low_url or "/login" in low_url:
        return "Session expired (redirected to Naukri login page)."
    if any(k in low_text for k in ("verify you are human", "captcha", "recaptcha", "cloudflare")):
        return "CAPTCHA or anti-bot challenge detected."
    if any(k in low_text for k in ("enter otp", "one time password", "verify otp")):
        return "OTP verification challenge detected."
    return None


def refresh_profile(storage_state_path: Path, *, headless: bool = True, dry_run: bool = False) -> int:
    if dry_run:
        print("[DRY-RUN] Playwright refresh skipped; storage state file verified.")
        return 0

    from playwright.sync_api import sync_playwright  # type: ignore

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"],
        )
        context = browser.new_context(
            storage_state=str(storage_state_path),
            viewport={"width": 1366, "height": 768},
            locale="en-IN",
            timezone_id="Asia/Kolkata",
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()
        page.set_default_timeout(25000)

        try:
            page.goto(PROFILE_URL, wait_until="domcontentloaded")
            time.sleep(random.uniform(3.0, 6.0))

            page_title = ""
            try:
                page_title = (page.title() or "").strip()
            except Exception:  # noqa: BLE001
                page_title = ""

            body_text = page.inner_text("body")[:4000]
            issue = detect_block_or_expiry(page.url, body_text, page_title=page_title)
            if issue:
                if "WAF / datacenter-IP block" in issue:
                    hint = "Run Naukri Resume Headline refresh locally on your HP laptop (residential IP) instead of GitHub Actions."
                else:
                    hint = "Please re-run export_naukri_state.py locally and update GitHub Secret NAUKRI_STORAGE_STATE_B64."
                msg = (
                    f"Naukri Resdex Refresh HALTED: {issue} "
                    f"(url={page.url} | title={page_title!r}). {hint}"
                )
                print(f"::warning::{msg}")
                send_telegram_warning(msg)
                return 0  # Clean exit; never retry aggressively

            # Lightweight headline touch to refresh profile recency timestamp
            edit_btn = page.locator(".widgetHead .edit.icon, span.edit.icon").first
            if edit_btn.count() == 0:
                msg = "Naukri Resdex Refresh HALTED: Profile edit selector not found (layout change or logged out)."
                print(f"::warning::{msg}")
                send_telegram_warning(msg)
                return 0

            edit_btn.click()
            time.sleep(random.uniform(1.5, 3.0))

            textarea = page.locator("#resumeHeadlineTxt").first
            if textarea.count() == 0:
                msg = "Naukri Resdex Refresh HALTED: Resume headline textarea (#resumeHeadlineTxt) not found."
                print(f"::warning::{msg}")
                send_telegram_warning(msg)
                return 0

            current_headline = textarea.input_value()
            # Toggle trailing period/space cleanly so Naukri registers an update without changing meaning
            updated = current_headline[:-1] if current_headline.endswith(" ") else current_headline + " "
            textarea.fill(updated)
            time.sleep(random.uniform(1.0, 2.0))

            save_btn = page.locator("button:has-text('Save'), button.btn-dark-ot[type='submit']").first
            save_btn.click()
            time.sleep(random.uniform(2.5, 4.0))

            # Restore clean original headline (no trailing space)
            if edit_btn.count() > 0:
                edit_btn.click()
                time.sleep(random.uniform(1.2, 2.2))
                textarea.fill(current_headline.rstrip())
                time.sleep(random.uniform(1.0, 1.8))
                save_btn.click()
                time.sleep(random.uniform(2.0, 3.0))

            print("[OK] Naukri profile recency refreshed successfully.")
            return 0
        except Exception as exc:  # noqa: BLE001
            msg = f"Naukri Resdex Refresh warning: {type(exc).__name__}: {exc}"
            print(f"::warning::{msg}")
            send_telegram_warning(msg)
            return 0
        finally:
            context.close()
            browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Daily Naukri Resdex Profile Refresh")
    parser.add_argument("--dry-run", action="store_true", help="Validate without launching browser")
    parser.add_argument("--headed", action="store_true", help="Run Chromium in headed mode for local debug")
    args = parser.parse_args()

    raw_b64 = os.getenv("NAUKRI_STORAGE_STATE_B64", "").strip()
    if not raw_b64:
        msg = "NAUKRI_STORAGE_STATE_B64 secret is not set. Run export_naukri_state.py locally to generate it."
        if args.dry_run:
            print(f"[DRY-RUN] {msg}")
            return 0
        print(f"::warning::{msg}")
        send_telegram_warning(msg)
        return 0

    state_dict = decode_storage_state_b64(raw_b64)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(state_dict, tmp)
        tmp_path = Path(tmp.name)

    try:
        return refresh_profile(tmp_path, headless=not args.headed, dry_run=args.dry_run)
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
