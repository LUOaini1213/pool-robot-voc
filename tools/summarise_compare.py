"""Turn the private, named comparison table into counts that name nobody: results/compare.json."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOT_STATED = "not stated"


def summarise(cells: list[dict]) -> dict:
    models, fields = {c["model"] for c in cells}, defaultdict(dict)
    for c in cells:
        if not c["source_url"].startswith("https://") or not c["checked_on"] or not c["value"]:
            raise ValueError(f"cell without value, source or date: {c['model']} {c['field']}")
        fields[c["field"]][c["model"]] = c["value"]
    if any(set(v) != models for v in fields.values()):
        raise ValueError("a model is missing a field")

    def n(field, test):
        return sum(test(v) for v in fields[field].values())
    prices = sorted(float(v) for v in fields["price_usd"].values())
    return {"models": len(models), "brands": len({c["brand"] for c in cells}), "fields": len(fields),
            "cells": len(cells), "cells_not_stated": sum(c["value"] == NOT_STATED for c in cells),
            "checked_on": sorted({c["checked_on"] for c in cells}),
            "price_from": round(prices[0]), "price_to": round(prices[-1]),
            "say_start_on_robot": n("start_without_app", lambda v: v.startswith("yes")),
            "say_5ghz": n("wireless", lambda v: "5 GHz" in v),
            "say_24ghz_only": n("wireless", lambda v: "2.4 GHz only" in v),
            "say_bluetooth_only": n("wireless", lambda v: v == "Bluetooth"),
            "wireless_not_stated": n("wireless", lambda v: v == NOT_STATED or "band not stated" in v),
            "say_control_under_water": n("control_under_water", lambda v: v == "yes"),
            "say_done_alert": n("done_alert", lambda v: v == "yes"),
            "say_comes_to_edge": n("comes_to_edge", lambda v: v != NOT_STATED),
            "say_schedule": n("schedule", lambda v: v == "yes")}


def main():
    with open(ROOT / "private" / "compare.csv", encoding="utf-8-sig") as f:
        out = summarise(list(csv.DictReader(f)))
    (ROOT / "results" / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out)


if __name__ == "__main__":
    sys.exit(main())
