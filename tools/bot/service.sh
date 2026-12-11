#!/bin/bash
# Службы обучения (launchd): панель, автопилот и живой статус живут сами, поднимаются после падения и при входе.
# tools/bot/service.sh install [папка обучения]   - поставить службы
# tools/bot/service.sh remove                     - снять службы
# tools/bot/service.sh status                     - показать состояние
set -u
cd "$(dirname "$0")/../.." || exit 1
ROOT="$(pwd)"
PY="$(command -v python3)"
LA="$HOME/Library/LaunchAgents"
RUNS="$ROOT/tools/_bot_runs"
RUN_DIR="${2:-$(ls -dt tools/_bot_runs/train2_2* 2>/dev/null | head -1)}"
UID_N="$(id -u)"

plist() {  # $1 label, $2 keepalive(true|failed), $3 лог, дальше - программа с аргументами
  local label="$1" keep="$2" log="$3"; shift 3
  local args=""
  for a in "$@"; do args="$args<string>$a</string>"; done
  local kalive
  if [ "$keep" = "true" ]; then kalive="<true/>"; else kalive="<dict><key>SuccessfulExit</key><false/></dict>"; fi
  cat > "$LA/$label.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key><array>$args</array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>EnvironmentVariables</key><dict><key>PYTHONUNBUFFERED</key><string>1</string><key>BOT_JOBS</key><string>${BOT_JOBS:-10}</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key>$kalive
  <key>ThrottleInterval</key><integer>30</integer>
  <key>StandardOutPath</key><string>$log</string>
  <key>StandardErrorPath</key><string>$log</string>
</dict></plist>
EOF
}

load() {  # $1 label
  launchctl bootout "gui/$UID_N/$1" > /dev/null 2>&1
  launchctl bootstrap "gui/$UID_N" "$LA/$1.plist" > /dev/null 2>&1 || launchctl load -w "$LA/$1.plist"
}

case "${1:-status}" in
  install)
    mkdir -p "$LA" "$RUNS"
    if [ -z "$RUN_DIR" ]; then echo "нет папки обучения: укажи tools/bot/service.sh install tools/_bot_runs/train2_..."; exit 1; fi
    pkill -f "tools/bot/dashboard.py" 2>/dev/null
    pkill -f "tools/bot/autopilot.py" 2>/dev/null
    pkill -f "tools/bot/train3.py" 2>/dev/null
    pkill -f "tools/bot/live.py" 2>/dev/null
    pkill -f "tools/bot/watchdog.py" 2>/dev/null
    plist com.pomoyka.botpanel true "$RUNS/dashboard.log" "$PY" -u "$ROOT/tools/bot/dashboard.py"
    plist com.pomoyka.bottrain failed "$RUNS/autopilot_agent.log" "$PY" -u "$ROOT/tools/bot/autopilot.py" "$RUN_DIR"
    plist com.pomoyka.botlive true "$RUNS/live.log" "$PY" -u "$ROOT/tools/bot/live.py"
    plist com.pomoyka.botwatch true "$RUNS/stall.log" "$PY" -u "$ROOT/tools/bot/stallcheck.py"
    cat > "$LA/com.pomoyka.botawake.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.pomoyka.botawake</string>
  <key>ProgramArguments</key><array><string>/usr/bin/caffeinate</string><string>-i</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>/dev/null</string>
  <key>StandardErrorPath</key><string>/dev/null</string>
</dict></plist>
PL
    for l in com.pomoyka.botpanel com.pomoyka.bottrain com.pomoyka.botlive com.pomoyka.botwatch com.pomoyka.botawake; do load "$l"; done
    echo "службы установлены: панель http://127.0.0.1:8765, обучение $RUN_DIR"
    ;;
  remove)
    for l in com.pomoyka.botpanel com.pomoyka.bottrain com.pomoyka.botcombat com.pomoyka.bottactics com.pomoyka.botlive com.pomoyka.botwatch com.pomoyka.botawake; do
      launchctl bootout "gui/$UID_N/$l" > /dev/null 2>&1 || launchctl unload -w "$LA/$l.plist" > /dev/null 2>&1
      rm -f "$LA/$l.plist"
    done
    echo "службы удалены"
    ;;
  *)
    for l in com.pomoyka.botpanel com.pomoyka.bottrain com.pomoyka.botcombat com.pomoyka.bottactics com.pomoyka.botlive com.pomoyka.botwatch com.pomoyka.botawake; do
      echo "== $l"
      launchctl print "gui/$UID_N/$l" 2>/dev/null | grep -E "state|pid" | head -3 || echo "   не установлена"
    done
    ;;
esac
