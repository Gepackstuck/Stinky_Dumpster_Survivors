#!/bin/bash
# Перезапуск базовой фермы баланса на новом балансе (рывки/урон), затем запуск новой эпохи обучения.
set -u
cd /Users/zhuchkov_n/Documents/StinkyDumpsterSurvivors || exit 1
LABEL="com.pomoyka.bottrain"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
UID_N="$(id -u)"
LOG="tools/_bot_runs/balance_restart.log"
echo "[$(date '+%H:%M:%S')] стоп обучения и старого цикла баланса" >> "$LOG"
launchctl bootout "gui/$UID_N/$LABEL" > /dev/null 2>&1
pkill -f "tools/bot/autopilot.py" 2>/dev/null
pkill -f "tools/bot/train3.py" 2>/dev/null
pkill -f "tools/bot/balance_loop.py" 2>/dev/null
pkill -f "tools/bot/farm.py" 2>/dev/null
pkill -f "tools/bot/surrogate.py" 2>/dev/null
sleep 3
echo "[$(date '+%H:%M:%S')] чистый цикл баланса на новом балансе (циклов 1, по 12 забегов на героя)" >> "$LOG"
python3 -u tools/bot/balance_loop.py --cycles 1 --per_hero 12 --jobs 12 --force --tag restart1 >> "$LOG" 2>&1
echo "[$(date '+%H:%M:%S')] цикл баланса закончил, готовлю новую эпоху" >> "$LOG"
mkdir -p tools/_bot_runs/train2_20261209_204501_e1
launchctl bootstrap "gui/$UID_N" "$PLIST" > /dev/null 2>&1
echo "[$(date '+%H:%M:%S')] служба обучения запущена заново" >> "$LOG"
