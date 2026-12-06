# Roadmap

## Planned

0. **Think on/off per chat.** For models that can reason, a switch to skip the thinking step so quick
   questions are answered in seconds (Ollama's native chat API has a `think` option). Small; can ship
   before or with v2.
1. **Web search and page reading (v2).** Read-only tools the model can ask to use. Each request shows
   the exact address and waits for your approval; a per-chat switch, off by default; a log of every
   outbound request. Optional private search through a self-hosted SearXNG.
2. **Memory database (v3).** Facts and notes reviewed and approved by you, recalled into chats by
   meaning (a small local embedding model through Ollama). Export and import as Markdown so notes
   can move between this app and other assistants. Owner's requirements:
   - **Shared across PCs through a OneDrive folder.** To keep that safe, no two PCs ever write the
     same file: each PC appends to its own log (for example `memories/<machine>.jsonl`), and every PC
     reads all the logs into a local index (not in OneDrive). Edits and deletions are new log entries
     that refer to a memory's id; the newest one wins.
   - **Every memory records the machine that created it** (and the one that last changed it).
   - **Scope: general or machine-specific.** General memories (for example, the vehicles the owner
     owns) apply everywhere. Machine-specific ones (a PC's CPU, memory, GPU, disks) apply to the
     machine they describe; other PCs see them only when asked about that machine. The app can
     offer to record a machine's own hardware as machine-specific memories.
3. **Side-by-side comparison.** One prompt sent to two or more models (or backends) at once, with
   their speed and answers next to each other.

## Ideas

- Attach documents (text, PDF, code) for the model to read.
- Download and remove Ollama models from Settings.
- Import chats from a JSON export (to move chats between PCs).
- Per-chat context length and temperature (Ollama's native API).

## Done

- v0.1.0: chat, saved chats, search, export, backends, speed and GPU stats.
