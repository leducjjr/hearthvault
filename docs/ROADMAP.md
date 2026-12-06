# Roadmap

## Next up (owner's notes, 2026-12-06)

1. **Bug: the chat's own system prompt wasn't followed.** With the all-chats prompt on, Web on, and a long
   chat prompt (a 10-day weather chart template), qwen3.5:9b acted as if it never saw the chat prompt;
   pasting the same text as a message worked. Likely cause: `api_send` sends up to three separate
   `system` messages (all-chats prompt, chat prompt, `WEB_NOTE`), and some model templates (Ollama's
   Qwen template among them) only use the first system message. Fix: merge them into ONE system message
   (all-chats, then chat, then the web note, separated by blank lines); add a smoke-test check that only
   one system message is sent; ask the owner to retest with the weather template.

   **Why it matters (owner's intent): report chats.** The owner sets up dedicated chats for questions he
   asks often. The chat's own prompt holds the standing instructions: what to gather, how to report it,
   and context such as "the area" (Willis, TX). He then asks a short question in that chat, for example
   "What's the forecast?", "What entertainment is happening in the area?" or "What dangerous things
   happened in the area this past week?", and the chat prompt supplies the rest. The workflow for
   creating them: ask questions until the output is right, ask the home AI to write a prompt that
   recreates that output, and save it as the chat's prompt. So the chat prompt must reliably reach the
   model with every question, and it should outrank the all-chats prompt for format and scope.
   Ideas to consider once the fix is in: a "Save as this chat's prompt" button on an answer (for the
   prompt the AI wrote), the web note telling the model to follow the chat prompt's data-gathering
   steps, and a way to list or pin report chats.
2. **Resizable screen areas.** Wide tables in answers scroll sideways. Let the user drag to resize: the
   sidebar width (drag handle, remembered per browser), and a wider chat column (a "wide view" toggle or
   a drag handle on the message column, which is capped at about 860px today). Check that wide Markdown
   tables then fit without the horizontal scroll bar.
3. **Export a selection of chats, with a choice of what's included.** An Export screen with a chat table
   (sortable, type-to-filter, tick boxes, "select all") to export some or all chats in one file (Markdown or
   JSON). Options for what's included, **everything ticked by default**: the model's thinking, web
   activity (searches, pages read, results), system prompts, speed and token stats, timestamps, and
   stopped or failed replies. Users can untick what they don't want to share (thinking is the main one).
   The per-chat Export .md / .json buttons should use the same options (today Markdown leaves thinking out
   and JSON includes it). Remember the last choices.
4. **New chats keep the Web setting of the chat in focus.** The owner keeps forgetting to turn Web on in a
   new chat. When **New chat** is clicked while a chat is open, start the new chat with that chat's Web
   setting (and probably its backend, model and Thinking setting too); with no chat open, use the
   Defaults in Settings. Consider a Settings choice: "New chats copy the open chat's settings" vs "New
   chats use the defaults". (Today's workaround: Settings > Defaults for new chats > Web search: On.)
5. **Collapsible sections in Settings.** Settings is getting long (trusted sites, do-not-use sites and
   the outbound log grow every day). Make each section (Backends, Web search, Trusted sites, Do-not-use
   sites, Outbound requests, System prompt for all chats, Defaults, Your data, Privacy) collapsible,
   with a row count in its heading (for example "Trusted sites (9)"), remembered per browser. Long
   tables could also show the first 10 to 20 rows with "Show all". Consider a small table of contents
   or tabs at the top of Settings.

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
