# Roadmap

## Notes from the first week (owner's chats, reviewed 2026-12-06)

- qwen3.5:9b is fast on the owner's GTX 1080 Ti (37 to 44 tokens/s, fully on the GPU) and good when it
  reads real pages, but it states wrong facts confidently when it doesn't search (legal history), fills
  charts with "estimated" values, and sometimes picks or changes a location on its own. Ideas: a stronger
  model as the default for fact questions, a "check its facts" step, and asking for the location when
  [Location] isn't given.
- Many news and reference sites refuse automated readers even with browser headers. Reading pages
  through a real (headless) browser would help, but needs a large download; consider it later.

## Planned

The vision (owner, 2026-12-07): **Hearthvault is the home AI.** It runs on one PC in the household,
keeps the household's chats and memory, takes load off public AI services and adds a layer of privacy.
The owner's other machines (and later a phone) use it through a browser. Selected memories can be
exported for a public AI of the owner's choice. Works on Windows, Mac and Linux; no OneDrive needed.

1. **Memories on one machine (v3, first). Done in v0.7.0**, except meaning-based search. Facts and notes that you approve: the model proposes
   ("Remember: ...?") and you Save, Edit or Skip, as with web approvals, so text from a web page can't
   plant a memory. Only the memories relevant to a question are sent with it (SQLite keyword search
   first; meaning-based search through a local embedding model later). A Memories screen to list,
   filter, edit and delete; export selected memories as Markdown or JSON. Each memory records:
   - **the machine that created it** (and the one that last changed it);
   - **scope:** household (applies everywhere), machine-specific (a PC's CPU, GPU, disks: used only
     on or about that machine) and optionally person-specific. The app can offer to record a
     machine's own hardware as machine-specific memories.
2. **The home hub. Done in v0.8.0** (pairing, home-network only, limits for devices; since then the
   name http://hearthvault.local and a QR code for phones); still to do: HTTPS
   on the home network and per-device permissions. One PC (ideally always on, with the best graphics card) is the hub: one database,
   no syncing. Other machines connect with a browser. Needs: listening on the home network as an
   opt-in, **device pairing** (each device approved once with a code on the hub, revocable),
   encrypted connections, and per-device permissions. The other machines' own graphics cards can
   still be used as backends.
   **Next for the hub: keep working after a restart with nobody signed in.** Today the hub needs someone signed in
   to Windows, Hearthvault's console window open, Ollama started (it's a startup app, so only after sign-in) and
   the PC awake. Plan: the installer offers to start Hearthvault and Ollama at boot as the same Windows user
   (Task Scheduler, "run whether the user is logged on or not"; needs the Windows password once and
   administrator rights, which the installer avoids today), Hearthvault runs without a console window and doesn't
   open a browser when started that way, and Settings → Home hub warns when the PC is set to sleep. Mac
   (launchd) and Linux (systemd user service with lingering) equivalents. Windows-only parts need testing on the
   owner's hub.
3. **Away from home and on a phone.** Never open the hub to the internet: devices reach it through a
   private VPN into the home (WireGuard, or Tailscale / self-hosted Headscale), then pair as above. A
   phone-friendly layout.
4. **Side-by-side comparison.** One prompt sent to two or more models (or backends) at once, with
   their speed and answers next to each other.
5. **Household files: bills and receipts.** Keep files in memory and ask about them in a general way later.
   Test case (from a friend of the owner): with a trip's receipts kept, "When did we go visit the Grand Canyon?"
   answers with the dates and lists the receipts it used. Plan:
   - A **Keep** button on an attached file (and its scan pages) adds it to a **Files** tab on the Memories screen;
     a whole folder or a batch of phone photos can be added at once and read in the background.
   - Text files (PDF, Word, Excel) keep their text. Scans and photos keep the vision model's transcription, which
     the user reviews and corrects before it counts, plus the original file to open again.
   - When a file is kept, its date, place, business and total are pulled out and confirmed once, so "when" and
     "how much" questions rest on checked facts, not a fresh reading of a picture. Answers list the files used,
     with those facts, rather than having a small model add things up.
   - Finding files: the memories' word matching first; then meaning-based search with a small Ollama embedding
     model (such as nomic-embed-text), so a Flagstaff hotel bill is found for "Grand Canyon". Everything stays on
     the hub.
   - **Built for ordinary hardware, not servers.** The heavy work (reading a picture) happens once per file, when
     it's kept, never at question time; questions only search and send a few short passages. So:
     - *Any PC, even without a graphics card:* keeping text files, word search, and facts typed in by hand.
     - *Gaming laptop (6-8 GB graphics memory):* everything, with photos read one at a time in the background
       (roughly 20-40 seconds a page with a 4B vision model; a shoebox of receipts is an overnight job). Embedding
       models are small (about 0.3 GB) and fast even without a graphics card.
     - *Bigger graphics cards:* the same, faster, with a larger and more accurate vision model.
     Settings shows which tier this PC is in and how long a batch will take before it starts.
   - Limits to say plainly: faded thermal receipts may need typing in; answers that need many files list them
     rather than summarise; small models still misread, which is what the review step is for.

