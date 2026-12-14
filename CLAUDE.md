# CLAUDE.md: context for future development sessions

## What this project is

Repo: `leducjjr/hearthvault` (renamed from `local-ai-chat` in 0.6.0; site hearthvault.org). The home
AI: a private chat page for self-hosted AI (Ollama first, but any
OpenAI-compatible backend: LM Studio, llama.cpp server, vLLM, LocalAI, Jan). Written from scratch;
Open WebUI is credited as inspiration only (README Acknowledgements). License: MIT.

The owner (a software developer on Windows) uses it for review and analysis questions with local
models and to compare self-hosted models with large commercial ones. Heavy development and long-term
memory stay with a larger assistant, so **exports are a hand-off format**: keep them readable and
complete.

## Hard rules

- **Nothing leaves the PC unless the user picks a backend that is elsewhere.** The server binds
  `127.0.0.1` only, except the opt-in **home hub** (`HubManager`, setting `hub_enabled`, off by default): a
  second listener on `0.0.0.0:hub_port` (8780) using a `remote=True` handler. On it: only `home_address`
  clients (private ranges, link-local, 100.64/10 for Tailscale); Host must be an IP literal or this PC's
  name; Origin must match Host; unpaired devices get only `PAIR_PAGE` (a plain form, the only page with
  `form-action 'self'` and `Referrer-Policy: same-origin`, so Chrome sends its Origin) and `/api/pair`;
  pairing codes are one-time, 10 minutes, `PAIR_TRIES` wrong tries cancel them; the device cookie
  (`hv_device`, HttpOnly, SameSite=Lax: Strict cookies aren't sent with links opened from the camera's QR code or
  other apps; `static` renews it as Lax on page loads, so GET routes must never change anything or send anything,
  hence `websearch_test` in `REMOTE_DENIED`; `opened_at` = the Host it paired at, `Handler.opened_at`; a browser
  pairing again with the same name, address and `opened_at` replaces its old row in `add_device`) holds a secret whose sha256 is in `devices`; `REMOTE_DENIED`
  route names are refused for devices (hub admin, backends, settings, web search setup, shutdown).
  `Handler.machine()` is the device's name for memories. **PC link**: another PC's own Hearthvault pairs with
  the same code through `POST /api/pc/pair` (JSON; device `kind='pc'`, its computer name, `version`) and then
  sends `Authorization: Bearer <token>` (never a cookie, so browsers can't use it); `linked_pc()` gates the
  hub's `/api/pc/*` routes (`pc_details` only accepts that PC's own `pc-<name>-hardware|role|drives` memories).
  The PC side keeps its link in table `hub_link` (token never sent to the page), `hub_address` (plain http, must
  resolve to a `home_address`), `hub_call` (no proxy, logged as kind `hub`); routes `/api/link*` are in
  `REMOTE_DENIED`. Only the PC starts connections, only on a click. **Joining without a code**: `HubManager`
  answers `DISCOVERY_ASK` on UDP `DISCOVERY_PORT` (8781, home addresses only, reply = name/host/port/version;
  `discover_hubs` on the PC side, on a click); `ask_to_join`/`join_status`/`decide_join` keep waiting requests in
  memory (`JOIN_MINUTES`, `JOIN_MAX`, `JOIN_MAX_PER_ADDRESS`, a 4-digit number shown on both sides). Browsers:
  form `POST /api/join` sets `hv_join`, `JOIN_PAGE` (meta refresh) hands over `hv_device` once approved. PCs:
  `/api/pc/join[/status|/cancel]`; PC side `/api/link/join[/check|/cancel]` (`Handler.pending_join`). The hub
  approves with `POST /api/hub/joins/<id>` (local only). A copy never links to itself (`THIS_COPY` in the
  discovery reply and in pair/join requests; tests set `ALLOW_SELF_LINK`). `lan_addresses`/`pick_home_addresses` list
  192.168 (else 172.16-31) addresses only, so VPN addresses don't confuse the address list. **hearthvault.local**: `LocalName`
  (multicast DNS on UDP 5353, only while the hub runs, `START_LOCAL_NAME`; tests turn it off or fake `start`) asks
  whether the name is taken (probe), then answers A questions from `home_address` askers with `address_for` the
  asker's network (`mdns_reply`; AAAA gets an NSEC "IPv4 only"; legacy unicast askers get id + question back);
  `allowed_host` accepts that name; `status()` lists it first and gives `phone_address` (first IP) for the QR code
  (`qrMatrix`/`qrPicture` in app.js, our own encoder between `// <qr>` markers, checked by `tests/qr_test.py` with
  zxing-cpp or OpenCV). No TLS yet (stdlib can't make certificates). The page's CSP (`CSP` in `hearthvault.py`) allows only `'self'`: no CDNs,
  fonts, analytics or remote images (Markdown pictures render as links). Don't loosen it.
- **Other sites must not be able to drive the app:** `allowed_host` (DNS rebinding) and
  `allowed_origin` (Origin must be ours; POST/PUT/PATCH must be `application/json`); no CORS.
  Requests to local/private backends bypass any proxy (`open_url`).
- **Web access is opt-in and approved per request.** Chats have `web` (off by default). Every
  `web_search` and `read_page` tool call waits in `Approvals` for Allow/Deny (10-minute timeout,
  closing the page denies). Never add a path that sends a search or fetches a page without an
  approval, except the user's own Test search in Settings and page reads on the user's **trusted
  sites** (`trusted_sites` table, `Store.trusted_for`; added with "Always allow <site>" on a card or in
  Settings). Trusted reads may only redirect within the trusted site (`SafeRedirect(stay_on)`), are
  logged as read without asking, and never cover searches. `normalise_domain` refuses IPs, local names
  and too-broad names like co.uk. **Do-not-use sites** (`blocked_sites`, `auto` = added because
  `read_page` raised `SiteBlocksReaders`: no readable text, 401/403/429/451, or the TLS connection cut
  mid-handshake (UNEXPECTED_EOF and similar)) are never fetched or
  asked about (logged as `skipped`) and their search results are filtered out in `run_tool`. `read_page` asks with
  `READER_HEADERS` (browser) first; on a refusal it calls `on_retry` (logged as `refused`) and asks once more with
  `HONEST_HEADERS` (Hearthvault/<version> +https://hearthvault.org, as Wikipedia's policy asks); only a refusal of
  both raises `SiteBlocksReaders`. Pages keep up to `MAX_PAGE_TEXT`; `Handler.page_answer` gives text up to
  `page_part_chars(context)` as is, else **notes**: `page_parts` of `note_part_chars(context)` (at most
  `MAX_NOTE_PARTS`), each sent with `NOTE_PROMPT` (the chat's prompt + question as the task, `page_task`) to the same
  model, thinking off, no tools; `clean_notes`; progress via `tool_status` working events with `tool.progress`.
  (Reading in parts with the model asking for part N was tried and dropped: thinking models keep their notes in
  thinking, which isn't sent back.) `MAX_TOOL_ROUNDS` 8. A domain
  is on one list at most (`Store.add_site` removes it from the other). API: `/api/sites/<trusted|blocked>`. Log every outbound request
  (`Store.log_request`), including declined ones ("not sent") and setup downloads.
- **read_page can't reach this PC or the user's network** (`check_public`, re-checked on every
  redirect by `SafeRedirect`). Only tests set `ALLOW_PRIVATE_PAGES`. Page and search text goes to
  the model labelled as untrusted data.
- **Private search (SearXNG) is downloaded at run time, never committed** (AGPL). `SearxManager`
  installs it into `data/searxng` (zip from GitHub, venv, `pip install -r requirements.txt`),
  writes `settings.yml` (127.0.0.1, JSON on, limiter off, own secret) and `runner.py` (a `pwd` shim
  for Windows; exits when its stdin closes, so it dies with Hearthvault) and
  `searx/version_frozen.py` (otherwise SearXNG runs `git` at start and crashes on PCs without git).
  Run `tests/searxng_test.py` with an empty PATH to check it works without git. It must stay usable by
  non-technical people: no Docker, no command line, progress shown in Settings. The Windows side is
  only verifiable on the owner's PC; ask him to test after changing it.
- **Date and time:** `add_time_note` puts `time_note()` ("(Sent on Tuesday, December 8, 2026 at 11:49 AM, CST.)")
  in front of the newest user message as it is sent (never saved), not in the system message, so the start of the
  conversation stays the same between questions (backend prompt caching). The smoke test's fake backend strips it
  into `body["time_notes"]`.
- **One system message.** `system_message()` starts with `APP_NOTE` (the model can't save, store, send or encrypt
  anything; memories and web need the user's OK), then joins the all-chats prompt, the chat's prompt (introduced by
  `CHAT_PROMPT_INTRO` as standing instructions that win) and the web note into ONE system message:
  Qwen and other templates ignore later system messages. Never send a second system message (the
  "answer now" nudge after `MAX_TOOL_ROUNDS` is a user message).
- **No memory is saved without the user.** The model only *suggests* (`save_memory` tool, offered only when
  the message matches `REMEMBER_WORDS`); each suggestion waits in `Approvals` like web requests, and the
  user can edit it on the card. Only the user's own adds (Memories screen, Remember...) and imports save
  directly. Memories go to the model inside the one system message (`memory_block`). Test data and
  screenshots use made-up households (the repo is public).
- **Updates only when the user clicks** (Help promises no update checks behind their back): Settings → Updates,
  `api_update_check` (fetches `UPDATE_FILES` + CHANGELOG.md from `UPDATE_RAW`, compares with `same_program_file`,
  lists new `changelog_items`; logged as kind `update`) and `api_update_run` (`update_command`: Windows
  `powershell -NoExit -Command "irm …/install.ps1 | iex"` in a new console, which stops and restarts this copy;
  elsewhere `curl … | sh` detached, output in `data/update.log`); both in `REMOTE_DENIED`. Never add an automatic or
  scheduled check. Tests point `UPDATE_RAW` at the fake server and set `UPDATE_COMMAND`.
- **API keys never reach the page** (`Store.backends` drops them; exports leave them out).
- **Standard library only**, Python 3.9+. Plain HTML/CSS/JS in `web/`, no build step, no libraries.
  If a library is ever needed, vendor it and list it in `THIRD_PARTY_NOTICES.md`.
- **The old name, Local AI Chat, must keep working where it touches users:** `OLD_APP_IDS` (settings
  files of kind `local-ai-chat-settings` import), `Stop-RunningCopy` stops either app id, and both
  installers move an old install's `data` folder into the Hearthvault folder and remove the old program
  files and shortcuts (`Find-OldInstall` / `Move-OldInstall` in `install.ps1`, `OLD` in `install.sh`).
  Page prefs keep their `lac.` localStorage prefix on purpose.
- File names users download keep only letters, digits, spaces and `. _ -` (`safe_filename`).
- Installers: `install.ps1` must stay ASCII and work in Windows PowerShell 5.1
  (`$ErrorActionPreference='Continue'`). PowerShell can't run in the dev workspace, so ask the owner
  to check it on Windows after changes. The default Windows install folder is
  `%LOCALAPPDATA%\Programs\Hearthvault`, deliberately not Documents (OneDrive + SQLite on two PCs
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
  pickers are. `showAllChoices` (wired to every `input[list]` in `wire()`) empties the box on focus so
  the browser lists every choice, and restores it on blur; add new pickers to the static HTML.
- No pop-up dialogs (`alert`/`confirm`/`prompt`): destructive buttons use `confirmClick`
  (click twice), messages use `toast`.

## Architecture

`hearthvault.py` (top to bottom):

1. **Store**: SQLite (`data/chats.db`, WAL). `MIGRATIONS` adds new columns to older databases.
   Tables `meta`, `settings`, `backends`, `chats` (with `web`, `think`, `use_global`, `fresh_from`:
   messages with id <= it are not sent to the model, see `start_fresh`, `delete_earlier`; `api_send` moves
   it back when answering a question asked before it), `trusted_sites`,
   `requests` (outbound log),
   `messages` (with `thinking`, token counts, `tokens_estimated`, `first_token_ms`, `duration_ms`,
   `tokens_per_sec`, `gpu_percent`, `status` ok/stopped/error, `error`, `memories` = JSON of the memories
   sent with that reply's question), `memories` (`uid` kept across export/import, `text`, `scope`
   household/machine/person, `about`, `always`, `source` you/chat/import, `created_on`/`updated_on` =
   machine; `add_memory`, `update_memory`, `delete_memories`, `import_memories` (newer `updated` wins)).
   Chats have `memory` (on by default; setting `default_memory`). One connection per call.
   First run adds "Ollama (this PC)" and makes it the default.
2. **Backends**: `where_is` (local / network / internet badge), `open_url` (optional `method`), `list_models`
   (Ollama: native `/api/tags` for sizes, else `/v1/models`), `ollama_gpu_percent` (`/api/ps`,
   like `ollama ps`), `stream_chat` (SSE from `/chat/completions` with
   `stream_options.include_usage`; `reasoning_content` or `reasoning` deltas are thinking) for other backends;
   **Ollama backends use `stream_ollama`** (native `/api/chat`, `ollama_messages` converts the history: pictures to
   `images`, tool arguments to objects, `tool_name`; `think: false` for Thinking off) so `options.num_ctx` can be set:
   `chosen_context` (setting `ollama_context`, a LOCAL_SETTING: "auto" or tokens; auto = `fit_context` for a local
   Ollama only: `ollama_show` model_info → `kv_bytes_per_token`, 90% of graphics memory less the model and 1.5 GB,
   `CONTEXT_CHOICES` up to 32k; after a reply that spilled (GPU < 100%) with only that model loaded, `step_down_context`
   stores the next smaller one in `ollama_context_learned`). The test backends answer `/api/chat` through `tests/native_adapter.py`.
   `ModelDownloads` pulls Ollama models in a background thread (`/api/pull`, progress summed over layer
   digests, logged as kind `model`); `delete_model` (`DELETE /api/delete`); `MODEL_NAME` validates names;
   `SUGGESTED_MODELS` (name -> download GB, use; update sizes from ollama.com/library), `detect_hardware`
   (cached in `_hardware`; nvidia-smi, else Windows registry `HardwareInformation.qwMemorySize`; Apple
   silicon = 2/3 of RAM; tests set `_hardware`), `model_fit` (size*1.1+1.5 GB vs graphics memory, then
   half the RAM), `/api/backends/<id>/suggestions` (local backends only). Routes `/api/backends/<id>/pull`, `/delete-model`, `/api/downloads` (Ollama only).
2a. **Household memory**: `machine_name` (setting `machine_name` or the network name), `clean_memory`,
   `recall_memories` (all `always` ones, then the top `MEMORY_RECALL` by simple stemmed-word overlap
   weighted by rarity; machine memories only for this machine or when the question names it),
   `memory_block`, `MEMORY_TOOL` / `MEMORY_NOTE` / `REMEMBER_WORDS` (incl. "please/can you save", "save the/my"),
   `claims_save` (a sentence with a saving verb and memory words, or a bare "I've saved that"; advice and negations
   don't count) adds `NOT_SAVED_NOTE` to answers that claim a save when no `save_memory` was done in that reply, `memories_markdown`, `memories_json`
   (kind `hearthvault-memories`). `computer_memories` (`os_description`, `cpu_description`, `drive_sizes`,
   `ollama_version`, `detect_hardware`) makes the standard PC-detail memories with fixed uids `pc-<name>-hardware|role|drives`,
   saved by `Store.set_memory` (source `system`) via `POST /api/memories/computer`. Routes `/api/memories` (GET, POST), `/api/memories/<id>` (PATCH),
   `/api/memories/delete`, `/api/memories/export?ids=&format=json|md`, `/api/memories/import`.
   `NO_TOOL_MODELS` remembers models that refused tools; `api_send` only accepts calls for tools it offered.
2b. **Web search**: `TOOLS`, `WEB_NOTE` (today's date, use sparingly, untrusted data, cite
   sources), provider `search_searxng` (setting `web_provider`: `searxng` managed / `searxng_url`;
   the owner removed a Wikipedia-only option, so don't add it back unasked), `read_page` (`PageText` HTML to text,
   3 MB / 8,000-character caps; PDFs via `pdf_text`; under 40 characters of text is a failure),
   `SearxManager`, `Approvals` (each waiting request keeps its url for "Always allow"). In a reply,
   `pages_done` reuses a page already read or tried instead of asking or fetching again.
2b2. **Documents and pictures** (section "documents and pictures"): a small stdlib PDF reader (`_Pdf`, `_Lexer`,
   `_FontDecoder` with ToUnicode/Differences/widths, `_TextWriter` placing text by position incl. `cm`/Type3),
   `pdf_text` (refuses locked/damaged with a `DocumentError` reason; no text at all raises `ScannedPdf`:
   `pdf_page_pictures` takes each page's largest picture out, JPEG (DCT) as is, Flate/LZW bitmaps (grey, RGB, CMYK,
   palette, 1-16 bit) via `_png`, CCITT fax (G3 1D/2D, G4; also as ImageMask) via `ccitt_decode` (pure Python, checked pixel
   for pixel against libtiff output; `tests/make_scan_samples.py` makes the samples, needs Pillow); JBIG2/JPX are refused
   naming the format (`PICTURE_FORMATS`) with "snip the pages"; `Handler.scanned_pdf` saves the PDF with
   a `SCAN_PREFIX` note as its text and returns the first `SCAN_MAX_PAGES` pictures in `scan`, which the page shrinks
   and attaches as pictures (`addScanPages`); answers get a check-the-numbers note; samples `tests/data/scan-*.pdf`, made up), `docx_text`, `plain_text`,
   `read_document` (returns text, pages/sheets/slides, mime; `DOC_KINDS` names them), `office_document`
   (`xlsx_text`, `xls_text` + `_Compound` OLE2 reader + `_read_sst`, `doc_text` (piece table), `pptx_text`,
   `opendocument_text`, `rtf_text`; XML parts via `_xml`, which refuses DOCTYPE/ENTITY; spreadsheets as CSV rows per
   sheet via `_sheets_text`; samples in `tests/data`, made-up content), `image_type` (magic bytes; no SVG). Table `attachments` (message_id NULL until sent; files in
   `data/attachments`, removed with their chat; unsent ones after a day by `prune_files`, which leaves files under
   10 minutes old alone). Routes `POST /api/attachments` (base64 JSON, `MAX_UPLOAD_BODY`), `GET`/`DELETE
   /api/attachments/<id>` (documents always download as octet-stream; only whitelisted picture types inline).
   `api_send` takes `attachments` ids; `content_for_model` puts documents' text before the question
   (`DOC_CHARS_TO_MODEL`) and pictures as `image_url` data URLs. `model_reads_images` (Ollama `/api/show`
   capabilities, cached in `MODEL_VISION`; `NO_IMAGE_MODELS` after a refusal). After a reply, `ollama_loaded`'s
   `context_length` vs the largest prompt adds a "filled the context" note. `read_page` reads PDFs too
   (`MAX_PDF_BYTES`, `MAX_PDF_CHARS`; a PDF that can't be read is a plain `WebError`, never `SiteBlocksReaders`).
   Page: `S.pending`, `addFiles` (shrinks pictures to `MAX_SIDE` in a canvas), `drawAttachRow`, `takeScreenshot`
   (`getDisplayMedia`: only on secure pages, so disabled on paired devices), paste and drop handlers,
   `attachmentsEl`.
2b3. **Help for app questions** (Ask Hearthvault, a pinned help chat, was removed after 0.9.4: small models answered
   too unreliably; `Store.retire_support_chat` turns an old `kind='support'` chat into an ordinary unpinned one at
   start). **Help search** is page-only, no AI: `#helpSearch`/`#helpResults` in `#helpView`, `searchHelp` in app.js
   (`loadHelpSections` cuts Help articles at `h3`, text via `helpText` (spaces between blocks, cells and list items);
   `helpWords` = the same stems as `memory_words`; `helpTerms`: whole words match exactly, the last word while still
   being typed (2+ letters, not a stop word) matches as a prefix; `helpHas` is the one match test for score, rarity,
   heading bonus and snippet; no terms = results hidden; rarer words and heading words count more), route `#/help?q=`. In chats, `asks_about_app` (`APP_QUESTION`) adds `app_help_note`
   (`HelpDocs`: Help articles + README sections, `APP_HELP_BUDGET`, sized by `help_budget(model_context(...))`,
   pictures counted as `PICTURE_CHARS`) to the one system message, and a `note` event with `help_search` (the page's
   `helpSearchButton`; saved answers starting with that note keep the button in their footer). Notes saved in front
   of an answer match `SAVED_NOTE` and are taken out of the history by `without_notes`. Replies with thinking but no
   answer are saved as errors (`finish` events: Ollama `done_reason`, OpenAI `finish_reason`; "length" = out of room).
2c. **System prompts**: `system_prompts(store, chat)` gives the all-chats prompt (setting
   `global_system_prompt`, unless the chat's `use_global` or `app_prompts` is 0) then the chat's own; chats with
   `app_prompts` 0 (`plain_prompt`) send ONLY the chat's prompt as written: `system_message` returns it alone (or ""
   when `prompt_place` is 'message', then `prompt_into_message` puts it, unchanged, directly before the newest
   question; nothing is added or trimmed), no time note, memories, web, tools or app-question help; **The owner's rule: no
   model-specific prompt fixes in code** (makers change their formats); docs point users to the model's own page
   (`#sysModelPage` links to ollama.com/library/<model>); used by
   `api_send` and both exports. `default_system_prompt` is obsolete (moved once, see `Store.__init__`).
   **Prompt advice** (no AI, hints only, never changes prompts): `prompt_advice` (tokens ≈ chars/3.5 vs
   `model_context`, `RULE_LINE` count vs `rule_limit(model_params)` from Ollama's parameter_size, `ARITHMETIC`,
   `EVERYTHING` unless the prompt says to read/search, `prompt_clashes`: `date_formats` (strftime and YYYY-MM-DD
   styles), `QUIET` vs `TALKATIVE`, `BRIEF` vs `LONG`) behind `POST /api/chats/<id>/prompt-check` (`#sysCheck`,
   `checkPrompt` in app.js, on typing); `reply_advice` after each reply (thinking > 40% when out of room or context
   filled, prompts > 20% of the context, `TABLE_ONLY` with prose outside the table, `FULL_DATE`s none in the asked
   format); its notes match `SAVED_NOTE`.
3. **Export**: `EXPORT_PARTS` (thinking, web, prompts, stats, times, failed, memories, attachments; all by default; setting
   `export_include`), optional period (`from`/`to` ISO times, `parse_time`, `in_period`, `period_text`;
   chats with no messages in it are skipped), `models_used` (also in the chats list), `chat_markdown(include)` (thinking in a folded `<details>`), `chat_json(include)`,
   `export_envelope`; `/api/export?ids=&format=md|json&include=&from=&to=&visible=1` for selections
   (`Handler.export_selection`; `visible=1` = `visible_part`, leaves out messages folded by Start fresh).
   **Private details check**: `POST /api/export/check?<same query>` streams `start`/`progress`/`done` lines;
   `pattern_findings` (`PRIVATE_PATTERNS`, Luhn for cards) plus `model_findings` (`CHECK_PROMPT`, JSON lines; only
   hits really in the text are kept) on `split_text` pieces (`CHECK_CHUNK`, `CHECK_MAX_CHUNKS`), with `check_model`
   (default backend/model; never one `where_is` 'internet'). `POST /api/export?<query>` with `{"remove": [...]}`
   (`clean_remove_list`, `remove_details`: whole-word, case-insensitive, also in JSON strings and the file name)
   gives the file. Page: `exportQuery`, `setExportToday` (each visit starts at today), `runCheck`, `#exReview`,
   `downloadReviewed` (blob download). Settings transfer:
   `settings_export` / `settings_import` (kind `hearthvault-settings`; no keys, no chats, not
   `LOCAL_SETTINGS`; backends matched by name, default backend by name, sites added via `add_site`),
   `/api/settings/export`, `POST /api/settings/import`.
4. **Handler**: routes in `ROUTES`. `api_send` saves the user message, streams NDJSON lines
   (`start`, `thinking`, `text`, `tool_request`, `tool_status`, `note`, `ping`, `done`) and saves the
   reply with stats and `tools` (JSON list of what was asked, allowed and found). With web on it loops
   up to `MAX_TOOL_ROUNDS`: model round, tool calls (each approved), results back as `tool` messages;
   later turns send only the answers. A model that rejects `tools` is asked again without them (with
   a note); `think='off'` sends `think: false` (Ollama's native chat); a model that refuses is asked again normally. The Stop button aborts the
   fetch; the next write fails and the partial reply is saved as `stopped`. Errors are saved as
   `status='error'` and left out of the history sent to the model. Regenerate drops the replies
   after the last user message. First message names a "New chat".
5. **serve**: reuses a running copy (`/api/ping`), tries ten ports, opens the browser. Page files
   are read once at start (`WEB_FILES`) so a running copy never serves newer pages than its own
   code; `/api/state` reports `restart_needed` (`files_fingerprint` of the program and page files differs from
   the one taken at start) and the page shows a
   banner. `/api/ping` and `/api/state` also give `build` (start of `STARTED_FINGERPRINT`); the page keeps the
   build it loaded from (`S.build`, `showUpdateState`, `checkForUpdate` every minute and on tab focus) and
   shows `#reloadBanner` when it changes. `install.ps1` calls `POST /api/shutdown` (`Stop-RunningCopy`) before updating and starts
   the program again afterwards.

`web/app.js`: helpers (`el`, `api`, `toast`, `confirmClick`, `pref`/`setPref` for per-browser layout
prefs in localStorage), a safe Markdown renderer
(`md`; escapes first; tested by `tests/markdown_test.js`), `makeTable`, state `S`, sidebar,
chat view (`send` reads the NDJSON stream and re-renders with `requestAnimationFrame`;
`refreshChat` reloads from the server afterwards), search view, settings view (web search panel polls setup progress; outbound requests table), web
tool cards (`toolCard`, `fillToolState`, `decide`; page cards offer Always allow / Never use),
site lists (`drawSites`, `wireSiteForm`, `SITE_UI`), collapsible Settings (`details.sect`,
`restoreSections`, `setCount`; `makeTable({limit})` shows "Show all"; `bulkTable` adds tick boxes and
Delete selected, backed by `POST /api/sites/<kind>/delete` and `/api/requests/delete`), the export screen (`openExport`;
also deletes the ticked chats that are shown, `exDeleteIds`, via `POST /api/chats/delete`),
layout (`wireLayout`: sidebar drag handle, Wide view), phones (`PHONE` media query ≤760px in app.js and style.css:
`#side` becomes a drawer, `openSide`/`#menuBtn`/`#menuBtn2` in `#phoneBar` on non-chat screens (`body.chatmode`),
`#sideShade`; `.chathead.open` via `openHead`/`#headBtn`, `drawSummary` fills `#chatSummary`; `fitPhone` sets the
short placeholder and "+" Attach; `.phoneonly` elements are hidden on computers), `newChat` copying the open chat's settings (setting
`new_chat_copies`), hash routing (`#/new`, `#/chat/ID[/mID]`, `#/search?q=`, `#/settings[/section]`,
`#/export[/chatId]` (the chat header's `Export…` link preselects that chat, `#exForChat`), `#/memories`, `#/help[/topic]`, `#/mission` (static `#missionView`: vision + `table.compare`)). **Help** (`#helpView` in index.html, `openHelp`) is static HTML:
update it with every user-visible change (smoke test checks its "remember" words against `REMEMBER_WORDS`). Home hub settings: `drawHub`/`wireHub` (`/api/hub` GET/PUT, `/api/hub/code`,
`/api/hub/devices/delete`); when `S.remote` is set (a paired device) Settings is hidden, `#remoteLine` says
which hub, and `WHERE.local` reads "Hub PC". Memories screen: `openMemories`, `drawMemories` (`bulkTable`; export links follow
the filter), `wireMemories` (form, import, the chat's `#memBtn`); `memoryCard` is the Save/Skip card for a
suggested memory (`decide(..., memory)` sends the edits); "Remember..." under user messages pre-fills the form.

## Testing

`python tests/smoke_test.py` starts a fake backend (OpenAI-compatible plus Ollama's `/api/tags`,
`/api/ps`, `/api/pull` and `/api/delete`; models `tiny`, `slow`, `broken`; a `/secure/` path needing an API key) and the app
on free ports, and checks the security rules, backends and keys, streaming, thinking, stats,
history, Regenerate, Stop, errors, search, exports, pinning, deleting, settings, and web search
(fake SearXNG and web page on the fake server; a `searcher` model that searches, reads,
then answers; `notools`; Allow, Deny, closing the page while waiting, the page safety checks,
the outbound log and the database upgrade). It also runs
`tests/markdown_test.js` when Node.js is installed and `tests/ui_test.py` (browser checks with
Playwright, using the `Demo` backend from `make_screenshots.py`; skipped without Playwright). Add
a browser check there for page-only bugs. `tests/searxng_test.py` installs, starts, stops and
removes the real private search (slow; set `HEARTHVAULT_SEARXNG_ZIP` to use a local zip). **`docs/TESTING.md`** is the
owner's hand-test list (16 cases, expected results, what to report): add or update a case with every user-visible
change.

## Website and community

GitHub Pages serves `docs/` from `main` (`docs/index.html` + `docs/site.css`, plain HTML/CSS, no build step;
`.nojekyll`; modelled on the export-iphone-messages site). One page: hero with a Q&A chat, feature rows using
`docs/images` demo screenshots, a short comparison (the full one is the app's Mission page), install steps,
recent releases, community. **`docs/help.html`, `docs/mission.html`, `docs/changes.html` are generated** by
`tests/make_site_pages.py` from `#helpView`/`#missionView` in `web/index.html`, the `// <site-help-search>` block of
`app.js` and `CHANGELOG.md` (GitHub links open a sign-in screen on phones, so the site links to these instead). Re-run it
after changing Help, Mission or the changelog; the smoke test fails when they're out of date. It also writes
**`docs/sitemap.xml`** (from `SITE_PAGES` in that script: add every new public page there; the smoke test fails if a
`docs/*.html` page is missing; no lastmod dates) and **`docs/robots.txt`** (allows all but `docs/*.md` and `fonts/`,
points to the sitemap); don't edit either by hand. The sitemap is submitted in **Google Search Console** as a Domain
property for hearthvault.org, verified with a TXT record at Bluehost. Font: Atkinson Hyperlegible, self-hosted in `docs/fonts` (OFL); no analytics and
no outside requests, by design. **At each release, add it to "What's new"** (newest first, three shown).
Custom domain **hearthvault.org** (Bluehost DNS: A records to GitHub Pages, `www` CNAME to leducjjr.github.io;
`docs/CNAME` holds the name). Feedback: Issues with forms (`.github/ISSUE_TEMPLATE/`, blank issues off),
Discussions (categories Q&A, Prompts, Models and hardware; forms in `.github/DISCUSSION_TEMPLATE/`, named by
category slug), `SECURITY.md` (private reporting), `CONTRIBUTING.md`. Every channel warns that posts are public. **The `// Copy buttons`
script in `docs/index.html` is the master copy** for the owner's sites: exportiphonemessages.org
(`leducjjr/export-iphone-messages`) uses it word for word. Change it here first, then tell the owner so the other
repo's session copies the block again (clipboard API on secure pages, else `execCommand('copy')` on the selected
command, else leave it selected and say Press Ctrl+C / ⌘C).

## Roadmap

[`docs/ROADMAP.md`](docs/ROADMAP.md). Vision: Hearthvault is the household's home AI on one hub PC; other
machines (later phones, through a private VPN like WireGuard/Tailscale) use it in a browser with device
pairing. OneDrive sharing was dropped (not everyone has it; it's a cloud). Next: memories on one machine
(v3: model proposes, owner approves; household / machine / person scope; records the machine), then the
hub, then remote access, then side-by-side model comparison.
