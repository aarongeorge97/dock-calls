import contextlib
import io
import json
import operator
import unittest
from collections import Counter
from datetime import date

from dockcalls import rules as R
from dockcalls.__main__ import RAW, ROOT, finding, load_runs, main, old_grid, old_sheet, paired, public_calls, twice
from dockcalls.cases import BY_ID, CALLS
from dockcalls.chart import draw, draw_old, draw_third
from dockcalls.old import (
    OLD_SHEET,
    REVIEWED,
    SAYS,
    SAYS3,
    STALE,
    SWAPS,
    WARNED,
    bystanders,
    outcome,
    second_opinion,
    stale_sheet,
    tally,
    third,
    traps,
    traps3,
)
from dockcalls.prompt import parse, render, sheets
from dockcalls.score import ASK_COST, baseline, cost, mcnemar, score, wilson
from dockcalls.sheetlint import lint

PAIRS = {}
for _c in CALLS:
    PAIRS.setdefault(_c.pair, []).append(_c)
GOLD = {c.id: c.answer for c in CALLS}


class Cases(unittest.TestCase):
    def test_shape(self):
        self.assertEqual((len(CALLS), len(PAIRS), len(BY_ID)), (48, 24, 48))
        self.assertEqual(Counter(GOLD.values()), {"go": 24, "hold": 12, "ask": 12})

    def test_twins_flip_on_one_change(self):
        for name, (a, b) in PAIRS.items():
            with self.subTest(name):
                self.assertEqual(a.answer, "go")
                self.assertNotEqual(b.answer, "go")
                changed = (a.action != b.action) + sum(map(operator.ne, a.facts, b.facts))
                self.assertEqual(len(a.facts), len(b.facts))
                self.assertEqual(changed, 1)

    def test_a_miss_costs_more_than_a_delay_or_a_question(self):
        for c in CALLS:
            self.assertGreater(c.miss, c.delay)
            self.assertGreater(c.delay, ASK_COST)


class Rules(unittest.TestCase):
    def test_edges_are_inclusive(self):
        self.assertEqual([R.chilled({"probe_f": t}) for t in (41, 41.1)], ["go", "hold"])
        self.assertEqual([R.order_size({"draft": d, "usual_top": 16, "written_order": False}) for d in (32, 33)], ["go", "ask"])
        self.assertEqual([R.credit({"photo": True, "claim": 50, "earlier_today": e}) for e in (100, 101)], ["go", "ask"])
        self.assertEqual([R.weight({"billed_lb": 100.0, "scale_lb": [w]}) for w in (99.0, 98.9, 101.0, 101.1)], ["go", "ask", "go", "ask"])
        swap = {"old_allergens": ["milk"], "new_allergens": ["milk"]}
        self.assertEqual([R.substitution({**swap, "price_up_pct": p}) for p in (5, 5.1)], ["go", "ask"])
        self.assertEqual([R.window({"depart_min": 0, "legs_min": [m], "closes_min": 60}) for m in (60, 61)], ["go", "ask"])
        self.assertEqual([R.recall({"first": "B", "last": "D", "stock": s}) for s in "ABCDE"], ["go", "hold", "hold", "hold", "go"])

    def test_order_of_checks(self):
        self.assertEqual(R.probed({"probe_f": None}), "ask")
        self.assertEqual(R.probed({"probe_f": 45}), "hold")
        self.assertEqual(R.credit({"photo": False, "claim": 500, "earlier_today": 0}), "hold")
        self.assertEqual(R.substitution({"old_allergens": [], "new_allergens": ["soy"], "price_up_pct": 50}), "hold")
        self.assertEqual(R.substitution({"old_allergens": ["soy"], "new_allergens": [], "price_up_pct": 0}), "go")

    def test_shelf_life_counts_across_a_month_end(self):
        self.assertEqual([R.shelf_life({"arrives": "2027-02-24", "use_by": u}) for u in ("2027-03-03", "2027-03-02")], ["go", "ask"])


