#!/usr/bin/env python3
"""Regenerate app/ranking-data.js from app/data/ranking_demo.json.

ranking_demo.json is the single source of truth. ranking-data.js embeds the
same data as window.LEARNLOOP_RANKING_DATA so the rankings page also works
from file://, where fetch() of a local JSON file fails. Re-run this script
whenever the JSON changes:
    python3 app/generate_ranking_data_js.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "data" / "ranking_demo.json"
DST = HERE / "ranking-data.js"

with open(SRC, encoding="utf-8") as f:
    data = json.load(f)

payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
header = (
    "// Generated from data/ranking_demo.json. Do not edit by hand.\n"
    "// Regenerate with: python3 app/generate_ranking_data_js.py\n"
)
DST.write_text(header + "window.LEARNLOOP_RANKING_DATA = " + payload + ";\n", encoding="utf-8")
print("Wrote " + str(DST) + " (" + str(len(payload)) + " chars of JSON)")
