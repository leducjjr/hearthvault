#!/usr/bin/env python3
# SPDX-License-Identifier: MIT  (see LICENSE)
"""
Local AI Chat: a private chat interface for self-hosted AI.

Works with any backend that offers the OpenAI-compatible chat API: Ollama, LM Studio, the
llama.cpp server, vLLM, LocalAI, Jan and others. Chats are kept in a SQLite file on this PC.

Run:   python local_ai_chat.py            (opens http://127.0.0.1:8765 in your browser)
Options: --port N  --data-dir PATH  --no-browser  --version

Standard library only (Python 3.9+). The web page lives in the web/ folder next to this file.
The server listens on this computer only (127.0.0.1) and the page is not allowed to contact
any other site (Content-Security-Policy), so nothing leaves this PC except the requests you
make to the backends you configure.
"""

import argparse
import ipaddress
import json
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_ID = "local-ai-chat"
VERSION = "0.1.0"
SCRIPT_DIR = Path(__file__).resolve().parent
WEB_DIR = SCRIPT_DIR / "web"
DEFAULT_PORT = 8765
SCHEMA_VERSION = 1

# Backends offered as one-click presets in Settings. All speak the OpenAI-compatible API.
PRESETS = [
    {"name": "Ollama (this PC)", "base_url": "http://127.0.0.1:11434/v1", "kind": "ollama"},
    {"name": "LM Studio (this PC)", "base_url": "http://127.0.0.1:1234/v1", "kind": "openai"},
    {"name": "llama.cpp server (this PC)", "base_url": "http://127.0.0.1:8080/v1", "kind": "openai"},
]

STATIC_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}

# The page may only talk to this server. Links still open in a new tab when clicked.
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'; "
       "frame-ancestors 'none'")


def now():
    """Local time with UTC offset, e.g. 2026-12-06T11:30:05-06:00."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ------------------------------------------------------------------------------------ database

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS backends(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    base_url TEXT NOT NULL,
    api_key TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL DEFAULT 'openai',
    created TEXT);
CREATE TABLE IF NOT EXISTS chats(
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL DEFAULT 'New chat',
    backend_id INTEGER,
    model TEXT NOT NULL DEFAULT '',
    system_prompt TEXT NOT NULL DEFAULT '',
    pinned INTEGER NOT NULL DEFAULT 0,
    created TEXT,
    updated TEXT);
CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY,
    chat_id INTEGER NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL DEFAULT '',
    thinking TEXT NOT NULL DEFAULT '',
    model TEXT NOT NULL DEFAULT '',
    backend TEXT NOT NULL DEFAULT '',
    created TEXT,
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    tokens_estimated INTEGER NOT NULL DEFAULT 0,
    first_token_ms INTEGER,
    duration_ms INTEGER,
    tokens_per_sec REAL,
    gpu_percent INTEGER,
    status TEXT NOT NULL DEFAULT 'ok',
    error TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_messages_chat ON messages(chat_id, id);
"""

DEFAULT_SETTINGS = {
    "default_backend_id": "",
    "default_model": "",
    "default_system_prompt": "",
    "theme": "auto",
}


