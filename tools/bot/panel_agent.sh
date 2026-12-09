#!/bin/bash
# Панель ботов как служба пользователя (launchd): стартует при входе и поднимается сама, если упала.
# tools/bot/panel_agent.sh install   - поставить службу
# tools/bot/panel_agent.sh remove    - снять службу
# tools/bot/panel_agent.sh status    - показать состояние
set -u
cd "$(dirname "$0")/../.." || exit 1
ROOT="$(pwd)"
LABEL="com.pomoyka.botpanel"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PY="$(command -v python3)"
LOG="$ROOT/tools/_bot_runs/dashboard.log"

case "${1:-status}" in
  install)
    mkdir -p "$HOME/Library/LaunchAgents" "$ROOT/tools/_bot_runs"
    pkill -f "tools/bot/dashboard.py" 2>/dev/null
    cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>-u</string><string>$ROOT/tools/bot/dashboard.py</string></array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
  <key>EnvironmentVariables</key><dict><key>PYTHONUNBUFFERED</key><string>1</string></dict>
</dict></plist>
EOF
    launchctl bootout "gui/$(id -u)/$LABEL" > /dev/null 2>&1
    launchctl bootstrap "gui/$(id -u)" "$PLIST" > /dev/null 2>&1 || launchctl load -w "$PLIST"
    echo "панель как служба установлена: $PLIST (лог $LOG)"
    ;;
  remove)
    launchctl bootout "gui/$(id -u)/$LABEL" > /dev/null 2>&1 || launchctl unload -w "$PLIST" > /dev/null 2>&1
    rm -f "$PLIST"
    echo "служба панели удалена"
    ;;
  *)
    launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null | grep -E "state|pid|path" | head -6 || echo "служба не установлена"
    ;;
esac
