# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens reviewed as images: qa/screenshots/desktop-home.png (first QA run), and crops of phone-text-250.png and tablet-text-200.png (third QA run). 3 screenshots opened in total.

## Audit

Light slop: the page was built against the signs list, so the audit found 4 signs, all fixed.

| Sign | Where | Fix |
|---|---|---|
| Chart dots overlapping and a wide empty band left of the data | gap chart, desktop | one row per seed with its label, a stem from zero, the interval as a band behind the rows, chart capped at 48rem |
| Status line "Saved results loaded" in body size above the title | top of page | kept as a live status, set in small muted heading type |
| Auto hyphenation splitting words in the first-screen finding ("train-ing") | lead paragraphs | hyphens off in the lead |
| Title wider than a 390px phone at 250% text (QA overflow by 5px) | h1 | smaller heading steps under 30rem |

Checked and not present: gradients, glows, gradient text, colored borders, emoji, uppercase tracked labels, weight 800 or 900, pills, badges, exclamation marks, hype words, animated or pulsing elements, more than one accent. The accent (#28485c) appears only on GraB marks, the primary action and focus.

## Direction kept

Lab-notebook paper with one ruler-like moment: the walk ledger, bars from a zero line for the largest prefix-sum norm, GraB in slate and random reshuffling in grey. Same three marks in the ledger, the evidence sheet and the chart.

## Enlarged text

Both enlarged-text screenshots read in one column with no clipped or squeezed text: tablet at 200% and phone at 250%. Card paragraphs hyphenate at 250%, which keeps long words inside the 390px column.

## QA runs

Run 1: 4 failures (phone 250% overflow, reduced-motion hidden play button overridden by display rule, Lighthouse CLS on mobile and desktop). Run 2: 2 failures (a visually hidden status flagged as a squeezed column). Run 3: 41 of 41 passed. Run 4, after adding a setting-named heading over our reproduction inside the paper card: 41 of 41 passed. Earlier reports are in qa/history/.
