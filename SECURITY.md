# Security policy

Local AI Chat runs only on your own computer. It listens on `127.0.0.1`, so other devices on your
network can't reach it, and it refuses requests that come from other web sites' pages (it checks the
`Host` and `Origin` headers and only accepts JSON). The page has a Content-Security-Policy that lets
it talk only to the app itself, so it loads no outside fonts, scripts, pictures or analytics.

Your messages go only to the backend you choose for each chat. API keys for backends are stored in
plain text in `data/chats.db` on your PC (protect the folder as you would any private file) and are
never sent to the page.

## Reporting a problem

Please report security problems **privately**, not in a public issue:
[Report a vulnerability](https://github.com/leducjjr/local-ai-chat/security/advisories/new).
Describe the problem with made-up chats; never include real conversations or API keys.

## Supported versions

Only the latest version on `main` is supported. Running the installer again updates it.
