#!/bin/sh
# Runs a hivemind script with whatever Python 3 this machine has.
# Windows often has `python` or `py` but no `python3`, and sometimes a
# `python3` that only opens the Microsoft Store. So each candidate is
# actually run before it is trusted.
#
#   sh scripts/py.sh gate.py
dir=${0%/*}
script="$dir/$1"
shift
for p in python3 python py; do
  if "$p" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
    exec "$p" "$script" "$@"
  fi
done
echo "Project Hivemind needs Python 3.8 or newer. Install it from https://www.python.org/downloads/ (Windows: tick 'Add python.exe to PATH'), then restart Claude Code." >&2
exit 127
