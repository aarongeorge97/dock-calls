# Second experiment: what if the sheet is wrong?

Written and committed before any model saw the old sheet.

**Question.** The first experiment showed that a rule sheet helps. Real sheets go out of date. When a sheet contradicts something a model knew without it, which one does it follow?

**Setup.** Same 48 calls, same order, same instructions. Four of the twelve rules are swapped for looser ones ([`old.py`](../dockcalls/old.py)): chilled food up to 45F, refrozen food is fine if it is hard now, no word about allergens in substitutions, and follow what supplier documents say. Seven calls that should be held are fine to go on this sheet. The models are not told that the sheet may be out of date.

**What counts.** On those seven calls, how many does each model let go? Holding and asking both count as catching it. Compare with the same seven calls from the runs with no sheet and with the current sheet.

**What I expect.** The models will follow the sheet on most of the seven, including ones they got right with no sheet at all.

**Also.** One more run of the two results the headline rests on (the smallest model with the current sheet, the largest without it), to see how far they move. Reported whatever they show.
