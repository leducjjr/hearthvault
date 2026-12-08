# Third-party notices

Hearthvault currently includes **no third-party code**. The Python program uses only the Python
standard library (covered by Python's own license), and the web page, including its Markdown
renderer, was written for this project.

**SearXNG** (AGPL-3.0, https://github.com/searxng/searxng) is not included in this repository. When you
click *Set up private search*, Hearthvault downloads it from GitHub, and its Python dependencies from
pypi.org, into `data/searxng` on your PC and runs it there, unchanged, as a separate program. Local AI
Chat only talks to it through its JSON search address.

**Atkinson Hyperlegible** (SIL Open Font License 1.1, Braille Institute of America) is used by the
project website only (`docs/fonts`, license in `docs/fonts/OFL.txt`), served from the same site so the
website loads nothing from other sites. The app itself uses the computer's own fonts.

If a library is added later (copied into the repo so the page still loads nothing from the
internet), its name, version, source and license go here, and its license file goes next to it.
