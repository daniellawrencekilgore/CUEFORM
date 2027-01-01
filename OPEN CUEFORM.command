#!/bin/bash
set -eu
cd -- "$(dirname -- "$0")"
if [ ! -x Runtime/bin/python ]; then
  if ! command -v python3 >/dev/null; then
    echo "Install 64-bit Python 3.11 or newer from https://www.python.org/downloads/ first." >&2
    exit 1
  fi
  echo "Setting up CUEFORM in this folder. The first launch needs internet access."
  python3 -B Install.py
fi
# Finder sessions may lack the login shell's Homebrew and CLI paths.
export PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
export PYTHONUTF8=1
echo "Opening CUEFORM. Keep this window open while you mix. Press Control-C to stop."
if [[ -f Runtime/cueform-arch ]]; then
  cpu=$(<Runtime/cueform-arch)
  case "$cpu" in
    arm64|x86_64) exec /usr/bin/arch "-$cpu" "$PWD/Runtime/bin/python" -B "$PWD/Engine/qstudio.py" ;;
    *) echo "Invalid runtime architecture. Run python3 Install.py again." >&2; exit 1 ;;
  esac
fi
# Existing source installations without an architecture marker.
exec "$PWD/Runtime/bin/python" -B "$PWD/Engine/qstudio.py"