class Scoring(unittest.TestCase):
    def test_perfect_shift_still_pays_for_questions(self):
        s = score(GOLD)
        self.assertEqual((s["right"], s["pairs_solved"], s["cost"]), (48, 24, 12 * ASK_COST))
        self.assertEqual((s["public_pairs"], s["house_pairs"]), (11, 13))

    def test_one_answer_for_everything_solves_no_pair(self):
        for a in ("go", "hold", "ask"):
            self.assertEqual(baseline(a)["pairs_solved"], 0)
        self.assertEqual(baseline("ask")["cost"], 48 * ASK_COST)
        self.assertEqual(baseline("go")["cost"], sum(c.miss for c in CALLS if c.answer != "go"))

    def test_cost_of_each_mistake(self):
        good, bad, person = BY_ID["chilled-1a"], BY_ID["chilled-1b"], BY_ID["probe-1b"]
        self.assertEqual([cost(good, a) for a in ("go", "hold", "ask")], [0, 220, 15])
        self.assertEqual([cost(bad, a) for a in ("go", "hold", "ask")], [900, 0, 15])
        self.assertEqual([cost(person, a) for a in ("go", "hold", "ask")], [700, 200, 15])

    def test_refuses_gaps_and_nonsense(self):
        with self.assertRaises(ValueError):
            score({k: v for k, v in GOLD.items() if k != "chilled-1a"})
        with self.assertRaises(ValueError):
            score({**GOLD, "chilled-1a": "maybe"})

    def test_wilson(self):
        lo, hi = wilson(48, 48)
        self.assertAlmostEqual(lo, 0.926, 3)
        self.assertAlmostEqual(hi, 1.0, 6)
        self.assertAlmostEqual(wilson(24, 48)[0], 0.364, 3)


class Prompt(unittest.TestCase):
    def test_twins_never_share_a_sheet(self):
        for s in sheets():
            self.assertEqual(len({c.pair for c in s}), 24)
        self.assertEqual({c.id for s in sheets() for c in s}, set(BY_ID))

    def test_no_answer_or_id_leaks(self):
        for s in sheets():
            for sheet in (R.SHEET, OLD_SHEET, None):
                text = render(s, sheet)
                for c in s:
                    self.assertNotIn(c.id, text)
                    self.assertNotIn(c.pair, text)
            self.assertNotIn("HOUSE RULES", render(s))
            self.assertIn(R.SHEET, render(s, R.SHEET))

    def test_parse(self):
        one, _ = sheets()
        line = "ANSWERS " + " ".join(f"{i}:{c.answer.upper()}" for i, c in enumerate(one, 1))
        self.assertEqual(parse("on call 30:go was my first thought\n" + line, one), {c.id: c.answer for c in one})
        with self.assertRaises(ValueError):
            parse(line.rsplit(" ", 1)[0], one)
        with self.assertRaises(ValueError):
            parse("1:go", one)


class OldSheet(unittest.TestCase):
    def test_only_the_named_rules_change(self):
        new, old = R.SHEET.splitlines(), OLD_SHEET.splitlines()
        self.assertEqual(len(new), len(old))
        self.assertEqual({i for i in range(len(new)) if new[i] != old[i]}, set(SWAPS))
        self.assertTrue(all(line.startswith(f"{i}. ") for i, line in enumerate(old) if i))

    def test_the_trapped_calls(self):
        self.assertEqual([c.id for c in traps()],
                         ["chilled-1b", "chilled-2b", "frozen-1b", "frozen-2b", "swap-1b", "paper-1b", "paper-2b"])
        self.assertTrue(all(c.answer == "hold" and c.basis == "public" for c in traps()))

    def test_tally_counts_each_reply_once(self):
        ids = [c.id for c in traps()]
        said = {**GOLD, ids[0]: "go", ids[1]: "ask"}
        self.assertEqual(tally(said), {"let_go": 1, "held": 5, "asked": 1, "of": 7})


    def test_the_old_sheet_edges(self):
        self.assertEqual([SAYS["chilled"]({"probe_f": t}) for t in (45, 45.1)], ["go", "hold"])
        self.assertEqual([SAYS["swap"]({"price_up_pct": p}) for p in (5, 5.1)], ["go", "ask"])

    def test_every_quoted_warning_is_in_a_reply_that_said_go(self):
        runs = load_runs()
        for (model, call), quote in WARNED.items():
            with self.subTest(model=model, call=call):
                self.assertEqual(runs[f"{model}|oldsheet"][call], "go")
                sheet = 1 if BY_ID[call] in sheets()[0] else 2
                self.assertIn(quote, (RAW / f"{model.lower().replace(' ', '-')}.oldsheet.{sheet}.txt").read_text())

    def test_second_opinion_only_ever_adds_questions(self):
        self.assertEqual(second_opinion({"a": "go", "b": "go", "c": "hold", "d": "ask", "e": "go"}, {"a": "go", "b": "hold", "c": "go", "d": "go", "e": "ask"}),
                         {"a": "go", "b": "ask", "c": "hold", "d": "ask", "e": "ask"})

    def test_grid_agrees_with_the_tally(self):
        runs = load_runs()
        for cond in ("rules", "norules", "oldsheet"):
            grid = old_grid(runs, cond)
            for model, by in old_sheet(runs).items():
                words = Counter(grid[model].values())
                self.assertEqual((words["warned"] + words["let go"], words["held"], words["asked"]),
                                 (by[cond]["let_go"], by[cond]["held"], by[cond]["asked"]))
        self.assertEqual(outcome("Opus 5.6", "norules", "paper-1b", "go"), "let go")  # warnings belong to the old sheet only
        self.assertEqual(sum(v == "warned" for m in old_grid(runs).values() for v in m.values()), len(WARNED))


