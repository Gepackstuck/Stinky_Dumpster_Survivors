#!/bin/bash

allowlist="$1"
no_godot=0
if [ "$2" = "--no-godot" ]; then
  no_godot=1
fi

if [ -z "$allowlist" ]; then
  echo "Использование: tools/check_stage.sh <allowlist_file> [--no-godot]" >&2
  exit 1
fi
if [ ! -f "$allowlist" ]; then
  echo "Файл allowlist не найден: $allowlist" >&2
  exit 1
fi

patterns=()
while IFS= read -r line || [ -n "$line" ]; do
  trimmed="${line#"${line%%[![:space:]]*}"}"
  case "$trimmed" in
    ""|"#"*) continue ;;
  esac
  patterns+=("$trimmed")
done < "$allowlist"

self="${0}"
case "$self" in
  */*) root="${self%/*}/.." ;;
  *) root="." ;;
esac
cd "$root" || exit 1

fail=0

tracked="$(git diff --name-only HEAD)"
untracked="$(git ls-files --others --exclude-standard)"

scope_bad=0
for f in $tracked $untracked; do
  hit=0
  for p in "${patterns[@]}"; do
    case "$f" in
      $p) hit=1; break ;;
    esac
  done
  if [ "$hit" -eq 0 ]; then
    if [ "$scope_bad" -eq 0 ]; then
      echo "НЕ ПРОШЛО Область изменений"
    fi
    scope_bad=1
    echo "  $f"
  fi
done
if [ "$scope_bad" -eq 0 ]; then
  echo "ПРОШЛО Область изменений"
else
  fail=$((fail + 1))
fi

awk_prog='
mode == "raw" { ln = NR; txt = $0; emit(); next }
mode == "diff" && /^@@/ { match($0, /\+[0-9]+/); ln = substr($0, RSTART + 1, RLENGTH - 1) + 0; next }
mode == "diff" && /^--- / { next }
mode == "diff" && /^\+\+\+ / { next }
mode == "diff" && /^\+/ { txt = substr($0, 2); emit(); ln++; next }
mode == "diff" && /^-/ { next }
mode == "diff" { next }
function emit(   t) {
  t = txt
  sub(/^[[:blank:]]+/, "", t)
  if (ext == "gdshader") {
    if (substr(t, 1, 2) == "//") report_c()
    else if (inline_c(txt, "//")) report_c()
  } else {
    if (substr(t, 1, 2) == "#!") { }
    else if (substr(t, 1, 1) == "#") report_c()
    else if (inline_c(txt, "#")) report_c()
  }
  check_as()
}
function check_as(   idx, pre) {
  if (ext != "gd") return
  idx = index(txt, "\"")
  if (idx > 0) pre = substr(txt, 1, idx - 1)
  else pre = txt
  if (pre ~ /[[:space:]]as[[:space:]]+[A-Za-z_]/) report_a()
}
function inline_c(s, m,   i, n, q, c, p) {
  n = length(s)
  q = 0
  for (i = 1; i <= n; i++) {
    c = substr(s, i, 1)
    if (c == "\"") { q++; continue }
    if (m == "#") {
      if (c == "#" && i > 1 && i < n) {
        p = substr(s, i - 1, 1)
        if (p ~ /[[:blank:]]/ && (q % 2) == 0) return 1
      }
    } else {
      if (c == "/" && substr(s, i + 1, 1) == "/" && i > 1 && (i + 1) < n) {
        p = substr(s, i - 1, 1)
        if (p ~ /[[:blank:]]/ && (q % 2) == 0) return 1
        i++
      }
    }
  }
  return 0
}
function report_c() { if (nc < 20) print "C " file ":" ln ":" txt; nc++ }
function report_a() { print "A " file ":" ln ":" txt }
'

tmp="${TMPDIR:-/tmp}/cs_check.$$"
out="$tmp.out"
gf="$tmp.godot"
trap 'rm -f "$out" "$gf"' EXIT

: > "$out"
for f in $tracked; do
  ext="${f##*.}"
  case "$ext" in
    gd|gdshader|py|sh) ;;
    *) continue ;;
  esac
  git diff -U0 HEAD -- "$f" | awk -v mode=diff -v file="$f" -v ext="$ext" "$awk_prog" >> "$out"
done
for f in $untracked; do
  ext="${f##*.}"
  case "$ext" in
    gd|gdshader|py|sh) ;;
    *) continue ;;
  esac
  awk -v mode=raw -v file="$f" -v ext="$ext" "$awk_prog" "$f" >> "$out"
done

comments="$(grep '^C ' "$out" | sed 's/^C //')"
casts="$(grep '^A ' "$out" | sed 's/^A //')"

if [ -n "$comments" ]; then
  echo "НЕ ПРОШЛО Комментарии в добавленном коде"
  printf '%s\n' "$comments" | sed 's/^/  /'
  fail=$((fail + 1))
else
  echo "ПРОШЛО Комментарии в добавленном коде"
fi

if [ -n "$casts" ]; then
  echo "НЕ ПРОШЛО Приведение типов as"
  printf '%s\n' "$casts" | sed 's/^/  /'
  fail=$((fail + 1))
else
  echo "ПРОШЛО Приведение типов as"
fi

if [ "$no_godot" -eq 1 ]; then
  echo "ПРОПУЩЕНО Godot без ошибок: --no-godot"
else
  godot="${GODOT:-$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot}"
  if [ -x "$godot" ]; then
    "$godot" --headless --quit > "$gf" 2>&1 &
    gpid=$!
    ( sleep 90; kill "$gpid" 2>/dev/null ) &
    kpid=$!
    wait "$gpid"
    grc=$?
    kill "$kpid" 2>/dev/null
    wait "$kpid" 2>/dev/null
    gerr="$(grep -E 'SCRIPT ERROR|Parse Error|ERROR:' "$gf" | grep -v 'still in use at exit')"
    if [ "$grc" -ne 0 ] || [ -n "$gerr" ]; then
      echo "НЕ ПРОШЛО Godot без ошибок"
      if [ "$grc" -ne 0 ]; then
        echo "  код возврата: $grc"
      fi
      printf '%s\n' "$gerr" | awk 'NR <= 20' | sed 's/^/  /'
      fail=$((fail + 1))
    else
      echo "ПРОШЛО Godot без ошибок"
    fi
  else
    echo "ПРОПУЩЕНО Godot без ошибок: не найден исполняемый файл"
  fi
fi

if [ "$fail" -eq 0 ]; then
  echo "ИТОГ: ПРОШЛО"
  exit 0
else
  echo "ИТОГ: НЕ ПРОШЛО ($fail)"
  exit 1
fi
