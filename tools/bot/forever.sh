#!/bin/bash
# Обучение без остановки: ждёт, пока закончится текущий train2.py, потом продолжает ту же папку без лимита поколений
# и перезапускает обучение, если оно упало. Остановить: touch tools/bot/STOP (закончит текущее поколение и выйдет).
# Запуск: tools/bot/forever.sh tools/_bot_runs/train2_...  (или через perl setsid, как в launch.sh)
cd "$(dirname "$0")/../.." || exit 1
RUN_DIR="$1"
while pgrep -f "tools/bot/train2.py" > /dev/null; do sleep 60; done
while true; do
  python3 -u tools/bot/train2.py --gens 0 --resume_dir "$RUN_DIR" --pop 10 --runs 12 --jobs 11 --resume >> "tools/_bot_runs/forever_$(basename "$RUN_DIR").log" 2>&1
  if [ -f tools/bot/STOP ]; then break; fi
  sleep 30
done