## Planned: the PC link (peer-to-peer between a PC's Hearthvault and the hub)

- Step 2: memories both ways (household memories to each PC, a PC's own to the hub) and settings from the hub
  (trusted and do-not-use sites, the all-chats prompt).
- Step 3: send chats from a PC to the hub; use the hub's models from a PC's own Hearthvault (the hub answers
  for its backends).
- A computers list on the hub (versions, last report).

## Ideas

- HTTPS on the home network (also lets paired devices take screenshots).
- Old PowerPoint (.ppt) files. (Scanned PDFs: done, read as pictures; JBIG2 and JPEG 2000 scans still to do.)
- Per-chat context length (Ollama's OpenAI-compatible API can't set it; would need its own API).
- Import chats from a JSON export (to move chats between PCs).
- Per-chat temperature.

## Done

- Unreleased: Ask Hearthvault replaced by a search box on the Help page (no AI, instant, works on any PC); an old
  Ask Hearthvault chat becomes an ordinary chat. Small models answered questions about the app too unreliably.
- v0.9.4: Ask Hearthvault (built-in help chat reading its own docs and code), Mission page, Export… opens the Export screen; context length set per question from what fits (Ollama's native chat); exports start at today, leave out folded messages, and check for private details (pattern + default model) with review and [removed].
- v0.9.3: Excel (.xlsx, .xls), PowerPoint (.pptx), OpenDocument (.odt, .ods, .odp), RTF and old Word (.doc) attachments.
- v0.9.2: ask to join (no code), approve at the hub; PCs find the hub on the home network (UDP 8781).
- v0.9.1: link a PC's own Hearthvault to the hub (PC link, step 1) and send its details to the hub's memories.
- v0.9.0: pictures and documents: attach, paste, drop or screenshot; pictures to models that read them;
  text, code, PDF and Word files read for the model; PDFs found on the web are read too.
- v0.8.0: home hub: other computers use this PC's Hearthvault after pairing with a one-time code.
- v0.7.0: household memory: Memories screen, recall into chats, "remember that..." suggestions you approve,
  export and import.
- v0.6.0: renamed from Local AI Chat to **Hearthvault** (repo `leducjjr/hearthvault`, hearthvault.org);
  installers move existing chats across.
- v0.5.1: delete several chats at once (Export screen).
- v0.5.0: Start fresh in a chat (earlier messages kept but not sent); default model not exported.
- v0.4.2: export and import settings to set up other PCs.
- v0.4.1: model suggestions checked against this PC's graphics memory and RAM.
- v0.4.0: Settings → Models (download with progress, delete), export by date and time, models used
  in exports and the Export table.
- v0.3.0: one system message (chat prompts work; report chats), Use as this chat's prompt, export
  screen with options, resizable layout and wide view, new chats copy the open chat's settings,
  collapsible Settings, repeated-search and away handling, browser-like page reader.
- v0.2.1: web search with per-request approval (self-installing private SearXNG, or your
  own SearXNG), outbound request log, Thinking on/off per chat.
- v0.2.2: trusted sites (pages read without asking), clearer empty-page failures, no repeated reads.
- v0.2.3: system prompt for all chats. v0.2.4: do-not-use sites (automatic and manual).
- v0.1.0: chat, saved chats, search, export, backends, speed and GPU stats.
