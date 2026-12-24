# Design

Written and committed before any review was read or labelled. Seen so far: only how many reviews
each feed offers and their star counts, which is how the six apps were chosen.

## Who it is for and what it answers

A product manager for robotic pool cleaners who has one week and no access to internal tickets.

1. What do people complain about most in one- and two-star reviews of the companion apps?
2. Which of those problems do competing models already address on paper, and at what price?
3. Which three product changes are worth testing first, and how would each test fail?

## What is studied

- **Apps.** Apps made only for pool-cleaning robots, one per brand, the brand's most-rated app in the
  US App Store. The six brands with the most US ratings under that rule are Brand A to Brand F
  (A has the most ratings). General pool-control apps (pumps, heaters) are out.
- **Countries.** United States, Canada, United Kingdom, Australia. English text only is labelled.
- **Source.** Apple's public customer-review feed, at most 500 recent reviews per app and country.
  The feed often answers with an empty page, so it is pulled several times and merged.
- **Valid review.** Has text, unique Apple review id, and not a repeat of the same text for the same
  brand (texts over 20 characters).

## How reviews are labelled

A review can carry several issues. Keyword rules in `poolvoc/taxonomy.yaml`, no language model.
Eight issues were set in advance: connection, pairing, battery and charging, missed spots, wall
climbing, filter cleaning, robot stranded or offline in the water, support and returns. Four are added
because app reviews are likely to need them: account and login, app faults, scheduling and control,
robot breakdown. Anything else is `other`.

Low-star English reviews are split at random (seed 20261224): 40% to write the rules, 60% untouched.
The rules are committed first. Then 100 reviews are drawn from the untouched 60%.

## How we know the labels are right

- An AI assistant reads the 100 reviews without seeing the rule labels, writes its own, and only then
  compares. It also wrote the rules, so this is a check, not an independent one. A blank sheet of
  30 of them is left for the author to label by hand.
- Scores: exact match of the whole issue set; precision, recall and F1 over all issue marks.
- **Simple method for comparison:** one or two obvious words per issue (`connect`, `battery`, ...).

## How complaints are ranked

- Main number: share of one- and two-star reviews that mention the issue, with a 95% Wilson interval.
- One brand may supply most reviews. So the ranking is repeated with every brand weighted equally, and
  with only the last 24 months. If the top issue changes, both answers are reported in the headline.
- 2,000 bootstrap resamples, stratified by brand, give how often each issue ranks first.
- A brand with fewer than 30 low-star reviews gets counts but no ranking.

## What counts as failure

- Fewer than 600 valid reviews: the study is not reported as planned.
- F1 below 0.70, or not better than the simple method: rule labels are not used for headlines.
- Precision below 0.60 for an issue with 5 or more rule marks in the 100: that issue is shown but not
  used to support a product opportunity.
- Top issue first in under 80% of resamples: written as "no clear top complaint".

## Comparison table, recalls, opportunities

- 6 to 8 current models. Price and features from the brand's own site only, each cell with its URL and
  date. Not found means `not stated`, never "no".
- Recalls: US Consumer Product Safety Commission public records, described for the whole category.
- Three opportunities, each with one number as evidence and one test with a pass mark set in advance.

## Limits known at the start

People who review a companion app mostly write about the app. Reviews are self-selected. The shares say
what reviewers complain about, not how often robots fail, and not how good a robot is.

## What stays private

Apple's terms cover the review text. The repository holds labels and statistics only: no text, no brand
names, no app ids, and only the year of each review. Texts, the named comparison table and the named
one-page brief stay on the author's machine.

## Changes after the first commit

- 2026-12-24, before any review was read: the app first picked as Brand B turned out to be a thermostat
  app from a maker that also sells pool robots. It broke the "only for pool robots" rule and was dropped.
  The remaining brands moved up one letter and the next brand by US ratings became Brand F.
- After the ranking was known: the issues behind each product change were grouped (app failure or log-in;
  connection or pairing; control, schedule or status). Shares for the groups count a review once.
- While writing the rules, before the check: a bare "does not work" was set to `other`, so that vague reviews cannot
  decide the top complaint. The rules were not changed after the check.
- After the results were known, in a second review of the work: the shares of the top problems were also corrected for
  the gap between rules and checker. This removed the claim that app failures come first. It is an added check.
- The optional look at 2023 retail reviews was dropped. The data set's page states no licence.
