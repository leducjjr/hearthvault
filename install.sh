#!/bin/sh
# SPDX-License-Identifier: MIT  (see LICENSE)
# Installs or updates Hearthvault on Mac or Linux:
#     curl -fsSL https://raw.githubusercontent.com/leducjjr/hearthvault/main/install.sh | sh
# Your chats (in the data folder) are never changed. To remove it, delete the folder.
# For tests: HEARTHVAULT_RAW (a URL or a local folder to copy from), HEARTHVAULT_DIR (install folder).
set -e
RAW="${HEARTHVAULT_RAW:-https://raw.githubusercontent.com/leducjjr/hearthvault/main}"
DIR="${HEARTHVAULT_DIR:-$HOME/Hearthvault}"
OLD="${HEARTHVAULT_OLD_DIR:-$HOME/Local AI Chat}"   # where it was installed before the rename (0.6.0)
FILES="hearthvault.py hearthvault.sh LICENSE web/index.html web/app.js web/style.css web/logo.svg README.md CHANGELOG.md docs/ROADMAP.md"

echo "Hearthvault installer"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3.9 or newer is needed. Install it (https://www.python.org/downloads/) and run this again."
  exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || {
  echo "Python 3.9 or newer is needed (found $(python3 --version))."; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || \
  echo "Note: private web search (SearXNG) needs Python 3.10 or newer; chat works without it."
command -v ollama >/dev/null 2>&1 && echo "Ollama is installed." || \
  echo "Ollama isn't installed. Get it from https://ollama.com, or use LM Studio or another backend."

mkdir -p "$DIR/web" "$DIR/docs"
# Moving from Local AI Chat (the old name): bring the chats across and remove the old program files.
if [ -f "$OLD/local_ai_chat.py" ] && [ "$OLD" != "$DIR" ]; then
  if pgrep -f local_ai_chat.py >/dev/null 2>&1; then
    echo "Local AI Chat is still running. Stop it (Ctrl+C in its window) and run this installer again."
    exit 1
  fi
  if [ -d "$OLD/data" ] && [ ! -e "$DIR/data" ]; then
    mv "$OLD/data" "$DIR/data" && echo "Moved your chats from $OLD/data to $DIR/data"
  elif [ -d "$OLD/data" ]; then
    echo "Both $OLD/data and $DIR/data exist, so nothing was moved. Your old chats are still in $OLD/data."
  fi
  for f in local_ai_chat.py local_ai_chat.sh LICENSE web/index.html web/app.js web/style.css web/logo.svg; do
    rm -f "$OLD/$f"
  done
  rmdir "$OLD/web" "$OLD" 2>/dev/null || true
  echo "Removed the old Local AI Chat program files."
fi
for f in $FILES; do
  case "$RAW" in
    http*) curl -fsSL "$RAW/$f" -o "$DIR/$f" ;;
    *)     cp "$RAW/$f" "$DIR/$f" ;;
  esac
done
chmod +x "$DIR/hearthvault.sh"
echo "Installed in $DIR"
echo "Start it with:  \"$DIR/hearthvault.sh\"   (opens http://127.0.0.1:8765)"
