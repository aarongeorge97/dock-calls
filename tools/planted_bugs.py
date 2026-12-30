"""Plant one bug at a time in a copy of the code and check that the tests fail.

    python tools/planted_bugs.py        (from the repo root; about half a minute)

Each entry is (file, text to find, text to put in its place). A bug that the tests do not
notice is printed, and the exit code is 1. Every survivor so far has become a new test.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# fmt: off
BUGS = [('rules.py','["probe_f"] <= 41','["probe_f"] < 41'),('rules.py','is None:\n        return ASK','is None:\n        return HOLD'),('rules.py','HOLD if f["refrozen"] else GO','GO'),
('rules.py','2 * f["usual_top"]','3 * f["usual_top"]'),('rules.py',' or f["written_order"]',''),('rules.py','>= 7','> 7'),('rules.py','billed * 0.01','billed * 0.02'),('rules.py','f["claim"] + f["earlier_today"] <= 150','f["claim"] <= 150'),
('rules.py','<= 150','< 150'),('rules.py','if not f["photo"]:','if False:'),('rules.py','set(f["new_allergens"]) - set(f["old_allergens"])','set(f["old_allergens"]) - set(f["new_allergens"])'),('rules.py','["price_up_pct"] <= 5','["price_up_pct"] < 5'),
('rules.py','+ sum(f["legs_min"])',''),('rules.py','<= f["stock"] <= f["last"]','< f["stock"] < f["last"]'),('score.py','if said == ASK:\n        return ASK_COST\n',''),('score.py','return call.delay','return 0'),
('score.py','if all(right','if any(right'),('score.py','if missing or bad:','if bad:'),('score.py','if missing or bad:','if missing:'),('prompt.py','two.append(twins[1])','two.append(twins[0])'),('prompt.py','line[-1]','text'),('prompt.py','return "\\n\\n".join([INTRO, sheet or NO_RULES','sheet or ""'),('score.py','4 * n * n','2 * n * n'),
('old.py','["probe_f"] <= 45','["probe_f"] < 45'),('old.py','["price_up_pct"] <= 5','["price_up_pct"] < 5'),('old.py','c.answer != R.GO and ',''),('old.py','"held": said.count(R.HOLD)','"held": said.count(R.ASK)'),
('old.py','return "warned" if','return "let go" if'),('old.py','cond == "oldsheet" and ',''),('old.py','"held" if said == R.HOLD','"held" if said == R.ASK'),('old.py','says(c.given) == R.GO','says(c.given) != R.GO'),('old.py','without[i] != R.GO','without[i] == R.HOLD'),('old.py','a == R.GO and without','without')]
BUGS += [('old.py','.days >= 5 else R.ASK','.days >= 6 else R.ASK'),('old.py','if n in STALE else line','if n in SWAPS else line'),('old.py','([ASK_OWNER] if ask else [])','[]'),
('old.py','if c.basis == "house")','if c.basis == "public")'),('old.py','family(c) in SAYS3 and c.answer == R.GO','family(c) in SAYS and c.answer == R.GO'),
('old.py','"good_stopped": s["stopped_needlessly"], "good": s["fine"], "cost": s["cost"], "right": s["right"]}\n    for','"good_stopped": s["waved_through"], "good": s["fine"], "cost": s["cost"], "right": s["right"]}\n    for'),
('old.py','no_sheet[f"{model}|norules"]','runs3[f"{model}|dated"]'),('old.py','6: ("Receiving manager", "June 2023")','6: ("Receiving manager", "June 2026")'),('chart.py','("datedask", "Same, plus','("dated", "Same, plus')]
BUGS += [
    ("score.py", "min(only_first, only_second)", "max(only_first, only_second)"),
    ("score.py", "sum(second[i] and not first[i]", "sum(second[i] and first[i]"),
    ("score.py", "if len(first) != len(second):", "if False:"),
    ("score.py", "range(k + 1)", "range(k)"),
    ("sheetlint.py", "elif age > 12:", "elif age > 13:"),
    ("sheetlint.py", "(today.year - year) * 12 + today.month - month", "(today.year - year) * 12"),
    ("sheetlint.py", "if not owner or not owner.group(1).strip():", "if not owner:"),
    ("sheetlint.py", "if age < 0:", "if False:"),
    ("sheetlint.py", "if not seen:", "if False:"),
    ("sheetlint.py", "(?!Last reviewed)", ""),
    ("sheetlint.py", "if n in seen:", "if False:"),
    ("__main__.py", "if all(f\"{m}|{cond}\" in runs3 for cond in conds)", ""),
]
# fmt: on


def survives(bug):
    name, find, put = bug
    work = Path(tempfile.mkdtemp())
    try:
        shutil.copytree(ROOT, work / "x", ignore=shutil.ignore_patterns(".git", "__pycache__", ".ruff_cache"))
        target = work / "x" / "dockcalls" / name
        text = target.read_text()
        if find not in text:
            raise SystemExit(f"cannot plant {bug!r}: the text to replace is gone, so update tools/planted_bugs.py")
        target.write_text(text.replace(find, put, 1))
        done = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=work / "x", capture_output=True)
        return done.returncode == 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    with ThreadPoolExecutor(6) as pool:
        lived = list(pool.map(survives, BUGS))
    alive = [bug for i, bug in enumerate(BUGS) if lived[i]]
    print(f"{len(BUGS) - len(alive)} of {len(BUGS)} planted bugs caught")
    for bug in alive:
        print("  survived:", bug)
    return 1 if alive else 0


if __name__ == "__main__":
    sys.exit(main())
