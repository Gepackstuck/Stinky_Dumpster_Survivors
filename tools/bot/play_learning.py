"""Play the current laboratory baseline in HD, without changing the user profile."""
import argparse
import os
from pathlib import Path
import subprocess

import balance_lab
from pool import GODOT
from training_guard import digest


BOOT = '''extends Node
func _ready() -> void:
\tProfile.sandbox = true
\tRunLog.dir = "res://tools/playtest/logs"
\tRunLog.events.dir = RunLog.dir
\tvar text: String = FileAccess.get_file_as_string("res://tools/playtest/lab_balance.json")
\tif text.sha256_text() != "__SHA__":
\t\tpush_error("Laboratory playtest balance changed")
\t\tget_tree().quit(1)
\t\treturn
\tvar values: Variant = JSON.parse_string(text)
\tif not values is Dictionary:
\t\tget_tree().quit(1)
\t\treturn
\tBalance.apply_overrides(values)
\tload("res://tools/bot/lab_overrides.gd").apply(values)
\tSettings.art_style = "new"
\tSettings.tilt_view = true
\tArtStyle.apply_ui()
\tDisplayServer.window_set_title("Помойка Survivors — лабораторная версия")
\tprint("LAB PLAYTEST balance=__SHA__ profile=sandbox")
\tget_tree().change_scene_to_file.call_deferred("res://scenes/ui/main_menu.tscn")
'''


def prepare():
    base=balance_lab.active_base()
    balance_lab.check(base)
    folder=base/'project/tools/playtest'
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'lab_balance.json').write_bytes((base/'balance.json').read_bytes())
    (folder/'lab_boot.gd').write_text(BOOT.replace('__SHA__',digest(base/'balance.json')))
    (folder/'lab_boot.tscn').write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://tools/playtest/lab_boot.gd" id="1"]\n[node name="LabPlaytest" type="Node"]\nscript = ExtResource("1")\n')
    return base


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--headless',action='store_true')
    parser.add_argument('--quit-after',type=int)
    args=parser.parse_args()
    base=prepare()
    cmd=[GODOT,'--path',str(base/'project')]
    if args.headless:cmd.append('--headless')
    if args.quit_after:cmd+=['--quit-after',str(args.quit_after)]
    cmd.append('res://tools/playtest/lab_boot.tscn')
    raise SystemExit(subprocess.call(cmd,env={**os.environ,'RUNLOG_EVENTS':'1'}))


if __name__=='__main__':main()
