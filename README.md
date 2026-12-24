# What buyers of pool-cleaning robots complain about in app reviews

This project sorts 1,301 public App Store reviews of six robotic pool cleaner apps by the problem they describe.
Three app problems lead the one- and two-star reviews: app failures (40.0%), lost connections (35.2%) and log-in trouble (30.8%).
They are too close to say which comes first: the order changes when brands count equally or labelling errors are corrected.
These are app reviews: they show what reviewers complain about, not how often robots fail or how well they clean.

Brands are called Brand A to Brand F here. Review texts, brand names and app ids are not in this repository.

## Findings

916 low-star (one- and two-star) English reviews. One review can name several problems.

| Problem | Reviews | Share (95% range) | Share if each brand counts equally | Last 24 months | Rules right in the check |
|---|---:|---:|---:|---:|---:|
| App crashes, hangs or stops working | 366 | 40.0% (36.8 to 43.2) | 29.0% | 38.6% | 32 of 45 |
| Connection drops or fails | 322 | 35.2% (32.1 to 38.3) | 30.6% | 34.0% | 27 of 30 |
| Log-in or account trouble | 282 | 30.8% (27.9 to 33.9) | 28.2% | 33.8% | 25 of 26 |
| Control, schedule or status missing or wrong | 157 | 17.1% (14.8 to 19.7) | 16.5% | 14.5% | 11 of 15 |
| Support, warranty and returns | 124 | 13.5% (11.5 to 15.9) | 15.8% | 13.0% | 10 of 14 |
| First set-up or pairing fails | 65 | 7.1% (5.6 to 8.9) | 4.8% | 6.0% | 6 of 7 |
| Robot stops working or breaks | 50 | 5.5% (4.2 to 7.1) | 6.3% | 4.8% | - |
| Robot stranded or unreachable in the water | 41 | 4.5% (3.3 to 6.0) | 8.0% | 4.6% | - |
| Misses spots or cleans poorly | 25 | 2.7% (1.9 to 4.0) | 6.6% | 2.7% | - |
| Walls and waterline | 21 | 2.3% (1.5 to 3.5) | 3.5% | 2.4% | - |
| Battery and charging | 13 | 1.4% (0.8 to 2.4) | 3.2% | 1.4% | - |
| Filter and debris basket | 6 | 0.7% (0.3 to 1.4) | 2.0% | 0.5% | - |

- **The answer depends on Brand A.** It supplies 613 of the 916 reviews. If the four ranked brands count equally,
  the leader is "connection drops or fails" (30.6%) just ahead of "app crashes, hangs or stops working" (29.0%).
  It ranks first in only 55.0% of redraws, so there is no clear single top complaint across brands.
- **It also depends on labelling errors.** In the 100 checked reviews the rules marked app failure 45 times and the checker 37;
  for connection it was 30 and 32. Corrected for these gaps, connection is about 37%, log-in trouble 33% and app failure 32%.
  App failure stays ahead of connection in only 14% of redraws. The fourth problem stays far behind at 16%.
- **The robot itself is rarely the subject.** The rules find battery, missed spots, walls and filter in 2.7% or less each,
  and the checker found each in at most 3 of 100 reviews. That says little about the machines: people write app reviews when the app fails.
- The rules found none of these problems in 11.0% of low-star reviews.

"Rules right in the check" is the share of the rule's marks that the checker agreed with, on 100 reviews. A dash means fewer than five marks.

## Reviews by brand and country

| Brand | US | Canada | UK | Australia | All | Low-star, English | Most common problem in low-star reviews |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 500 | 55 | 21 | 225 | 801 | 613 | App crashes, hangs or stops working, 45.4% (41.5 to 49.3) |
| B | 102 | 6 | 1 | 3 | 112 | 30 | Connection drops or fails, 33.3% (19.2 to 51.2) |
| C | 93 | 14 | 0 | 24 | 131 | 46 | Log-in or account trouble, 37.0% (24.5 to 51.4) |
| D | 188 | 14 | 4 | 15 | 221 | 193 | Log-in or account trouble, 45.1% (38.2 to 52.1) |
| E | 26 | 1 | 0 | 0 | 27 | 26 | not ranked |
| F | 8 | 1 | 0 | 0 | 9 | 8 | not ranked |

