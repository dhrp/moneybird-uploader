#!/bin/bash
# Installs moneybird-upload on this Mac using pipx.
#
# Copy the whole project folder (with pyproject.toml, src/, macos/ and .env)
# to your Mac, then run: macos/install.sh
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG_DIR="$HOME/.config/moneybird-upload"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. Install the Xcode Command Line Tools first:"
  echo "  xcode-select --install"
  exit 1
fi

# pipx installs Python command-line tools into isolated environments.
if command -v pipx >/dev/null 2>&1; then
  PIPX="pipx"
elif command -v brew >/dev/null 2>&1; then
  echo "Installing pipx via Homebrew..."
  brew install pipx
  PIPX="pipx"
else
  echo "Installing pipx via pip..."
  python3 -m pip install --user pipx
  PIPX="python3 -m pipx"
fi

$PIPX ensurepath >/dev/null 2>&1 || true

echo "Installing moneybird-upload from $PROJECT_DIR ..."
$PIPX install --force "$PROJECT_DIR"

mkdir -p "$CONFIG_DIR"
if [ ! -f "$CONFIG_DIR/.env" ]; then
  if [ -f "$PROJECT_DIR/.env" ]; then
    cp "$PROJECT_DIR/.env" "$CONFIG_DIR/.env"
  else
    echo "Warning: no .env found. Create $CONFIG_DIR/.env with:"
    echo "  MONEYBIRD_ACCESS_TOKEN=..."
    echo "  MONEYBIRD_ADMINISTRATION_ID=..."
  fi
fi
chmod 600 "$CONFIG_DIR/.env" 2>/dev/null || true

BIN="${PIPX_BIN_DIR:-$HOME/.local/bin}/moneybird-upload"
"$BIN" --help >/dev/null

echo
echo "Installed: $BIN"
echo "Config:    $CONFIG_DIR/.env"
echo "Next: create the Automator Folder Action. See the comments at the"
echo "top of macos/folder-action.sh for step-by-step instructions."
