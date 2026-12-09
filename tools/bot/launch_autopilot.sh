#!/bin/bash
# Запуск автопилота отдельной сессией (переживает закрытие терминала/сессии), с caffeinate и живым статусом.
cd "$(dirname "$0")/../.." || exit 1
rm -f tools/bot/STOP
LOG="tools/_bot_runs/autopilot_$(date +%Y%m%d_%H%M%S).log"
mkdir -p tools/_bot_runs
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/autopilot.py "$1" > "$LOG" 2>&1 < /dev/null &
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/live.py > /dev/null 2>&1 < /dev/null &
echo "автопилот запущен, лог: $LOG, живой статус: tools/bot/LIVE.md"

pgrep -f "tools/bot/dashboard.py" > /dev/null || perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' python3 -u tools/bot/dashboard.py > /dev/null 2>&1 < /dev/null &
echo "панель: http://127.0.0.1:8765"
