"""Cleaning, rules, statistics. All review texts here are made up."""
import numpy as np
import pytest

from poolvoc.dataset import is_english, split, valid_reviews
from poolvoc.rules import ISSUES, label, mask, taxonomy
from poolvoc.stats import corrected, first_place, score, shares, stays_ahead, wilson


def row(key, text="Great little machine for a small pool", brand="A", rating=1, title=""):
    return {"key": key, "brand": brand, "country": "us", "rating": rating, "date": "2026-01-01", "title": title, "text": text}


def test_cleaning_drops_empty_and_repeated():
    rows, dropped = valid_reviews([row("a"), row("a", "other words here that are long"), row("b"), row("c", ""),
                                   row("d", brand="B"), row("e", "Bad"), row("f", "Bad")])
    assert sorted(r["key"] for r in rows) == ["a", "d", "e", "f"]
    assert dropped == {"no_text": 1, "repeated_id": 1, "repeated_text": 1}


def test_english_check():
    assert is_english("Garbage")
    assert is_english("Une disaster")  # a single foreign word is not enough to drop a review
    assert is_english("The app is good but the pool robot is not")
    assert not is_english("Le robot ne marche pas et je ne peux pas me connecter avec")
    assert not is_english("\u6cf3\u6c60\u673a\u5668\u4eba")


def test_split_is_low_star_english_only_and_40_60():
    rows = [{**row(f"k{i}"), "english": True} for i in range(50)]
    rows += [{**row("high", rating=3), "english": True}, {**row("french"), "english": False}]
    parts = split(rows)
    assert len(parts) == 50 and list(parts.values()).count("dev") == 20
    assert parts == split(rows[::-1])


@pytest.mark.parametrize("text,issue", [
    ("It won\u2019t connect to my phone", "connection"),
    ("The app cannot find the robot", "pairing"),
    ("I must log in before every swim", "account_login"),
    ("Just a blank screen since the last update", "app_fault"),
    ("There is no way to set a weekly schedule", "control_schedule"),
    ("The unit will not charge any more", "battery_charging"),
    ("It misses the same corners", "missed_spots"),
    ("It does not climb the walls", "wall_climbing"),
    ("The filter is hard to rinse", "filter_cleaning"),
    ("My cousin had to dive in and fetch it", "stranded_offline"),
    ("The motor failed after a month", "robot_breakdown"),
    ("Customer service never replied", "support_returns"),
])
def test_each_issue_is_found(text, issue):
    assert issue in label("", text)


def test_rules_stay_quiet():
    assert label("Rubbish", "Does not work") == []
    assert label("", "Connects quickly and cleans well") == []
    assert "wall_climbing" not in label("", "It broke the firewall settings")


def test_labels_in_order_and_simple_method_is_weaker():
    text = "Cannot log in and it keeps losing connection"
    assert label("", text) == ["connection", "account_login"]
    assert label("", "It keeps signing me out", kind="simple") == []
    assert label("", "It keeps signing me out") == ["account_login"]


def test_title_counts():
    assert label("App crashes", "Every day") == ["app_fault"]


def test_mask_hides_product_names():
    assert mask("My Acme X1 stopped", ["acme x1"]) == "My robot stopped"


def test_taxonomy_complete():
    assert set(ISSUES) == set(taxonomy()["issues"]) and len(ISSUES) == 12
    assert all(v["definition"] and v["simple"] for v in taxonomy()["issues"].values())


def test_wilson_known_value():
    lo, hi = wilson(50, 100)
    assert (round(lo, 4), round(hi, 4)) == (0.4038, 0.5962)
    assert wilson(0, 10)[0] == 0
    with pytest.raises(ValueError):
        wilson(0, 0)


def test_equal_brand_share_ignores_brand_size():
    marks = np.array([[1, 0]] * 9 + [[0, 1]], dtype=bool)
    brands = np.array(["A"] * 9 + ["B"])
    assert shares(marks, brands).tolist() == [0.9, 0.1]
    assert shares(marks, brands, ["A", "B"]).tolist() == [0.5, 0.5]


def test_first_place():
    clear = np.array([[1, 0]] * 40, dtype=bool)
    assert first_place(clear, np.array(["A"] * 40), n_boot=50).tolist() == [1.0, 0.0]
    tie = np.array([[1, 1]] * 10, dtype=bool)
    assert first_place(tie, np.array(["A"] * 10), n_boot=50).tolist() == [0.5, 0.5]
    # redrawing within brands keeps each brand's size, so B can never outgrow A
    marks = np.array([[1, 0]] * 11 + [[0, 1]] * 9, dtype=bool)
    assert first_place(marks, np.array(["A"] * 11 + ["B"] * 9), n_boot=200).tolist() == [1.0, 0.0]


def test_correction_moves_the_share_towards_the_checker():
    truth, guess = np.array([1, 0, 0, 0], dtype=bool), np.array([1, 1, 0, 0], dtype=bool)
    assert corrected(0.5, truth, guess) == 0.25  # rules marked twice as many as the checker


def test_order_can_flip_after_correction():
    truth = np.zeros((20, 2), dtype=bool)
    guess = np.array([[1, 0]] * 20, dtype=bool)  # issue 0 is always a false alarm
    assert stays_ahead((0.6, 0.5), truth, guess, n_boot=50) == 0.0
    assert stays_ahead((0.6, 0.5), truth, truth, n_boot=50) == 1.0


def test_score():
    truth = np.array([[1, 0], [1, 1], [0, 0]], dtype=bool)
    guess = np.array([[1, 0], [1, 0], [0, 1]], dtype=bool)
    s = score(truth, guess)
    assert (s["exact"], s["tp"], s["fp"], s["fn"]) == (1, 2, 1, 1)
    assert s["precision"] == s["recall"] == s["f1"] == 0.667
