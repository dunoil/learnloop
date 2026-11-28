#!/usr/bin/env python3
"""Regenerate app/data.js from app/data/model_outputs.json.

model_outputs.json is the single source of truth. data.js embeds the same
data as window.LEARNLOOP_DATA so the dashboard also works from file://,
where fetch() of a local JSON file fails. Re-run this script whenever the
JSON changes:
    python3 app/generate_data_js.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "data" / "model_outputs.json"
DST = HERE / "data.js"

with open(SRC, encoding="utf-8") as f:
    data = json.load(f)

payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
header = (
    "// Generated from data/model_outputs.json. Do not edit by hand.\n"
    "// Regenerate with: python3 app/generate_data_js.py\n"
)
DST.write_text(header + "window.LEARNLOOP_DATA = " + payload + ";\n", encoding="utf-8")
print("Wrote " + str(DST) + " (" + str(len(payload)) + " chars of JSON)")
