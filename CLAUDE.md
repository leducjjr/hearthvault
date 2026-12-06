# CLAUDE.md: context for future development sessions

## What this project is

Repo: `leducjjr/local-ai-chat`. A private chat page for self-hosted AI (Ollama first, but any
OpenAI-compatible backend: LM Studio, llama.cpp server, vLLM, LocalAI, Jan). Written from scratch;
Open WebUI is credited as inspiration only (README Acknowledgements). License: MIT.

The owner (a software developer on Windows) uses it for review and analysis questions with local
models and to compare self-hosted models with large commercial ones. Heavy development and long-term
memory stay with a larger assistant, so **exports are a hand-off format**: keep them readable and
complete.

## Hard rules

- **Nothing leaves the PC unless the user picks a backend that is elsewhere.** The server binds
  `127.0.0.1` only. The page's CSP (`CSP` in `local_ai_chat.py`) allows only `'self'`: no CDNs,
  fonts, analytics or remote images (Markdown pictures render as links). Don't loosen it.
- **Other sites must not be able to drive the app:** `allowed_host` (DNS rebinding) and
  `allowed_origin` (Origin must be ours; POST/PUT/PATCH must be `application/json`); no CORS.
  Requests to local/private backends bypass any proxy (`open_url`).
- **API keys never reach the page** (`Store.backends` drops them; exports leave them out).
- **Standard library only**, Python 3.9+. Plain HTML/CSS/JS in `web/`, no build step, no libraries.
  If a library is ever needed, vendor it and list it in `THIRD_PARTY_NOTICES.md`.
- File names users download keep only letters, digits, spaces and `. _ -` (`safe_filename`).
- Installers: `install.ps1` must stay ASCII and work in Windows PowerShell 5.1
  (`$ErrorActionPreference='Continue'`). PowerShell can't run in the dev workspace, so ask the owner
  to check it on Windows after changes. The default Windows install folder is
  `%LOCALAPPDATA%\Programs\Local AI Chat`, deliberately not Documents (OneDrive + SQLite on two PCs
  can corrupt the database). `$Files` in `install.ps1` and `FILES` in `install.sh` must list every
  file the program needs.
- Run `python tests/smoke_test.py` after every change and add a check for every fix or feature.
  Re-run `python tests/make_screenshots.py` after visible UI changes (made-up data only; the repo
  is public).
- Repo rule: the owner and AI agents working for him commit and push straight to `main` once all
  tests pass. Everyone else uses pull requests.
- Add user-visible changes to `CHANGELOG.md` under **Unreleased**. Keep `docs/ROADMAP.md` current.

## Usability expectations (owner's standards)

- Tables have **sortable columns** (click the header) and a **type-to-filter** box: use
  `makeTable` in `web/app.js`.
- Picklists are **type-to-filter** (`<input list=…>` + `<datalist>`), as the backend and model
  pickers are.
- No pop-up dialogs (`alert`/`confirm`/`prompt`): destructive buttons use `confirmClick`
  (click twice), messages use `toast`.

## Architecture

`local_ai_chat.py` (top to bottom):

1. **Store**: SQLite (`data/chats.db`, WAL). Tables `meta`, `settings`, `backends`, `chats`,
   `messages` (with `thinking`, token counts, `tokens_estimated`, `first_token_ms`, `duration_ms`,
   `tokens_per_sec`, `gpu_percent`, `status` ok/stopped/error, `error`). One connection per call.
   First run adds "Ollama (this PC)" and makes it the default.
2. **Backends**: `where_is` (local / network / internet badge), `open_url`, `list_models`
   (Ollama: native `/api/tags` for sizes, else `/v1/models`), `ollama_gpu_percent` (`/api/ps`,
   like `ollama ps`), `stream_chat` (SSE from `/chat/completions` with
   `stream_options.include_usage`; `reasoning_content` or `reasoning` deltas are thinking).
3. **Export**: `chat_markdown` (no thinking), `chat_json`, `export_envelope`.
4. **Handler**: routes in `ROUTES`. `api_send` saves the user message, streams NDJSON lines
   (`start`, `thinking`, `text`, `done`) and saves the reply with stats. The Stop button aborts the
   fetch; the next write fails and the partial reply is saved as `stopped`. Errors are saved as
   `status='error'` and left out of the history sent to the model. Regenerate drops the replies
   after the last user message. First message names a "New chat".
5. **serve**: reuses a running copy (`/api/ping`), tries ten ports, opens the browser.

`web/app.js`: helpers (`el`, `api`, `toast`, `confirmClick`), a safe Markdown renderer
(`md`; escapes first; tested by `tests/markdown_test.js`), `makeTable`, state `S`, sidebar,
chat view (`send` reads the NDJSON stream and re-renders with `requestAnimationFrame`;
`refreshChat` reloads from the server afterwards), search view, settings view, hash routing
(`#/new`, `#/chat/ID[/mID]`, `#/search?q=`, `#/settings`).

## Testing

`python tests/smoke_test.py` starts a fake backend (OpenAI-compatible plus Ollama's `/api/tags`
and `/api/ps`; models `tiny`, `slow`, `broken`; a `/secure/` path needing an API key) and the app
on free ports, and checks the security rules, backends and keys, streaming, thinking, stats,
history, Regenerate, Stop, errors, search, exports, pinning, deleting and settings. It also runs
`tests/markdown_test.js` when Node.js is installed and `tests/ui_test.py` (browser checks with
Playwright, using the `Demo` backend from `make_screenshots.py`; skipped without Playwright). Add
a browser check there for page-only bugs.

## Roadmap

[`docs/ROADMAP.md`](docs/ROADMAP.md). Planned: web search with per-request approval (v2), a
local memory database (v3; shared through OneDrive with one log file per machine, each memory
recording its machine and a general or machine-specific scope; see the roadmap), side-by-side model comparison.
