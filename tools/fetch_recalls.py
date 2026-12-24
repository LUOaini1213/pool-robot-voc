"""Count US recalls of robotic pool cleaners from the public CPSC recall service: results/recalls.json.

Company names are left out on purpose: the point is the hazard, not a maker.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.saferproducts.gov/RestWebServices/Recall?"
QUERIES = [("RecallTitle", "Pool"), ("RecallTitle", "Robotic"), ("ProductName", "Pool"), ("RecallDescription", "robotic")]
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def is_pool_robot(r: dict) -> bool:
    text = " ".join([r["Title"], *(p["Name"] or "" for p in r["Products"])]).lower()
    return "robot" in text and "pool" in text


def first_number(text: str) -> int:
    """'About 22,000 (In addition...)' -> 22000; 'received ten reports' -> 10."""
    m = re.search(r"\d[\d,]*|\b(?:" + "|".join(WORDS) + r")\b", text.lower())
    if not m:
        raise ValueError(f"no number in {text!r}")
    return WORDS.get(m[0]) or int(m[0].replace(",", ""))


def summarise(recalls: list[dict]) -> dict:
    rows = sorted(({"date": r["RecallDate"][:10], "us_units": first_number(r["Products"][0]["NumberOfUnits"]),
                    "reports": first_number(re.search(r"received (.{1,40}?) reports?", r["Injuries"][0]["Name"])[1])}
                   for r in {r["RecallNumber"]: r for r in recalls if is_pool_robot(r)}.values()), key=lambda r: r["date"])
    return {"recalls": len(rows), "us_units": sum(r["us_units"] for r in rows), "reports": sum(r["reports"] for r in rows),
            "years": [r["date"][:4] for r in rows], "source": URL + "format=json", "hazard": "battery, charging cord or adapter overheats"}


def main():
    got = []
    for field, word in QUERIES:
        q = urllib.parse.urlencode({"format": "json", field: word})
        with urllib.request.urlopen(URL + q, timeout=40) as resp:  # fixed https host
            got += json.load(resp)
    out = {"checked_on": sys.argv[1], **summarise(got)}
    (ROOT / "results" / "recalls.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(out)


if __name__ == "__main__":
    main()