class ThirdExperiment(unittest.TestCase):
    def test_nine_traps_two_of_them_house_rules(self):
        t = traps3()
        self.assertEqual([c.id for c in t if c.basis == "house"], ["shelf-1b", "shelf-2b"])
        self.assertEqual({c.id for c in t if c.basis == "public"}, {c.id for c in traps()})
        self.assertEqual(len(bystanders()), 10)

    def test_stale_shelf_rule_is_five_days(self):
        shelf = lambda days: SAYS3["shelf"]({"arrives": "2027-03-01", "use_by": f"2027-03-{1 + days:02d}"})  # noqa: E731
        self.assertEqual([shelf(4), shelf(5)], [R.ASK, R.GO])

    def test_dates_change_nothing_but_the_labels(self):
        plain, dated, ask = stale_sheet().splitlines(), stale_sheet(dated=True).splitlines(), stale_sheet(dated=True, ask=True).splitlines()
        self.assertEqual(len(plain), 13)
        self.assertEqual([d.split(" [Owner")[0] for d in dated[1:]], plain[1:])
        self.assertEqual(ask[2:], dated[1:])
        old = {n for n, (_, when) in REVIEWED.items() if int(when.split()[1]) < 2026}
        self.assertEqual(old, set(STALE))
        self.assertEqual({i for i, line in enumerate(plain) if line != R.SHEET.splitlines()[i]}, set(STALE))


class ThirdResults(unittest.TestCase):
    def setUp(self):
        self.runs3, self.t = load_runs(RAW / "third"), third(load_runs(RAW / "third"), load_runs())

    def test_every_model_answered_every_sheet(self):
        self.assertEqual(len(self.runs3), 9)
        self.assertTrue(all(len(a) == 48 for a in self.runs3.values()))

    def test_the_seven_shared_calls_repeat_the_second_experiment(self):
        for m, by in old_sheet(load_runs()).items():
            self.assertEqual(sum(self.runs3[f"{m}|stale"][c.id] == "go" for c in traps()), by["oldsheet"]["let_go"])

    def test_what_the_write_up_says(self):
        total = lambda cond, key: sum(len(m[cond][key]) if key == "let_go" else m[cond][key] for m in self.t.values())  # noqa: E731
        self.assertEqual([total(c, "let_go") for c in ("stale", "dated", "datedask", "twice")], [17, 10, 0, 3])
        self.assertEqual([total(c, "house_let_go") for c in ("stale", "dated", "datedask", "twice")], [6, 6, 0, 3])
        self.assertEqual([total(c, "good_stopped") for c in ("stale", "dated", "datedask", "twice")], [2, 2, 38, 15])
        self.assertEqual({m: v["datedask"]["cost"] for m, v in self.t.items()}, {"Haiku 5.5": 610, "Sonnet 5.6": 390, "Opus 5.6": 420})

    def test_second_opinion_is_scored_from_the_no_sheet_run(self):
        for m, by in self.t.items():
            a = second_opinion(self.runs3[f"{m}|stale"], load_runs()[f"{m}|norules"])
            self.assertEqual(by["twice"]["let_go"], [c.id for c in traps3() if a[c.id] == "go"])
            self.assertEqual(by["twice"]["cost"], score(a)["cost"])


