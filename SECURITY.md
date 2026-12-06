# Security policy

Local AI Chat runs only on your own computer. It listens on `127.0.0.1`, so other devices on your
network can't reach it, and it refuses requests that come from other web sites' pages (it checks the
`Host` and `Origin` headers and only accepts JSON). The page has a Content-Security-Policy that lets
it talk only to the app itself, so it loads no outside fonts, scripts, pictures or analytics.

Your messages go only to the backend you choose for each chat. API keys for backends are stored in
plain text in `data/chats.db` on your PC (protect the folder as you would any private file) and are
never sent to the page.

## Web search

Web search is off unless you turn it on for a chat, and every search and page read waits for your
approval. Pages on this PC or your own network (127.x, 10.x, 192.168.x and similar) can't be read, even
after redirects, so a web page can't steer the model to your router or other devices. Page text is
sent to the model marked as untrusted data, but small models can still be misled by what they read:
check the sources listed with an answer. The private SearXNG that Local AI Chat can install listens
on `127.0.0.1` only, has its own secret key, and stops when Local AI Chat stops. Every outbound request
is listed in Settings.

Trusted sites, which you add yourself, are the one exception to asking: their pages are read without
a prompt (never searches). A trusted page can't redirect to another site without asking, and local
addresses and very broad names (like co.uk) can't be trusted. A model could still put words from your
chat into an address on a trusted site, so trust only sites you'd visit yourself.

## Reporting a problem

Please report security problems **privately**, not in a public issue:
[Report a vulnerability](https://github.com/leducjjr/local-ai-chat/security/advisories/new).
Describe the problem with made-up chats; never include real conversations or API keys.

## Supported versions

Only the latest version on `main` is supported. Running the installer again updates it.
