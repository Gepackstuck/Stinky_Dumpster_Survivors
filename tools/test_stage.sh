#!/bin/bash
stage="$1"
full="$2"
if [ -z "$stage" ]; then
  echo "Использование: tools/test_stage.sh <этап: y4|...> [--full]" >&2
  exit 1
fi
cd "${0%/*}/.." || exit 1
GODOT="$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"
PY=tools/_venv/py/bin/python
fail=0
total=0

check() {
  total=$((total + 1))
  if [ "$2" = "0" ]; then
    echo "ПРОШЛО  $1"
  else
    echo "НЕ ПРОШЛО  $1"
    [ -n "$3" ] && echo "$3" | head -5 | sed 's/^/    /'
    fail=$((fail + 1))
  fi
}

run_smoke() {
  log="/tmp/test_stage_$1.log"
  : > "$log"
  "$GODOT" --screen 0 --audio-driver Dummy "res://tools/smoke/$1.tscn" > "$log" 2>&1 &
  gpid=$!
  waited=0
  while kill -0 "$gpid" 2>/dev/null && ! grep -q "$2" "$log" && [ "$waited" -lt 240 ]; do
    sleep 2
    waited=$((waited + 2))
  done
  sleep 1
  kill "$gpid" 2>/dev/null
  wait "$gpid" 2>/dev/null
  grep -q "$2" "$log"
  ok=$?
  errs="$(grep -E "ERROR|SCRIPT ERROR|Parse Error" "$log" | grep -v "still in use")"
  [ -n "$errs" ] && ok=1
  check "смоук $1 ($2)" "$ok" "$errs"
}

allow="docs/plans/Y${stage#y}_allowed.txt"
if [ -f "$allow" ]; then
  out="$(tools/check_stage.sh "$allow" 2>&1)"
  echo "$out" | grep -q "ИТОГ: ПРОШЛО"
  check "check_stage $allow" "$?" "$(echo "$out" | grep "НЕ ПРОШЛО")"
fi

out="$("$GODOT" --headless --quit 2>&1 | grep -E "ERROR|SCRIPT ERROR|Parse Error" | grep -v "still in use")"
[ -z "$out" ]
check "godot --headless --quit" "$?" "$out"

case "$stage" in
  y4)
    names="tv_on tv_off tv_hit tv_hit_2 tv_hit_3 tv_hum tape_insert tape_load tape_chew tape_eject tape_rewind tape_stop tape_rattle tape_rattle_2 tape_rattle_3 console_grab"
    out="$($PY -I - $names <<'PYEOF'
import sys, wave
import numpy as np
bad = []
for n in sys.argv[1:]:
    try:
        w = wave.open("assets/sfx/%s.wav" % n)
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 44100):
            bad.append(n + " формат")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2") / 32768.0
        if np.sqrt(np.mean(x * x)) < 0.01:
            bad.append(n + " тишина")
        if np.max(np.abs(x)) > 0.95:
            bad.append(n + " пик")
    except Exception as e:
        bad.append(n + " " + str(e))
