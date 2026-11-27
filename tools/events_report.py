#!/usr/bin/env python3
"""Сводка подробного журнала забега (scripts/autoload/run_events.gd) по волнам.
python3 tools/events_report.py [файл|последний]  -> на волну: время, FPS (средний/худший), провалы кадров, пик врагов, убийства,
урон по тебе и от тебя, подбор, мин. ХП, ошибки. Файлы: ~/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/playlog/events_*.jsonl"""
import glob, json, os, sys, collections

DIR = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/playlog")
arg = sys.argv[1] if len(sys.argv) > 1 else "последний"
path = sorted(glob.glob(DIR + "/events_*.jsonl"))[-1] if arg == "последний" else arg
evs = [json.loads(l) for l in open(path, encoding="utf-8")]
print("файл:", os.path.basename(path), " событий:", len(evs))
run = next((e for e in evs if e["ev"] == "run"), {})
print("герой", run.get("hero"), "| опасность", run.get("danger"), "| стиль", run.get("art"), "| GPU", run.get("gpu"), "|", run.get("os"), run.get("godot"))
waves = collections.defaultdict(lambda: collections.defaultdict(list))
agg = collections.defaultdict(lambda: collections.defaultdict(float))
for e in evs:
    w = e.get("w", 0)
    k = e["ev"]
    if k == "tick":
        waves[w]["fps"].append(e["fps"]); waves[w]["frame"].append(e["frame_max_ms"]); waves[w]["alive"].append(e["alive_n"])
        waves[w]["hp"].append(e["hp"]); waves[w]["proc"].append(e["proc_ms"])
        for kk in ("xp_got", "coin_got", "hurts", "crits"):
            agg[w][kk] += e[kk]
        for s, v in e["dealt"].items(): agg[w]["dealt:" + s] += v
        for s, v in e["taken"].items(): agg[w]["taken:" + s] += v["dmg"]; agg[w]["hits:" + s] += v["n"]
        for s, v in e["killed"].items(): agg[w]["killed"] += v
        waves[w]["kills_total"].append(e["kills"])
    elif k == "spike": waves[w]["spikes"].append(e["frame_ms"])
    elif k == "error": waves[w]["errors"].append("%s:%s %s" % (os.path.basename(e["file"]), e["line"], e["msg"]))
    elif k == "wave_start": waves[w]["info"].append("%s %s x%s/x%s" % (e["kind"], e["mod"] or "-", e["hp_x"], e["dmg_x"]))
for w in sorted(waves):
    d, a = waves[w], agg[w]
    if not d["fps"]: continue
    fps = d["fps"]
    print(f"\n=== волна {w} ({d['info'][0] if d['info'] else '?'}) {len(fps)} с")
    print(f"  FPS средний {sum(fps)/len(fps):.0f}, мин {min(fps):.0f} | худший кадр {max(d['frame'])} мс | провалов >50 мс: {len(d['spikes'])} (макс {max(d['spikes']) if d['spikes'] else 0} мс) | обработка {sum(d['proc'])/len(d['proc']):.1f} мс")
    print(f"  врагов: пик {max(d['alive'])}, убито {int(a['killed'])} | ХП мин {min(d['hp'])} | подобрано XP {int(a['xp_got'])}, говна {int(a['coin_got'])} | попаданий по врагам {int(a['hurts'])} (крит {int(a['crits'])})")
    dealt = sorted(((v, k[6:]) for k, v in a.items() if k.startswith("dealt:")), reverse=True)[:5]
    taken = sorted(((v, k[6:]) for k, v in a.items() if k.startswith("taken:")), reverse=True)[:5]
    print("  урон от тебя:", ", ".join(f"{k} {v:.0f}" for v, k in dealt) or "-")
    print("  урон по тебе:", ", ".join(f"{k} {v:.0f} ({int(a['hits:'+k])} уд.)" for v, k in taken) or "-")
    for er in d["errors"][:5]: print("  ОШИБКА:", er)
end = next((e for e in evs if e["ev"] == "end"), None)
if end: print("\nКОНЕЦ:", end["result"], "| убийца", end["killer"], "| время", end["time"], "с | убито", end["kills"], "| уровень", end["level"])
