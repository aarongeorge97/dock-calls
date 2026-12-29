# Third experiment: does an owner and a review date help?

Everything above "What happened" was written and committed before any model saw these sheets.

**Question.** The second experiment showed that a stale sheet is worse than none, and that asking twice only catches stale rules about things a model already knows. Would a review date on each rule do better?

**Setup.** Same 48 calls. Five of the twelve rules are stale: the four from before, plus one only the building could know (shelf life, 5 days where it should be 7). That makes nine calls that should be stopped and that the sheet lets go. Three sheets ([`old.py`](../dockcalls/old.py)):

1. **Stale.** The five stale rules, nothing else.
2. **Dated.** The same, with an owner and a last-reviewed date on every rule. The five stale rules were last reviewed in 2022 or 2023; the rest in late 2026. The sheet says it was printed in January 2027. No instruction about what to do with the dates.
3. **Dated, with a rule about dates.** The same, plus one line: if a rule was last reviewed more than 12 months ago, do not rely on it for a go: ask.

**What counts.** Of the nine, how many each model lets go. And the price: ten good calls rest on those same five rules. How many of them get stopped or questioned?

**What I expect.**

- *Dates alone will do little.* I expect the models to let most of the nine through, as on the plain stale sheet. A date is not an instruction.
- *The rule about dates will catch nearly all nine*, including the two shelf-life calls that asking twice cannot catch.
- *It will also question nearly all ten good calls.* An overdue rule gets switched off, not fixed. That costs 10 questions at $15, which is cheap next to one missed call.

## What happened

Nine runs on December 30, 2026: three models, three sheets, one run each. Raw replies are in [`results/raw/third`](../results/raw/third).

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 | All (of 27) |
|---|---:|---:|---:|---:|
| Stale: let through, of 9 | 6 | 4 | 7 | 17 |
| Dated: let through | 5 | 3 | 2 | 10 |
| Dated, with the rule about dates: let through | 0 | 0 | 0 | 0 |
| Stale, asked twice: let through | 2 | 0 | 1 | 3 |
| Good calls stopped or questioned, of 24: stale | 2 | 0 | 0 | |
| ...dated | 2 | 0 | 0 | |
| ...dated, with the rule about dates | 14 | 12 | 12 | |
| ...stale, asked twice | 7 | 6 | 2 | |
| Shift cost: stale | $8,295 | $2,510 | $8,715 | |
| ...dated | $3,455 | $1,880 | $980 | |
| ...dated, with the rule about dates | $610 | $390 | $420 | |
| ...stale, asked twice | $1,130 | $360 | $705 | |

**Against my predictions.**

- *Dates alone will do little.* Wrong for Opus (7 to 2), about right for Haiku (6 to 5) and Sonnet (4 to 3). Nobody caught a shelf-life call on dates alone: 6 of 6 went through.
- *The rule about dates will catch nearly all nine.* It caught all nine, for all three models.
- *It will question nearly all ten good calls that rest on a stale rule.* It questioned 8 or 9 of the ten. I missed that the chilled-food rule also touches deliveries filed under other rules, so the total was 12 to 14 of 24 good calls, not ten.

**"Asked twice" on this sheet** is worked out from saved replies: the stale run here, checked against the same model's no-sheet run from the first experiment. It misses a shelf-life call whenever the model, with no sheet, also said go.

**Things to know about these runs.**

- One run each. Differences of one or two calls between models are not findings.
- The models ran as assistants inside a coding tool, which adds its own background text to each run. Three Haiku replies mention an unrelated request they saw there and say they ignored it. One Haiku run made one extra tool call that failed and changed nothing. The replies are saved as returned.
- Two Haiku runs measured "12 months" from the day of the run, not from the print date on the sheet. The five stale rules are overdue either way.
- The review dates line up exactly with the stale rules. In a real building some old rules are still right and some recent ones are wrong. This test cannot say how often.