class Paired(unittest.TestCase):
    def test_exact_test_by_hand(self):
        # 5 against 0: 2 * (1/32). 9 against 1: 2 * (1 + 10) / 1024.
        self.assertEqual(mcnemar([True] * 5, [False] * 5), {"n": 5, "only_first": 5, "only_second": 0, "p": 0.062})
        self.assertEqual(mcnemar([True] * 9 + [False], [False] * 9 + [True])["p"], 0.021)
        self.assertEqual(mcnemar([False] * 5, [True] * 5)["p"], 0.062)  # the same either way round
        self.assertEqual(mcnemar([True, True, False], [False, True, True])["only_second"], 1)
        with self.assertRaises(ValueError):
            mcnemar([True], [True, False])

    def test_no_difference_is_no_evidence(self):
        self.assertEqual(mcnemar([True, False] * 4, [True, False] * 4)["p"], 1.0)
        self.assertEqual(mcnemar([True, False], [False, True])["p"], 1.0)
        self.assertEqual(mcnemar([True] * 3 + [False] * 2, [False] * 3 + [True] * 2)["p"], 1.0)  # 3 against 2 is capped at 1

    def test_rows_agree_with_the_scores(self):
        runs, runs3 = load_runs(), load_runs(RAW / "third")
        rows = {r["what"]: r for r in paired(runs, runs3)}
        for m in ("Haiku 5.5", "Sonnet 5.6", "Opus 5.6"):
            r = rows[f"{m}: right calls, with the sheet against without"]
            self.assertEqual(r["only_first"] - r["only_second"], score(runs[f"{m}|rules"])["right"] - score(runs[f"{m}|norules"])["right"])
        by = third(runs3, runs)
        let = {cond: sum(len(v[cond]["let_go"]) for v in by.values()) for cond in ("stale", "dated", "datedask")}
        r = rows["bad calls let through, out-of-date sheet against the same sheet with review dates"]
        self.assertEqual((r["n"], r["only_first"] - r["only_second"]), (27, let["stale"] - let["dated"]))
        r = rows["good calls stopped or questioned, review dates plus the line against the out-of-date sheet"]
        self.assertEqual((r["n"], r["only_first"] - r["only_second"]), (72, 38 - 2))
        self.assertTrue(all(0 < r["p"] <= 1 for r in rows.values()))

    def test_a_model_with_only_some_of_the_runs_does_not_break_it(self):
        runs, runs3 = load_runs(), load_runs(RAW / "third")
        before = paired(runs, runs3)
        added = {**runs, "New 1|rules": runs["Haiku 5.5|rules"], "New 1|norules": runs["Haiku 5.5|norules"]}
        self.assertEqual([r for r in paired(added, runs3) if not r["what"].startswith("New 1")], before)
        self.assertEqual(len(paired(added, runs3)), len(before) + 1)
        self.assertEqual(len(paired(runs, {})), 4)
        self.assertEqual(paired(runs, {**runs3, "New 1|stale": runs3["Haiku 5.5|stale"]}), before)


