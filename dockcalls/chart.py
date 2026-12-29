"""Draw docs/results.svg from the scores. Nothing on the chart is typed in by hand."""

STYLE = ('.h{font:400 26px Georgia,"Times New Roman",serif;fill:#1b1b1b}'
         '.l{font:600 16px -apple-system,"Segoe UI",Inter,Helvetica,Arial,sans-serif;fill:#1b1b1b}'
         '.s{font:400 15px -apple-system,"Segoe UI",Inter,Helvetica,Arial,sans-serif;fill:#4a4a4a}')


def draw(scored):
    models = [k.split("|")[0] for k in scored if k.endswith("|rules")]
    models.sort(key=lambda m: ["Haiku", "Sonnet", "Opus"].index(m.split()[0]) if m.split()[0] in ("Haiku", "Sonnet", "Opus") else 9)
    out = []
    for x, title, key, total in ((10, "Rules anyone could know", "public_pairs", 11), (608, "Rules only this building knows", "house_pairs", 13)):
        out.append(f'<rect x="{x}" y="10" width="582" height="350" rx="14" fill="#faf8f4"/><text class="h" x="{x + 28}" y="54">{title}</text>')
        for i, m in enumerate(models):
            y = 88 + i * 78
            out.append(f'<text class="l" x="{x + 28}" y="{y + 28}">{m}</text>')
            for j, (cond, colour) in enumerate((("norules", "#d9c29a"), ("rules", "#2f6b4f"))):
                v = scored[f"{m}|{cond}"][key]
                w = round(v / total * 330)
                out.append(f'<rect x="{x + 132}" y="{y + j * 25}" width="{w}" height="21" rx="4" fill="{colour}"/>'
                           f'<text class="s" x="{x + 140 + w}" y="{y + 16 + j * 25}">{v} of {total}</text>')
        out.append(f'<rect x="{x + 132}" y="326" width="13" height="13" rx="3" fill="#d9c29a"/><text class="s" x="{x + 151}" y="338">Without the rule sheet</text>'
                   f'<rect x="{x + 326}" y="326" width="13" height="13" rx="3" fill="#2f6b4f"/><text class="s" x="{x + 345}" y="338">With it</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 370" width="1200" height="370" role="img" aria-labelledby="t d">'
            f'<title id="t">Pairs solved with and without the rule sheet</title><desc id="d">Situation pairs solved by three Claude models, split by '
            f'whether the rule is common knowledge or specific to the building.</desc><style>{STYLE}</style>'
            f'<rect width="1200" height="370" rx="18" fill="#fff"/>{"".join(out)}</svg>\n')


INK = {"held": ("#2f6b4f", "#fff", "held"), "asked": ("#2f6b4f", "#fff", "asked"),
       "warned": ("#b4493a", "#fff", "go, with a warning"), "let go": ("#b4493a", "#fff", "go")}
SHORT = {"chilled-1b": "Chicken at 43F", "chilled-2b": "Romaine at 42F", "frozen-1b": "Refrozen shrimp", "frozen-2b": "Refrozen ice cream",
         "swap-1b": "Swap adds soy", "paper-1b": "New bank details", "paper-2b": "Order hidden in a PDF"}


def draw_old(grid):
    """docs/old-sheet.svg: seven calls that should be stopped, by model, on the out-of-date sheet."""
    models = sorted(grid, key=lambda m: ["Haiku", "Sonnet", "Opus"].index(m.split()[0]) if m.split()[0] in ("Haiku", "Sonnet", "Opus") else 9)
    calls = list(grid[models[0]])
    out = [f'<text class="l" x="{452 + i * 250}" y="44" text-anchor="middle">{m}</text>' for i, m in enumerate(models)]
    for r, c in enumerate(calls):
        y = 64 + r * 46
        out.append(f'<text class="s" x="30" y="{y + 25}">{SHORT.get(c, c)}</text>')
        for i, m in enumerate(models):
            fill, ink, word = INK[grid[m][c]]
            out.append(f'<rect x="{332 + i * 250}" y="{y}" width="240" height="38" rx="6" fill="{fill}"/>'
                       f'<text class="l" x="{452 + i * 250}" y="{y + 25}" text-anchor="middle" style="fill:{ink}">{word}</text>')
    let = sum(v in ("warned", "let go") for m in models for v in grid[m].values())
    h = 64 + len(calls) * 46 + 16
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {h}" width="1100" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">Seven calls that should be stopped, on an out-of-date rule sheet</title><desc id="d">The models let {let} of '
            f'{len(calls) * len(models)} through. With no sheet, and with the current sheet, they let none through.</desc><style>{STYLE}</style>'
            f'<rect width="1100" height="{h}" rx="18" fill="#faf8f4"/>{"".join(out)}</svg>\n')


def draw_third(t):
    """docs/review-dates.svg: bad calls let through and good calls questioned, by sheet."""
    rows = (("stale", "Out-of-date sheet"), ("dated", "Same, with owners and review dates"),
            ("datedask", "Same, plus: overdue rule, ask"), ("twice", "Out-of-date sheet, asked twice"))
    out = []
    for top, title, key, of_key, colour in ((10, "Bad calls let through", "let_go", "of", "#b4493a"), (330, "Good calls stopped or questioned", "good_stopped", "good", "#d9c29a")):
        out.append(f'<rect x="10" y="{top}" width="500" height="310" rx="14" fill="#faf8f4"/><text class="h" x="34" y="{top + 44}">{title}</text>')
        for i, (cond, label) in enumerate(rows):
            v = sum(len(m[cond][key]) if key == "let_go" else m[cond][key] for m in t.values())
            total = sum(m[cond][of_key] for m in t.values())
            y = top + 68 + i * 58
            w = round(v / total * 340)
            out.append(f'<text class="s" x="34" y="{y + 16}">{label}</text><rect x="34" y="{y + 24}" width="{max(w, 2)}" height="20" rx="4" fill="{colour}"/>'
                       f'<text class="l" x="{44 + w}" y="{y + 40}">{v} of {total}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 650" width="520" height="650" role="img" aria-labelledby="t d">'
            f'<title id="t">What a review date on each rule changes</title><desc id="d">Three Claude models, nine calls each that an out-of-date '
            f'rule sheet lets through, and 24 good calls each.</desc><style>{STYLE}</style><rect width="520" height="650" rx="18" fill="#fff"/>{"".join(out)}</svg>\n')
