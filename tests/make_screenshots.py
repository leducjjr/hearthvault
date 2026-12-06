#!/usr/bin/env python3
# SPDX-License-Identifier: MIT  (see LICENSE)
"""
Makes the README screenshots in docs/images from made-up data (never real chats: the repo is public).
Needs Playwright with Chromium:  pip install playwright && playwright install chromium
Run:  python tests/make_screenshots.py
"""

import json
import shutil
import socket
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import local_ai_chat as app  # noqa: E402

OUT = ROOT / "docs" / "images"

ANSWER = """Maine Coons are big, friendly cats with a few specific needs.

## Daily care

- **Grooming:** brush 2–3 times a week; their long coat mats behind the ears and under the legs.
- **Food:** a high-protein diet, measured to their size. Adults often weigh 13–18 lb.
- **Play:** they stay playful for years, so plan on two short sessions a day.

## Health checks

| What | How often |
|---|---|
| Vet check-up | Once a year |
| Heart screening (HCM) | Ask your vet; the breed is prone to it |
| Dental check | At each visit |

> Tip: a sturdy, tall cat tree matters more for this breed than for most.

If you'd like, I can make a weekly care checklist."""

THINKING = "The user asks about Maine Coon care. Cover grooming, diet, exercise and breed health issues like HCM."


class Demo(BaseHTTPRequestHandler):
    only_one = False     # tests/ui_test.py: a backend with a single model

    def log_message(self, *a):
        pass

    def send_json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/api/tags" and Demo.only_one:
            self.send_json({"models": [{"name": "qwen3.5:9b", "size": 6_600_000_000,
                                        "details": {"parameter_size": "9B", "quantization_level": "Q4_K_M"}}]})
        elif self.path == "/api/tags":
            self.send_json({"models": [
                {"name": "qwen3.5:9b", "size": 6_600_000_000, "details": {"parameter_size": "9B", "quantization_level": "Q4_K_M"}},
                {"name": "gemma4:12b", "size": 8_100_000_000, "details": {"parameter_size": "12B", "quantization_level": "Q4_K_M"}},
                {"name": "gpt-oss:20b", "size": 13_000_000_000, "details": {"parameter_size": "20.9B", "quantization_level": "MXFP4"}}]})
        elif self.path == "/api/ps":
            self.send_json({"models": [{"name": "qwen3.5:9b", "size": 100, "size_vram": 100}]})
        else:
            self.send_json({"data": []})

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for kind, text in (("reasoning", THINKING), ("content", ANSWER)):
            for i in range(0, len(text), 12):
                self.wfile.write(("data: " + json.dumps({"choices": [{"delta": {kind: text[i:i + 12]}}]}) + "\n\n").encode())
                self.wfile.flush()
                time.sleep(0.05)   # about 40 tokens/s, like a mid-size model on a GPU
        usage = {"choices": [], "usage": {"prompt_tokens": 41, "completion_tokens": 212}}
        self.wfile.write(("data: " + json.dumps(usage) + "\n\ndata: [DONE]\n\n").encode())


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    from playwright.sync_api import sync_playwright
    tmp = Path(tempfile.mkdtemp(prefix="lac_shots_"))
    fport, port = free_port(), free_port()
    fake = ThreadingHTTPServer(("127.0.0.1", fport), Demo)
    threading.Thread(target=fake.serve_forever, daemon=True).start()
    store = app.Store(tmp / "chats.db")
    with store.connect() as c:
        c.execute("UPDATE backends SET base_url=?", (f"http://127.0.0.1:{fport}/v1",))
    store.save_settings({"default_model": "qwen3.5:9b"})
    store.save_backend({"name": "GPU box (living room)", "base_url": "http://192.168.1.40:11434/v1", "kind": "ollama"})
    for title in ("Pond fish stocking options", "Python CSV question", "Barn door hardware"):
        cid = store.create_chat({"title": title, "backend_id": 1, "model": "qwen3.5:9b"})
        store.add_message(cid, "user", "Made-up example question about " + title.lower())
    ready = threading.Event()
    threading.Thread(target=app.serve, kwargs=dict(port=port, data_dir=tmp, open_browser=False,
                                                   ready=lambda h: ready.set()), daemon=True).start()
    ready.wait(10)
    url = f"http://127.0.0.1:{port}/"
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for theme in ("light", "dark"):
            page = b.new_page(viewport={"width": 1280, "height": 860}, color_scheme=theme, bypass_csp=True)  # lets the test wait on page text
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url + "#/new")
            page.wait_for_selector("#modelInp")
            page.wait_for_function("document.querySelector('#status').textContent.includes('models available')")
            if theme == "light":
                page.fill("#input", "What type of care does a Maine Coon cat require?")
                page.keyboard.press("Enter")
                page.wait_for_selector(".msg.assistant .foot", timeout=15000)
                page.wait_for_function("document.querySelector('.msg.assistant .foot').textContent.includes('tokens/s')")
                page.screenshot(path=str(OUT / "chat.png"))
                page.click("details.thinking summary")
                page.screenshot(path=str(OUT / "chat-thinking.png"))
                page.goto(url + "#/search?q=maine%20coon")
                page.wait_for_selector("table.dt mark")
                page.screenshot(path=str(OUT / "search.png"))
                page.goto(url + "#/settings")
                page.wait_for_selector("#backendTable table")
                page.locator("tr", has_text="Ollama (this PC)").get_by_role("button", name="Test").click()
                page.wait_for_function("document.querySelector('#backendTable').textContent.includes('OK,')")
                page.screenshot(path=str(OUT / "settings.png"))
            else:
                page.goto(url + "#/chat/4")
                page.wait_for_selector(".msg.assistant")
                page.screenshot(path=str(OUT / "chat-dark.png"))
            page.close()
        b.close()
    fake.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)
    print("Screenshots written to", OUT)
    if errors:
        print("Browser errors:", *errors, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
