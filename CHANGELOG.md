# Changelog

User-visible changes. Newest first.

## Unreleased

Version 0.2.1: web search.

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
