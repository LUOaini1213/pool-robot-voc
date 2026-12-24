"""Draw the 100 untouched low-star reviews for the hand check. Text goes to private/ only, without rule labels.

Also writes a blank sheet with the first 30 for the author to label by hand.
"""
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from poolvoc.dataset import SEED, split, valid_reviews  # noqa: E402
from poolvoc.rules import ISSUES  # noqa: E402
from tools.label_reviews import PRIV, rows_and_keys  # noqa: E402

N, N_AUTHOR = 100, 30


def main():
    rows, _ = valid_reviews(json.loads((PRIV / "reviews.json").read_text(encoding="utf-8")))
    held = sorted(k for k, p in split(rows).items() if p == "held")
    keys = random.Random(SEED + 2).sample(held, N)
    ids = rows_and_keys()[1]
    by = {r["key"]: r for r in rows}
    with open(PRIV / "check_sample.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "id", "title", "text"])
        w.writerows([n, ids[k], by[k]["title"], by[k]["text"]] for n, k in enumerate(keys, 1))
    with open(PRIV / "author_check_30_blank.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "title", "text", *ISSUES, "none_of_these"])
        w.writerows([ids[k], by[k]["title"], by[k]["text"]] + [""] * (len(ISSUES) + 1) for k in keys[:N_AUTHOR])


if __name__ == "__main__":
    main()
