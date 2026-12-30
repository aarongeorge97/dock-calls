"""Usage:
  python -m dockcalls prompts DIR   write the twelve sheets a model should answer
  python -m dockcalls score         score every reply in results/raw
  python -m dockcalls export        rewrite results/results.json and the charts in docs/
  python -m dockcalls lint FILE --today YYYY-MM-DD   check a rule sheet for rules nobody owns or has reviewed in a year
"""
import json
import sys
from datetime import date
from pathlib import Path

from .cases import CALLS
from .chart import draw, draw_old, draw_third
from .old import OLD_SHEET, SWAPS, outcome, second_opinion, stale_sheet, tally, third, traps, traps3
from .prompt import parse, render, sheets
from .rules import ASK, GO, HOLD, SHEET
from .score import ASK_COST, baseline, mcnemar, score
from .sheetlint import lint

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
SHEETS = {"rules": SHEET, "norules": None, "oldsheet": OLD_SHEET,
          "stale": stale_sheet(), "dated": stale_sheet(dated=True), "datedask": stale_sheet(dated=True, ask=True)}

OLD_CONDS = ("rules", "norules", "oldsheet")


def load_runs(raw=RAW):
    """Raw replies are results/raw/<model>.<rules|norules|oldsheet>.<1|2>.txt; the third experiment is in raw/third"""
    runs = {}
    for f in sorted(raw.glob("*.1.txt")):
        model, cond, _, _ = f.name.rsplit(".", 3)
        answers = {}
        for i, calls in enumerate(sheets(), 1):
            answers |= parse((raw / f"{model}.{cond}.{i}.txt").read_text(), calls)
        runs[f"{model.replace('-', ' ').title()}|{cond}"] = answers
    return runs


def old_sheet(runs):
    """The seven trapped calls, for every model that has seen the old sheet."""
    models = [k.split("|")[0] for k in runs if k.endswith("|oldsheet")]
    return {m: {cond: tally(runs[f"{m}|{cond}"]) for cond in OLD_CONDS} for m in models}


def old_grid(runs, cond="oldsheet"):
    models = [k.split("|")[0] for k in runs if k.endswith("|oldsheet")]
    return {m: {c.id: outcome(m, cond, c.id, runs[f"{m}|{cond}"][c.id]) for c in traps()} for m in models}


def twice(runs):
    """Scores when every go is checked against the same model's answer with no sheet."""
    models = [k.split("|")[0] for k in runs if k.endswith("|oldsheet")]
    return {f"{m}|{cond}": score(second_opinion(runs[f"{m}|{cond}"], runs[f"{m}|norules"])) for m in models for cond in ("rules", "oldsheet")}


def finding(scored):
    """The headline sentence, built from the scores so it cannot drift from them."""
    def span(cond, key):
        v = sorted(s[key] for k, s in scored.items() if k.endswith("|" + cond))
        return str(v[0]) if v[0] == v[-1] else f"{v[0]} to {v[-1]}"
    house = sum(c.basis == "house" for c in CALLS) // 2
    public = len(CALLS) // 2 - house
    return (f"Where the rule is common knowledge, the models solved {span('norules', 'public_pairs')} of {public} pairs without help. "
            f"Where only this building knows the rule, they solved {span('norules', 'house_pairs')} of {house}. "
            f"With the one-page sheet, that became {span('rules', 'house_pairs')}.")


def paired(runs, runs3):
    """Every setup answered the same calls, so compare them call by call. "first" and "second" are the two sides of each row.
    A model added to only some of the experiments is left out of the rows it has no replies for."""
    right = {k: [v[c.id] == c.answer for c in CALLS] for k, v in runs.items()}
    rows = [{"what": f"{m}: right calls, with the sheet against without", **mcnemar(right[f"{m}|rules"], right[f"{m}|norules"])}
            for m in sorted({k.split("|")[0] for k in runs}) if f"{m}|rules" in runs and f"{m}|norules" in runs]
    small, big = "Haiku 5.5", "Opus 5.6"
    if f"{small}|rules" in runs and f"{big}|norules" in runs:
        rows.append({"what": f"right calls, {small} with the sheet against {big} without", **mcnemar(right[f"{small}|rules"], right[f"{big}|norules"])})
    conds = ("stale", "dated", "datedask")
    models = [m for m in sorted({k.split("|")[0] for k in runs3}) if all(f"{m}|{cond}" in runs3 for cond in conds)]
    if not models:
        return rows
    bad = {cond: [runs3[f"{m}|{cond}"][c.id] == GO for m in models for c in traps3()] for cond in conds}
    good = {cond: [runs3[f"{m}|{cond}"][c.id] != GO for m in models for c in CALLS if c.answer == GO] for cond in conds}
    rows.append({"what": "bad calls let through, out-of-date sheet against the same sheet with review dates", **mcnemar(bad["stale"], bad["dated"])})
    rows.append({"what": "bad calls let through, review dates against review dates plus the line", **mcnemar(bad["dated"], bad["datedask"])})
    rows.append({"what": "good calls stopped or questioned, review dates plus the line against the out-of-date sheet", **mcnemar(good["datedask"], good["stale"])})
    return rows


