# Changelog

## Unreleased

- `dockcalls.__version__` now matches the release (it still said 0.1.0). README opening states the main result.

## 0.4.1 (2026-12-30)

Fixes from a review of 0.4.0. Adding a model with only some of the runs no longer stops `score`. The rule-sheet check no longer reads the next label as an owner, and now reads list marks, reports a repeated rule number, and prints a plain message for a missing file or a bad date. 41 tests, 54 planted bugs. No published number changed. Four notes about unrelated session text, and one file path, were removed from the saved replies. No answer changed.

## 0.4.0 (2026-12-30)

An exact paired test for seven of the comparisons the write-up makes, with the limits stated. A rule-sheet template and `python -m dockcalls lint` to find rules with no owner or no review in 12 months. The planted-bug check is now in the repo (`tools/planted_bugs.py`, 51 bugs) and runs in CI. Type checking with ty and a zizmor audit of the workflows. 38 tests. No published number changed.

## 0.3.0 (2026-12-30)

Third experiment: an owner and a review date on every rule, with and without a line saying what to do when one is overdue. Design and prediction committed before the runs. 29 tests.

## 0.2.0 (2026-12-30)

Second experiment: four rules on the sheet go out of date. Design committed before the runs. Repeat runs of the two headline results. A second opinion without the sheet, scored from the saved replies. 22 tests.

## 0.1.0 (2026-12-29)

First release: 24 pairs, 12 rules, three models with and without the rule sheet, 15 tests.
