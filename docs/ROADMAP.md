# Roadmap

## Planned

1. **Memory database (v3).** Facts and notes reviewed and approved by you, recalled into chats by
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
2. **Side-by-side comparison.** One prompt sent to two or more models (or backends) at once, with
   their speed and answers next to each other.

## Ideas

- Download and remove Ollama models from Settings (asked for; a good next small feature).
- Read PDFs found on the web, not just web pages.
- Attach documents (text, PDF, code) for the model to read.
- Import chats from a JSON export (to move chats between PCs).
- Per-chat context length and temperature.

## Done

- v0.2.1: web search with per-request approval (self-installing private SearXNG, or your
  own SearXNG), outbound request log, Thinking on/off per chat.
- v0.2.2: trusted sites (pages read without asking), clearer empty-page failures, no repeated reads.
- v0.2.3: system prompt for all chats. v0.2.4: do-not-use sites (automatic and manual).
- v0.1.0: chat, saved chats, search, export, backends, speed and GPU stats.
