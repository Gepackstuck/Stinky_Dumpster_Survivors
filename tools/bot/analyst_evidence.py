"""Deterministic facts and a small source-backed glossary for run analysis.

Reads literal Balance tables only; never executes GDScript or changes the game.
The glossary covers identifiers mentioned in a draft and equipped weapons, not
every mechanic. Missing entries are unknown, not evidence that an effect is absent.
"""
from __future__ import annotations

import ast
import collections
import copy
import hashlib
import json
import math
from pathlib import Path
import re

import benchmark_local_models as bench

ROOT = bench.ROOT
BALANCE = "scripts/autoload/balance.gd"
FROZEN = "tools/_bot_runs/train2_20261211_frozen1/frozen/balance.json"
SOURCE_FILES = [BALANCE, FROZEN, "tools/bot/bot_runner.gd", "scripts/player/dash_component.gd",
                "scripts/player/ultimate_component.gd", "scripts/player/player_controller.gd", "scripts/systems/item_library.gd"]


def literal_table(text: str, name: str) -> dict:
    match = re.search(r"^(?:var|const) " + re.escape(name) + r": Dictionary\s*=\s*", text, re.M)
    if match is None:
        raise ValueError(f"Missing literal table: {name}")
    # Tokenization excludes comments and quoted braces from brace depth.
    tokens = re.finditer(r'"(?:\\.|[^"\\])*"|\#[^\n]*|[{}]|[^"#{}]+', text[match.end():])
    depth, parts = 0, []
    for token in tokens:
        value = token.group()
        if value.startswith("#"):
            continue
        parts.append(value)
        depth += (value == "{") - (value == "}")
        if depth == 0:
            break
    raw = "".join(parts).replace('&"', '"')
    constants = {m[1]: ast.literal_eval(m[2]) for m in re.finditer(r"^const (\w+): (?:float|int) = (-?\d+(?:\.\d+)?)\s*(?:#.*)?$", text, re.M)}
    constants.update(true=True, false=False)
    class ResolveConstants(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.AST:
            if node.id not in constants:
                raise ValueError(f"Unknown literal constant: {node.id}")
            return ast.copy_location(ast.Constant(value=constants[node.id]), node)
    result = ast.literal_eval(ResolveConstants().visit(ast.parse(raw, mode="eval")))
    if not isinstance(result, dict):
        raise ValueError("Expected a dictionary literal")
    return result


def scale_numbers(value: object, factor: float) -> object:
    if isinstance(value, dict):
        return {k: scale_numbers(v, factor) for k, v in value.items()}
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value * factor
    if isinstance(value, int):
        scaled = value * factor
        return math.floor(scaled + 0.5) if scaled >= 0 else math.ceil(scaled - 0.5)
    return value


def facts_for(run: dict) -> dict:
    sources: dict[str, float] = collections.defaultdict(float)
    for wave in run.get("waves", []):
        for key, value in wave.get("src", {}).items():
            if key != "?":
                sources[key] += value
    return {"metrics": bench.expected_metrics(run),
            "incoming_source_sums": {k: round(v, 6) for k, v in sorted(sources.items(), key=lambda p: (-p[1], p[0]))},
            "wave_paths": {str(w["w"]): f"waves[{i}]" for i, w in enumerate(run.get("waves", []))},
            "largest_outgoing": max(run.get("dealt", {}), key=run["dealt"].get) if run.get("dealt") else None}


def glossary_for(run: dict, draft: dict, *, root: Path = ROOT, override_path: Path | None = None) -> dict:
    text = (root / BALANCE).read_text()
    items = literal_table(text, "ITEMS")
    weapons = literal_table(text, "WEAPONS")
    ults = literal_table(text, "HERO_ULT")
    overrides = json.loads((override_path or root / FROZEN).read_text())
    mentioned = set(re.findall(r"[a-z][a-z0-9_]*", json.dumps(draft, ensure_ascii=False)))
    mentioned.update(w["id"] for w in run.get("weapons", []))
    mentioned.add("dash_shoes")
    entries = {}
    for key in sorted(mentioned):
        if key in items:
            data = copy.deepcopy(items[key])
            factor = overrides.get("_scale", {}).get("ITEMS", {}).get(key, 1.0)
            entries.setdefault(key, {})["item"] = {part: scale_numbers(data[part], factor) for part in ("mods", "fx") if part in data}
        if key in weapons:
            data = copy.deepcopy(weapons[key])
            data["damage"] *= overrides.get("_scale", {}).get("WEAPONS", {}).get(key, 1.0)
            for stat,factor in overrides.get('_lab_weapon',{}).get(key,{}).items():
                if stat in data and isinstance(data[stat],(int,float)):
                    value=data[stat]*max(.5,min(2.,factor))
                    data[stat]=max(.01,value) if isinstance(data[stat],float) else max(1,math.floor(value+.5))
            for stat,step in overrides.get('_lab_weapon_integer',{}).get(key,{}).items():
                if isinstance(data.get(stat),int):data[stat]=min(20,max(1 if stat=='pellets' else 0,data[stat]+step))
            entries.setdefault(key, {})["weapon"] = {k: v for k, v in data.items() if k != "projectile"}
    return {"scope": "Only draft identifiers/equipped weapons; base parameters after frozen _scale, before tier/hero/class modifiers. Unlisted effects are unknown; do not infer them from names.",
            "entries": entries, "hero_ult_kind": ults.get(run.get("hero"), [None, None])[1],
            "definitions": {
                "mods": "Additive stat modifiers; speed/attack_speed/dodge/crit are percentage points. armor mitigates raw incoming hits; max_hp raises capacity, not boss-specific resistance.",
                "set_kitchen": "Counts toward kitchen weapon-class set; no dedicated boss resistance is defined by this effect.",
                "dash": "Dash charges require owned dash_shoes; dash provides brief invulnerability. A zero count without shoes does not show a missed opportunity.",
                "ult": "Charges from kills; freeze/heal/rage can help without direct dealt. Count alone gives no availability or timing.",
                "logging": "dealt is outgoing; src sums player_hit events by attacker; dmg samples HP decreases per frame. Their totals need not match. min_hp_ratio is a within-wave minimum, not start HP. killer is only written for death; timeout/win are not death.",
                "bought_log": "Entries are [wave, id, kind, price]; paths use zero-based list indices. Purchase before outcome is not a causal test.",
            },
            "sources": {"entries": BALANCE + ": ITEMS, WEAPONS, HERO_ULT; frozen _scale",
                        "stats": "scripts/player/player_controller.gd:_on_hurt; scripts/systems/item_library.gd:_PERCENT_STATS",
                        "set_kitchen": "scripts/systems/item_library.gd:description",
                        "dash": "scripts/player/dash_component.gd:_owned_charges,try_dash",
                        "ult": "scripts/player/ultimate_component.gd:_ready,fire",
                        "logging": "tools/bot/bot_runner.gd:_on_hit,_close_wave,_end_run,_physics_process"}}


def evidence_for(case: dict, draft: dict) -> dict:
    return {"calculated_facts": facts_for(case["input"]), "mechanics": glossary_for(case["input"], draft)}


def source_hashes() -> dict:
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCE_FILES}
