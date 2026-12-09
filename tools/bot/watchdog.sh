#!/bin/bash
# Сторож обучения: раз в 30 с проверяет, живы ли автопилот, живой статус и панель, и поднимает упавшее.
# Останавливается вместе с обучением по файлу tools/bot/STOP.
cd "$(dirname "$0")/../.." || exit 1
RUN_DIR="${1:-tools/_bot_runs/train2_$(date +%Y%m%d_%H%M%S)}"
LOG="tools/_bot_runs/watchdog.log"
mkdir -p tools/_bot_runs
echo "[$(date '+%H:%M:%S')] сторож следит за $RUN_DIR" >> "$LOG"
while :; do
  if [ -f tools/bot/STOP ]; then
    echo "[$(date '+%H:%M:%S')] STOP, сторож выходит" >> "$LOG"
    exit 0
  fi
  if ! pgrep -f "tools/bot/autopilot.py" > /dev/null; then
    echo "[$(date '+%H:%M:%S')] автопилот упал, поднимаю" >> "$LOG"
    tools/bot/launch_autopilot.sh "$RUN_DIR" >> "$LOG" 2>&1
  fi
  if ! pgrep -f "tools/bot/live.py" > /dev/null; then
    echo "[$(date '+%H:%M:%S')] живой статус упал, поднимаю" >> "$LOG"
    perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/live.py > /dev/null 2>&1 < /dev/null &
  fi
  sleep 30
done
