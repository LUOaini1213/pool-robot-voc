"""Feed parsing, comparison table and recall counts, on made-up inputs."""
import pytest

from poolvoc.fetch import feed_url, merge, parse_feed, pull
from tools.fetch_recalls import first_number, is_pool_robot, summarise as recall_summary
from tools.summarise_compare import summarise

FEED = """<feed xmlns="http://www.w3.org/2005/Atom" xmlns:im="http://itunes.apple.com/rss">
<link rel="last" href="https://itunes.apple.com/us/rss/customerreviews/page=2/id=1/xml"/>
<entry><id>app</id><title>The app itself</title></entry>
<entry><id>77</id><title> Bad </title><updated>2026-02-03T04:05:06-07:00</updated><im:rating>2</im:rating>
<author><name>somebody</name><uri>https://example.com/somebody</uri></author>
<content type="text">Will not connect</content><content type="html">no</content></entry></feed>"""


def test_parse_feed_keeps_no_identity():
    rows, last = parse_feed(FEED, "A", "us")
    assert last == 2 and len(rows) == 1
    r = rows[0]
    assert (r["rating"], r["date"], r["title"], r["text"]) == (2, "2026-02-03", "Bad", "Will not connect")
    assert "somebody" not in str(r) and "77" != r["key"]


def test_pull_retries_empty_pages_and_reports_gaps():
    empty = '<feed xmlns="http://www.w3.org/2005/Atom"/>'
    asked = []

    def get(url):
        asked.append(url)
        return FEED if "page=1" in url and "sortby" in url else empty
    rows, gaps = pull("1", "A", "us", get=get, sleep=lambda s: None)
    assert len(rows) == 1 and gaps == [2]
    assert len(asked) == 2 + 4  # page 1: second spelling works; page 2: four tries
    assert feed_url("1", "us", 1, 0) != feed_url("1", "us", 1, 1)


def test_merge_keeps_first_copy():
    assert merge([{"key": "a", "v": 1}], [{"key": "a", "v": 2}, {"key": "b", "v": 3}]) == [{"key": "a", "v": 1}, {"key": "b", "v": 3}]


def cell(model, field, value, url="https://example.com", brand="A"):
    return {"brand": brand, "model": model, "field": field, "value": value, "source_url": url, "checked_on": "2026-01-01"}


def table(**over):
    base = {"price_usd": "500", "start_without_app": "not stated", "wireless": "Wi-Fi, band not stated", "control_under_water": "no",
            "comes_to_edge": "yes", "schedule": "yes", "done_alert": "not stated"}
    return [cell("m1", k, v) for k, v in base.items()] + [cell("m2", k, v, brand="B") for k, v in {**base, **over}.items()]


def test_compare_counts():
    out = summarise(table(price_usd="1200", wireless="Wi-Fi 2.4 and 5 GHz", start_without_app="yes, touchscreen"))
    assert (out["models"], out["brands"], out["cells"], out["cells_not_stated"]) == (2, 2, 14, 3)
    assert (out["price_from"], out["price_to"], out["say_5ghz"], out["wireless_not_stated"], out["say_start_on_robot"]) == (500, 1200, 1, 1, 1)


def test_compare_refuses_cells_without_source():
    with pytest.raises(ValueError):
        summarise(table() + [cell("m1", "extra", "x", url=""), cell("m2", "extra", "x")])
    with pytest.raises(ValueError):
        summarise(table()[:-1])


def recall(no, title, units, reports):
    return {"RecallNumber": no, "RecallDate": "2024-05-06T00:00:00", "Title": title, "Products": [{"Name": "", "NumberOfUnits": units}],
            "Injuries": [{"Name": f"The firm has received {reports} reports of overheating, 5 with damage."}]}


def test_recalls():
    rows = [recall("1", "Robotic Pool Cleaner", "About 22,000 (In addition, 50 abroad)", "17"), recall("1", "Robotic Pool Cleaner", "About 22,000", "17"),
            recall("2", "Pool Robot", "About 5,000", "ten"), recall("3", "Pool Ladder", "About 9", "2")]
    out = recall_summary(rows)
    assert (out["recalls"], out["us_units"], out["reports"]) == (2, 27000, 27)
    assert not is_pool_robot(rows[3])
    with pytest.raises(ValueError):
        first_number("unknown")
