#!/bin/sh
# Starts Local AI Chat and opens it in your browser (Mac and Linux). Ctrl+C stops it.
cd "$(dirname "$0")" || exit 1
exec python3 local_ai_chat.py "$@"
