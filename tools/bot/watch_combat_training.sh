#!/bin/zsh
set -u
cd "$(dirname -- "$0")/../.."
while true; do
  if [[ -f tools/bot/STOP ]]; then
    exit 0
  fi
  /opt/homebrew/bin/python3 -B tools/bot/train3.py \
    --resume_dir tools/_bot_runs/train3_20261211_combat2 \
    --gens 0 --until_converged --min_run_gens 3 \
    --pop 12 --jobs 10 --bench_every 1000000 --probe_every 1000000
  code=$?
  if [[ -f tools/bot/STOP ]]; then
    exit 0
  fi
  echo "[watch] train3 exited code=$code, restart in 30s $(date)"
  sleep 30
done
