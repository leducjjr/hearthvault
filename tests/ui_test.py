#!/usr/bin/env python3
# SPDX-License-Identifier: MIT  (see LICENSE)
"""
Browser checks for the page (needs Playwright with Chromium; skipped without it).
Run:  python tests/ui_test.py   (smoke_test.py runs it too)
"""

import shutil
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
import local_ai_chat as app  # noqa: E402
from make_screenshots import Demo, free_port  # noqa: E402

FAILS = []


def check(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  (Playwright not installed: skipped the browser checks)")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="lac_ui_"))
    Demo.only_one = True
    fport, port = free_port(), free_port()
    fake = ThreadingHTTPServer(("127.0.0.1", fport), Demo)
    threading.Thread(target=fake.serve_forever, daemon=True).start()
    store = app.Store(tmp / "chats.db")
    with store.connect() as c:
        c.execute("UPDATE backends SET base_url=?", (f"http://127.0.0.1:{fport}/v1",))
    ready = threading.Event()
    threading.Thread(target=app.serve, kwargs=dict(port=port, data_dir=tmp, open_browser=False,
                                                   ready=lambda h: ready.set()), daemon=True).start()
    ready.wait(10)
    errors = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(bypass_csp=True)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{port}/#/new")
            page.wait_for_function("document.querySelector('#status').textContent.includes('model available')")
            page.wait_for_function("document.querySelector('#modelInp').value !== ''", timeout=5000)
            check(page.input_value("#modelInp") == "qwen3.5:9b", "with one model, it is picked and shown in the Model box")
            check(not page.is_visible("#restartBanner"), "no restart banner when nothing was updated")
            page.click("#sysBtn")
            check(page.is_checked("#sysUseGlobal") and "no system prompt for all chats" in page.text_content("#sysGlobalText"),
                  "the chat's System prompt panel shows the prompt for all chats and its switch")
            page.click("#sysClose")
            page.fill("#input", "Hello")
            page.keyboard.press("Enter")
            page.wait_for_selector(".msg.assistant .foot", timeout=20000)
            check(page.input_value("#modelInp") == "qwen3.5:9b", "the Model box still shows it after a reply")
            page.goto(f"http://127.0.0.1:{port}/#/chat/1")
            page.reload()
            page.wait_for_selector(".msg.assistant")
            page.wait_for_function("document.querySelector('#modelInp').value !== ''", timeout=5000)
            check(page.input_value("#modelInp") == "qwen3.5:9b", "a reopened chat shows its model")
            # Web search: Allow both requests, then check the saved answer and Settings.
            with store.connect() as db:
                db.execute("UPDATE settings SET value='searxng_url' WHERE key='web_provider'")
                db.execute("UPDATE settings SET value=? WHERE key='web_searxng_url'", (f"http://127.0.0.1:{fport}/searx",))
            app.ALLOW_PRIVATE_PAGES = True
            page.goto(f"http://127.0.0.1:{port}/#/new")
            page.reload()
            page.wait_for_function("document.querySelector('#status').textContent.includes('model available')")
            page.click("#webBtn")
            check(page.text_content("#webBtn") == "Web: on", "the Web switch turns on")
            page.fill("#input", "Any adoption events?")
            page.keyboard.press("Enter")
            page.wait_for_selector(".tool.pending")
            check("Search the web for" in page.text_content(".tool.pending"), "an Allow/Deny card shows the search words")
            page.click(".tool.pending >> text=Allow")
            page.wait_for_function("document.querySelectorAll('.tool').length === 2", timeout=10000)
            check("/page.html" in page.text_content(".tool.pending"), "the page card shows the full address")
            check(page.locator(".tool.pending >> text=Always allow 127.0.0.1").count() == 1,
                  "a page card offers 'Always allow' for its site")
            check(page.locator(".tool.pending >> text=Never use 127.0.0.1").count() == 1,
                  "a page card offers 'Never use' for its site")
            page.click(".tool.pending >> text=Always allow 127.0.0.1")
            page.wait_for_function("document.querySelector('#toast').textContent.includes('trusted site')", timeout=5000)
            check(True, "'Always allow' confirms the site is now trusted")
            page.wait_for_function("document.querySelector('#sendBtn').textContent === 'Send'", timeout=20000)
            page.wait_for_selector(".msg.assistant .tool.done >> nth=1")
            check(page.locator(".msg.assistant .tool.done").count() == 2, "both cards are saved with the answer")
            check("Adoption event" in page.text_content(".msg.assistant:last-child .md:last-child"), "the answer follows the cards")
            page.goto(f"http://127.0.0.1:{port}/#/settings")
            page.wait_for_selector("#requestTable table")
            check(page.locator("#requestTable tbody tr").count() == 2, "Settings lists the two outbound requests")
            check(page.locator("#requestTable a.ellip").count() == 2, "long chat titles in the log stay on one line")
            page.wait_for_selector("#blockedTable table")
            check("No do-not-use sites" in page.text_content("#blockedTable"), "Settings shows the (empty) do-not-use list")
            page.fill("#bSite", "https://www.slow-site.example/page")
            page.click("#bAdd")
            page.wait_for_function("document.querySelector('#blockedTable').textContent.includes('slow-site.example')", timeout=5000)
            check("Added by you" in page.text_content("#blockedTable"), "a do-not-use site can be added in Settings")
            page.click("#blockedTable >> text=Delete")
            page.click("#blockedTable >> text=Click again to confirm")
            page.wait_for_function("document.querySelector('#blockedTable').textContent.includes('No do-not-use')", timeout=5000)
            check(True, "a do-not-use site can be deleted in Settings")
            page.wait_for_selector("#trustedTable table")
            check("127.0.0.1" in page.text_content("#trustedTable"), "Settings lists the trusted site")
            page.click("#trustedTable >> text=Edit")
            page.fill("#tSite", "example.com")
            page.click("#tAdd")
            page.wait_for_function("document.querySelector('#trustedTable').textContent.includes('example.com')", timeout=5000)
            check("127.0.0.1" not in page.text_content("#trustedTable"), "a trusted site can be edited in Settings")
            page.fill("#tSite", "co.uk")
            page.click("#tAdd")
            page.wait_for_function("document.querySelector('#toast').textContent.includes('too broad')", timeout=5000)
            check(True, "a too-broad site is explained in Settings")
            page.click("#trustedTable >> text=Delete")
            page.click("#trustedTable >> text=Click again to confirm")
            page.wait_for_function("document.querySelector('#trustedTable').textContent.includes('No trusted sites')", timeout=5000)
            check(True, "a trusted site can be deleted in Settings (two clicks)")
            page.select_option("#wProvider", "searxng")
            check(page.locator("#wButtons >> text=Set up private search").count() == 1,
                  "private search offers a Set up button when it isn't installed")
            app.SEARXNG_ZIP = str(Path(tmp) / "no-such-searxng.zip")     # setup starts, then fails on purpose
            page.click("#wButtons >> text=Set up private search")
            page.wait_for_function("document.querySelector('#wState').textContent.includes('Problem')", timeout=15000)
            toast_text = page.text_content("#toast") if page.is_visible("#toast") else ""
            check("refused" not in toast_text, "the Set up button is accepted by the program" + (f" (toast: {toast_text})" if toast_text else ""))
            check(page.is_visible("#wSteps") and "Downloading" in page.text_content("#wSteps"),
                  "setup progress is shown, and a failure is reported as a Problem")
            check("null" not in page.text_content("#wState") and "undefined" not in page.text_content("#wState"),
                  "the private search status has no stray 'null'")
            app.ALLOW_PRIVATE_PAGES = False
            b.close()
    finally:
        fake.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    check(not errors, "no script errors in the page" + (": " + "; ".join(errors) if errors else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
