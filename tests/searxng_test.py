#!/usr/bin/env python3
# SPDX-License-Identifier: MIT  (see LICENSE)
"""
Installs, starts, searches and removes the private SearXNG for real (slow: downloads about 50 MB of
Python packages from pypi.org). Not part of smoke_test.py.

Run:  python tests/searxng_test.py
      Also run it with PATH emptied (no git), as most Windows PCs have no git:
      PATH= /usr/bin/python3 tests/searxng_test.py
      LOCAL_AI_CHAT_SEARXNG_ZIP=path/to/searxng.zip python tests/searxng_test.py   (use a local copy)
"""

import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import local_ai_chat as app  # noqa: E402

FAILS = []


def check(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="lac_searx_"))
    store = app.Store(tmp / "chats.db")
    m = app.SearxManager(tmp, store)
    try:
        check(m.status()["state"] == "not_installed", "starts out not installed")
        check(m.install_async(), "setup starts")
        check(not m.install_async(), "a second setup can't start at the same time")
        for _ in range(1200):
            if not m.busy:
                break
            time.sleep(0.5)
        print("   " + "\n   ".join(m.steps))
        st = m.status()
        check(st["state"] == "running" and not st["error"], "installed and running" + (": " + st["error"] if st["error"] else ""))
        check(m.base_url().startswith("http://127.0.0.1:"), "it listens on this PC only")
        check((m.root / "src" / "searx" / "version_frozen.py").is_file(), "SearXNG's version file is written (it doesn't need git)")
        settings = (m.root / "settings.yml").read_text()
        check("bind_address: \"127.0.0.1\"" in settings and "json" in settings and "limiter: false" in settings,
              "settings: this PC only, JSON on, no limiter")
        try:
            app.search_searxng(m.base_url(), "maine coon", managed=True)
            check(True, "a search goes through (results depend on internet access)")
        except app.WebError as e:
            check("didn't answer" in str(e), f"the JSON search works (engines offline here: {e})")
        old_port = m.port
        m.stop()
        check(not m.running(), "it stops")
        m.ensure_running()
        check(m.running(), "it starts again when a search needs it (port %s, before %s)" % (m.port, old_port))
        p = m.proc
        p.stdin.close()            # what happens when Local AI Chat itself closes
        p.wait(15)
        check(p.poll() is not None, "it stops by itself when Local AI Chat closes")
        m.remove()
        check(not m.root.exists() and m.status()["state"] == "not_installed", "Remove deletes it")
        logged = {r["target"] for r in store.requests()}
        check(any("pip install" in t for t in logged), "the setup downloads are in the outbound log")
    finally:
        m.stop()
        shutil.rmtree(tmp, ignore_errors=True)
    print()
    print(f"{len(FAILS)} check(s) FAILED" if FAILS else "All checks passed.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
