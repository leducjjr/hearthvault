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
            page.fill("#input", "Hello")
            page.keyboard.press("Enter")
            page.wait_for_selector(".msg.assistant .foot", timeout=20000)
            check(page.input_value("#modelInp") == "qwen3.5:9b", "the Model box still shows it after a reply")
            page.goto(f"http://127.0.0.1:{port}/#/chat/1")
            page.reload()
            page.wait_for_selector(".msg.assistant")
            page.wait_for_function("document.querySelector('#modelInp').value !== ''", timeout=5000)
            check(page.input_value("#modelInp") == "qwen3.5:9b", "a reopened chat shows its model")
            b.close()
    finally:
        fake.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    check(not errors, "no script errors in the page" + (": " + "; ".join(errors) if errors else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
