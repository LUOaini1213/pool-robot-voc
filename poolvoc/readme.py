"""Write README.md from the result files, so no number in it is typed by hand."""
from __future__ import annotations

import json
from pathlib import Path

COUNTRY = {"us": "US", "ca": "Canada", "gb": "UK", "au": "Australia"}


def render(root: Path, res: dict) -> str:
    cov, rank, chk, ev = res["coverage"], res["ranking"], res["label_check"], res["evidence"]
    cmp_, rec, mut = (json.loads((root / "results" / f"{n}.json").read_text(encoding="utf-8"))
                      for n in ("compare", "recalls", "mutation"))
    t = rank["table"]
    by = {r["issue"]: r for r in t}
    top, second = t[0], t[1]
    eq = sorted(t, key=lambda r: -r["equal_brand_share"])
    a = cov["low_star_english_by_brand"]["A"]
    o1, o2, o3 = ev["controls_without_app"], ev["setup_that_explains"], ev["status_you_can_trust"]
    fix, seen = chk["corrected_share"], chk["checked_by_brand"]
    third, fourth = t[2], t[3]
    issues = "\n".join(f"| {r['title']} | {r['reviews']} | {r['share']}% ({r['low']} to {r['high']}) | "
                       f"{r['equal_brand_share']}% | {r['recent_share']}% | {_check(chk['per_issue'][r['issue']])} |" for r in t)
    brands = "\n".join(f"| {b} | " + " | ".join(str(c[k]) for k in COUNTRY) + f" | {sum(c.values())} | "
                       f"{cov['low_star_english_by_brand'][b]} | {_top(rank, by, b)} |" for b, c in cov["by_brand_country"].items())
    parts = ("battery_charging", "missed_spots", "wall_climbing", "filter_cleaning")
    hardware, reader_hw = max(by[i]["share"] for i in parts), max(chk["per_issue"][i]["reader"] for i in parts)
    return f"""# What buyers of pool-cleaning robots complain about in app reviews

This project sorts {cov['valid_reviews']:,} public App Store reviews of six robotic pool cleaner apps by the problem they describe.
Three app problems lead the one- and two-star reviews: app failures ({top['share']}%), lost connections ({second['share']}%) and log-in trouble ({third['share']}%).
They are too close to say which comes first: the order changes when brands count equally or labelling errors are corrected.
These are app reviews: they show what reviewers complain about, not how often robots fail or how well they clean.

Brands are called Brand A to Brand F here. Review texts, brand names and app ids are not in this repository.

## Findings

{rank['n']} low-star (one- and two-star) English reviews. One review can name several problems.

| Problem | Reviews | Share (95% range) | Share if each brand counts equally | Last 24 months | Rules right in the check |
|---|---:|---:|---:|---:|---:|
{issues}

- **The answer depends on Brand A.** It supplies {a} of the {rank['n']} reviews. If the four ranked brands count equally,
  the leader is "{eq[0]['title'].lower()}" ({eq[0]['equal_brand_share']}%) just ahead of "{eq[1]['title'].lower()}" ({eq[1]['equal_brand_share']}%).
  It ranks first in only {eq[0]['first_equal_brand']}% of redraws, so there is no clear single top complaint across brands.
- **It also depends on labelling errors.** In the 100 checked reviews the rules marked app failure {chk['per_issue'][top['issue']]['rules']} times and the checker {chk['per_issue'][top['issue']]['reader']};
  for connection it was {chk['per_issue'][second['issue']]['rules']} and {chk['per_issue'][second['issue']]['reader']}. Corrected for these gaps, connection is about {fix[second['issue']]:.0f}%, log-in trouble {fix[third['issue']]:.0f}% and app failure {fix[top['issue']]:.0f}%.
  App failure stays ahead of connection in only {chk['first_stays_ahead_of_second']:.0f}% of redraws. The fourth problem stays far behind at {fix[fourth['issue']]:.0f}%.
- **The robot itself is rarely the subject.** The rules find battery, missed spots, walls and filter in {hardware}% or less each,
  and the checker found each in at most {reader_hw} of 100 reviews. That says little about the machines: people write app reviews when the app fails.
- The rules found none of these problems in {rank['no_issue_share']}% of low-star reviews.

"Rules right in the check" is the share of the rule's marks that the checker agreed with, on 100 reviews. A dash means fewer than five marks.

## Reviews by brand and country

| Brand | {' | '.join(COUNTRY.values())} | All | Low-star, English | Most common problem in low-star reviews |
|---|---:|---:|---:|---:|---:|---:|---|
{brands}

Brands with fewer than 30 low-star reviews are counted but not ranked. Apple's feed gives at most 500 recent reviews
per app and country; only Brand A in the US reaches that cap. Reviews date from {cov['years'][0]} to {cov['years'][1]}.

## Three product changes worth testing

| Change | Evidence from low-star reviews | What {cmp_['models']} current models say | Test, with the pass mark set first |
|---|---|---|---|
| Core controls that work without the app: start and mode buttons on the robot, local Bluetooth control with no account | {o1['share']}% ({o1['reviews']} of {o1['of']}) name an app failure or log-in trouble | {cmp_['say_start_on_robot']} of {cmp_['models']} product pages describe starting on the robot itself | 12 owners, phone logged out and router off, asked to start a floor clean. Pass: 10 finish within 60 seconds |
| Set-up that names the cause: checks Wi-Fi band, signal and distance, and falls back to Bluetooth | {o2['share']}% ({o2['reviews']} of {o2['of']}) name connection or pairing | {cmp_['say_5ghz']} state 5 GHz Wi-Fi, {cmp_['say_24ghz_only']} says 2.4 GHz only, {cmp_['say_bluetooth_only']} mention only Bluetooth, {cmp_['wireless_not_stated']} do not state the band | 12 people, five deliberately broken home networks, old and new flow. Pass: 80% connect first time and at least 30 points better than the old flow |
| Status people can trust: battery, time left, finished and stuck alerts, saved mode and weekly plan | {o3['share']}% ({o3['reviews']} of {o3['of']}) name control, schedule or status | {cmp_['say_done_alert']} of {cmp_['models']} mention an alert when cleaning ends; {cmp_['say_schedule']} mention a schedule | 10 owners, two weeks, app status compared with a poolside camera. Pass: 95% of alerts correct and within 2 minutes |

The tests are proposals. None has been run.

**Safety limit for all three.** US records list {rec['recalls']} recalls of robotic pool cleaners ({', '.join(rec['years'])}), about {rec['us_units']:,} units and
{rec['reports']} reports of overheating, melting or fire. All three concern the battery, the charging cord or the adapter.
A change that touches charging needs its own safety test first. Counted across the category, no maker singled out.

## How far to trust the labels

Keyword rules label each review; no language model is used. The rules were written on 40% of the low-star reviews and
committed. Then 100 of the other 60% were **reviewed by an AI assistant**, which did not see the rule labels.
The same assistant wrote the rules, so this is not an independent check. A 30-review check by the author is still to be done.

| | Same full set of problems | Precision | Recall | F1 (balance of the two) |
|---|---:|---:|---:|---:|
| Keyword rules | {chk['rules']['exact']} of 100 ({chk['rules']['exact_ci'][0]:.0f} to {chk['rules']['exact_ci'][1]:.0f}) | {chk['rules']['precision']} | {chk['rules']['recall']} | {chk['rules']['f1']} |
| Simple method: one or two obvious words per problem | {chk['simple']['exact']} of 100 ({chk['simple']['exact_ci'][0]:.0f} to {chk['simple']['exact_ci'][1]:.0f}) | {chk['simple']['precision']} | {chk['simple']['recall']} | {chk['simple']['f1']} |

Shares hold up better than single labels. In the 100, the rules found the three groups above in {o1['check_rules']}, {o2['check_rules']} and {o3['check_rules']}
reviews; the checker found {o1['check_reader']}, {o2['check_reader']} and {o3['check_reader']}. The rules over-count app failures ({chk['per_issue']['app_fault']['rules']} against {chk['per_issue']['app_fault']['reader']}).
Of the 100, {seen['A']} are about Brand A and only {seen['B'] + seen['C']} about Brands B and C, so the equal-brand column is barely checked.
Labels for battery, missed spots, walls, filter and stranded robots are too rare in the check to be trusted.

## Limits

- App Store only, English only, self-selected reviewers, four countries.
- One app per brand. Other apps of the same brand were left out.
- Model prices and features come from the brands' own sites on {cmp_['checked_on'][0]}, during holiday sales: ${cmp_['price_from']:,} to ${cmp_['price_to']:,}.
  {cmp_['cells_not_stated']} of {cmp_['cells']} cells are "not stated", which does not mean the feature is missing.
- The grouping of problems into three changes was chosen after the ranking was known.

## Run it

```
pip install -r requirements.txt
python run.py          # rebuilds results/ and this README from data/labels.csv
python -m pytest -q
python tools/mutation_check.py   # breaks the code {mut['mutations']} ways; {mut['caught']} were caught by the tests
```

Labels can be recomputed; review texts cannot be shared, so re-labelling needs your own pull:
see `tools/fetch_reviews.py` and `tools/label_reviews.py`. The method was written down first in [docs/design.md](docs/design.md).

Code: MIT, Wenjie Luo. Reviews belong to their authors and are covered by Apple's terms. Recall data: US Consumer Product
Safety Commission, public domain. Built with AI assistance.

## 中文摘要

1. 整理了六个泳池清洁机器人应用在美、加、英、澳四国的 {cov['valid_reviews']:,} 条苹果商店公开评论，按问题分类。
2. 一、二星评论里，{top['share']}% 说应用闪退、卡死或停用，{second['share']}% 说连不上或老断线，{by['account_login']['share']}% 说登录有问题；三者太接近，分不出第一。
3. 其中约三分之二来自同一个品牌；四个品牌各算一份，或按复查结果校正规则误差后，连接问题都略高于应用故障。
4. 分类用关键词规则，抽 100 条由 AI 助手复查，F1 为 {chk['rules']['f1']}；本人复查 30 条待做。
5. 应用评论不等于机器口碑；三个产品改进方向都写了验证办法，还没有做过测试。
"""


def _check(p: dict) -> str:
    return f"{p['both']} of {p['rules']}" if p["rules"] >= 5 else "-"


def _top(rank: dict, by: dict, brand: str) -> str:
    if brand not in rank["per_brand"]:
        return "not ranked"
    i = rank["per_brand"][brand]["issues"][0]
    return f"{by[i['issue']]['title']}, {i['share']}% ({i['low']} to {i['high']})"
