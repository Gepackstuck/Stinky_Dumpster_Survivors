#!/bin/bash
# Запуск автопилота отдельной сессией (переживает закрытие терминала/сессии), с caffeinate и живым статусом.
cd "$(dirname "$0")/../.." || exit 1
rm -f tools/bot/STOP
RUN_DIR="${1:-tools/_bot_runs/train2_$(date +%Y%m%d_%H%M%S)}"
LOG="tools/_bot_runs/autopilot_$(date +%Y%m%d_%H%M%S).log"
mkdir -p tools/_bot_runs
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/autopilot.py "$RUN_DIR" > "$LOG" 2>&1 < /dev/null &
if ! pgrep -f "tools/bot/live.py" > /dev/null; then
  perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/live.py > /dev/null 2>&1 < /dev/null &
fi
WPID="$(cat tools/_bot_runs/watchdog.pid 2>/dev/null)"
if [ -z "$WPID" ] || ! ps -p "$WPID" -o command= 2>/dev/null | grep -q "watchdog.py"; then
  perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/watchdog.py "$RUN_DIR" > /dev/null 2>&1 < /dev/null &
fi
echo "автопилот запущен, лог: $LOG, живой статус: tools/bot/LIVE.md"
echo "панель http://127.0.0.1:8765 поднимет и откроет сам автопилот"