Brands with fewer than 30 low-star reviews are counted but not ranked. Apple's feed gives at most 500 recent reviews
per app and country; only Brand A in the US reaches that cap. Reviews date from 2019 to 2026.

## Three product changes worth testing

| Change | Evidence from low-star reviews | What 8 current models say | Test, with the pass mark set first |
|---|---|---|---|
| Core controls that work without the app: start and mode buttons on the robot, local Bluetooth control with no account | 60.5% (554 of 916) name an app failure or log-in trouble | 2 of 8 product pages describe starting on the robot itself | 12 owners, phone logged out and router off, asked to start a floor clean. Pass: 10 finish within 60 seconds |
| Set-up that names the cause: checks Wi-Fi band, signal and distance, and falls back to Bluetooth | 39.0% (357 of 916) name connection or pairing | 2 state 5 GHz Wi-Fi, 1 says 2.4 GHz only, 2 mention only Bluetooth, 3 do not state the band | 12 people, five deliberately broken home networks, old and new flow. Pass: 80% connect first time and at least 30 points better than the old flow |
| Status people can trust: battery, time left, finished and stuck alerts, saved mode and weekly plan | 17.1% (157 of 916) name control, schedule or status | 2 of 8 mention an alert when cleaning ends; 5 mention a schedule | 10 owners, two weeks, app status compared with a poolside camera. Pass: 95% of alerts correct and within 2 minutes |

The tests are proposals. None has been run.

**Safety limit for all three.** US records list 3 recalls of robotic pool cleaners (2023, 2025, 2026), about 59,660 units and
46 reports of overheating, melting or fire. All three concern the battery, the charging cord or the adapter.
A change that touches charging needs its own safety test first. Counted across the category, no maker singled out.

## How far to trust the labels

Keyword rules label each review; no language model is used. The rules were written on 40% of the low-star reviews and
committed. Then 100 of the other 60% were **reviewed by an AI assistant**, which did not see the rule labels.
The same assistant wrote the rules, so this is not an independent check. A 30-review check by the author is still to be done.

| | Same full set of problems | Precision | Recall | F1 (balance of the two) |
|---|---:|---:|---:|---:|
| Keyword rules | 51 of 100 (41 to 61) | 0.777 | 0.767 | 0.772 |
| Simple method: one or two obvious words per problem | 30 of 100 (22 to 40) | 0.693 | 0.467 | 0.558 |

Shares hold up better than single labels. In the 100, the rules found the three groups above in 63, 35 and 15
reviews; the checker found 60, 39 and 14. The rules over-count app failures (45 against 37).
Of the 100, 74 are about Brand A and only 4 about Brands B and C, so the equal-brand column is barely checked.
Labels for battery, missed spots, walls, filter and stranded robots are too rare in the check to be trusted.

## Limits

- App Store only, English only, self-selected reviewers, four countries.
- One app per brand. Other apps of the same brand were left out.
- Model prices and features come from the brands' own sites on 2026-12-24, during holiday sales: $499 to $2,299.
  26 of 120 cells are "not stated", which does not mean the feature is missing.
- The grouping of problems into three changes was chosen after the ranking was known.

## Run it

```
pip install -r requirements.txt
python run.py          # rebuilds results/ and this README from data/labels.csv
python -m pytest -q
python tools/mutation_check.py   # breaks the code 21 ways; 21 were caught by the tests
```

Labels can be recomputed; review texts cannot be shared, so re-labelling needs your own pull:
see `tools/fetch_reviews.py` and `tools/label_reviews.py`. The method was written down first in [docs/design.md](docs/design.md).

Code: MIT, Wenjie Luo. Reviews belong to their authors and are covered by Apple's terms. Recall data: US Consumer Product
Safety Commission, public domain. Built with AI assistance.

## 中文摘要

1. 整理了六个泳池清洁机器人应用在美、加、英、澳四国的 1,301 条苹果商店公开评论，按问题分类。
2. 一、二星评论里，40.0% 说应用闪退、卡死或停用，35.2% 说连不上或老断线，30.8% 说登录有问题；三者太接近，分不出第一。
3. 其中约三分之二来自同一个品牌；四个品牌各算一份，或按复查结果校正规则误差后，连接问题都略高于应用故障。
4. 分类用关键词规则，抽 100 条由 AI 助手复查，F1 为 0.772；本人复查 30 条待做。
5. 应用评论不等于机器口碑；三个产品改进方向都写了验证办法，还没有做过测试。
