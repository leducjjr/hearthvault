# Changelog

User-visible changes. Newest first.

## Unreleased

Since 0.9.4 (in the next release):

- **Prompt advice.** Under a chat's System prompt box, a check shows how much of the model's room the prompts take,
  how many rules they have against what a model of that size usually follows, and warning signs: arithmetic,
  complete lists from memory, and the chat's prompt and the one for all chats pulling different ways. After a reply,
  a note says when thinking crowded out the answer, when an "only the table" rule wasn't kept, or when dates aren't
  in the format asked for. Hints only; prompts are never changed.
- **Fixed: Wikipedia ended up on the do-not-use list.** When a site refuses a page, Hearthvault now asks once more
  as itself ("Hearthvault/<version> (+https://hearthvault.org; …)"), as Wikipedia asks of automated readers. Only a
  site that refuses both goes on the do-not-use list automatically; both tries are listed under Outbound requests.
- **Long pages become notes.** The model used to see only the first 8,000 characters of a page. A page that fits
  its context length (about 12,000 characters at 16k) is now given as is; a longer one is gone through part by part,
  with the same model copying out what the chat's task needs in short requests (thinking off), and the model answers
  from those notes. The card shows the progress; the page is fetched and approved once. A reply can now use up to 8
  rounds of searches and reads (was 5).
- **Exports say what Hearthvault added.** Each chat now has a line "Hearthvault's own instructions: on (…)" naming what
  was sent besides the prompts (its note, the date and time, memories, web tools), or "off" when only the chat's
  prompt was sent.
- **Find the hub more easily.** While the home hub is on it answers to **http://hearthvault.local:8780** on your home
  network (Windows, Macs and iPhones; it keeps working when the router hands out new addresses), and Settings →
  Home hub shows a **QR code** a phone's camera can open. The name is announced only on your home network and only
  while the hub is on; a second hub becomes hearthvault-2.local.
- **Made for phones.** On a narrow screen the chat's settings fold away behind **⚙** with a one-line summary
  (model, Web, Memory), the chat list slides in from **☰** (also on Search, Settings, Help and the other screens), and
  the message box is compact and no longer makes iPhones zoom in.
- **Paired devices list where they paired** (an **Opened at** column), and a device that pairs again at the same
  address replaces its old pairing instead of adding a row.
- **Fixed: a paired phone showed the pairing page** when Hearthvault was opened from the camera's QR code or another
  app. Browsers don't send strict cookies with links opened from outside the browser; the pairing cookie is now
  SameSite=Lax, and pairings made earlier are renewed the next time the device opens Hearthvault.
- **Settings → Updates.** **Check for updates** compares this copy with the latest on GitHub and lists what's new;
  **Update now** (click twice) runs the installer for you (on Windows in its own window, which restarts
  Hearthvault). Both happen only when you click, are listed under Outbound requests, and aren't available to paired
  devices. Hearthvault still never checks for updates by itself.