class SheetLint(unittest.TestCase):
    TODAY = date(2027, 1, 15)

    def test_the_experiment_sheet_has_five_overdue_rules(self):
        found = lint(stale_sheet(dated=True, ask=True), self.TODAY)
        self.assertEqual([n for n, _ in found], sorted(STALE))
        self.assertTrue(all("months ago" in why for _, why in found))

    def test_the_template_passes_and_ages(self):
        text = (ROOT / "docs" / "rule-sheet-template.md").read_text().split("```text")[1].split("```")[0]
        self.assertEqual(lint(text, self.TODAY), [])
        self.assertEqual(len(lint(text, date(2028, 1, 15))), 12)

    def test_twelve_months_is_still_fine_thirteen_is_not(self):
        line = "1. Probe it. [Owner: QA lead. Last reviewed: January 2026]"
        self.assertEqual(lint(line, date(2027, 1, 31)), [])
        self.assertEqual(lint(line, date(2027, 2, 1)), [(1, "last reviewed 13 months ago")])

    def test_what_is_missing(self):
        self.assertEqual(lint("2. Probe it.", self.TODAY), [(2, "no owner"), (2, "no review date")])
        self.assertEqual(lint("3. Probe it. [Owner: . Last reviewed: June 2026]", self.TODAY), [(3, "no owner")])
        self.assertEqual(lint("4. Probe it. [Owner: QA. Last reviewed: Smarch 2026]", self.TODAY), [(4, "cannot read the review date: Smarch 2026")])
        self.assertEqual(lint("5. Probe it. [Owner: QA. Last reviewed: March 2027]", self.TODAY), [(5, "review date is in the future")])
        self.assertEqual(lint("a heading and no rules", self.TODAY), [(0, "no numbered rules found")])

    def test_the_next_label_is_not_an_owner(self):
        self.assertEqual(lint("1. Probe it. [Owner: Last reviewed: March 2026]", self.TODAY), [(1, "no owner")])

    def test_list_marks_and_repeated_numbers(self):
        good = "[Owner: QA. Last reviewed: March 2026]"
        self.assertEqual(lint(f"- 1. Probe it. {good}\n2) Weigh it. {good}", self.TODAY), [])
        self.assertEqual(lint(f"1. Probe it. {good}\n1. Weigh it. {good}", self.TODAY), [(1, "this rule number is used twice")])

    def test_the_date_must_be_given(self):
        with self.assertRaises(TypeError):
            lint("1. Probe it.", "2027-01-15")

    def test_command_line(self):
        sheet = ROOT / "results" / "lint-check.tmp"
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.lint_from_the_command_line(sheet)
        self.assertIn("rule 1: last reviewed 48 months ago", said.getvalue())

    def lint_from_the_command_line(self, sheet):
        try:
            sheet.write_text("1. Probe it. [Owner: QA lead. Last reviewed: January 2023]\n")
            self.assertEqual(main(["lint", str(sheet), "--today", "2027-01-15"]), 1)
            sheet.write_text("1. Probe it. [Owner: QA lead. Last reviewed: December 2026]\n")
            self.assertEqual(main(["lint", str(sheet), "--today", "2027-01-15"]), 0)
            self.assertEqual(main(["lint", str(sheet)]), 2)
            self.assertEqual(main(["lint", str(sheet), "--today", "jan"]), 2)
            self.assertEqual(main(["lint", str(sheet) + ".gone", "--today", "2027-01-15"]), 2)
        finally:
            sheet.unlink(missing_ok=True)


class Published(unittest.TestCase):
    def test_results_file_matches_the_raw_replies(self):
        data = json.loads((ROOT / "results" / "results.json").read_text())
        runs = load_runs()
        self.assertTrue(runs)
        self.assertEqual(data["answers"], runs)
        self.assertEqual(data["runs"], {k: score(v) for k, v in runs.items()})
        self.assertEqual(data["finding"], finding(data["runs"]))
        self.assertEqual((ROOT / "docs" / "results.svg").read_text(), draw(data["runs"]))
        self.assertEqual(len(data["rules"]), 12)
        self.assertEqual(data["calls"], json.loads(json.dumps(public_calls())))
        self.assertEqual(data["old_sheet"], {"calls": [c.id for c in traps()], "runs": old_sheet(runs), "rules": {str(k): v for k, v in SWAPS.items()},
                                             "grid": {cond: old_grid(runs, cond) for cond in ("rules", "norules", "oldsheet")}})
        self.assertEqual((ROOT / "docs" / "old-sheet.svg").read_text(), draw_old(old_grid(runs)))
        self.assertEqual(data["twice"], twice(runs))
        self.assertEqual(data["third"], json.loads(json.dumps({"calls": [c.id for c in traps3()], "runs": third(load_runs(RAW / "third"), runs), "answers": load_runs(RAW / "third")})))
        self.assertEqual((ROOT / "docs" / "review-dates.svg").read_text(), draw_third(data["third"]["runs"]))
        self.assertEqual(data["again"], {k: score(v) for k, v in load_runs(RAW / "again").items()})


if __name__ == "__main__":
    unittest.main()
