#!/bin/bash
set -eu
cd -- "$(dirname -- "$0")"
if [ ! -x Runtime/bin/python ]; then
  echo "Run python3 Install.py from the extracted CUEFORM folder first." >&2
  exit 1
fi
# Finder sessions may lack the login shell's Homebrew and CLI paths.
export PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
export PYTHONUTF8=1
echo "Opening CUEFORM. Keep this window open while you mix. Press Control-C to stop."
exec "$PWD/Runtime/bin/python" -B "$PWD/Engine/qstudio.py"
