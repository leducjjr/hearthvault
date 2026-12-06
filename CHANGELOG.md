# Changelog

User-visible changes. Newest first.

## Unreleased

First version (planned as v0.1.0):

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
