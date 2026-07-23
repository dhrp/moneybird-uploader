#!/bin/bash
# moneybird-upload - Automator Folder Action
#
# Setup on your Mac (one time):
#   1. Run macos/install.sh first; it installs the moneybird-upload command
#      with pipx and puts your API credentials in ~/.config/moneybird-upload/.
#   2. Open Automator -> New Document -> choose "Folder Action".
#   3. At the top, next to "Folder Action receives files and folders added
#      to:", choose the folder you save invoices to.
#   4. In the library on the left, find the action "Run Shell Script" and
#      drag it into the workflow.
#   5. In that action, set "Pass input:" to "as arguments".
#   6. Replace the example text with the full contents of this file.
#   7. Save (Cmd-S), e.g. as "Upload invoices to Moneybird".
#
# From then on, every file you add to that folder is uploaded to your
# Moneybird inbox automatically, and a notification shows the result.
# The log file is ~/.config/moneybird-upload/upload.log.

UPLOAD_BIN="$HOME/.local/bin/moneybird-upload"
CONFIG_DIR="$HOME/.config/moneybird-upload"
LOG="$CONFIG_DIR/upload.log"

# After a successful upload, move the file into an "Uploaded" subfolder
# inside the watched folder. Set to false to leave files in place.
MOVE_UPLOADED=true

mkdir -p "$CONFIG_DIR"

notify() {
  osascript -e 'on run argv' \
            -e 'display notification (item 1 of argv) with title "Moneybird upload"' \
            -e 'end run' -- "$1"
}

if [ ! -x "$UPLOAD_BIN" ]; then
  notify "moneybird-upload is not installed - run install.sh first"
  exit 1
fi

for f in "$@"; do
  [ -f "$f" ] || continue

  # Wait until the file is fully written (max ~30 s): folder actions can
  # fire while a file is still being copied or downloaded.
  last=-1
  i=0
  while [ "$i" -lt 30 ]; do
    size=$(stat -f%z "$f" 2>/dev/null) || break
    if [ "$size" = "$last" ]; then
      break
    fi
    last=$size
    i=$((i + 1))
    sleep 1
  done

  echo "$(date '+%Y-%m-%d %H:%M:%S') uploading: $f" >>"$LOG"
  if "$UPLOAD_BIN" "$f" >>"$LOG" 2>&1; then
    notify "$(basename "$f") is uploaded to Moneybird"
    if [ "$MOVE_UPLOADED" = true ]; then
      dest_dir="$(dirname "$f")/Uploaded"
      mkdir -p "$dest_dir"
      dest="$dest_dir/$(basename "$f")"
      if [ -e "$dest" ]; then
        dest="$dest_dir/$(date '+%Y%m%d-%H%M%S')-$(basename "$f")"
      fi
      mv "$f" "$dest"
      echo "$(date '+%Y-%m-%d %H:%M:%S') moved to: $dest" >>"$LOG"
    fi
  else
    notify "Upload FAILED: $(basename "$f") - see upload.log"
  fi
done
