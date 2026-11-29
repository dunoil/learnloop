#!/usr/bin/env python3
"""Validate app/data/ranking_demo.json against the demo contract.

Checks: top-level keys, 30 institutions (10 per level), unique ids,
required fields per record, numeric ranges, aggregate consistency,
weights summing to 1, benchmark values, and ordered priority bands.

Usage:
    python3 app/validate_ranking_demo.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "data" / "ranking_demo.json"
FALLBACK = HERE / "ranking-data.js"

errors = []


def fail(message):
    errors.append(message)


def main():
    try:
        data = json.loads(SRC.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL: cannot read ranking_demo.json: " + str(exc))
        return 1

    for key in ["schema_version", "generated", "demo", "disclaimer",
                "real_data_caveat", "benchmarks", "scoring", "institutions"]:
        if key not in data:
            fail("missing top-level key: " + key)

    if data.get("demo") is not True:
        fail("top-level 'demo' must be true")

    for key in ["disclaimer", "real_data_caveat"]:
        if not isinstance(data.get(key), str) or not data[key].strip():
            fail("top-level '" + key + "' must be a non-empty string")

    benchmarks = data.get("benchmarks", {})
    expected_benchmarks = {
        "primary": (0.75, 55),
        "secondary": (1.5, 50),
        "tertiary": (8.0, 45),
    }
    for level, (books, utilisation) in expected_benchmarks.items():
        bench = benchmarks.get(level, {})
        if bench.get("books_per_learner") != books:
            fail(level + " benchmark books_per_learner should be " + str(books))
        if bench.get("target_utilisation_pct") != utilisation:
            fail(level + " benchmark target_utilisation_pct should be " + str(utilisation))
        if not bench.get("label"):
            fail(level + " benchmark is missing its label")

    scoring = data.get("scoring", {})
    for name, expected in [("library_score_weights",
                            {"collection": 0.35, "condition": 0.25,
                             "utilisation": 0.20, "digital": 0.20}),
                           ("priority_weights",
                            {"textbook_gap": 0.35, "collection_gap": 0.30,
                             "condition_gap": 0.20, "digital_gap": 0.15})]:
        weights = scoring.get(name, {})
        total = sum(weights.values()) if weights else 0
        if abs(total - 1.0) > 1e-9:
            fail(name + " must sum to 1, got " + str(total))
        for key, value in expected.items():
            if weights.get(key) != value:
                fail(name + "." + key + " should be " + str(value))

    bands = scoring.get("priority_bands", {})
    if bands.get("high_min") != 71 or bands.get("medium_min") != 40:
        fail("priority_bands should be high_min 71 and medium_min 40")
    if not (bands.get("high_min", 0) > bands.get("medium_min", 0)):
        fail("priority_bands high_min must be above medium_min")

    institutions = data.get("institutions", [])
    if len(institutions) != 30:
        fail("expected 30 institutions, got " + str(len(institutions)))

    counts = {"primary": 0, "secondary": 0, "tertiary": 0}
    seen_ids = set()
    required = ["id", "name", "level", "ownership", "country", "state",
                "learners", "library_books", "unique_titles",
                "books_in_good_condition", "active_borrowers",
                "core_textbook_coverage_pct", "digital_access_pct",
                "requested_books", "requested_support", "estimated_cost_usd",
                "submitted_on", "submitted_by_role", "verification",
                "verification_note", "data_quality_flags", "notes"]
    numeric_ranges = {
        "learners": (1, None),
        "library_books": (0, None),
        "unique_titles": (0, None),
        "books_in_good_condition": (0, None),
        "active_borrowers": (0, None),
        "core_textbook_coverage_pct": (0, 100),
        "digital_access_pct": (0, 100),
        "requested_books": (0, None),
        "estimated_cost_usd": (0, None),
    }

    for i, inst in enumerate(institutions):
        label = inst.get("id", "record " + str(i))
        for key in required:
            if key not in inst:
                fail(label + " is missing required field: " + key)
        if inst.get("id") in seen_ids:
            fail("duplicate institution id: " + str(inst.get("id")))
        seen_ids.add(inst.get("id"))

        level = inst.get("level")
        if level in counts:
            counts[level] += 1
        else:
            fail(label + " has unknown level: " + str(level))

        for key, (low, high) in numeric_ranges.items():
            value = inst.get(key)
            if not isinstance(value, (int, float)) or value != value:
                fail(label + "." + key + " must be a number")
                continue
            if low is not None and value < low:
                fail(label + "." + key + " is below " + str(low))
            if high is not None and value > high:
                fail(label + "." + key + " is above " + str(high))

        if isinstance(inst.get("library_books"), (int, float)) and \
                isinstance(inst.get("unique_titles"), (int, float)):
            if inst["unique_titles"] > inst["library_books"]:
                fail(label + ": unique_titles exceeds library_books")
        if isinstance(inst.get("library_books"), (int, float)) and \
                isinstance(inst.get("books_in_good_condition"), (int, float)):
            if inst["books_in_good_condition"] > inst["library_books"]:
                fail(label + ": books_in_good_condition exceeds library_books")
        if isinstance(inst.get("learners"), (int, float)) and \
                isinstance(inst.get("active_borrowers"), (int, float)):
            if inst["active_borrowers"] > inst["learners"]:
                fail(label + ": active_borrowers exceeds learners")
        if inst.get("country") != "Nigeria":
            fail(label + ": country should be Nigeria, got " + str(inst.get("country")))
        if inst.get("verification") != "demo":
            fail(label + ": verification should be 'demo'")
        if not inst.get("verification_note"):
            fail(label + ": verification_note is empty")
        flags = inst.get("data_quality_flags")
        if not isinstance(flags, list) or not flags:
            fail(label + ": data_quality_flags must be a non-empty list")
        support = inst.get("requested_support")
        if not isinstance(support, list) or not support:
            fail(label + ": requested_support must be a non-empty list")
        for key in ["name", "state", "notes", "submitted_by_role", "submitted_on"]:
            if not inst.get(key):
                fail(label + ": " + key + " is empty")

    for level, count in counts.items():
        if count != 10:
            fail("expected 10 " + level + " institutions, got " + str(count))

    if not FALLBACK.exists():
        fail("fallback file missing: app/ranking-data.js (run generate_ranking_data_js.py)")
    elif "window.LEARNLOOP_RANKING_DATA" not in FALLBACK.read_text(encoding="utf-8"):
        fail("app/ranking-data.js does not define window.LEARNLOOP_RANKING_DATA")

    if errors:
        print("FAIL: ranking_demo.json has " + str(len(errors)) + " problem(s):")
        for error in errors:
            print("  - " + error)
        return 1

    print("OK: 30 institutions (10 primary, 10 secondary, 10 tertiary); "
          "weights sum to 1; bands 71/40; fallback present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
