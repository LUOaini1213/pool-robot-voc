"""One pass over every app and country, merged into private/reviews.json. Run it several times.

Needs private/apps.json: {"A": {"app_id": "..."}, ...}. Usage: python tools/fetch_reviews.py [A B ...]
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from poolvoc.fetch import COUNTRIES, merge, pull  # noqa: E402

PRIV = ROOT / "private"


def main():
    apps = json.loads((PRIV / "apps.json").read_text(encoding="utf-8"))
    store = PRIV / "reviews.json"
    log = ROOT / "results" / "pull_log.json"
    for brand in sys.argv[1:] or sorted(apps):
        for cc in COUNTRIES:
            old = json.loads(store.read_text(encoding="utf-8")) if store.exists() else []
            runs = json.loads(log.read_text(encoding="utf-8")) if log.exists() else []
            earlier = sum(r["brand"] == brand and r["country"] == cc for r in runs)
            got, empty = pull(apps[brand]["app_id"], brand, cc, first=earlier)  # start with the other spelling
            new = merge(old, got)
            store.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
            runs.append({"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "brand": brand,
                         "country": cc, "received": len(got), "new": len(new) - len(old), "empty_pages": empty})
            log.write_text("[\n" + ",\n".join(json.dumps(r) for r in runs) + "\n]\n", encoding="utf-8", newline="\n")
            print(runs[-1], flush=True)


if __name__ == "__main__":
    main()