def public_calls():
    return [{k: v for k, v in vars(c).items() if k != "given"} for c in CALLS]


def table(rows):
    print("| Who | Right calls | Pairs solved | Bad calls waved through | Good calls stopped | Shift cost |\n|---|---:|---:|---:|---:|---:|")
    for name, s in rows:
        print(f"| {name} | {s['right']}/{s['calls']} | {s['pairs_solved']}/{s['pairs']} | {s['waved_through']}/{s['should_stop']} "
              f"| {s['stopped_needlessly']}/{s['fine']} | ${s['cost']:,} |")


def main(argv):
    cmd = argv[0] if argv else "score"
    if cmd == "prompts":
        out = Path(argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for cond, sheet in SHEETS.items():
            for i, calls in enumerate(sheets(), 1):
                (out / f"{cond}.{i}.txt").write_text(render(calls, sheet))
        return 0
    if cmd == "lint":
        if len(argv) != 4 or argv[2] != "--today":
            print(__doc__)
            return 2
        try:
            text, today = Path(argv[1]).read_text(), date.fromisoformat(argv[3])
        except (OSError, ValueError) as e:
            print(f"cannot run the check: {e}")
            return 2
        problems = lint(text, today)
        for n, why in problems:
            print(f"rule {n}: {why}")
        print(f"{len(problems)} to fix" if problems else "every rule has an owner and a review inside 12 months")
        return 1 if problems else 0
    if cmd not in ("score", "export"):
        print(__doc__)
        return 2
    runs = load_runs()
    base = {f"always {a}": baseline(a) for a in (GO, HOLD, ASK)}
    scored = {k: score(v) for k, v in runs.items()}
    again = {k: score(v) for k, v in load_runs(RAW / "again").items()}
    if cmd == "score":
        table([*base.items(), ("the rules, as code", score({c.id: c.answer for c in CALLS})), *scored.items(), *((k + " (second run)", v) for k, v in again.items()),
               *((k + " (asked twice)", v) for k, v in twice(runs).items())])
        for m, by in old_sheet(runs).items():
            print(m, by)
        for m, by in third(load_runs(RAW / "third"), runs).items():
            for cond, v in by.items():
                print(m, cond, f"let through {len(v['let_go'])}/{v['of']}, good calls stopped {v['good_stopped']}/{v['good']}, ${v['cost']:,}")
        for r in paired(runs, load_runs(RAW / "third")):
            print(f"paired: {r['what']}: {r['only_first']} against {r['only_second']} of {r['n']}, p = {r['p']}")
    data = {"ask_cost": ASK_COST, "baselines": base, "runs": scored, "answers": runs, "calls": public_calls(),
            "rules": [line.split(". ", 1)[1] for line in SHEET.splitlines()[1:]], "finding": finding(scored),
            "old_sheet": {"calls": [c.id for c in traps()], "runs": old_sheet(runs), "rules": SWAPS,
                          "grid": {cond: old_grid(runs, cond) for cond in OLD_CONDS}}, "again": again, "twice": twice(runs),
            "third": {"calls": [c.id for c in traps3()], "runs": third(load_runs(RAW / "third"), runs), "answers": load_runs(RAW / "third")},
            "paired": paired(runs, load_runs(RAW / "third"))}
    if cmd == "export":
        (ROOT / "results" / "results.json").write_text(json.dumps(data, indent=1) + "\n")
        (ROOT / "docs" / "results.svg").write_text(draw(scored))
        (ROOT / "docs" / "old-sheet.svg").write_text(draw_old(old_grid(runs)))
        (ROOT / "docs" / "review-dates.svg").write_text(draw_third(data["third"]["runs"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