class Store:
    """All database access. Each call opens its own connection, so threads never share one."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as c:
            c.execute("PRAGMA journal_mode=WAL")
            c.executescript(SCHEMA)
            c.execute("INSERT OR IGNORE INTO meta VALUES('schema_version', ?)", (str(SCHEMA_VERSION),))
            for k, v in DEFAULT_SETTINGS.items():
                c.execute("INSERT OR IGNORE INTO settings VALUES(?, ?)", (k, v))
            if not c.execute("SELECT 1 FROM backends LIMIT 1").fetchone():
                p = PRESETS[0]
                cur = c.execute("INSERT INTO backends(name, base_url, kind, created) VALUES(?,?,?,?)",
                                (p["name"], p["base_url"], p["kind"], now()))
                c.execute("UPDATE settings SET value=? WHERE key='default_backend_id'", (str(cur.lastrowid),))

    def connect(self):
        c = sqlite3.connect(str(self.path), timeout=15)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c

    # -- settings
    def settings(self):
        with self.connect() as c:
            return {r["key"]: r["value"] for r in c.execute("SELECT key, value FROM settings")}

    def save_settings(self, values):
        with self.connect() as c:
            for k, v in values.items():
                if k in DEFAULT_SETTINGS:
                    c.execute("INSERT OR REPLACE INTO settings VALUES(?, ?)", (k, "" if v is None else str(v)))
        return self.settings()

    # -- backends
    def backends(self, with_keys=False):
        with self.connect() as c:
            rows = [dict(r) for r in c.execute("SELECT * FROM backends ORDER BY name COLLATE NOCASE")]
        for b in rows:
            b["where"] = where_is(b["base_url"])
            b["has_key"] = bool(b["api_key"])
            if not with_keys:
                del b["api_key"]
        return rows

    def backend(self, backend_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM backends WHERE id=?", (backend_id,)).fetchone()
        return dict(r) if r else None

    def save_backend(self, data, backend_id=None):
        name = (data.get("name") or "").strip()
        url = normalise_url(data.get("base_url") or "")
        kind = data.get("kind") if data.get("kind") in ("ollama", "openai") else "openai"
        if not name or not url:
            raise ValueError("A backend needs a name and an address.")
        with self.connect() as c:
            if backend_id is None:
                cur = c.execute("INSERT INTO backends(name, base_url, api_key, kind, created) VALUES(?,?,?,?,?)",
                                (name, url, (data.get("api_key") or "").strip(), kind, now()))
                backend_id = cur.lastrowid
            else:
                c.execute("UPDATE backends SET name=?, base_url=?, kind=? WHERE id=?", (name, url, kind, backend_id))
                if data.get("clear_key"):
                    c.execute("UPDATE backends SET api_key='' WHERE id=?", (backend_id,))
                elif (data.get("api_key") or "").strip():
                    c.execute("UPDATE backends SET api_key=? WHERE id=?", (data["api_key"].strip(), backend_id))
        return backend_id

    def delete_backend(self, backend_id):
        with self.connect() as c:
            c.execute("DELETE FROM backends WHERE id=?", (backend_id,))
            c.execute("UPDATE chats SET backend_id=NULL WHERE backend_id=?", (backend_id,))

    # -- chats
    def chats(self):
        with self.connect() as c:
            return [dict(r) for r in c.execute(
                "SELECT c.id, c.title, c.model, c.backend_id, c.pinned, c.created, c.updated, "
                "(SELECT COUNT(*) FROM messages m WHERE m.chat_id=c.id) AS message_count "
                "FROM chats c ORDER BY c.pinned DESC, c.updated DESC")]

    def chat(self, chat_id, with_messages=True):
        with self.connect() as c:
            r = c.execute("SELECT * FROM chats WHERE id=?", (chat_id,)).fetchone()
            if not r:
                return None
            chat = dict(r)
            if with_messages:
                chat["messages"] = [dict(m) for m in c.execute(
                    "SELECT * FROM messages WHERE chat_id=? ORDER BY id", (chat_id,))]
        return chat

    def create_chat(self, data):
        t = now()
        with self.connect() as c:
            cur = c.execute(
                "INSERT INTO chats(title, backend_id, model, system_prompt, created, updated) VALUES(?,?,?,?,?,?)",
                ((data.get("title") or "New chat").strip()[:200] or "New chat", data.get("backend_id"),
                 data.get("model") or "", data.get("system_prompt") or "", t, t))
            return cur.lastrowid

    def update_chat(self, chat_id, data, touch=False):
        fields = {k: data[k] for k in ("title", "backend_id", "model", "system_prompt", "pinned") if k in data}
        if "title" in fields:
            fields["title"] = (fields["title"] or "").strip()[:200] or "New chat"
        if "pinned" in fields:
            fields["pinned"] = 1 if fields["pinned"] else 0
        if touch:
            fields["updated"] = now()
        if fields:
            sets = ", ".join(f"{k}=?" for k in fields)
            with self.connect() as c:
                c.execute(f"UPDATE chats SET {sets} WHERE id=?", (*fields.values(), chat_id))

    def delete_chat(self, chat_id):
        with self.connect() as c:
            c.execute("DELETE FROM chats WHERE id=?", (chat_id,))

    def add_message(self, chat_id, role, content, **extra):
        cols = ["chat_id", "role", "content", "created"] + list(extra)
        vals = [chat_id, role, content, now()] + list(extra.values())
        with self.connect() as c:
            cur = c.execute(f"INSERT INTO messages({', '.join(cols)}) VALUES({', '.join('?' * len(cols))})", vals)
            c.execute("UPDATE chats SET updated=? WHERE id=?", (now(), chat_id))
            return cur.lastrowid

    def message(self, message_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM messages WHERE id=?", (message_id,)).fetchone()
        return dict(r) if r else None

    def drop_trailing_replies(self, chat_id):
        """Removes assistant replies after the last user message (used by Regenerate)."""
        with self.connect() as c:
            last_user = c.execute("SELECT MAX(id) FROM messages WHERE chat_id=? AND role='user'", (chat_id,)).fetchone()[0]
            if last_user is None:
                return False
            c.execute("DELETE FROM messages WHERE chat_id=? AND id>? AND role='assistant'", (chat_id, last_user))
            return True

    def search(self, query, limit=500):
        words = [w for w in query.split() if w]
        if not words:
            return []
        where = " AND ".join("m.content LIKE ? ESCAPE '\\'" for _ in words)
        params = ["%" + w.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%" for w in words]
        with self.connect() as c:
            rows = [dict(r) for r in c.execute(
                "SELECT m.id, m.chat_id, m.role, m.content, m.created, m.model, c.title AS chat_title "
                f"FROM messages m JOIN chats c ON c.id=m.chat_id WHERE {where} ORDER BY m.id DESC LIMIT ?",
                (*params, limit))]
        for r in rows:
            r["snippet"] = snippet(r.pop("content"), words[0])
        return rows


def snippet(text, word, width=180):
    i = text.lower().find(word.lower())
    start = max(0, i - width // 3) if i >= 0 else 0
    s = text[start:start + width].replace("\n", " ")
    return ("…" if start > 0 else "") + s + ("…" if start + width < len(text) else "")


# ------------------------------------------------------------------------------------ backends

def normalise_url(url):
    url = url.strip().rstrip("/")
    if url and not re.match(r"^https?://", url, re.I):
        url = "http://" + url
    return url


def host_of(url):
    try:
        return (urllib.parse.urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def where_is(url):
    """'local' (this PC), 'network' (a private address on your network) or 'internet'."""
    host = host_of(url)
    if host in ("localhost", "") or host.endswith(".localhost"):
        return "local"
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return "network" if host.endswith((".local", ".lan", ".home.arpa")) or "." not in host else "internet"
    if ip.is_loopback:
        return "local"
    if ip.is_private or ip.is_link_local:
        return "network"
    return "internet"


class BackendError(Exception):
    pass


def open_url(url, body=None, api_key="", timeout=600):
    headers = {"Accept": "application/json, text/event-stream", "User-Agent": f"{APP_ID}/{VERSION}"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    # Requests to this PC or your own network never go through a proxy.
    handlers = [urllib.request.ProxyHandler({})] if where_is(url) != "internet" else []
    try:
        return urllib.request.build_opener(*handlers).open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        raise BackendError(describe_http_error(e)) from None
    except urllib.error.URLError as e:
        raise BackendError(f"Can't reach {url.split('/v1')[0]} ({e.reason}). Is the backend running?") from None
    except (TimeoutError, OSError) as e:
        raise BackendError(f"Can't reach {url.split('/v1')[0]} ({e}). Is the backend running?") from None


def describe_http_error(e):
    detail = ""
    try:
        raw = e.read().decode("utf-8", "replace")
        obj = json.loads(raw)
        err = obj.get("error", obj)
        detail = err.get("message") if isinstance(err, dict) else str(err)
    except Exception:
        detail = ""
    hint = {401: "The API key is missing or wrong.", 404: "Not found: check the address and the model name."}.get(e.code, "")
    return " ".join(x for x in (f"The backend answered {e.code} {e.reason}.", detail or "", hint) if x)


def ollama_root(base_url):
    return re.sub(r"/v1$", "", base_url)


def list_models(backend):
    """Models the backend offers. Ollama also reports size, parameters and quantization."""
    if backend["kind"] == "ollama":
        try:
            with open_url(ollama_root(backend["base_url"]) + "/api/tags", api_key=backend["api_key"], timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
            models = []
            for m in data.get("models", []):
                d = m.get("details") or {}
                models.append({"id": m.get("name") or m.get("model"), "size": m.get("size"),
                               "params": d.get("parameter_size", ""), "quant": d.get("quantization_level", ""),
                               "family": d.get("family", ""), "modified": m.get("modified_at", "")})
            return sorted(models, key=lambda m: m["id"].lower())
        except BackendError:
            pass   # fall back to the OpenAI-compatible list below
    with open_url(backend["base_url"] + "/models", api_key=backend["api_key"], timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    return sorted(({"id": m["id"]} for m in data.get("data", []) if m.get("id")), key=lambda m: m["id"].lower())


def ollama_gpu_percent(backend, model):
    """How much of a loaded Ollama model sits in GPU memory (like 'ollama ps'), or None."""
    if backend["kind"] != "ollama":
        return None
    try:
        with open_url(ollama_root(backend["base_url"]) + "/api/ps", api_key=backend["api_key"], timeout=5) as r:
            data = json.loads(r.read().decode("utf-8"))
    except (BackendError, ValueError):
        return None
    for m in data.get("models", []):
        if model in (m.get("name"), m.get("model")) and m.get("size"):
            return round(100 * (m.get("size_vram") or 0) / m["size"])
    return None


def stream_chat(backend, model, messages):
    """Yields ('thinking', text), ('text', text) and finally ('usage', dict or None)."""
    body = {"model": model, "messages": messages, "stream": True, "stream_options": {"include_usage": True}}
    resp = open_url(backend["base_url"] + "/chat/completions", body, api_key=backend["api_key"])
    usage = None
    with resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                obj = json.loads(payload)
            except ValueError:
                continue
            if obj.get("error"):
                err = obj["error"]
                raise BackendError(err.get("message") if isinstance(err, dict) else str(err))
            if obj.get("usage"):
                usage = obj["usage"]
            for choice in obj.get("choices") or []:
                delta = choice.get("delta") or {}
                think = delta.get("reasoning_content") or delta.get("reasoning")
                if think:
                    yield "thinking", think
                if delta.get("content"):
                    yield "text", delta["content"]
    yield "usage", usage


# -------------------------------------------------------------------------------------- export

def safe_filename(text):
    """Letters, digits, spaces and . _ - only (so Windows and OneDrive never trip on it)."""
    name = re.sub(r"[^\w .-]", "", text, flags=re.UNICODE).replace("_", " ")
    name = re.sub(r"\s+", " ", name).strip(" .")
    return (name or "chat")[:80]


def backend_label(store, backend_id):
    b = store.backend(backend_id) if backend_id else None
    return (b["name"], b["base_url"]) if b else ("(removed backend)", "")


def chat_markdown(store, chat):
    name, url = backend_label(store, chat["backend_id"])
    out = [f"# {chat['title']}", "",
           f"- Exported: {now()} from Local AI Chat {VERSION}",
           f"- Backend: {name}" + (f" ({url})" if url else ""),
           f"- Model: {chat['model'] or '(not set)'}",
           f"- Started: {chat['created']}"]
    if chat["system_prompt"].strip():
        out += ["", "**System prompt:**", "", "> " + chat["system_prompt"].strip().replace("\n", "\n> ")]
    for m in chat["messages"]:
        out += ["", "---", ""]
        if m["role"] == "user":
            out.append(f"### You · {m['created']}")
        else:
            bits = [f"### Assistant ({m['model'] or chat['model']}) · {m['created']}"]
            if m["completion_tokens"]:
                bits.append(f"{m['completion_tokens']}{'~' if m['tokens_estimated'] else ''} tokens")
            if m["tokens_per_sec"]:
                bits.append(f"{m['tokens_per_sec']:.1f} tokens/s")
            out.append(" · ".join(bits))
            if m["status"] == "stopped":
                out.append("*(stopped before the end)*")
        out += ["", m["content"] if m["content"] else ""]
        if m["status"] == "error":
            out += ["", f"> Error: {m['error']}"]
    return "\n".join(out).rstrip() + "\n"


def chat_json(store, chat):
    name, url = backend_label(store, chat["backend_id"])
    c = dict(chat)
    c["backend"] = {"name": name, "base_url": url}
    return c


def export_envelope(chats):
    return {"app": APP_ID, "version": VERSION, "exported": now(), "chats": chats}


# ------------------------------------------------------------------------------------- server

class Handler(BaseHTTPRequestHandler):
    server_version = f"LocalAIChat/{VERSION}"
    store = None          # set in serve()
    port = DEFAULT_PORT

    def log_message(self, fmt, *args):   # keep the console quiet; errors are shown in the page
        pass

    # ---- checks
    def allowed_host(self):
        host = (self.headers.get("Host") or "").lower()
        return host in {f"127.0.0.1:{self.port}", f"localhost:{self.port}", f"[::1]:{self.port}"}

    def allowed_origin(self):
        """Blocks other web sites from using this server through your browser."""
        origin = self.headers.get("Origin")
        if origin and origin.lower() not in {f"http://127.0.0.1:{self.port}", f"http://localhost:{self.port}",
                                             f"http://[::1]:{self.port}"}:
            return False
        if self.command in ("POST", "PUT", "PATCH"):
            return (self.headers.get("Content-Type") or "").split(";")[0].strip() == "application/json"
        return True

    # ---- responses
    def common_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")

    def send_json(self, obj, status=200, filename=None):
        body = json.dumps(obj, ensure_ascii=False, indent=2 if filename else None).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if filename:
            self.attachment(filename)
        self.common_headers()
        self.end_headers()
        self.wfile.write(body)

    def send_text(self, text, ctype, filename=None, status=200):
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if filename:
            self.attachment(filename)
        self.common_headers()
        self.end_headers()
        self.wfile.write(body)

    def attachment(self, filename):
        ascii_name = filename.encode("ascii", "ignore").decode() or "chat"
        self.send_header("Content-Disposition", f"attachment; filename=\"{ascii_name}\"; "
                                                f"filename*=UTF-8''{urllib.parse.quote(filename)}")

    def error(self, status, message):
        self.send_json({"error": message}, status)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        data = json.loads(self.rfile.read(n).decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    # ---- routing
    ROUTES = [
        ("GET", r"/api/ping", "ping"),
        ("GET", r"/api/state", "state"),
        ("PUT", r"/api/settings", "put_settings"),
        ("GET", r"/api/backends", "get_backends"),
        ("POST", r"/api/backends", "post_backend"),
        ("PUT", r"/api/backends/(\d+)", "put_backend"),
        ("DELETE", r"/api/backends/(\d+)", "delete_backend"),
        ("GET", r"/api/backends/(\d+)/models", "get_models"),
        ("GET", r"/api/chats", "get_chats"),
        ("POST", r"/api/chats", "post_chat"),
        ("GET", r"/api/chats/(\d+)", "get_chat"),
        ("PATCH", r"/api/chats/(\d+)", "patch_chat"),
        ("DELETE", r"/api/chats/(\d+)", "delete_chat"),
        ("POST", r"/api/chats/(\d+)/send", "send"),
        ("GET", r"/api/chats/(\d+)/export", "export_chat"),
        ("GET", r"/api/export", "export_all"),
        ("GET", r"/api/search", "search"),
    ]

    def route(self):
        if not self.allowed_host():
            return self.error(403, "Wrong host name. Open the page at http://127.0.0.1:%d" % self.port)
        if not self.allowed_origin():
            return self.error(403, "Request refused: it didn't come from this app's own page.")
        url = urllib.parse.urlsplit(self.path)
        self.query = urllib.parse.parse_qs(url.query)
        if not url.path.startswith("/api/"):
            if self.command != "GET":
                return self.error(405, "Not allowed.")
            return self.static(url.path)
        for method, pattern, name in self.ROUTES:
            m = re.fullmatch(pattern, url.path)
            if m and method == self.command:
                try:
                    return getattr(self, "api_" + name)(*(int(g) for g in m.groups()))
                except (ValueError, KeyError) as e:
                    return self.error(400, str(e) or "Bad request.")
                except BackendError as e:
                    return self.error(502, str(e))
                except (BrokenPipeError, ConnectionResetError):
                    return None
        return self.error(404, "Unknown address.")

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = route

    def do_OPTIONS(self):   # no CORS: other sites' pages can't call this server
        self.error(405, "Not allowed.")

    def static(self, path):
        name = "index.html" if path in ("/", "/index.html") else path.lstrip("/")
        allowed = {p.name: p for p in WEB_DIR.iterdir() if p.is_file()} if WEB_DIR.is_dir() else {}
        f = allowed.get(name)
        if not f or "/" in name or f.suffix not in STATIC_TYPES:
            return self.error(404, "Not found.")
        data = f.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", STATIC_TYPES[f.suffix])
        self.send_header("Content-Length", str(len(data)))
        self.common_headers()
        self.end_headers()
        self.wfile.write(data)

    # ---- API
    def api_ping(self):
        self.send_json({"app": APP_ID, "version": VERSION})

    def api_state(self):
        self.send_json({"app": APP_ID, "version": VERSION, "settings": self.store.settings(),
                        "backends": self.store.backends(), "presets": PRESETS,
                        "data_file": str(self.store.path)})

    def api_put_settings(self):
        self.send_json(self.store.save_settings(self.body()))

    def api_get_backends(self):
        self.send_json(self.store.backends())

    def api_post_backend(self):
        bid = self.store.save_backend(self.body())
        self.send_json({"id": bid, "backends": self.store.backends()}, 201)

    def api_put_backend(self, bid):
        if not self.store.backend(bid):
            return self.error(404, "No such backend.")
        self.store.save_backend(self.body(), bid)
        self.send_json({"id": bid, "backends": self.store.backends()})

    def api_delete_backend(self, bid):
        self.store.delete_backend(bid)
        self.send_json({"backends": self.store.backends()})

    def api_get_models(self, bid):
        b = self.store.backend(bid)
        if not b:
            return self.error(404, "No such backend.")
        self.send_json({"models": list_models(b), "where": where_is(b["base_url"])})

    def api_get_chats(self):
        self.send_json(self.store.chats())

    def api_post_chat(self):
        cid = self.store.create_chat(self.body())
        self.send_json(self.store.chat(cid), 201)

    def api_get_chat(self, cid):
        chat = self.store.chat(cid)
        return self.send_json(chat) if chat else self.error(404, "No such chat.")

    def api_patch_chat(self, cid):
        if not self.store.chat(cid, with_messages=False):
            return self.error(404, "No such chat.")
        self.store.update_chat(cid, self.body())
        self.send_json(self.store.chat(cid, with_messages=False))

    def api_delete_chat(self, cid):
        self.store.delete_chat(cid)
        self.send_json({"deleted": cid})

    def api_search(self):
        q = (self.query.get("q") or [""])[0]
        self.send_json({"query": q, "results": self.store.search(q)})

    def api_export_chat(self, cid):
        chat = self.store.chat(cid)
        if not chat:
            return self.error(404, "No such chat.")
        fmt = (self.query.get("format") or ["md"])[0]
        base = f"Chat - {safe_filename(chat['title'])} - {chat['created'][:10]}"
        if fmt == "json":
            return self.send_json(export_envelope([chat_json(self.store, chat)]), filename=base + ".json")
        self.send_text(chat_markdown(self.store, chat), "text/markdown; charset=utf-8", filename=base + ".md")

    def api_export_all(self):
        chats = [chat_json(self.store, self.store.chat(c["id"])) for c in self.store.chats()]
        self.send_json(export_envelope(chats), filename=f"Local AI Chat - all chats - {now()[:10]}.json")

    def api_send(self, cid):
        """Adds your message (unless regenerating) and streams the reply as JSON lines."""
        data = self.body()
        chat = self.store.chat(cid)
        if not chat:
            return self.error(404, "No such chat.")
        backend = self.store.backend(chat["backend_id"]) if chat["backend_id"] else None
        if not backend:
            return self.error(400, "This chat has no backend. Pick one at the top of the chat.")
        if not chat["model"]:
            return self.error(400, "Pick a model at the top of the chat first.")
        content = (data.get("content") or "").strip()
        if data.get("regenerate"):
            if not self.store.drop_trailing_replies(cid):
                return self.error(400, "There is no message to answer again.")
        elif content:
            first = not any(m["role"] == "user" for m in chat["messages"])
            self.store.add_message(cid, "user", content)
            if first and chat["title"] == "New chat":
                self.store.update_chat(cid, {"title": " ".join(content.split())[:60]})
        else:
            return self.error(400, "The message is empty.")

        chat = self.store.chat(cid)
        history = []
        if chat["system_prompt"].strip():
            history.append({"role": "system", "content": chat["system_prompt"]})
        history += [{"role": m["role"], "content": m["content"]} for m in chat["messages"]
                    if m["status"] != "error" and m["role"] in ("user", "assistant")]

        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.common_headers()
        self.end_headers()

        def emit(obj):
            self.wfile.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
            self.wfile.flush()

        user_msg = chat["messages"][-1] if chat["messages"] and chat["messages"][-1]["role"] == "user" else None
        connected = True
        try:
            emit({"type": "start", "chat": {k: chat[k] for k in ("id", "title")}, "user_message": user_msg})
        except (BrokenPipeError, ConnectionResetError):
            connected = False

        text, thinking, usage, status, error = [], [], None, "ok", ""
        t0 = time.monotonic()
        first_token = None
        if connected:
            try:
                for kind, value in stream_chat(backend, chat["model"], history):
                    if kind == "usage":
                        usage = value
                        continue
                    if first_token is None:
                        first_token = time.monotonic()
                    (thinking if kind == "thinking" else text).append(value)
                    try:
                        emit({"type": kind, "text": value})
                    except (BrokenPipeError, ConnectionResetError):
                        status, connected = "stopped", False   # the Stop button closes the connection
                        break
            except BackendError as e:
                status, error = "error", str(e)
            except (OSError, ValueError) as e:
                status, error = "error", f"The connection to the backend broke: {e}"
        else:
            status = "stopped"
        t1 = time.monotonic()

        content_out, thinking_out = "".join(text), "".join(thinking)
        estimated = 0
        prompt_tokens = completion_tokens = None
        if usage:
            prompt_tokens, completion_tokens = usage.get("prompt_tokens"), usage.get("completion_tokens")
        if not completion_tokens and (content_out or thinking_out):
            completion_tokens, estimated = max(1, round(len(content_out + thinking_out) / 4)), 1
        gen_seconds = (t1 - first_token) if first_token else 0
        tps = round(completion_tokens / gen_seconds, 1) if completion_tokens and gen_seconds > 0.05 else None
        gpu = ollama_gpu_percent(backend, chat["model"]) if status != "error" else None
        mid = self.store.add_message(
            cid, "assistant", content_out, thinking=thinking_out, model=chat["model"], backend=backend["name"],
            prompt_tokens=prompt_tokens, completion_tokens=completion_tokens, tokens_estimated=estimated,
            first_token_ms=round(1000 * (first_token - t0)) if first_token else None,
            duration_ms=round(1000 * (t1 - t0)), tokens_per_sec=tps, gpu_percent=gpu, status=status, error=error)
        if connected:
            try:
                emit({"type": "done", "message": self.store.message(mid)})
            except (BrokenPipeError, ConnectionResetError):
                pass


# ------------------------------------------------------------------------------------- startup

def already_running(port):
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/ping", headers={"Host": f"127.0.0.1:{port}"})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=1.5) as r:
            return json.loads(r.read().decode("utf-8")).get("app") == APP_ID
    except Exception:
        return False


def serve(port=DEFAULT_PORT, data_dir=None, open_browser=True, ready=None):
    data_dir = Path(data_dir) if data_dir else SCRIPT_DIR / "data"
    store = Store(data_dir / "chats.db")
    if already_running(port):
        print(f"Local AI Chat is already running: http://127.0.0.1:{port}")
        if open_browser:
            webbrowser.open(f"http://127.0.0.1:{port}/")
        return None
    httpd = None
    for p in range(port, port + 10):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", p), type("H", (Handler,), {"store": store, "port": p}))
            break
        except OSError:
            continue
    if not httpd:
        sys.exit(f"Ports {port}-{port + 9} are all busy. Try --port with another number.")
    httpd.daemon_threads = True
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"Local AI Chat {VERSION} is running at {url}")
    print(f"Chats are saved in {store.path}")
    print("Close this window (or press Ctrl+C) to stop it.")
    if ready:
        ready(httpd)
    if open_browser:
        threading.Timer(0.6, webbrowser.open, (url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()
    return httpd


def main(argv=None):
    ap = argparse.ArgumentParser(description="Local AI Chat: a private chat page for self-hosted AI.")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port on this PC (default {DEFAULT_PORT})")
    ap.add_argument("--data-dir", help="folder for chats.db (default: the data folder next to this script)")
    ap.add_argument("--no-browser", action="store_true", help="don't open the browser")
    ap.add_argument("--version", action="version", version=f"Local AI Chat {VERSION}")
    args = ap.parse_args(argv)
    if not (WEB_DIR / "index.html").is_file():
        sys.exit(f"The web folder is missing ({WEB_DIR}). Keep local_ai_chat.py and its web folder together.")
    serve(args.port, args.data_dir, not args.no_browser)


if __name__ == "__main__":
    main()
