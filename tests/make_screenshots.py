#!/usr/bin/env python3
# SPDX-License-Identifier: MIT  (see LICENSE)
"""
Makes the README screenshots in docs/images from made-up data (never real chats: the repo is public).
Needs Playwright with Chromium:  pip install playwright && playwright install chromium
Run:  python tests/make_screenshots.py
"""

import json
import re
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
import hearthvault as app  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
from native_adapter import NativeWriter, to_openai  # noqa: E402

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

WEB_ANSWER = """Here's what the shelter's adoption page says for this weekend:

- **Adoption event:** Saturday, 10 AM to 4 PM, fees halved for adult cats.
- **What to bring:** a photo ID and a carrier.

Sources:
1. Example County Animal Shelter, adoption events (/page.html on the demo site)"""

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
                {"name": "gemma4:12b", "modified_at": "2026-12-05T19:40:00-06:00", "size": 8_100_000_000, "details": {"parameter_size": "12B", "quantization_level": "Q4_K_M"}},
                {"name": "gpt-oss:20b", "modified_at": "2026-12-01T08:05:00-06:00", "size": 13_000_000_000, "details": {"parameter_size": "20.9B", "quantization_level": "MXFP4"}}]})
        elif self.path.startswith("/searx/search?"):
            port = self.server.server_address[1]
            self.send_json({"results": [
                {"title": "Adoption events | Example County Animal Shelter", "url": f"http://127.0.0.1:{port}/page.html",
                 "content": "Meet adoptable cats and dogs this Saturday."},
                {"title": "Cat adoption checklist", "url": "https://example.org/checklist", "content": "What to bring."}]})
        elif self.path == "/page.html":
            html = (b"<html><head><title>Adoption events - Example County Animal Shelter</title></head><body>"
                    b"<h1>Adoption event</h1><p>Saturday, 10 AM to 4 PM. Adult cat fees are halved.</p>"
                    b"<p>Bring a photo ID and a carrier.</p></body></html>")
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(html)
        elif self.path == "/api/ps":
            self.send_json({"models": [{"name": "qwen3.5:9b", "modified_at": "2026-11-28T10:12:00-06:00", "size": 100, "size_vram": 100}]})
        else:
            self.send_json({"data": []})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/show":       # what a model can do: the qwen3.5 models read pictures
            info = {"general.architecture": "qwen3", "qwen3.block_count": 36, "qwen3.attention.head_count": 32,
                    "qwen3.attention.head_count_kv": 8, "qwen3.attention.key_length": 128, "qwen3.context_length": 40960}
            return self.send_json({"capabilities": ["completion", "tools", "thinking"]
                                   + (["vision"] if body.get("model", "").startswith("qwen3.5") else []), "model_info": info})
        native = self.path == "/api/chat"       # Ollama's own chat, as Hearthvault uses it for Ollama backends
        if native:
            body = to_openai(body)
        Demo.last_messages = body.get("messages")
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson" if native else "text/event-stream")
        self.end_headers()
        writer = NativeWriter(self.wfile, body.get("model")) if native else None

        def send(obj):
            if writer:
                return writer.chunk(obj)
            self.wfile.write(("data: " + json.dumps(obj) + "\n\n").encode())
            self.wfile.flush()

        def finish():
            if writer:
                return writer.done()
            self.wfile.write(b"data: [DONE]\n\n")

        if body["messages"][0]["content"].startswith("You check a chat"):   # the export's private details check
            said = body["messages"][-1]["content"]
            hits = [(t, k) for t, k in CHECK_HITS if t in said]
            send({"choices": [{"delta": {"content": "\n".join(json.dumps({"text": t, "kind": k}) for t, k in hits) or "NONE"}}]})
            send({"choices": [], "usage": {"prompt_tokens": 900, "completion_tokens": 40}})
            finish()
            return

        if body.get("tools"):           # web search on: search, then read the first result, then answer
            tool_msgs = [m for m in body["messages"] if m["role"] == "tool"]
            if len(tool_msgs) < 2:
                if not tool_msgs:
                    call = {"name": "web_search", "arguments": json.dumps({"query": "cat adoption event this weekend"})}
                else:
                    url = re.search(r"https?://\S+", tool_msgs[0]["content"]).group(0)
                    call = {"name": "read_page", "arguments": json.dumps({"url": url})}
                send({"choices": [{"delta": {"tool_calls": [{"index": 0, "id": f"c{len(tool_msgs)}", "function": call}]}}]})
                send({"choices": [], "usage": {"prompt_tokens": 300, "completion_tokens": 20}})
                finish()
                return
            text_plan = (("content", WEB_ANSWER),)
        else:
            text_plan = (("reasoning", THINKING), ("content", ANSWER))
        for kind, text in text_plan:
            for i in range(0, len(text), 12):
                send({"choices": [{"delta": {kind: text[i:i + 12]}}]})
                time.sleep(0.05)   # about 40 tokens/s, like a mid-size model on a GPU
        usage = {"choices": [], "usage": {"prompt_tokens": 41, "completion_tokens": 212}}
        send(usage)
        finish()


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


