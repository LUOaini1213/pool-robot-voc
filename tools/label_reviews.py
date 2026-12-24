"""Label the private reviews and write data/labels.csv, which holds no text, no names and no app ids.

Needs private/reviews.json and private/names.json (product names, swapped for "robot" before matching).
"""
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from poolvoc.dataset import SEED, split, valid_reviews  # noqa: E402
from poolvoc.rules import ISSUES, label, mask  # noqa: E402

PRIV = ROOT / "private"
FIELDS = ["id", "brand", "country", "rating", "year", "recent", "english", "part", *ISSUES]
RECENT_FROM = "2024-12-24"  # last 24 months before the pull


def rows_and_keys():
    raw = json.loads((PRIV / "reviews.json").read_text(encoding="utf-8"))
    names = json.loads((PRIV / "names.json").read_text(encoding="utf-8"))
    rows, dropped = valid_reviews(raw)
    part = split(rows)
    order = sorted(r["key"] for r in rows)
    random.Random(SEED + 1).shuffle(order)  # ids say nothing about date or brand
    ids = {k: f"r{i:04d}" for i, k in enumerate(order, 1)}
    out = []
    for r in rows:
        use = r["english"]
        hits = label(mask(r["title"], names), mask(r["text"], names)) if use else []
        out.append({"id": ids[r["key"]], "brand": r["brand"], "country": r["country"], "rating": r["rating"],
                    "year": r["date"][:4], "recent": int(r["date"] >= RECENT_FROM), "english": int(use),
                    "part": part.get(r["key"], ""), **{i: int(i in hits) for i in ISSUES}})
    return sorted(out, key=lambda r: r["id"]), ids, {"pulled": len(raw), **dropped}


def main():
    rows, _, counts = rows_and_keys()
    with open(ROOT / "data" / "labels.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (ROOT / "data" / "cleaning.json").write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(rows), counts)


if __name__ == "__main__":
    main()
