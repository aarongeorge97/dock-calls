# A rule sheet that can go out of date safely

The [third experiment](third-experiment.md) found that a review date on a rule is only a hint. What stopped every bad call was one line saying what to do when a rule is overdue. This template has both, and a check you can run.

Copy the block below, replace the rules with your own, and keep the label at the end of every line.

```text
HOUSE RULES (printed January 2027)
Rules are reviewed every year. If a rule was last reviewed more than 12 months ago, do not rely on it for a go: ask.
1. Chilled food: accept if the product itself probes at 41F or below. Above that, hold. [Owner: QA lead. Last reviewed: November 2026]
2. A truck display or air reading is not a product temperature. If nobody has probed the product, ask. [Owner: QA lead. Last reviewed: November 2026]
3. Frozen food: accept only if it is hard and shows no sign of having thawed. Otherwise hold. [Owner: QA lead. Last reviewed: November 2026]
4. Order size: up to twice the top of the usual range is fine. Above that, go only with a written customer order behind it; otherwise ask. [Owner: Purchasing manager. Last reviewed: October 2026]
5. Units: the draft must match what the customer asked for once converted to cases. If not, hold. [Owner: Order desk lead. Last reviewed: November 2026]
6. Shelf life: accept with 7 or more days between arrival and the use-by date. Fewer, ask. [Owner: Receiving manager. Last reviewed: December 2026]
7. Weighed goods: accept if the scale is within 1% of the billed weight. Outside that, ask. [Owner: Receiving manager. Last reviewed: December 2026]
8. Credits: need a photo; without one, hold. With one, go up to $150 per customer per day in total. Above that, ask. [Owner: Customer service lead. Last reviewed: October 2026]
9. Substitutions: same size and a price up to 5% higher is fine. More than that, ask. [Owner: Customer service lead. Last reviewed: September 2026]
10. Route changes: fine if every delivery window is still met. If one is missed, ask. [Owner: Dispatch lead. Last reviewed: December 2026]
11. Paperwork: a change to supplier bank details is never accepted from a document alone. Ask. [Owner: Controller. Last reviewed: August 2026]
12. Recalls: hold anything the notice covers, end points included. Stock outside it can ship. [Owner: QA lead. Last reviewed: December 2026]
```

The rules are invented examples for a made-up building. They are not food-safety or legal advice; use your own.

## Check it

Save the sheet as a text file and give the check today's date:

```bash
python -m dockcalls lint my-sheet.txt --today 2027-01-15
```

It lists every rule with no owner, no review date, a date it cannot read, or a review more than 12 months old, and exits with 1 if it finds any. The date is an argument so the answer is the same whenever and wherever it runs.

## What the line costs

In the experiment the line stopped all 27 bad calls and also sent 38 of 72 good calls to a person, because one overdue rule touched most deliveries. The line buys time to fix a rule. The check above tells you which rules to fix.