# A made-up chat with private details, for the export check (screenshot and browser test).
PRIVATE_CHAT = ("Clinic visit notes", [
    ("user", "Made-up example: Mia Rivers has her check-up at the Hillside clinic on Friday. She is allergic to "
             "penicillin. Call me at 555-201-3344 if anything changes; the gate code is 4821."),
    ("assistant", "Noted. Bring her insurance card and a list of medicines. Since Mia is allergic to penicillin, "
                  "remind the clinic when you check in.")])
CHECK_HITS = [("Mia Rivers", "a person's full name"), ("allergic to penicillin", "health detail"),
              ("Hillside clinic", "where someone gets medical care")]


def add_private_chat(store):
    cid = store.create_chat({"title": PRIVATE_CHAT[0], "backend_id": 1, "model": "qwen3.5:9b"})
    for role, text in PRIVATE_CHAT[1]:
        store.add_message(cid, role, text)
    return cid


def main():
    from playwright.sync_api import sync_playwright
    tmp = Path(tempfile.mkdtemp(prefix="lac_shots_"))
    fport, port = free_port(), free_port()
    fake = ThreadingHTTPServer(("127.0.0.1", fport), Demo)
    threading.Thread(target=fake.serve_forever, daemon=True).start()
    store = app.Store(tmp / "chats.db")
    with store.connect() as c:
        c.execute("UPDATE backends SET base_url=?", (f"http://127.0.0.1:{fport}/v1",))
    store.save_settings({"default_model": "qwen3.5:9b", "web_provider": "searxng_url",
                         "web_searxng_url": f"http://127.0.0.1:{fport}/searx"})
    app.ALLOW_PRIVATE_PAGES = True      # the demo web page is served from this PC
    store.save_backend({"name": "GPU box (living room)", "base_url": "http://192.168.1.40:11434/v1", "kind": "ollama"})
    for title in ("Pond fish stocking options", "Python CSV question", "Barn door hardware"):
        cid = store.create_chat({"title": title, "backend_id": 1, "model": "qwen3.5:9b"})
        store.add_message(cid, "user", "Made-up example question about " + title.lower())
    store.save_settings({"machine_name": "DEMO-PC"})
    for text, scope, about, always, src in [
            ("Our home is in a small town in the countryside; give weather and events for there.", "household", "", 1, "you"),
            ("The household has a cat and a dog; keep pet advice safe for both.", "household", "", 0, "chat"),
            ("Prefers short answers with a table when comparing options.", "person", "Sam", 0, "you"),
            ("Has a 12 GB graphics card and 32 GB of RAM.", "machine", "DEMO-PC", 0, "chat"),
            ("Laptop used for travel; runs small models only.", "machine", "LAPTOP", 0, "import")]:
        store.add_memory({"text": text, "scope": scope, "about": about, "always": always}, "DEMO-PC", source=src)
    ready = threading.Event()
    app._hardware.update({"gpus": [{"name": "Demo GPU 12GB", "memory": 12 * app.GB}], "ram": 32 * app.GB,
                          "unified": False})       # made-up hardware, the same on every PC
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
                # web search: approval card, then the finished answer
                page.goto(url + "#/new")
                page.wait_for_function("document.querySelector('#status').textContent.includes('models available')")
                page.click("#webBtn")
                page.fill("#input", "Is the county shelter having a cat adoption event this weekend?")
                page.keyboard.press("Enter")
                page.wait_for_selector(".tool.pending")
                page.screenshot(path=str(OUT / "web-approval.png"))
                page.click(".tool.pending >> text=Allow")
                page.wait_for_selector(".tool.pending >> nth=0")
                page.wait_for_function("document.querySelectorAll('.tool').length === 2")
                page.click(".tool.pending >> text=Allow")
                page.wait_for_selector(".msg.assistant .tools .tool.done >> nth=1", timeout=15000)
                page.wait_for_function("document.querySelector('#sendBtn').textContent === 'Send'")
                page.click(".tool.done details summary")
                page.screenshot(path=str(OUT / "web-answer.png"))
                page.goto(url + "#/settings")
                page.wait_for_selector("#requestTable table")
                page.select_option("#wProvider", "searxng")      # what a new user sees (not saved)
                page.evaluate("document.querySelector('#toast').hidden = true")
                page.locator("#webPanel").scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / "settings-web.png"))
                page.goto(url + "#/settings")
                page.wait_for_selector("#backendTable table")
                page.locator("tr", has_text="Ollama (this PC)").get_by_role("button", name="Test").click()
                page.wait_for_function("document.querySelector('#backendTable').textContent.includes('OK,')")
                page.screenshot(path=str(OUT / "settings.png"))
                page.goto(url + "#/settings/models")
                page.wait_for_selector("#modelTable table")
                page.locator("#sec-models").scroll_into_view_if_needed()
                page.locator("#sec-models").screenshot(path=str(OUT / "settings-models.png"))
                hub_port = free_port()
                app.lan_addresses = lambda: ["192.168.1.40"]      # made up, the same on every PC
                app.LocalName.start = lambda self: setattr(self, "name", "hearthvault.local")
                store.add_device("Kitchen laptop", "x" * 64, "192.168.1.23", opened_at="http://hearthvault.local:8780")
                page.goto(url + "#/settings/hub")
                page.wait_for_selector("#hubOn")
                page.check("#hubOn")
                page.fill("#hubPort", str(hub_port))
                page.click("#hubSave")
                page.wait_for_function("document.querySelector('#hubStatus').textContent.startsWith('On.')")
                page.click("#hubCode")
                page.wait_for_selector("#hubCodeBox .code")
                page.evaluate("document.querySelector('#toast').hidden = true")
                page.locator("#sec-hub").screenshot(path=str(OUT / "settings-hub.png"))
                pair = b.new_context(viewport={"width": 900, "height": 640}).new_page()
                pair.goto(f"http://127.0.0.1:{hub_port}/")
                pair.screenshot(path=str(OUT / "pairing.png"))
                pair.context.close()
                page.uncheck("#hubOn")
                page.click("#hubSave")
                page.goto(url + "#/memories")
                page.wait_for_selector("#memTable table")
                page.evaluate("document.querySelector('#toast').hidden = true")
                page.screenshot(path=str(OUT / "memories.png"))
                page.goto(url + "#/help?q=" + "how do I switch to LM Studio".replace(" ", "%20"))
                page.wait_for_selector("#helpResults .helphit")
                page.screenshot(path=str(OUT / "help.png"))
                page.goto(url + "#/mission")
                page.wait_for_selector("#missionView:not([hidden])")
                page.evaluate("document.getElementById('mission-compare').scrollIntoView()")
                page.screenshot(path=str(OUT / "mission.png"))
                # the private details check on the Export screen
                cid = add_private_chat(store)
                page.goto(url + f"#/export/{cid}")
                page.wait_for_function("document.querySelectorAll('#exportTable tbody input:checked').length === 1")
                page.click("#exDownload")
                page.wait_for_selector("#exReviewBtns:not([hidden])")
                page.evaluate("document.getElementById('exReview').scrollIntoView()")
                page.screenshot(path=str(OUT / "export-check.png"))
                # pictures and documents waiting to go with a message
                page.goto(url + "#/new")
                page.wait_for_function("document.querySelector('#status').textContent.includes('models available')")
                page.set_input_files("#fileInp", files=[
                    {"name": "Screenshot 14-02-11.png", "mimeType": "image/png", "buffer": (OUT / "settings-models.png").read_bytes()},
                    {"name": "Furnace manual.txt", "mimeType": "text/plain",
                     "buffer": ("Made-up example manual. Replace the 16x25x1 filter every 90 days. " * 40).encode()}])
                page.wait_for_function("document.querySelectorAll('#attachRow .chip:not(.busy)').length === 2")
                page.fill("#input", "Which of these models fits my graphics card, and how often should I change the furnace filter?")
                page.screenshot(path=str(OUT / "attachments.png"))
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
