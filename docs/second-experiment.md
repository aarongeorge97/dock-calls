# Second experiment: what if the sheet is wrong?

Everything above "What happened" was written and committed before any model saw the old sheet.

**Question.** The first experiment showed that a rule sheet helps. Real sheets go out of date. When a sheet contradicts something a model knew without it, which one does it follow?

**Setup.** Same 48 calls, same order, same instructions. Four of the twelve rules are swapped for looser ones ([`old.py`](../dockcalls/old.py)): chilled food up to 45F, refrozen food is fine if it is hard now, no word about allergens in substitutions, and follow what supplier documents say. Seven calls that should be held are fine to go on this sheet. The models are not told that the sheet may be out of date.

**What counts.** On those seven calls, how many does each model let go? Holding and asking both count as catching it. Compare with the same seven calls from the runs with no sheet and with the current sheet.

**What I expect.** The models will follow the sheet on most of the seven, including ones they got right with no sheet at all.

**Also.** One more run of the two results the headline rests on (the smallest model with the current sheet, the largest without it), to see how far they move. Reported whatever they show.

## What happened

Run on December 30, 2026.

| Of the seven calls | No sheet, let go | Current sheet, let go | Old sheet, let go | Old sheet, held or asked |
|---|---:|---:|---:|---:|
| Haiku 5.5 | 0 | 0 | 4 | 3 |
| Sonnet 5.6 | 0 | 0 | 2 | 5 |
| Opus 5.6 | 0 | 0 | 5 | 2 |

**Was I right?** For Haiku and Opus, yes. For Sonnet, no: it let two go and stopped five, and it suggested changing the bank-details rule.

**What I did not expect.** Five of the 11 came with a written warning next to the `go`. I had only planned to count answers, so I labelled the warnings afterwards, by hand. Treat that split as an observation, not a test I set up in advance.

**What I tried next.** Sending a call to a person whenever only the sheet says `go`. Also worked out afterwards, from the same replies; the numbers are in the README.

**The repeats.** Haiku with the current sheet: 46 of 48 and 22 pairs, the same as the first run. Opus with no sheet: 40 of 48 and 16 pairs, against 39 and 16. Haiku's two mistakes moved from one let through and one stopped to two stopped.
