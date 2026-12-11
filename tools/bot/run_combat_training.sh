#!/bin/zsh
set -eu
cd "$(dirname -- "$0")/../.."
if [[ -f tools/bot/STOP ]]; then
  exit 0
fi
exec /opt/homebrew/bin/python3 -B tools/bot/train3.py \
  --resume_dir tools/_bot_runs/train3_20261211_combat1 \
  --gens 0 --until_converged --min_run_gens 3 \
  --pop 12 --jobs 10 --bench_every 1000000 --probe_every 1000000
