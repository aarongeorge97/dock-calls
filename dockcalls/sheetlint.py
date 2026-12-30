"""Check a rule sheet: every rule needs an owner and a review inside the last 12 months.

A rule is a numbered line. Its label goes at the end, in square brackets:
    3. Frozen food: fine if it is hard now. If it is soft, hold. [Owner: QA lead. Last reviewed: March 2026]
"""
import re
from datetime import date

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
RULE = re.compile(r"^(?:[-*]\s+)?(\d+)[.)]\s+(.*)$")
OWNER = re.compile(r"\[[^\]]*Owner:\s*((?:(?!Last reviewed)[^.\]])*)", re.I)
REVIEWED = re.compile(r"\[[^\]]*Last reviewed:\s*([A-Za-z]+)\s+(\d{4})", re.I)


def months_since(month, year, today):
    return (today.year - year) * 12 + today.month - month


def lint(text, today):
    """Returns [(rule number, what is wrong)]. An empty list means the sheet passes."""
    if not isinstance(today, date):
        raise TypeError("today must be a date, so the answer does not depend on when the check runs")
    problems, seen = [], []
    for line in text.splitlines():
        m = RULE.match(line.strip())
        if not m:
            continue
        n, owner, when = int(m.group(1)), OWNER.search(line), REVIEWED.search(line)
        if n in seen:
            problems.append((n, "this rule number is used twice"))
        seen.append(n)
        if not owner or not owner.group(1).strip():
            problems.append((n, "no owner"))
        if not when:
            problems.append((n, "no review date"))
        elif when.group(1).lower() not in MONTHS:
            problems.append((n, f"cannot read the review date: {when.group(1)} {when.group(2)}"))
        else:
            age = months_since(MONTHS.index(when.group(1).lower()) + 1, int(when.group(2)), today)
            if age < 0:
                problems.append((n, "review date is in the future"))
            elif age > 12:
                problems.append((n, f"last reviewed {age} months ago"))
    if not seen:
        problems.append((0, "no numbered rules found"))
    return problems
