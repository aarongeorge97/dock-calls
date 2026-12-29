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
