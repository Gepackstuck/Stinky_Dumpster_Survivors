#!/bin/bash
# Запуск обучения/фермы так, чтобы процесс пережил закрытие терминала и сессии: новая сессия (setsid через perl), caffeinate против сна.
# Продолжение прерванного: tools/bot/launch.sh tools/bot/train2.py --resume_dir tools/_bot_runs/train2_...  --gens 12 ...
cd "$(dirname "$0")/../.." || exit 1
LOG="tools/_bot_runs/launch_$(date +%Y%m%d_%H%M%S).log"
mkdir -p tools/_bot_runs
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u "$@" > "$LOG" 2>&1 < /dev/null &
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' caffeinate -i python3 -u tools/bot/live.py > /dev/null 2>&1 < /dev/null &
echo "запущено, лог: $LOG, живой статус: tools/bot/LIVE.md"
