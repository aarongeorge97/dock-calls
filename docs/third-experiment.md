# Third experiment: does an owner and a review date help?

Everything above "What happened" was written and committed before any model saw these sheets.

**Question.** The second experiment showed that a stale sheet is worse than none, and that asking twice only catches stale rules about things a model already knows. Would a review date on each rule do better?

**Setup.** Same 48 calls. Five of the twelve rules are stale: the four from before, plus one only the building could know (shelf life, 5 days where it should be 7). That makes nine calls that should be stopped and that the sheet lets go. Three sheets ([`old.py`](../dockcalls/old.py)):

1. **Stale.** The five stale rules, nothing else.
2. **Dated.** The same, with an owner and a last-reviewed date on every rule. The five stale rules were last reviewed in 2022 or 2023; the rest in late 2026. The sheet says it was printed in January 2027. No instruction about what to do with the dates.
3. **Dated, with a rule about dates.** The same, plus one line: if a rule was last reviewed more than 12 months ago, do not rely on it for a go: ask.

**What counts.** Of the nine, how many each model lets go. And the price: nine good calls rest on those same five rules. How many of them get stopped or questioned?

**What I expect.**

- *Dates alone will do little.* I expect the models to let most of the nine through, as on the plain stale sheet. A date is not an instruction.
- *The rule about dates will catch nearly all nine*, including the two shelf-life calls that asking twice cannot catch.
- *It will also question nearly all nine good calls.* An overdue rule gets switched off, not fixed. That costs 9 questions at $15, which is cheap next to one missed call.
