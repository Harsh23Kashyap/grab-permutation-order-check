# UI spec: GraB on MNIST logistic regression

## Audience and job

A reader who knows SGD and wants to know two things in under a minute: what the GraB paper (arXiv 2205.10733v3, NeurIPS 2022) set out to show, and whether its logistic regression result held when we ran it again on 7 sealed seeds. The page's one job is to let that reader pick a seed, see the loss and the prefix-sum evidence for it, compare GraB with random reshuffling or shuffle once, and export that comparison.

## Direction (from the research object)

- Product: a study page for one ordering result in SGD, for ML researchers.
- Character: exact, quiet, a little lab-notebook.
- World: a training log printed on paper, a ruler laid across it. The thing GraB changes is how far the running sum of centered gradients wanders from zero in one epoch. A random order lets it wander; GraB's balanced order keeps it near zero.
- Moment: the walk ledger, one bar per method for the largest prefix-sum norm of the chosen seed, drawn from zero on one shared scale.
- Signature: the GraB bar in slate, random reshuffling in grey, shuffle once as a grey outline. The same three marks are used in the ledger, the evidence sheet and the strip chart, and nowhere else.

## Type pairing

Seravek for headings and labels (weights 400 and 500, sentence case), Iowan Old Style for text, Menlo for seeds and figures with tabular numbers. Fallbacks: Gill Sans Nova, Calibri; Palatino Linotype, P052; Consolas. No web fonts are downloaded.

## Palette with contrast

Measured by `prt contrast palette.json` (WCAG ratio, light and dark):

- Text `#22262a` on paper `#f7f6f2`; muted text `#50565c` on paper.
- Accent slate `#28485c` (GraB, focus ring, primary button); registered with a CIEDE2000 distance of at least 15 from the registry window.
- Random reshuffling grey `#6b7076`, hairline `#d6d2c8` (decorative only, no contrast claim).
- Dark: text `#e7e5e0` on `#15181b`, muted `#a7abb0`, accent `#8db2c8`, random reshuffling `#8f949a`.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48. Cards pad 24, page edge 24 (16 on phones). Space inside a group is smaller than between groups.

## Layout archetype

Walk-ledger split. First screen: question, what the paper showed and our finding with its denominator on the left; the walk ledger for one saved seed (1000) on the right with one action under it ("Open the seed bench"). Then the paper half beside our half, each under a heading that names its setting. Then the seed bench: seed list, evidence sheet, compare picker, step-through, export, and the one measured chart (per-seed gap D with the mean and 95% interval). Then closed disclosures: methods, limits, evidence, sources and licenses.

```
| question, paper, finding  | walk ledger (seed 1000) |
| paper half                | our half                |
| seed list | evidence sheet + compare | gap strip    |
| disclosures ...                                     |
```

## Control states

Buttons and the seed list: idle (hairline), hover (surface step, inside `@media (hover:hover)`), focus (2px slate outline, offset 2), pressed and selected (`aria-pressed="true"`, slate fill with paper text), disabled (muted text, no fill). Loading uses `aria-busy` with a status line; a failed load shows the reason and a Retry button.

## Motion

One user-started step-through of the 7 seeds, 1.2 s a step, finite, pausable, paused when the tab is hidden. Under reduced motion the play control is hidden and the seed list is the only path. No other animation.

## Copy tone

Plain statements with denominators. Setting named in every heading that carries a claim. The shuffle-once difference sits in our half and is described as a difference in setup, not as a headline.

## References used

1. Unslop, Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list: decided sentence-case labels, no glow or gradients, one accent used on GraB only.
2. The GraB paper's own Figure 2(a): decided that the three methods keep one fixed visual identity each, and that the chart shows a measured quantity, not a decorative curve.
3. A printed training log with a steel ruler: decided the paper tint and the bars drawn from a zero line.
4. The /ui skill spacing and type scale: decided the 4px steps and the 1.25 type ratio.
