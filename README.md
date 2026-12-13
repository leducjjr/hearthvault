# Hearthvault

**Your home's own AI.** Hearthvault (formerly *Local AI Chat*) is a private chat page for the AI models
running on your own computer, growing into a home AI that keeps your household's chats and memory
under your roof. See [hearthvault.org](https://hearthvault.org) and the [roadmap](docs/ROADMAP.md).
It works with
[Ollama](https://ollama.com), LM Studio, the llama.cpp server and anything else that offers the
OpenAI-compatible chat API. Your chats are saved in a file on your PC and go nowhere else.

> **Still in development.** Hearthvault is new and has so far been tested by one household, on a few Windows
> PCs. Expect rough edges and changes between versions. Keep exports of chats and memories you care about
> (**Export** in the sidebar), and please [report problems](https://github.com/leducjjr/hearthvault/issues)
> so they can be fixed.

![A chat about Maine Coon care with a 9B model running on this PC](docs/images/chat.png)

- **Private by design.** It runs on your PC only (`127.0.0.1`). The page loads nothing from the
  internet and the browser is told not to let it contact any other site.
- **Any backend.** Ollama, LM Studio, llama.cpp, vLLM, LocalAI, Jan, or a more powerful machine on
  your network. Each chat shows where its answers come from: *This PC*, *Your network* or *Internet*.
- **Saved chats** with a type-to-filter list, pinning, renaming and full-text search.
- **Speed you can see:** tokens, tokens per second, time to the first word, and (with Ollama)
  whether the model runs on the GPU or spills over to the slower CPU.
- **Web search you approve.** Turn on *Web* for a chat and the model can search and read pages, but
  each search and each page waits for your **Allow**. Private search (SearXNG) sets itself up with
  one click: no Docker, no command line. Every outbound request is listed in Settings.
- **Thinking** from reasoning models is shown separately and folded away, or switched off for speed.
- **Export** one chat or a selection as Markdown or JSON, choosing what to include (thinking, web
  activity, prompts, stats), for your records or to bring to a larger AI for review.
- **Report chats:** put standing instructions in a chat's own prompt (what to gather, how to lay it out,
  which area) and then just ask "What's the forecast?". **Use as this chat's prompt** under an answer
  saves a prompt the AI wrote for you.
- **Resizable layout:** drag the chat list's edge, and **Wide view** for wide tables.
- **Stop** and **Regenerate**, a **system prompt for all chats** plus one per chat, light and dark themes.
- **Exact prompts** for models that need one (such as translategemma): a chat's **System prompt** can leave out
  Hearthvault's own instructions, so only the chat's prompt is sent, unchanged, as the system message or directly in
  front of the question. Hearthvault doesn't adjust prompts for particular models: the model's own page (for
  example on ollama.com) says how it must be asked, and its makers can change that, so check it there.
- Standard-library Python only. Nothing to `pip install`. MIT license.

## What computer you need

Only one computer needs to be strong: the one that runs the models (the hub). Every other computer, and later
phones, just opens Hearthvault in a browser.

- **Best: a PC or laptop with an NVIDIA graphics card.** These are often sold as **gaming PCs or gaming laptops**,
  because games need the same card. What matters most is the card's **graphics memory** (VRAM), listed in the
  specs as "6 GB GDDR6" or similar. Roughly: 6 GB runs small models (about 4 billion parameters) well, 8 GB
  runs 8B models, 12 GB runs models up to about 14B, and 16 GB or more runs larger ones.
- **16 GB of RAM** or more.
- **Tested so far** on a gaming desktop with a GeForce GTX 1080 Ti (11 GB) and a gaming laptop with a GeForce
  RTX 4050 (6 GB, 16 GB RAM), both on Windows.
- **Macs with Apple silicon** (M1 and later) and **AMD graphics cards** should work through Ollama, but haven't
  been tested yet.
- **Without a graphics card** it still works, but slowly: answers can take a minute or more.

**Settings → Models** shows which models fit your graphics card once Hearthvault is installed.

## Install

**Coming from Local AI Chat?** Just run the installer below. It moves your chats and settings into the
Hearthvault folder, removes the old program files and shortcuts, and starts Hearthvault.

You need Windows 10 or 11, macOS or Linux, and a backend such as Ollama. The installer can install
Ollama for you on Windows.

**Windows:** paste this into PowerShell (no admin rights needed):

```powershell
irm https://raw.githubusercontent.com/leducjjr/hearthvault/main/install.ps1 | iex
```

It installs Python if needed, offers to install Ollama, puts the program in
`%LOCALAPPDATA%\Programs\Hearthvault` and adds a **Hearthvault** shortcut to the Start menu and
desktop. Run the same command again to update, or use **Settings → Updates**: **Check for updates** compares
this copy with the latest on GitHub (only when you click), and **Update now** runs this same command for you.
Answer **U** at the first question to uninstall (your chats are kept).

**Mac or Linux:**

```sh
curl -fsSL https://raw.githubusercontent.com/leducjjr/hearthvault/main/install.sh | sh
```

**By hand:** download `hearthvault.py`, `hearthvault.bat` (or `.sh`) and the `web` folder, keep
them together, and double-click the `.bat` (or run `python3 hearthvault.py`).

## Use

1. Start **Hearthvault**. It opens `http://127.0.0.1:8765` in your browser. A small window stays
   open (minimized) while it runs; close it to stop the program.
2. Pick a **model** at the top (type to filter the list). If the list is empty, download a model
   first in **Settings → Models** (type a name such as `qwen3.5:9b` and click **Download**).
3. Type your question. **Enter** sends, **Shift+Enter** starts a new line, **Esc** or **Stop** ends
   a reply early.

Stuck? **Help** (sidebar) has a search box: it shows the matching parts of Help as you type, even before a word is
finished ("encr" finds "encrypted"), with no AI involved, so it can't make anything up. Ask a chat about the app and the answer gets a **Search Help for
this** button, because a model can get the app's buttons and screens wrong. **Mission** (sidebar) explains what
Hearthvault is for and compares it with a paid AI subscription.

Under each answer you'll see its speed. *On GPU* means the whole model fits in your graphics card's
memory; *x% GPU, rest on CPU* means part of it runs on the processor, which is much slower. Pick a
smaller model or a shorter context length if that happens.

| | |
|---|---|
| ![Search across all chats](docs/images/search.png) | ![Backends in Settings](docs/images/settings.png) |

### Pictures and documents

Attach files to a message with **Attach**, by dropping them on the chat, or by pasting (**Ctrl+V**) a
picture you copied or snipped (Windows+Shift+S). **Screenshot** captures a screen or window you choose.
Each file shows as a chip above the message box until you send it; ✕ removes it.

- **Pictures** (PNG, JPEG, GIF, WebP) go to models that can read them. The model line says
  **reads pictures** for those (qwen3.5 and gemma4, for example). Large pictures are shrunk to 1,600 pixels
  on the longest side first.
- **Documents**: text, code and CSV files, PDFs, Word (.docx, .doc), Excel (.xlsx, .xls), PowerPoint (.pptx),
  OpenDocument (.odt, .ods, .odp) and RTF files. Spreadsheets become rows of values, sheet by sheet (dates as
  dates, formulas as their results). Old PowerPoint (.ppt) and password-protected files can't be read. Hearthvault reads the text out of them
  and gives it to the model with your question (up to 60,000 characters of each, about 15,000 tokens).
  **Scanned PDFs** (pictures of pages, such as a doctor's office scan) are attached as pictures instead: the first 6
  pages, for a model that reads pictures, with a note under the answer to check names and numbers against the
  original. Colour, grey and black-and-white scans work, including the CCITT fax format many office scanners
  use. Scans in JBIG2 or JPEG 2000 and password-locked PDFs can't be read; snip those pages and paste them instead.

Attached files stay with the chat (in the `data\attachments` folder) and are listed in exports; the JSON
export can carry the pictures themselves. A model only sees as much as its **context length** allows (see
Recommended Ollama settings): if a document doesn't fit, the answer says so.

![A screenshot and a document attached to a question](docs/images/attachments.png)

**Screenshot** only works on the hub PC itself: browsers allow screen capture only on secure (HTTPS) pages,
and paired devices connect without HTTPS for now. On those, snip and paste instead.

### Web search

1. Go to **Settings → Web search** and click **Set up private search**. It downloads SearXNG (free,
   open-source search) and the parts it needs, about 60 MB, and starts it. That's the only setup:
   afterwards Hearthvault starts it when a chat searches and stops it when you close the program.
   Already run SearXNG? Choose **A SearXNG server you already run** and enter its address.
2. In a chat, click **Web: off** to turn it **on**.
3. Ask something that needs current or local facts. When the model wants to search or read a page,
   a card shows the exact search words or address. Nothing is sent until you click **Allow**;
   **Deny** tells the model no.

| | |
|---|---|
| ![The model asks to search; Allow or Deny](docs/images/web-approval.png) | ![The answer with its search results and the page it read](docs/images/web-answer.png) |

**Trusted sites:** on a page request, **Always allow example.com** reads that page and, from then on,
any page from that site without asking. Manage the list in **Settings → Trusted sites** (add, edit,
delete). Searches always ask.

Hearthvault asks for a page as a browser does; if the site refuses, it asks once more as Hearthvault (saying
who it is, as Wikipedia asks of automated readers). A page the model can hold (sized to its context length) is
given to it as is. A longer page becomes notes: Hearthvault goes through it part by part, asking the same model in
short requests to copy out what the chat's task needs, and the model answers from those notes. The page is fetched
and approved once.

**Do-not-use sites:** sites that refuse both tries (some movie and shopping sites, for
example) are added to this list automatically, so the model stops trying them; **Never use
example.com** on a page request adds one yourself. Their pages are skipped and their search results
left out. Manage it in **Settings → Do-not-use sites**. Only trust sites you'd visit yourself: the whole page address is sent
without a prompt.

The searches and pages are saved with the answer and included in the Markdown export. For safety,
pages on this PC or your own network can't be read, and web text is passed to the model as untrusted
data. The model can read PDFs it finds as well as web pages. Small models are hit-and-miss at deciding when to search and at using what they read, so check
the sources. SearXNG asks search engines on your behalf without an account or cookies; they still
see the search words and your internet address.

**Thinking: off** (next to the Web switch) skips the thinking step for models that allow it, so quick
questions are answered in seconds.

### Backends

A backend is the program that runs the models. Hearthvault doesn't include one: Ollama is a separate free
program (the installer offers to install it), and **Ollama (this PC)** is already in the list for it. Add others
in **Settings → Backends** (presets for LM Studio and the llama.cpp server are one click), then pick one in the
**Backend** box at the top of a chat. **Settings → Defaults for new chats** sets the one new chats start with.
The address is the server's OpenAI-compatible base URL:

| Backend | Address | Type |
|---|---|---|
| Ollama | `http://127.0.0.1:11434/v1` | Ollama |
| LM Studio | `http://127.0.0.1:1234/v1` | OpenAI-compatible |
| llama.cpp server | `http://127.0.0.1:8080/v1` | OpenAI-compatible |
| Ollama on another PC | `http://192.168.1.40:11434/v1` | Ollama |

Choose type **Ollama** for Ollama servers to also see model sizes and GPU use. An API key is only
needed for servers that ask for one; it is stored in your chat database on this PC and never sent
to the page.

### Memories

**Memories** (in the sidebar) is what your home AI knows about your household: where you live, your pets,
your computers, people's preferences. Chats with **Memory: on** send each question with the memories that
matter to it, plus the ones marked **Always use it**, and each answer shows which it used. Say "remember
that..." and the model suggests a memory on a card you can edit before you **Save** or **Skip** it; nothing
is saved without you. Each memory is about the household, one computer (used on that computer, or when you
name it) or one person, and records the computer that created it. **Export** makes a file to import on
another PC, or a readable list to give to a public AI.

**Asking a chat to remember something:** the model can suggest a memory only when your message asks it to.
These words do that, anywhere in the message: *remember, memorize, don't forget, do not forget, keep in mind,
note that, make a note, save this / that / it, for future reference*. For example "Please remember that our router
is in the hall closet". The chat needs **Memory: on** and a model that can use tools (qwen3.5 can). Ordinary
questions never trigger it.

**Help** (in the sidebar) explains every part of Hearthvault in short.

**Fill in this PC's details** adds the same standard memories on every computer: its Windows (or other system)
version, processor, RAM, graphics card and graphics memory (always used), its role and Ollama version (always
used), and its drives. Click it again after changing hardware or updating to bring them up to date. Serial
numbers, keys and network addresses are never included.

![The Memories screen](docs/images/memories.png)

### Using it from your other computers (home hub)

On the PC with the best graphics card, open **Settings → Home hub**, tick **Let paired devices on my home
network use this Hearthvault** and click **Save** (if Windows asks whether Python may use the network,
choose *Private networks*). It shows the addresses to open: `http://hearthvault.local:8780` (Windows, Macs and
iPhones; it survives the router handing out new addresses), the PC's own name, and its number address, plus a
**QR code** to point a phone's camera at. Open one on the other device, give it a name and click **Ask to join**,
then approve it on the hub when the numbers match (or use a one-time code from **Add a device**). That device now
uses the hub's chats, memories and models in its browser. Browsers keep the pairing per address, so pick one and
bookmark it. Remove a device in the same place.

![Home hub settings](docs/images/settings-hub.png)

Only paired devices on your home network can use it, and they can't change the hub's settings. Traffic on
your home network isn't encrypted yet; for use away from home, a VPN into your home (planned) will carry it.

**Keeping the hub available:** devices can use the hub only while someone is signed in to Windows on it (a locked
screen is fine), Hearthvault's window is open (minimised is fine), Ollama is running and the PC is awake. Set
**Settings → System → Power → Make my device sleep after** to **Never** when plugged in (the screen can still turn
off). After Windows restarts for an update, nothing runs until someone signs in and starts Hearthvault again;
starting by itself after a restart, with nobody signed in, is planned.

**Adding devices in one sitting:** on each device, open the hub's address and click **Ask to join** (no code
needed). Each waits with a 4-digit number. Then, at the hub, **Settings → Home hub** lists the waiting requests:
**Approve** the ones whose number matches the device's, and each opens Hearthvault by itself. Requests expire after
an hour.

**Linking another PC's own Hearthvault:** a PC that runs Hearthvault itself (a laptop that travels, say) can be
linked to the hub in its **Settings → Link to a home hub**: **Find hubs on my network**, then **Ask to join** and
approve it at the hub (or type the hub's address and a code from its **Add a device**). Then **Send this PC's details to the hub** puts that PC's details in the hub's memories. Its
chats stay on the PC. Only the PC starts a connection, only when you click; the hub never reaches into it.

### Starting fresh in a long chat

Every question normally sends the whole chat to the model, so long chats get slow. **Start fresh** at the
top of a chat makes your next question start over (the chat's prompt still applies), which suits chats
you reuse, such as "What's the weather for (place)?": ask, ask a few follow-ups, then Start fresh before
the next place. The earlier messages stay in the chat, folded away, and in exports; you can include them
again or delete them.

### Models

**Settings → Models** lists the models on an Ollama backend and downloads new ones from
[Ollama's library](https://ollama.com/library): type a name (suggestions appear as you type) and click
**Download**. Suggestions appear when you click the box, checked against your graphics card's memory and
RAM: each says whether it fits in graphics memory (fast), runs partly on the processor (slower) or is too
big, with the best fits first. A progress bar shows how far it has got, and it keeps going if you leave the page.
**Delete** (click twice) frees the disk space. A model runs fastest when its size fits in your graphics
card's memory.

![Models in Settings](docs/images/settings-models.png)

To compare models, switch a chat to the new model and ask the same question again: each answer shows
which model wrote it.

**Why the same question gets a different answer:** models choose each word with a little chance built in, so
asking twice (or clicking **Regenerate**) can change the wording, the length and even the details, and small
models vary more than large ones. To compare two models or two prompts, ask the same question two or three times
with each and look at the pattern rather than one answer. For an answer that matters, Regenerate once or twice: if
the answers disagree, check the fact.

### Recommended Ollama settings

In the Ollama app's **Settings**:

- **Cloud: off**, if you want everything to stay on your PC. That turns off Ollama's cloud models
  and its own web search (which goes through Ollama's servers).
- **Context length:** Hearthvault sets this itself for each question (it talks to Ollama through Ollama's own
  chat, which accepts it), so the Ollama app's setting only matters for other programs. See below.

**Context length** is how much of a conversation (and of attached documents and help) a model can read at once.
Ollama's 4k default forgets the start of longer chats. **Settings → Models** shows, for each model, how much fits
in your graphics memory beside it (**Reads at once**), and **Automatic** (the default) asks Ollama for that much,
up to 32k. Pick a number there to use the same for every model. More helps long chats, documents and Ask
Hearthvault, but uses more memory and makes the first word slower. For Ollama on another computer, Hearthvault
leaves its setting alone unless you pick a number.

### Exporting a chat

**Export** (sidebar) lets you pick chats, choose Markdown or JSON, and choose what to include: the model's
thinking, web activity, system prompts, speed and token counts, dates, stopped or failed replies, and
the text of attached files and the pictures (all included unless you untick them). The **Export…** button on a chat
opens the same screen with that chat picked, so you can check what goes into the file first.

To make it harder to share too much by accident, the Export screen starts at **today** each time, leaves out messages
folded away by **Start fresh** (**Only what the chats show**), and runs a **private details check** before downloading:
a quick pattern search plus the default model look through exactly what the file would hold and list possible private
details (names with personal facts, addresses, phone numbers, codes, health and money details) with the words around
each. Ticked ones become `[removed]` in the file. The check never sends anything to a backend on the internet, and it
can miss things, so read the file before sharing it.

![The private details check on the Export screen](docs/images/export-check.png) **From** and **To** keep only the messages from a period (chats with nothing in it are left
out), and each export lists the models that answered in each chat. **Settings → Your data → Download all
chats** saves one JSON file with everything, as a backup.

### Setting up another PC

**Settings → Your data → Export settings** saves your backends, trusted and do-not-use sites, prompts and
defaults in one file. Install Hearthvault on the other PC, then use **Import settings** there with that
file. Chats and API keys are not copied (type keys again on each PC), and private search has to be set up
once on each PC.

## Where your data is

Chats are kept in `data\chats.db` (SQLite) inside the program folder. On Windows that folder is not
in Documents on purpose: Documents is often synced by OneDrive, and a database that two PCs open
at the same time through OneDrive can be damaged. Each PC keeps its own chats; use the exports to
move them.

Your messages go only to the backend you pick for each chat. If that backend is on the internet,
the chat shows an orange **Internet** badge. Web searches and pages read (only in chats with Web on,
and only after you click Allow) are listed in **Settings → Outbound requests**.

Private search lives in `data\searxng` (Settings shows the folder) and can be removed there with one
click.

## What Hearthvault sends, and when

Hearthvault sends nothing about you to us: no accounts, analytics, crash reports or automatic update checks.
Only these leave the PC, and each starts with something you do:

- **Your messages**, to the backend you pick (Ollama on this PC never leaves it; an internet backend shows an
  orange **Internet** badge).
- **Web searches and page reads**, only in chats with Web on and after you click Allow (or straight away for
  your trusted sites). Private search passes the words to search engines, without your name, chats or memories.
- **Model downloads** from the Ollama library, when you click Download.
- **Private search setup** (SearXNG from GitHub, its parts from pypi.org), when you click Install.
- **Update checks and updates** (from GitHub), only when you click **Check for updates** or **Update now** in
  Settings → Updates.
- **Home hub** traffic inside your home network, if you turn the hub on and pair devices.

All of these except your chats with a backend are listed in **Settings → Outbound requests**, including
declined ones ("not sent").

## Command-line options

```
python hearthvault.py [--port 8765] [--data-dir FOLDER] [--no-browser] [--version]
```

Starting it again while it runs just opens the page. If the port is busy it tries the next nine.

## Community

Ask questions, share prompts that work well and compare models and hardware in
[Discussions](https://github.com/leducjjr/hearthvault/discussions). Report problems and ideas in
[Issues](https://github.com/leducjjr/hearthvault/issues/new/choose). Posts are public: use made-up names,
places and details, never real chats.

## Testing

`python tests/smoke_test.py` runs the automated checks. [docs/TESTING.md](docs/TESTING.md) is the list of checks a
person runs on a real PC with a real model, one case at a time, with what to expect and what to report.

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md). Next up: a local memory database shared between your PCs,
then side-by-side model comparison.

## Development

```
python tests/smoke_test.py         # the whole API against a fake backend, plus the Markdown checks
node tests/markdown_test.js        # just the Markdown renderer
python tests/make_screenshots.py   # README screenshots from made-up data (needs Playwright)
python tests/searxng_test.py       # installs, runs and removes private search for real (slow)
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Acknowledgements

- [Open WebUI](https://github.com/open-webui/open-webui) showed what a self-hosted chat interface
  can offer and inspired the feature list. No code from it is used.
- [Ollama's API documentation](https://docs.ollama.com) for `/api/tags`, `/api/ps` and its
  OpenAI-compatible endpoints.
- The OpenAI-compatible Chat Completions format, which most self-hosted servers implement.
- [SearXNG](https://github.com/searxng/searxng) (AGPL-3.0), the private search engine Hearthvault
  can download and run for you. It is not included in this repository.

No third-party code is included; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
