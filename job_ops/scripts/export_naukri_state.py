#!/usr/bin/env python3
"""Local one-time helper to export signed-in Naukri Playwright session as Base64.

Run locally on your personal HP laptop (NEVER on corporate laptop or office Wi-Fi):
    python job_ops/scripts/export_naukri_state.py

Saves the Base64 string to gitignored `job_ops/data/naukri_storage_state.b64`
and copies it to clipboard (Windows `clip` if available) for pasting into
GitHub Actions Secret `NAUKRI_STORAGE_STATE_B64`.
"""

from __future__ import annotations

import base64
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = REPO_ROOT / "job_ops" / "data" / "naukri_storage_state.b64"
LOGIN_URL = "https://www.naukri.com/nlogin/login"


def copy_to_clipboard(text: str) -> bool:
    if shutil.which("clip"):
        proc = subprocess.run(["clip"], input=text, text=True, check=False)
        return proc.returncode == 0
    return False


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print(
            "Playwright is not installed. Run:\n"
            "  pip install -r job_ops/requirements.txt\n"
            "  playwright install chromium"
        )
        return 1

    print("=" * 68)
    print("Naukri Session Exporter -> GitHub Secret NAUKRI_STORAGE_STATE_B64")
    print("=" * 68)
    print("1. A visible Chromium window will open to Naukri login.")
    print("2. Sign in manually (complete any OTP/CAPTCHA yourself).")
    print("3. Confirm you can see your Naukri profile/dashboard.")
    print("4. Return here and press ENTER to export the session state.")
    print("=" * 68)

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(viewport={"width": 1366, "height": 768}, locale="en-IN")
            page = context.new_page()
            page.goto(LOGIN_URL, wait_until="domcontentloaded")
            input("\nPress ENTER once you are fully signed into Naukri... ")
            context.storage_state(path=str(tmp_path))
            browser.close()

        raw_bytes = tmp_path.read_bytes()
        encoded = base64.b64encode(raw_bytes).decode("ascii")

        OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUT_PATH.write_text(encoded, encoding="utf-8")

        copied = copy_to_clipboard(encoded)
        print(f"\n[OK] Exported Base64 session state ({len(encoded)} chars).")
        print(f"[OK] Saved locally (gitignored): {OUT_PATH}")
        if copied:
            print("[OK] Copied to Windows clipboard! Paste into GitHub Secret NAUKRI_STORAGE_STATE_B64.")
        else:
            print("[INFO] Open the file above, copy its single-line text, and save as GitHub Secret NAUKRI_STORAGE_STATE_B64.")
        print("[REMINDER] Never commit, share, or upload this file to Google Drive.")
        return 0
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
