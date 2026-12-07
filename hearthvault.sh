#!/bin/sh
# Starts Hearthvault and opens it in your browser (Mac and Linux). Ctrl+C stops it.
cd "$(dirname "$0")" || exit 1
exec python3 hearthvault.py "$@"