- "First word after" no longer counts the time a Save card or a web request waited for you.
- **"Please save…" and "Can you save…" now count as asking to remember**, so the chat offers a Save card (before, only
  "save this/that/it" did, and a model could claim a save it couldn't make).
- **When a model claims it saved something and nothing was saved**, a note under its answer says so and how to
  save for real. Small models sometimes say "I've saved that to your household memory" without a Save card.
- A scanned PDF's note to the model now reads as Hearthvault's own, so models no longer argue that "the user" was
  wrong about the scan having no text.
- **Scanned PDFs can be read.** A PDF with no text (pictures of pages, such as a doctor's office scan) is now
  attached as pictures: the first 6 pages, for a model that reads pictures. Answers carry a note to check names,
  dates and numbers against the original. Colour, grey and black-and-white scans work, including the CCITT fax
  format many office scanners use (decoded by Hearthvault itself). Scans in JBIG2 or JPEG 2000 can't be taken
  apart yet; Hearthvault names the format and suggests snipping the pages.
- **Help search shows results while you type a word**: "encr" already finds the encrypted section (the last word, once it
  has 2 letters and isn't a word like "the", matches Help words that start with it). An empty box, one letter or just
  "the" shows nothing instead of "Nothing matches". Snippets keep the spaces between table cells and list items. The
  website's Help search works the same way.
- The website has a **sitemap.xml** and a **robots.txt**, so search engines can find every page (the developer notes
  and fonts are left out).
- Help, the README and the System prompt panel say plainly to follow the model's own page for how it must be asked:
  Hearthvault doesn't adjust prompts for particular models. With Hearthvault's instructions unticked, the panel links
  to the chat's model page on ollama.com.
- **Exact prompts for models that need them.** A chat's **System prompt** panel has a new box, **Add Hearthvault's
  own instructions** (ticked by default). Untick it and only the chat's prompt is sent, unchanged (nothing added or
  trimmed, so you type any blank lines the model asks for), either as the system message or directly in front of
  the question:
  no app note, date and time, all-chats prompt, memories, web or Help. Web and Memory are off in such a chat, and
  exports say so.
- **Settings → Models** shows the largest model download that runs fast on this PC's graphics card (and partly on
  the processor), and which **Download size** to pick on ollama.com. A new **Finding models on ollama.com** guide
  there (and in Help) explains Local, Tools and Vision, tags, and what cloud, $ and 1M mean.
- Help and README: "Keeping the hub available": the hub works only while someone is signed in to Windows,
  Hearthvault's window is open, Ollama is running and the PC is awake, with how to stop it sleeping. Starting by
  itself after a restart is on the roadmap.
- When Ollama on this PC isn't running, the message now says so and how to start it (Start menu, then reload),
  and that Ollama starts by itself only after someone signs in, which often explains it after a restart. LM Studio
  and backends on other computers get their own hints.
- README, website and Help: "What computer you need": a PC or laptop with an NVIDIA graphics card (often sold as
  a gaming PC or laptop), how much graphics memory runs which models, and what has been tested so far.
- The website now has its own copies of **Help**, **Mission** and **What's new** (hearthvault.org/help.html and
  so on), so people without a GitHub account can read them; on phones, GitHub links open GitHub's sign-in screen.
  They're made from the app's own pages, Help search included.
- README, website and Help say plainly that Hearthvault is still in development and so far tested by one household.
- Opening a search result from before **Start fresh** now opens the folded earlier messages and shows it (it used
  to stay hidden in the fold). A result whose message was deleted says so. The fold has an arrow to show it opens.
- **Ask Hearthvault is replaced by a search box on the Help page.** Type a few words and the matching parts of Help
  show straight away, with no AI involved, so nothing is made up and it works on any computer. (Small models
  answered questions about the app too unreliably.) An existing Ask Hearthvault chat becomes an ordinary chat:
  unpinned, and you can delete it. Asking a chat about the app now offers **Search Help for this**.
- A reply where the model only thought and never answered is now shown as a failure, with why (it ran out of room)
  and Regenerate, instead of an empty answer. An answer cut off for lack of room says so.
- Hearthvault's notes on an answer (like "This model reads only 4,096 tokens…") are no longer sent back to the model
  as its own words, which confused it.
- Pictures count when sizing the Help sent with a question about the app.
- The model mentions the date only when the question is about dates or times.
- Help and README: how to switch to another backend (add it in Settings → Backends, then pick it in the chat's
  Backend box), and that Ollama is a separate program.
- Help and README: "What Hearthvault sends, and when" lists every connection the program makes and where to see it.
- Website, Mission page and Help: "sends nothing about you to us or anyone else" instead of "never phones home", which could confuse people about a home AI.
- Website and Mission page: "A household can use both" (no claim about how many use it).

Version 0.9.4: **Ask Hearthvault, Mission, and safer exports**.

- **Ask Hearthvault**: a chat pinned at the top of the list that answers questions about Hearthvault itself. With
  each question it sends the model the matching parts of the Help page, README, changelog, roadmap and source code
  on this PC (in the one system message), so answers follow the version you have. It can't be deleted; clear it with
  Start fresh, then Delete them. The installers now also copy README.md, CHANGELOG.md and docs/ROADMAP.md.
- **Mission** (sidebar): the vision, and a side-by-side comparison of Hearthvault with a paid AI subscription
  (privacy, cost, quality, speed, offline use, memory, data ownership, upkeep and more).
- Exports are safer by default: the Export screen starts at **today**; **Only what the chats show** (ticked) leaves
  out messages folded away by Start fresh; and **Check for private details first** (ticked) makes Download a
  **Check and download** that looks through exactly what the file would hold (a pattern search plus the default
  model; never a backend on the internet), lists what it finds with the words around it, and replaces the ticked
  details with [removed] in the file (Markdown and JSON).
