# Roadmap

## Planned

1. **Web search and page reading (v2).** Read-only tools the model can ask to use. Each request shows
   the exact address and waits for your approval; a per-chat switch, off by default; a log of every
   outbound request. Optional private search through a self-hosted SearXNG.
2. **Memory database (v3).** Facts and notes in SQLite on your PC, reviewed and approved by you,
   recalled into chats by meaning (a small local embedding model through Ollama). Export and import
   as Markdown so notes can move between this app and other assistants.
3. **Side-by-side comparison.** One prompt sent to two or more models (or backends) at once, with
   their speed and answers next to each other.

## Ideas

- Attach documents (text, PDF, code) for the model to read.
- Download and remove Ollama models from Settings.
- Import chats from a JSON export (to move chats between PCs).
- Per-chat context length and temperature (Ollama's native API).

## Done

- v0.1.0: chat, saved chats, search, export, backends, speed and GPU stats.
