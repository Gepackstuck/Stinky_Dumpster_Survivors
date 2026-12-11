#!/bin/zsh
set -eu
cd -- "$(dirname -- "$0")"
exec python3 -B tools/bot/play_learning.py "$@"