- A project website (hearthvault.org, from `docs/`), issue and discussion forms (Q&A, Prompts, Models and
  hardware), an updated CONTRIBUTING.md and SECURITY.md.
- The private details check no longer flags Hearthvault's own words: the model reads only the chat (not the
  export's headings, times and speed figures), is told what not to flag, and its suggestions that match the app's
  Help or README text, a model name or a speed figure are left out (the review says how many).
- The check now catches a detail wherever the chat repeats it: names, places and dates inside a longer finding are
  listed on their own (with a person's first name), the model is asked for the shortest words, and removal matches
  any dash and spacing ("Dec 20–27" also removes "Dec 20-27") and plurals ("peanut allergy" also removes "peanut
  allergies"). The code pattern only takes codes with a digit. The app's own words are matched as whole words, so a
  name like Emma isn't mistaken for part of "gemma4". Months match short or long ("Dec 20–27" also removes "December 20-27"), and
  doctors' names ("Dr. Patel") and medical providers ("Oakridge Pediatrics") are found by pattern as well. The same
  detail written differently ("Dr. Patel’s", "December 20-27") is listed once.
- Every chat now tells the model, at the start of its one system message, that it can't save, store, send or
  encrypt anything itself and that memories and web searches need the user's OK, so small models stop claiming they
  "saved it to your vault".
- Every question is sent with today's date and the time on this PC (in front of the newest question, not saved), so
  models can answer about today, this weekend or how long until a date, with Web off too.
- A question about Hearthvault itself in an ordinary chat ("where do I click save in the app?") now gets the matching
  Help excerpts, so the model has facts instead of guessing, plus a note with an **Ask Hearthvault this** button that
  opens Ask Hearthvault with the question typed in. Every chat is also told not to guess about the app's buttons and
  settings.
- **Context length is set for you.** Hearthvault now talks to Ollama through Ollama's own chat, which lets it ask
  for a context length with every question. **Settings → Models** shows how much each model can read at once on
  this PC (from its size, its shape and the graphics memory), and **Automatic** (the default) uses that, up to 32k;
  or pick one number for every model. It leaves room for the screen and Ollama's working space (a 4B model on a 6 GB
  laptop card gets 8k instead of Ollama's 4k default), and if a model still spills onto the processor while it's
  the only one loaded, it uses the next smaller context for that model from then on (and says so). When two models
  share the card, the answer says that instead.
- The model may now say a memory was saved when you really clicked Save: the result it gets after you save says so
  plainly. Otherwise it mustn't claim anything was saved or stored, and when you want something kept it tells you
  to start a message with "Remember that" or to use **Remember…** under your message.
- Memory cards no longer show the word "null" under the suggestion and the saved line.
- The private details check always finds date ranges ("Dec 20–27", "December 28 to Jan 3"), which often say when
  a home is empty; single dates are left to the model.
- The private details check leaves out the chat's own dates and time zones (models repeat the date note).
- The **Ask Hearthvault this** button also stays under the finished answer (it used to scroll away with the note).
- Ask Hearthvault fits its help to what the model can read at once: with Ollama's 4k default it sends fewer
  excerpts (and says so, suggesting a larger context length), and it sends only the last exchange with each new
  question, so the help isn't cut off.
- Help and README: why the same question gets a different answer, and how to compare models fairly.
- Help: "Do I need Hearthvault on every computer?" under Home hub.
- The running version is shown beside the name at the top of the sidebar.
- The Export and Memories screens scroll when they're longer than the window.
- A chat's **Export…** button (replacing Export .md / .json) opens the Export screen with that chat picked, so what
  goes into the file is in view before downloading.
- Warnings about private details next to every export: the Export screen (what to untick and check before sharing
  outside the household), Memories export, the chat's Export buttons, Settings → Your data (the full download is
  a private backup), and Help → Exports and backups.
Version 0.9.3: **more document types**.

- Attach **Excel** (.xlsx, .xlsm, .xls), **PowerPoint** (.pptx), **OpenDocument** (.odt, .ods, .odp), **RTF** and old
  **Word** (.doc) files, as well as text, CSV, PDF and .docx. Spreadsheets reach the model as rows of values, sheet by
  sheet, with dates as dates and formulas as their calculated results; presentations slide by slide; Word tables as
  rows. Old PowerPoint (.ppt) and password-protected files are refused with the reason.
- **Help** in the sidebar: short explanations of chats, pictures and documents, web search, memories (including
  the words that make a chat suggest a memory), the home hub, linking PCs, exports, models and speed, privacy,
  and what to do when something goes wrong. Topics open directly, for example `#/help/memories`.
- A new chat with no model picked starts with the default model (Settings → Defaults for new chats; on a paired
  device, the hub's), else the model of the most recent chat on that backend, else the first one. Newly paired
  devices no longer start with an empty Model box.
- The "waiting to join" page now shows with Hearthvault's look and logo (it was plain, unstyled text).
- Settings → Home hub: a ticked device no longer unticks itself after a few seconds (the section's regular
  refresh redrew the list; now it leaves the list alone unless the devices change).
- The hub can't join or link to itself: **Find hubs** on the hub PC leaves the hub out, and its **Link to a home
  hub** section says the PC is the hub. (Asking anyway is refused with the reason.)
Version 0.9.2: **ask to join, approve at the hub**.

- The pairing page has **Ask to join**: type a name, and the device waits with a 4-digit number. On the hub,
  **Settings → Home hub** lists waiting requests with the same number: **Approve** or **Deny** them all in one
  sitting, and each waiting device opens Hearthvault by itself. Pairing codes still work ("Have a pairing code
  instead?").
- **Settings → Link to a home hub → Find hubs on my network**: a PC's own Hearthvault finds the hub without typing
  its address, then **Ask to join** works the same way.
- While Home hub is on, the hub answers "is a Hearthvault hub here?" on the home network (UDP port 8781) with its
  name, port and version, and nothing else. Requests expire after an hour; one address can have at most three
  waiting.
Version 0.9.1: **link a PC's own Hearthvault to the home hub**.

- **Settings → Link to a home hub** (on a PC that runs its own Hearthvault): type the hub's address and a code
  from the hub's **Add a device**, and the two are linked. The PC appears in the hub's device list as
  "Hearthvault on a PC", under its real computer name and with its version.
- **Send this PC's details to the hub** (in that section and on the Memories screen): the PC's standard details
  go into the hub's memories as memories about that computer. Sending again updates them.
- Only the PC starts a connection, only when you click, and each one is listed under Outbound requests. The PC's
  key stays in its database and never reaches the page. A linked PC can only send details about itself.
  **Unlink** forgets the key and removes the PC from the hub's list.
- **Memories → Fill in this PC's details**: adds standard memories about the computer (system version,
  processor, RAM, graphics card and its memory, role and Ollama version, drives), the same way on every PC.
  Clicking it again updates them instead of adding copies. On a paired device it fills in the hub PC's details.
- PDF reading: pages from Word and InDesign PDFs that came out empty or garbled are now read (fonts written
  with two-byte character maps, and the font being restored after a nested drawing). Small-capital headings
  read as written, and justified text no longer splits words ("cu rrently").
- The model picker's list starts each entry with the model's name (Edge showed only the size and type).
- Settings → Home hub lists the PC's name address first (for example `http://office-pc:8780`): it keeps
  working when the router gives the PC a different IP address. A device paired at one address isn't paired
  at another, because browsers keep the pairing per address.
- The links under the chat list (Search, Memories, Export, Settings) wrap onto a second line when the
  chat list is narrow, instead of running into the chat.

Version 0.9.0: **pictures and documents**.

- **Attach** pictures and documents to a message: the Attach button, drag and drop onto the chat, or paste
  (Ctrl+V) a copied or snipped picture. Each shows as a chip above the message box (✕ removes it).
- **Screenshot** captures a screen or window you choose and attaches it (on the hub PC itself; paired
  devices need HTTPS for that, so snip and paste there).
- Pictures go to models that can read them; the model line says **reads pictures** for those (Ollama tells
  which). A picture for a model that can't read it is refused before sending, with the reason.
- Documents: text and code files, PDFs and Word (.docx). Their text goes to the model with your question
  (up to 60,000 characters each). Scanned and password-locked PDFs are refused with the reason.
- When a question and its files fill all the model's context, the answer says so and suggests a larger
  context length in Ollama's settings.
- The model can read **PDFs found on the web** (read_page), not just web pages. A scanned PDF there is a
  plain failure; it doesn't put the site on the do-not-use list.
- Attached files stay with the chat and are deleted with it. Exports list them; the new export part
  "Attached files' text and pictures" adds the documents' text (Markdown and JSON) and the pictures (JSON).

Version 0.8.2:

- Home hub: the address list shows your home-network address and leaves out VPN addresses (such as
  10.5.0.2) when there is a home one.
- On paired devices, the hub's "Ollama (this PC)" backend is shown as "Ollama (hub PC)".
- A site that cuts the secure connection instead of showing the page (a security filter turning away
  automated readers) now says so plainly and goes on the do-not-use list, like sites that refuse readers.

Version 0.8.1:

- An open page notices when Hearthvault behind it was updated and restarted (checked every minute and when
  you come back to the tab) and shows **Reload**, so an old page never talks to a new program. On a paired
  device it says the hub was updated.
- Paired devices show the hub's version under the sidebar, and the "update waiting" notice on them says it
  takes effect when the hub PC restarts Hearthvault.

Version 0.8.0: **the home hub**.

- **Settings → Home hub** (off by default): let your other computers use this PC's Hearthvault (its chats,
  memories, models and web search) in their browser. It shows the address to open (for example
  `http://192.168.1.20:8780`).
- **Pairing**: a device that opens the address sees only a pairing page. On the hub, **Add a device** shows
  a one-time code (10 minutes; five wrong tries cancel it); type it on the device with a name such as
  "Laptop". Paired devices are listed with their last address and use, and can be removed.
- Only devices on your home network (or a home VPN) are answered, other web sites and domain names can't
  use it, and paired devices can't change the hub, its backends or web search setup, or shut it down. They
  don't see Settings; the page says which hub they use, and the backend badge says *Hub PC*.
- Memories added or used from a paired device are about that device (its name is the computer's name).
- Not encrypted on the home network yet (see the roadmap).

Version 0.7.1:

- When Windows Smart App Control (or an organisation's app control) stops private search from starting,
  Settings explains it in plain words and what to do, instead of only showing the raw Windows error.

Version 0.7.0: **the household memory** (first stage of the home AI).

- **Memories screen** (sidebar): what your home AI knows about your household. Add, change (click a row),
  filter, sort and delete memories. Each one is about the household, one computer or one person, can be
  marked **Always use it**, and records which computer created and last changed it.
- **Chats use memories**: with **Memory: on** (new switch beside Web; on by default, also in Settings >
  Defaults), each question is sent with the memories that matter to it, plus every "always" one. Memories
  about another computer are only used when the question names it. Each answer shows **Used N
  memories**, and exports list them.
- **"Remember that..."**: ask a chat to remember something and the model suggests it as a memory on a card
  you can edit, then **Save memory** or **Skip**. Nothing is saved without you. **Remember...** under each
  of your messages saves something yourself.
- **Export and import**: export all memories (or the ones the filter shows) as JSON to import on another
  PC (no duplicates; a newer copy replaces an older one), or as readable Markdown to keep or to give to a
  public AI.

Version 0.6.0: **Local AI Chat is now Hearthvault**, the start of a home AI (see the roadmap).

- New name, repo (`leducjjr/hearthvault`) and site (hearthvault.org). Your chats and settings are
  unchanged.
- Updating: run the new installer command from the README. On Windows it stops the running copy,
  moves your chats from `...\Programs\Local AI Chat` (or wherever its shortcut pointed) to
  `...\Programs\Hearthvault`, removes the old program files and shortcuts, and starts Hearthvault. The
  Mac/Linux installer moves `~/Local AI Chat/data` to `~/Hearthvault/data` the same way.
- Settings files exported by Local AI Chat still import.

Version 0.5.2:

- Model suggestions in Settings → Models now show the model's name in every browser (some showed only
  the size and description).

Version 0.5.1:

- **Delete several chats at once**: on the Export screen (now "Export or delete chats"), tick the chats
  and click **Delete selected** twice. Only ticked chats you can see are deleted (a filter can't hide one
  that would go too), and the ticks are cleared each time the screen opens. A note by the buttons says so, and
  that deleting can't be undone (download first to keep a copy).

Version 0.5.0:

- **Start fresh** (button at the top of a chat): your next question is answered without the model
  reading the messages so far. Good for pinned "report" chats: ask about one place or topic, ask follow-up
  questions, then Start fresh before the next one. Answers come faster and the chat's prompt still
  applies. The earlier messages stay, folded under "Earlier messages", and in exports (marked "Fresh
  start"); **Include them again** undoes it and **Delete them** (click twice) removes them for good.
- Settings export no longer includes the default model: each PC picks its own models.

Version 0.4.4:

- Importing settings keeps sites that were blocked automatically as automatic, so they still come off
  the do-not-use list after 30 days on the new PC (they had become permanent).
- The reason for an automatic block no longer ends in two full stops.

Version 0.4.3:

- **Pickers list every choice**: clicking the Backend or Model box (and the other pickers) now lists
  all the choices, not just the one already in the box (the browser filtered by it). The current choice
  shows faintly while you look, and comes back if you leave without picking; Escape also puts it back.

Version 0.4.2:

- **Copy settings to another PC**: Settings → Your data → **Export settings** saves backends, trusted and
  do-not-use sites, prompts and defaults in one file; **Import settings** on the other PC adds them
  (same-named backends are updated, nothing is added twice). Chats, the outbound log and API keys are
  not included; the import says which backends need their key typed again.

Version 0.4.1:

- **Suggested models fit your PC**: Settings → Models reads your graphics card's memory and your RAM
  (NVIDIA through `nvidia-smi`, any make on Windows through the registry, Apple silicon's shared memory)
  and marks each suggestion with its size, what it's good at, and whether it **fits in graphics memory**
  (fast), runs **partly on the processor** (slower) or is **too big**, best fits first. Models already
  downloaded are marked. Nothing is sent anywhere to do this.

Version 0.4.0: models and comparing them.

- **Settings → Models**: see the models on an Ollama backend (parameters, quantization, size, date),
  **download** new ones by name (suggestions included, with a progress bar; it keeps going if you leave
  the page) and **delete** ones you no longer want (click twice). Downloads are listed under Outbound
  requests.
- **Export by date and time**: **From** and **To** on the Export screen (and a **Today** button) keep only
  the messages in that period; chats with nothing in it are skipped.
- **Models used**: the Export table has a Models used column, and exports list every model that
  answered in a chat (each answer already names its model), so you can switch a chat to a new model,
  ask the same question again and tell the answers apart.

Version 0.3.2:

- Markdown exports push the headings inside answers down three levels, so a model's own "# Title" no
  longer looks like the start of a new chat in the file's outline.

Version 0.3.1:

- **Bulk delete** in Settings: Trusted sites, Do-not-use sites and Outbound requests have tick boxes,
  **Select all shown** (respects the filter box), **Select none** and **Delete selected** (click twice).

Version 0.3.0: report chats, layout and export.

- **Fixed: a chat's own system prompt was ignored** by some models (Qwen among them), which only read the
  first of several system messages. Everything (prompt for all chats, the chat's prompt, the web
  instructions) now goes in one system message, and the chat's prompt is presented as standing
  instructions that take priority, so "report chats" work: put the reporting instructions in a chat's
  prompt and just ask "What's the forecast?".
- **Use as this chat's prompt** button under answers: puts the answer (or the first boxed block in it)
  into the chat's prompt for you to review and save.
- **Export screen** (sidebar, Export): pick chats, choose Markdown or JSON and what to include (the
  model's thinking, web activity, system prompts, speed, dates, stopped or failed replies), all included
  by default. Each chat's Export buttons use the same choices. Markdown now includes thinking (folded).
- **Resizable layout:** drag the edge of the chat list to resize it (double-click to reset), and **Wide
  view** in a chat uses the full window width, for wide tables. Both are remembered.
- **New chat copies the open chat's** backend, model, Web and Thinking settings (change this in
  Settings, Defaults for new chats).
- **Settings sections fold up**, with row counts, Collapse all / Expand all, links to each section, and
  long tables showing the first rows with "Show all".
- The same search asked twice in one answer is done once; after one request goes unanswered, the app
  doesn't ask again in that answer (no more three prompts waiting while you're away).
- Pages are requested the way an ordinary browser asks for them (and compressed pages are unpacked), so
  fewer sites refuse; sites put on the do-not-use list automatically come off it after 30 days.
- A "this PC or your network" refusal now says which address the site's name turned into (a VPN or ad
  blocker can make a public site look private).

Version 0.2.4: web search.

- **Do-not-use sites:** sites that block automated readers (no readable text, or a 401/403/429/451
  answer) go on this list automatically, and you can add them with **Never use <site>** on a page
  request or in Settings (add, edit, delete). Their pages are skipped without asking or sending, and
  their search results are left out, so the model stops trying them. A site is on the trusted list
  or the do-not-use list, never both: the latest choice wins.
- Outbound requests: long chat titles stay on one line (full title on hover).
- Search words that already contain quotes are no longer shown in doubled quotes.

- **System prompt for all chats** (Settings): sent first in every chat, before the chat's own prompt.
  A chat can leave it out (tick box in its System prompt panel, which also shows the shared prompt).
  Exports list both prompts. The old "Defaults: System prompt", which only copied text into new
  chats, is replaced: its text moves to the all-chats prompt and the copies in chats are removed, so
  nothing is sent twice.

- **Trusted sites:** click **Always allow example.com** on a page request, or add sites in Settings,
  Trusted sites (add, edit, delete). Pages from a trusted site and its subdomains are read without
  asking; searches still ask. A trusted page can't redirect to an untrusted site without asking. The
  outbound log marks pages read this way.
- Pages with no readable text (sites that need JavaScript or block automated readers, like some
  IMDb pages) now count as a failure with a clear reason, instead of "Read 0 characters".
- If the model asks for a page it already read (or tried) in the same answer, the earlier result is
  reused: no second request and no second prompt.

- **Web: on/off** per chat (off by default). The model can search the web and read pages, and every
  search and every page waits for your **Allow** or **Deny**; nothing is sent until you choose.
  Results and pages read are kept with the answer and listed in the Markdown export.
- **Private search that sets itself up:** Settings, Web search, **Set up private search** installs
  SearXNG on this PC (no Docker, no technical steps), starts it when a chat needs it, stops it with
  the program, and updates or removes it with one click. Your own SearXNG server is the other choice.
- **Outbound requests** table in Settings: every search, page and setup download, with its chat.
- **Thinking: off** per chat (and as a default) for faster answers from models that think first.
- Safety: pages on this PC or your network can't be read, web text is marked as untrusted data for
  the model, and a model without tool support answers without the web and says so.
- The Windows installer now makes sure Python is 3.10 or newer (needed by SearXNG).
- Updating is smoother: the installer stops the running copy, updates it and starts it again. If an
  older copy is still running after an update, the page shows a banner asking you to restart it,
  and a running copy always serves the page that matches it (no more "Unknown address"). The banner
  compares the files themselves, so it also appears for fixes that keep the same version number.
- Fixed: the private search status no longer ends in a stray "null".
- Fixed: private search didn't start on PCs without git (most Windows PCs). SearXNG asked git for its
  version number; Local AI Chat now writes that information for it.
- Private search: if SearXNG fails to start, Settings now shows the real error instead of a Python
  shutdown message, and its parent-watch no longer causes that shutdown message.
- Removed the "Wikipedia only" search choice (it only found Wikipedia articles). Anyone who had chosen
  it is moved to private search.
- Fixed: Set up, Start, Stop and Remove for private search were refused ("Request refused: it didn't
  come from this app's own page").

## v0.1.0

First version:

- Chat with any OpenAI-compatible backend (Ollama, LM Studio, llama.cpp server and others), with replies
  streaming in as they are written, Stop and Regenerate.
- Saved chats with a type-to-filter list, pinning, renaming, deleting and full-text search.
- A system prompt per chat, and defaults for new chats.
- Speed under each answer: tokens, tokens per second, time to the first word, and GPU use with Ollama.
- Thinking from reasoning models shown separately.
- Export a chat as Markdown or JSON; download all chats as one JSON file.
- Backends in Settings with presets, a Test button, optional API keys and a This PC / Your network /
  Internet badge.
- Runs on 127.0.0.1 only; the page can't contact other sites; other sites can't use the app.
- One-command installers for Windows and Mac/Linux.
- Fixed: when a backend has only one model, the Model box now shows the model it picked.
