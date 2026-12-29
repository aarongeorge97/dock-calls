# dock-calls

[![ci](https://github.com/aarongeorge97/dock-calls/actions/workflows/ci.yml/badge.svg)](https://github.com/aarongeorge97/dock-calls/actions/workflows/ci.yml) [![codeql](https://github.com/aarongeorge97/dock-calls/actions/workflows/codeql.yml/badge.svg)](https://github.com/aarongeorge97/dock-calls/actions/workflows/codeql.yml)

**Can an AI make the calls on a food distributor's dock? And how much of the answer is in rules nobody wrote down?**

<p align="center"><img src="docs/results.svg" alt="Without the rule sheet, three Claude models solved 10 to 11 of 11 pairs where the rule is common knowledge, but 2 to 6 of 13 where only the building knows it. With the sheet, 11 to 13 of 13." width="100%"></p>

24 situations, each told twice with one fact changed, so that the right answer flips. Chicken probes at 40F, or at 43F. The yogurt has seven days left, or six. The agent has to let it go, hold it, or ask a person.

**[Work the dock yourself](https://aarongeorge97.github.io/dock/)**: ten calls, then see what each model did with the same ten.

## What it found

1. **The models already knew what anyone could know.** Food temperatures, recalls, allergens, changed bank details: 10 to 11 of 11 pairs, with no help.
2. **They could not know what one building knows.** How short a shelf life is too short here? How big an order needs a second look? 2 to 6 of 13.
3. **A one-page rule sheet beat a bigger model.** The smallest model with the sheet solved 22 of 24 pairs. The largest without it solved 16.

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

## Why pairs

An agent that asks about everything looks safe and is useless. Here it costs $720, less than some models, but it solves no pairs. To solve one, an agent has to stop the bad version **and** let the good one through.

## Where the answers come from

No case carries a hand-typed answer. Twelve house rules live in [`rules.py`](dockcalls/rules.py) twice: as the sheet a new hire would read, and as code. The code decides every answer, so if you dispute an answer, you are disputing a rule, and it is in one place.

The rules and thresholds are invented for this test. The 41F receiving limit follows the FDA Food Code (section 3-202.11). Dollar figures are invented too: a question costs $15 of someone's time, and a missed problem costs $130 to $5,000. No real company, customer or product is in here.

## Run it

```bash
git clone https://github.com/aarongeorge97/dock-calls && cd dock-calls
python -m dockcalls score                      # rescore the saved replies
python -m dockcalls prompts sheets/            # write the four sheets for your own model
python -m unittest discover -s tests -t .
```

To add a model, give it each sheet in a fresh conversation, save the replies as `results/raw/<model>.<rules|norules>.<1|2>.txt`, and run `score`. The two halves of a pair are always on different sheets.

Python 3.10+, standard library only. 15 tests; I also planted 23 bugs in copies of the code, and the suite catches all 23. One survived the first time and led to a stronger parser test.

## How the runs were done

Three Claude models, December 29, 2026, one run each. Every sheet went to a fresh Claude Code subagent, which was told to read that one file and nothing else. The transcripts show one file read per run. The replies are in [`results/raw`](results/raw), unedited, and a test fails if the published numbers stop matching them.

## What this does not show

- **Not a ranking of models.** One run of 48 calls. On right calls without the sheet, the 95% intervals overlap: Haiku 61% to 85%, Opus 68% to 90%.
- **The house rules are unknowable without the sheet, on purpose.** Low scores there are not bad judgement. In some of those cases a cautious "ask" is what I would want from a new hire.
- **With the sheet, it is close to the ceiling.** Two models got everything right, so this cannot separate them. Real sheets are longer, older and contradict themselves.
- **One vendor, and the models ran inside Claude Code**, which adds its own instructions. A bare API call may differ.
- **Text only.** Nobody had to notice that the box felt soft.
- **Claude helped write the cases** as well as answer them. The rules in code are there so you can check them without trusting either of us.

## Related work

[SupChain-Bench](https://github.com/Damon-GSY/SC-bench) tests long supply-chain procedures with tools. [RetailBench](https://github.com/linghuazhang01/RetailBench) runs a simulated supermarket. [MariBench](https://arxiv.org/html/2612.12986) compares models with experts on maritime judgement. This one is much smaller, and asks a narrower question: what changes when you write the rules down?

Sibling project: [replenishment-lab](https://github.com/aarongeorge97/replenishment-lab), on how much of an agent's work a person needs to check.

MIT licensed.
