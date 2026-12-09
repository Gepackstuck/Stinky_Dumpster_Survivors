#!/usr/bin/env python3
"""Справочник по победам пользователя (только end.result == "won"; смерти и брошенные забеги выкидываются).
Пишет tools/bot/human_wins.json: по каждой победе и волне уровень, оружие с тирами, урон в секунду (по фактически нанесённому), статы, монеты, hp_min, время, danger, герой.
Это справочник для отчётов, не потолок для бота и не база баланса. При n < 10 выводов по героям делать нельзя."""
import glob, json, os, sys

LOG_DIR = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/playlog")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "human_wins.json")


def main():
    runs = {}
    for p in sorted(glob.glob(os.path.join(LOG_DIR, "2*.jsonl"))):
        if "events_" in p:
            continue
        for line in open(p):
            try:
                e = json.loads(line)
            except Exception:
                continue
            rec = runs.setdefault(e.get("run"), {"waves": []})
            if e.get("ev") == "run":
                rec["hero"], rec["danger"] = e.get("hero"), e.get("danger", 0)
            elif e.get("ev") == "wave":
                dealt = sum(e.get("dealt", {}).values())
                rec["waves"].append({"wave": e["wave"], "level": e.get("level"), "weapons": e.get("weapons", []), "dps": round(dealt / max(e.get("sec", 1.0), 1.0), 1),
                                     "stats": e.get("stats", {}), "coins": e.get("coins"), "hp_min": e.get("hp_min"), "max_hp": e.get("max_hp"), "sec": e.get("sec")})
            elif e.get("ev") == "end":
                rec["result"], rec["time"] = e.get("result"), e.get("time")
    wins = [{"run": k, **v} for k, v in runs.items() if v.get("result") == "won" and v.get("waves")]
    json.dump(wins, open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"побед: {len(wins)} -> {OUT}")
    for w in wins:
        print(f"  {w['run']} {w.get('hero')} danger {w.get('danger')} {w['time']} с")
    if len(wins) < 10:
        print("ВНИМАНИЕ: побед меньше 10, выводов по героям и сборкам делать нельзя")


if __name__ == "__main__":
    main()
