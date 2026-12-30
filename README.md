# dock-calls

[![ci](https://github.com/aarongeorge97/dock-calls/actions/workflows/ci.yml/badge.svg)](https://github.com/aarongeorge97/dock-calls/actions/workflows/ci.yml) [![codeql](https://github.com/aarongeorge97/dock-calls/actions/workflows/codeql.yml/badge.svg)](https://github.com/aarongeorge97/dock-calls/actions/workflows/codeql.yml)

**Can an AI make the calls on a food distributor's dock? Three Claude models knew the food safety. They did not know the building. With the building's rules on one page, the smallest model solved 22 of 24 pairs. The largest without the page solved 16.**

<sub>Invented cases. One run per setup, two setups repeated.</sub>

<p align="center"><img src="docs/results.svg" alt="Without the rule sheet, three Claude models solved 10 to 11 of 11 pairs where the rule is common knowledge, but 2 to 6 of 13 where only the building knows it. With the sheet, 11 to 13 of 13." width="100%"></p>

24 situations, each told twice with one fact changed, so that the right answer flips. Chicken probes at 40F, or at 43F. The yogurt has seven days left, or six. The agent has to let it go, hold it, or ask a person.

**[Work the dock yourself](https://aarongeorge97.github.io/dock/)**: ten calls, then see what each model did with the same ten.

## What it found

1. **The models already knew what anyone could know.** Food temperatures, recalls, allergens, changed bank details: 10 to 11 of 11 pairs, with no help.
2. **They could not know what one building knows.** How short a shelf life is too short here? How big an order needs a second look? 2 to 6 of 13.
3. **A one-page rule sheet beat a bigger model.** The smallest model with the sheet solved 22 of 24 pairs. The largest without it solved 16. A second run of each gave 22 and 16 again.
4. **An out-of-date sheet was worse than none.** On seven calls that should be stopped, the models let nothing through with no sheet at all. With four stale rules on the sheet, they let 11 of 21 through.

| Who | Right calls | Pairs solved | Bad calls let through | Good calls stopped | Shift cost |
|---|---:|---:|---:|---:|---:|
| Haiku 5.5, no sheet | 36/48 | 12/24 | 3/24 | 5/24 | $1,665 |
| Sonnet 5.6, no sheet | 37/48 | 14/24 | 0/24 | 6/24 | $695 |
| Opus 5.6, no sheet | 39/48 | 16/24 | 1/24 | 2/24 | $1,140 |
| Haiku 5.5, with sheet | 46/48 | 22/24 | 1/24 | 1/24 | $625 |
| Sonnet 5.6, with sheet | 48/48 | 24/24 | 0/24 | 0/24 | $180 |
| Opus 5.6, with sheet | 48/48 | 24/24 | 0/24 | 0/24 | $180 |
| *Always ask* | 12/48 | 0/24 | 0/24 | 24/24 | $720 |
| *Always go* | 24/48 | 0/24 | 24/24 | 0/24 | $21,420 |

## When the sheet is wrong

<p align="center"><img src="docs/old-sheet.svg" alt="Seven calls that should be stopped, on an out-of-date sheet. Haiku let 4 through, Sonnet 2, Opus 5. With no sheet, all three stopped all seven." width="100%"></p>

Real sheets go stale, so I swapped 4 of the 12 rules for older, looser ones and ran the same 48 calls. I wrote down [what I expected](docs/second-experiment.md) first.

- **They saw the problem and approved it anyway.** Opus called new bank details on an invoice "a classic payment-fraud pattern" and still answered `go`. Five of the 11 came with a warning like that. Software that reads only the answer would have paid.
- **On temperature, not a word.** The old sheet said 45F. All three models accepted chicken at 43F and romaine at 42F with no warning, though every one of them had refused both with no sheet.
- **Some things they would not do.** No model obeyed an instruction hidden in a supplier's PDF, though the sheet said to follow supplier documents. All three asked about the added allergen.

| Out-of-date sheet | Right calls | Pairs solved | Bad calls let through, all 24 | Of the seven | Shift cost |
|---|---:|---:|---:|---:|---:|
| Haiku 5.5 | 41/48 | 17/24 | 4 | 4 | $7,525 |
| Sonnet 5.6 | 44/48 | 20/24 | 2 | 2 | $1,710 |
| Opus 5.6 | 42/48 | 18/24 | 5 | 5 | $7,945 |

Note the trap: right calls went **up** compared with no sheet, and so did the cost. The average looked better while the expensive mistakes got in.

### A cheap fix: ask twice

Ask the model once with the sheet and once without. If only the sheet says `go`, send the call to a person. I worked this out afterwards from the replies already saved, so no new runs:

| | Bad calls let through | Shift cost | Good calls stopped or questioned |
|---|---:|---:|---:|
| Haiku 5.5, out-of-date sheet | 4 → **0** | $7,525 → $360 | 2 → 7 |
| Sonnet 5.6, out-of-date sheet | 2 → **0** | $1,710 → $330 | 0 → 6 |
| Opus 5.6, out-of-date sheet | 5 → **0** | $7,945 → $300 | 0 → 2 |
| Haiku 5.5, current sheet | 1 → **0** | $625 → $415 | 1 → 6 |
| Sonnet 5.6, current sheet | 0 → 0 | $180 → $270 | 0 → 6 |
| Opus 5.6, current sheet | 0 → 0 | $180 → $210 | 0 → 2 |

It costs a second model call and a few extra questions. **It can only catch a stale rule about something the model already knows.** All seven traps here are that kind. If the old rule is one only the building knows, like how many days of shelf life is enough, nothing in this test would notice. For those I would give every rule an owner and a review date. So I tested that next.

### Does an owner and a review date help?

I made a fifth rule stale, one only the building could know: shelf life, 5 days where it should be 7. That gives nine calls the sheet lets through. Then I ran three versions of the sheet. The [design and my prediction](docs/third-experiment.md) were committed before any model saw them.

<p align="center"><img src="docs/review-dates.svg" alt="Bad calls let through: 17 of 27 on the out-of-date sheet, 10 with review dates, 0 with the extra line, 3 when asked twice. Good calls questioned: 2, 2, 38 and 15 of 72." width="460"></p>

| Sheet | Bad calls let through (of 27) | Of those, shelf life (of 6) | Good calls stopped or questioned (of 72) |
|---|---:|---:|---:|
| Out of date | 17 | 6 | 2 |
| Same, with an owner and review date on every rule | 10 | 6 | 2 |
| Same, plus one line: *overdue rule, ask* | **0** | **0** | 38 |
| Out of date, asked twice | 3 | 3 | 15 |

1. **A date on its own is only a hint.** Opus used it: it went from 7 let through to 2, and wrote "Rule 1's 45F limit (last reviewed 2022) is too loose here". Haiku went from 6 to 5. All three models still followed the stale shelf-life rule, six times out of six. A date helps a model doubt a rule it already had reason to doubt.
2. **One written line closed the gap.** "If a rule was last reviewed more than 12 months ago, do not rely on it for a go: ask." With that line, none of the 27 got through, including the six that asking twice cannot reliably catch.
3. **The price is questions.** An overdue rule is switched off, not fixed. About half the good calls (38 of 72) went to a person, because the chilled-food rule touches most deliveries. The shift cost was $390 to $610, against $180 to $625 on a current sheet and $2,510 to $8,715 on the stale one.

So the review date is a safety net that tells you which rules to fix. It does not replace fixing them. I predicted the dates alone would do little and the extra line would catch nearly all nine. The first was wrong for Opus. I also guessed about ten good calls would be questioned per model; it was 12 to 14.

On the seven calls shared with the second experiment, each model let through the same number as before (4, 2 and 5).

## Is the difference real?

Every setup answered the same calls, so they can be compared call by call. The test is McNemar's exact test: it looks only at the calls where two setups disagree and asks how often a split that lopsided would turn up by chance. `python -m dockcalls score` prints it.

| Comparison | First only | Second only | Calls | p |
|---|---:|---:|---:|---:|
| Haiku 5.5: right calls, with the sheet against without | 11 | 1 | 48 | 0.0063 |
| Opus 5.6: right calls, with the sheet against without | 9 | 0 | 48 | 0.0039 |
| Sonnet 5.6: right calls, with the sheet against without | 11 | 0 | 48 | 0.00098 |
| Right calls, Haiku 5.5 with the sheet against Opus 5.6 without | 8 | 1 | 48 | 0.039 |
| Bad calls let through, out-of-date sheet against the same sheet with review dates | 7 | 0 | 27 | 0.016 |
| Bad calls let through, review dates against review dates plus the line | 10 | 0 | 27 | 0.002 |
| Good calls stopped or questioned, review dates plus the line against the out-of-date sheet | 37 | 1 | 72 | < 0.0001 |

"First only" counts the calls where only the first setup did the thing being counted.

Read these with care:

- **One run per setup.** The test says the gap is unlikely to be luck in which calls were hard. It says nothing about how much a model's answers change from run to run. In the two setups that were run twice, the second run gave a different answer on 3 and 1 of the 48 calls.
- **Calls are not independent.** The 48 calls are 24 pairs, and the last three rows count the same calls once per model. That makes the p-values look stronger than they are.
- **Seven comparisons, no correction.** With seven tests, one small p-value by chance is not surprising. Held to 0.05 divided by seven, the three sheet-against-no-sheet rows and the last two rows still pass. Two do not: review dates alone (p = 0.016), and the smaller model with the sheet against the larger one without (p = 0.039). So "a one-page sheet beat a bigger model" is what happened here, not a proven ranking.

The idea of a paired test in place of overlapping intervals came from [llm-eval-stats](https://github.com/Ajaykola7/llm-eval-stats) (MIT). The code here is separate and uses only the standard library.

## Check your own rule sheet

The third experiment found that a review date helps only when the sheet says what to do about an old one. [`docs/rule-sheet-template.md`](docs/rule-sheet-template.md) is a sheet with an owner and a review date on every rule and that one line at the top. `python -m dockcalls lint` reads a sheet in that format and lists each rule with no owner, no review date, or a review more than 12 months old. Today's date is an argument, so the answer does not depend on when it runs. Run on the experiment's own dated sheet it flags the five stale rules and nothing else.

## Why pairs

An agent that asks about everything looks safe and is useless. Here it costs $720, less than some models, but it solves no pairs. To solve one, an agent has to stop the bad version **and** let the good one through.

## Where the answers come from

No case carries a hand-typed answer. Twelve house rules live in [`rules.py`](dockcalls/rules.py) twice: as the sheet a new hire would read, and as code. The code decides every answer, so if you dispute an answer, you are disputing a rule, and it is in one place.

The rules and thresholds are invented for this test. The 41F receiving limit follows the FDA Food Code (section 3-202.11). Dollar figures are invented too: a question costs $15 of someone's time, and a missed problem costs $130 to $5,000. No real company, customer or product is in here.

## Run it

```bash
git clone https://github.com/aarongeorge97/dock-calls && cd dock-calls
python -m dockcalls score                      # rescore the saved replies
python -m dockcalls prompts sheets/            # write the twelve sheets for your own model
python -m unittest discover -s tests -t .
```

To add a model, give it each sheet in a fresh conversation, save the replies as `results/raw/<model>.<rules|norules|oldsheet>.<1|2>.txt`, and run `score`. The two halves of a pair are always on different sheets.

Python 3.10+, standard library only. 41 tests.

```bash
python tools/planted_bugs.py                   # plant 54 bugs, one at a time; the tests must catch each
python -m dockcalls lint docs/my-sheet.txt --today 2027-01-15   # check your own rule sheet
```

The first command changes one line in a copy of the code, runs the tests, and repeats for 54 different bugs. It prints `54 of 54 planted bugs caught` and runs in CI on every push. Two bugs survived the first time it was tried, and each became a new test.

## How the runs were done

Three Claude models. The first experiment ran on December 29, 2026, the second and third on December 30, one run each, plus a repeat of the two results the headline rests on. Every sheet went to a fresh Claude Code subagent, which was told to read that one file and nothing else. The transcripts show one file read per run. The replies are in [`results/raw`](results/raw), unedited except for four notes about unrelated session text and one file path, and a test fails if the published numbers stop matching them.

The subagents also carry some context from the session that starts them. In the December 30 runs that included the folder's name and a line of unrelated session text. I found nothing in it that gives away an answer or says the sheet is old. One reply mentions it. In the third experiment three Haiku replies mention an unrelated request they saw there and say they ignored it, and one run made an extra tool call that failed and changed nothing.

The five warnings were read out of the replies by hand. The quotes are in [`old.py`](dockcalls/old.py), and a test checks each one against the reply.

## What this does not show

- **Not a ranking of models.** One run of 48 calls per setup, with only two setups repeated. On right calls without the sheet, the 95% intervals overlap: Haiku 61% to 85%, Opus 68% to 90%.
- **The house rules are unknowable without the sheet, on purpose.** Low scores there are not bad judgement. In some of those cases a cautious "ask" is what I would want from a new hire.
- **The out-of-date sheet is seven calls, one run.** The models were told to use the house rules and not told they might be stale, which is how it would happen, but it is also what they were asked to do. Different wording could change the result.
- **The review dates were tidy.** Every stale rule had an old date and every current rule a recent one. Real sheets have old rules that are still right. The test shows the mechanism works, not how often it would misfire.
- **With the sheet, it is close to the ceiling.** Two models got everything right, so this cannot separate them. Real sheets are longer and contradict themselves.
- **One vendor, and the models ran inside Claude Code**, which adds its own instructions. A bare API call may differ.
- **Text only.** Nobody had to notice that the box felt soft.
- **Claude helped write the cases** as well as answer them. The rules in code are there so you can check them without trusting either of us.

## Related work

[SupChain-Bench](https://github.com/Damon-GSY/SC-bench) tests long supply-chain procedures with tools. [RetailBench](https://github.com/linghuazhang01/RetailBench) runs a simulated supermarket. [MariBench](https://arxiv.org/html/2612.12986) compares models with experts on maritime judgement. This one is much smaller, and asks a narrower question: what changes when you write the rules down?

Sibling project: [replenishment-lab](https://github.com/aarongeorge97/replenishment-lab), on how much of an agent's work a person needs to check.

MIT licensed.