print("\n".join(bad))
PYEOF
)"
    [ -z "$out" ]
    check "16 WAV: формат, не тишина, пик" "$?" "$out"
    for pat in 'tv_on' 'tape_load' 'tape_chew' 'tv_hit'; do
      grep -rq "$pat" scripts
      check "в scripts есть вызов $pat" "$?"
    done
    grep -q "TV_HIT_SFX_GAP" scripts/autoload/balance.gd
    check "Balance.TV_HIT_SFX_GAP" "$?"
    ;;
  y5b)
    for f in scenes/ui/cassette_select.tscn scripts/ui/cassette_select.gd; do
      [ -f "$f" ]
      check "есть $f" "$?"
    done
    grep -q "cassette_select.tscn" scripts/ui/main_menu.gd
    check "меню ведёт на cassette_select" "$?"
    grep -q "cassette_select.tscn" scripts/autoload/art_style.gd
    check "cassette_select в TV_SCENES" "$?"
    for c in CASSETTE_INSERT_SEC CASSETTE_GRID_COLS CASSETTE_SCALE CASSETTE_BOB_PX CASSETTE_BOB_PERIOD; do
      grep -q "$c" scripts/autoload/balance.gd
      check "Balance.$c" "$?"
    done
    ! grep -n " as " scripts/ui/cassette_select.gd
    check "нет as в cassette_select.gd" "$?"
    ;;
  y5c)
    [ -f scripts/ui/reject_shelf.gd ]
    check "есть reject_shelf.gd" "$?"
    grep -q "return_kind" scripts/autoload/scene_flow.gd
    check "SceneFlow.return_kind" "$?"
    for f in scripts/ui/death_screen.gd scripts/ui/victory_cutscene.gd scripts/levels/win_gate.gd; do
      ! grep -q "scenes/ui/graveyard.tscn" "$f"
      check "$f не ведёт на graveyard" "$?"
    done
    for c in CASSETTE_RETURN_DEATH_SEC CASSETTE_RETURN_WIN_SEC CASSETTE_EJECT_SEC; do
      grep -q "$c" scripts/autoload/balance.gd
      check "Balance.$c" "$?"
    done
    ! grep -n " as " scripts/ui/reject_shelf.gd scripts/ui/cassette_select.gd
    check "нет as в экранах кассет" "$?"
    [ ! -e scripts/ui/graveyard.gd ] && [ ! -e scenes/ui/graveyard.tscn ]
    check "graveyard удалён" "$?"
    ! grep -rn "graveyard.tscn\|Graveyard" scripts tools/smoke translations project.godot
    check "нет ссылок на graveyard" "$?"
    ;;
  y9)
    ! grep -nEi "\bлох|\bлошар|\bурод|слабак|вонючк|неудачник|рукож|нытик|тормоз|\bтрус|ссыш|мудак|хуй|пизд|бляд|ебан" scripts/systems/flavor_text.gd translations/ui.csv
    check "нет оскорблений и мата в текстах" "$?"
    $PY -I - <<'PYEOF'
import csv, re, sys
src = open("scripts/systems/flavor_text.gd", encoding="utf-8").read()
lines = re.findall(r'^\t(?:&"\w+": )?"([^"]+)"', src, re.M)
rows = {r[0]: r for r in csv.reader(open("translations/ui.csv", encoding="utf-8", newline="")) if r}
missing = [l for l in lines if l not in rows or not rows[l][2].strip() or rows[l][1] != l]
counts = {n: len(re.findall(r'"', re.search(n + r'[^=]*= \[(.*?)\n\]', src, re.S).group(1))) // 2 for n in ["DEATH_LINES", "WIN_LINES", "WAVE_LINES", "BOSS_LINES", "INTRO_LINES"]}
print("фраз:", len(lines), "без en:", missing, counts)
ok = not missing and counts["DEATH_LINES"] >= 15 and counts["WIN_LINES"] >= 6 and counts["WAVE_LINES"] >= 8 and counts["BOSS_LINES"] >= 4 and counts["INTRO_LINES"] >= 8
sys.exit(0 if ok else 1)
PYEOF
    check "у всех фраз есть en, число фраз не уменьшилось" "$?"
    ! grep -n " as " scripts/systems/flavor_text.gd scripts/ui/commentator.gd
    check "нет as в flavor_text и commentator" "$?"
    ;;
  y10)
    grep -q "func play_death_fx" scripts/autoload/art_style.gd
    check "ArtStyle.play_death_fx" "$?"
    grep -q "play_death_fx" scripts/ui/death_screen.gd
    check "экран смерти вызывает play_death_fx" "$?"
    grep -q "tv_hum" scripts/ui/room_props.gd && grep -q "tv_off" scripts/autoload/art_style.gd
    check "tv_hum и tv_off подключены" "$?"
    for c in TV_DEATH_OFF_SEC TV_DEATH_CHEW_SEC TV_DEATH_HOLD_SEC TV_HUM_DB; do
      grep -q "$c" scripts/autoload/balance.gd
      check "Balance.$c" "$?"
    done
    ! grep -n " as " scripts/ui/room_props.gd
    check "нет as в room_props" "$?"
    ;;
  y12)
    for f in dock_open dock_close tv_zoom freeze_frame mouse_to_view; do
      grep -q "func $f" scripts/autoload/art_style.gd
      check "ArtStyle.$f" "$?"
    done
    grep -q "dock_open" scripts/ui/pause_menu.gd && grep -q "dock_open" scripts/ui/level_up_screen.gd && grep -q "dock_open" scripts/ui/main_menu.gd
    check "экраны привязаны к мониторам" "$?"
    [ -f assets/hd/ui/tv_body.png ]
    check "есть tv_body.png" "$?"
    ! grep -n " as " scripts/ui/pause_menu.gd scripts/ui/main_menu.gd
    check "нет as в pause_menu и main_menu" "$?"
    ;;
  y13_1)
    grep -q "TV_ZOOM_SEC: float = 1.1" scripts/autoload/balance.gd
    check "зум 1.1 с" "$?"
    ! grep -q "TRANS_BACK" scripts/autoload/art_style.gd
    check "зум без отскока" "$?"
    grep -q "_update_camera_limits" scripts/player/player_controller.gd
    check "лимиты камеры под ультравайд" "$?"
    grep -q "barrel_free" assets/shaders/horror_grade.gdshader
    check "бочка со свободной зоной" "$?"
    grep -q "_prop_alpha" scripts/ui/room_props.gd
    check "комната скрывается при наезде" "$?"
    $PY -I - <<'PYEOF'
