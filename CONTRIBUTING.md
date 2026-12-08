# Getting help and contributing

- **Questions and setup help:** [Discussions](https://github.com/leducjjr/hearthvault/discussions)
  (the Q&A category). The **Help** page and the **Ask Hearthvault** chat inside the app answer many questions.
- **Prompts that work well:** share them in the
  [Prompts](https://github.com/leducjjr/hearthvault/discussions/categories/prompts) category, with the model you used.
- **Models and hardware:** what runs well on which graphics card, in
  [Models and hardware](https://github.com/leducjjr/hearthvault/discussions/categories/models-and-hardware).
- **Something broken:** open a [bug report](https://github.com/leducjjr/hearthvault/issues/new/choose).
- **Ideas:** open a [feature idea](https://github.com/leducjjr/hearthvault/issues/new/choose).
- **Security problems:** report them [privately](https://github.com/leducjjr/hearthvault/security/advisories/new).

## Keep private data out

Everything in Issues and Discussions is public. Chats, memories and exports can hold private details
about you and the people you know: names, addresses, codes, health and money matters. Don't post
screenshots of real chats or paste exports. Use made-up examples; the demo data in
`tests/make_screenshots.py` shows the idea.

## Changing the code

- `hearthvault.py` uses only Python's standard library (3.9+); the page is plain HTML, CSS and
  JavaScript in `web/`, with no build step and no libraries.
- Run `python tests/smoke_test.py` before sending a pull request, and add a check for what you changed.
- [`CLAUDE.md`](CLAUDE.md) describes the architecture and the rules the project follows.

By contributing, you agree that your contribution is licensed under the [MIT license](LICENSE).
