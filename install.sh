#!/bin/sh
# SPDX-License-Identifier: MIT  (see LICENSE)
# Installs or updates Local AI Chat on Mac or Linux:
#     curl -fsSL https://raw.githubusercontent.com/leducjjr/local-ai-chat/main/install.sh | sh
# Your chats (in the data folder) are never changed. To remove it, delete the folder.
# For tests: LOCAL_AI_CHAT_RAW (a URL or a local folder to copy from), LOCAL_AI_CHAT_DIR (install folder).
set -e
RAW="${LOCAL_AI_CHAT_RAW:-https://raw.githubusercontent.com/leducjjr/local-ai-chat/main}"
DIR="${LOCAL_AI_CHAT_DIR:-$HOME/Local AI Chat}"
FILES="local_ai_chat.py local_ai_chat.sh LICENSE web/index.html web/app.js web/style.css web/logo.svg"

echo "Local AI Chat installer"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3.9 or newer is needed. Install it (https://www.python.org/downloads/) and run this again."
  exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || {
  echo "Python 3.9 or newer is needed (found $(python3 --version))."; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || \
  echo "Note: private web search (SearXNG) needs Python 3.10 or newer; Wikipedia search works without it."
command -v ollama >/dev/null 2>&1 && echo "Ollama is installed." || \
  echo "Ollama isn't installed. Get it from https://ollama.com, or use LM Studio or another backend."

mkdir -p "$DIR/web"
for f in $FILES; do
  case "$RAW" in
    http*) curl -fsSL "$RAW/$f" -o "$DIR/$f" ;;
    *)     cp "$RAW/$f" "$DIR/$f" ;;
  esac
done
chmod +x "$DIR/local_ai_chat.sh"
echo "Installed in $DIR"
echo "Start it with:  \"$DIR/local_ai_chat.sh\"   (opens http://127.0.0.1:8765)"