from PIL import Image
import sys
im = Image.open("assets/hd/ui/tv_body.png")
ok = im.size == (2036, 928)
for (x, y) in ((224 + 680, 48 + 382), (1636 + 160, 56 + 90), (1636 + 160, 308 + 90)):
    ok = ok and im.getpixel((x, y))[3] == 0
sys.exit(0 if ok else 1)
PYEOF
    check "tv_body 2036x928 с тремя вырезами" "$?"
    grep -q "Vector2(2036.0, 928.0)" scripts/autoload/balance.gd && grep -q "Rect2(224.0, 48.0, 1360.0, 764.0)" scripts/autoload/balance.gd
    check "Balance совпадает с корпусом" "$?"
    ! grep -n " as " scripts/ui/room_props.gd
    check "нет as в room_props" "$?"
    ;;
  y13_2)
    for f in dock_open dock_close dock_busy _reset_dock _start_dock_zoom _capture_ui_frame; do
      grep -q "func $f" scripts/autoload/art_style.gd
      check "ArtStyle.$f" "$?"
    done
    grep -q "monitor_fade" assets/shaders/horror_grade.gdshader && grep -q "frozen_ui_tex" assets/shaders/horror_grade.gdshader
    check "шейдер: гаснущий монитор и замороженное меню" "$?"
    ! grep -q "Engine.time_scale" scripts/ui/boss_intro.gd
    check "превью босса без замедления игры" "$?"
    grep -q "paused = true" scripts/ui/boss_intro.gd && grep -q "_pause_for_preview" scripts/ui/wave_banner.gd
    check "пауза на превью босса и элиты" "$?"
    grep -q "TV_DOCK_DELAY_SEC" scripts/autoload/balance.gd && grep -q "TV_MONITOR_OFF_SEC" scripts/autoload/balance.gd
    check "числа дока в Balance" "$?"
    ! grep -n " as " scripts/ui/boss_intro.gd scripts/ui/wave_banner.gd | grep -v "load(sheet_path) as Texture2D"
    check "нет новых as в boss_intro и wave_banner" "$?"
    ;;
  y13_3)
    grep -q "_danger_step" scripts/ui/cassette_select.gd && grep -q "KEY_Q" scripts/ui/cassette_select.gd
    check "выбор опасности: шаг и клавиши Q/E" "$?"
    grep -q "CASSETTE_DANGER" translations/ui.csv && grep -q "DEATH_CASSETTES" translations/ui.csv && grep -q "DEATH_MENU" translations/ui.csv
    check "тексты кнопок и опасности с en" "$?"
    grep -q "_on_cassettes" scripts/ui/death_screen.gd && grep -q "_on_menu" scripts/ui/death_screen.gd && grep -q "reload_current_scene" scripts/ui/death_screen.gd
    check "три кнопки на экране смерти" "$?"
    ! grep -n " as " scripts/ui/cassette_select.gd | grep -v "as Texture2D"
    check "нет новых as в cassette_select" "$?"
    ;;
  y13_4)
    grep -q "func refresh_offer" scripts/ui/perk_card.gd && grep -q "_refresh_offer_cards" scripts/ui/level_up_screen.gd
    check "карточки Ларька пересчитываются после слияния" "$?"
    grep -q "SHOP_MAX_SAME" scripts/autoload/balance.gd && grep -q "_same_count" scripts/systems/shop_library.gd
    check "повторы одного товара ограничены" "$?"
    grep -q "ТВОИ КЛАССЫ" scripts/ui/level_up_screen.gd
    check "панель классов в Ларьке" "$?"
    grep -q "SafeFrame.attach(self)" scripts/ui/wave_event.gd
    check "событие по центру безопасной зоны" "$?"
    grep -q "dock_released" scripts/ui/level_up_screen.gd
    check "следующая волна ждёт отъезда камеры" "$?"
    ! grep -n " as " scripts/ui/wave_event.gd scripts/systems/shop_library.gd
    check "нет as в wave_event и shop_library" "$?"
    ;;
  y13_5)
    [ -f scripts/ui/inventory_panel.gd ] && grep -q "InventoryPanel" scripts/ui/pause_menu.gd
    check "инвентарь вынесен в InventoryPanel" "$?"
    grep -q "INV_TITLE" translations/ui.csv && grep -q "INV_HINT" translations/ui.csv
    check "тексты инвентаря с en" "$?"
    ! grep -n '"; "\|" · "' scripts/ui/inventory_panel.gd
    check "нет символов вне шрифта в инвентаре" "$?"
    ! grep -n " as " scripts/ui/inventory_panel.gd
    check "нет as в inventory_panel" "$?"
    ;;
  y13_6)
    grep -q "PLAYER_MAX_HIT_FRACTION: float = 0.22" scripts/autoload/balance.gd && grep -q "WAVE_DAMAGE_GROWTH: float = 0.22" scripts/autoload/balance.gd && grep -q "WAVE_DAMAGE_QUAD: float = 0.08" scripts/autoload/balance.gd
    check "числа урона врагов и потолок удара" "$?"
    grep -q "COIN_LATE_DECAY" scripts/autoload/balance.gd && grep -q "late_k" scripts/autoload/game_state.gd
    check "убывающая награда говном в поздних волнах" "$?"
    grep -q "HP_PER_LEVEL" scripts/player/player_controller.gd
    check "рост максимума ХП с уровнем" "$?"
    [ -f scripts/ui/hit_vignette.gd ] && grep -q "HitVignette" scripts/ui/hud.gd
    check "красная кайма при ударе и малом ХП" "$?"
    grep -q "HEAVY_HIT_FRACTION" scripts/player/player_controller.gd
    check "усиленная отдача тяжёлого удара" "$?"
    ! grep -n " as " scripts/ui/hit_vignette.gd
    check "нет as в hit_vignette" "$?"
    ;;
  y13_7)
    [ -f scripts/ui/monitor_top.gd ] && grep -q "MON_CHAIN_SCORE" scripts/ui/monitor_top.gd
    check "серия убийств на верхнем мониторе" "$?"
    ! grep -q "_chain_label" scripts/ui/hud.gd
    check "текст серии посреди экрана убран" "$?"
    grep -q "MON_CHAIN_BROKEN" translations/ui.csv && grep -q "MON_CHAIN_DAMAGE" translations/ui.csv
    check "тексты значка с en" "$?"
    ! grep -n " as " scripts/ui/monitor_top.gd
    check "нет as в monitor_top" "$?"
    ;;
esac

if [ "$full" = "--full" ]; then
  run_smoke power_on_shots "POWER DONE"
  run_smoke aspect_shots "ASPECT DONE"
  run_smoke room_shots "ROOM DONE"
  { [ "$stage" = "y5b" ] || [ "$stage" = "y5c" ]; } && run_smoke cassette_shots "CASSETTE DONE"
fi

echo "ИТОГ: $((total - fail)) из $total"
[ "$fail" -eq 0 ]
