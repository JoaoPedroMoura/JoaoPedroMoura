"""Gera os cards de atividade com dados reais da conta, incluindo repositórios privados.

Requer a variável GH_TOKEN: token pessoal (classic) com os escopos `repo` e `read:user`.
Sem token, use `python profile/gen_stats.py --demo` para gerar com dados de exemplo.
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import config as C
from theme import (AMBER, BG, BLUE, BORDER, DIM, GREEN, HEAT, MONO, MUTED, PANEL, PANEL2, PURPLE, SANS, TEXT,
                   fade_in, panel, svg, text)

OUT = Path(__file__).parent
USER = os.environ.get("GH_USER", C.USER)
W = 880

# Linguagens que só poluem o gráfico
IGNORED = {"HTML", "CSS", "SCSS", "Dockerfile", "Shell", "PowerShell", "Batchfile", "Makefile", "Procfile",
           "Jupyter Notebook", "Just", "TSQL", "PLpgSQL", "Smarty", "Mako"}
# Repositórios a ignorar (nome ou dono/nome)
SKIP_REPOS = {f"{C.USER}/{C.USER}"}

MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
# Níveis de cor calculados pelo GitHub, na ordem da escala HEAT
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


# ------------------------------------------------------------------ coleta
def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": f"{USER}-profile"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]


Q_RANGE = """query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){ createdAt
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount contributionLevel } } }
    } } }"""

Q_REPOS = """query($login:String!,$cursor:String){
  user(login:$login){
    repositories(first:100, after:$cursor, ownerAffiliations:[OWNER,COLLABORATOR,ORGANIZATION_MEMBER]){
      pageInfo{ hasNextPage endCursor }
      nodes{ nameWithOwner isFork owner{ login }
        languages(first:15, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } } } }"""


def collect(token):
    now = datetime.now(timezone.utc)
    year = gql(Q_RANGE, {"login": USER, "from": (now - timedelta(days=364)).isoformat(),
                         "to": now.isoformat()}, token)["user"]
    created = datetime.fromisoformat(year["createdAt"].replace("Z", "+00:00"))
    cal = year["contributionsCollection"]["contributionCalendar"]
    calendar = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    levels = {d["date"]: LEVELS.index(d["contributionLevel"]) for w in cal["weeks"] for d in w["contributionDays"]}

    total = commits = prs = reviews = 0
    for y in range(created.year, now.year + 1):
        c = gql(Q_RANGE, {"login": USER, "from": f"{y}-01-01T00:00:00Z", "to": f"{y}-12-31T23:59:59Z"},
                token)["user"]["contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]
        prs += c["totalPullRequestContributions"]
        reviews += c["totalPullRequestReviewContributions"]

    # Linguagens: cada repositório pesa igual, para um projeto gigante não dominar o gráfico
    shares, colors, repos, cursor = {}, {}, 0, None
    while True:
        r = gql(Q_REPOS, {"login": USER, "cursor": cursor}, token)["user"]["repositories"]
        for n in r["nodes"]:
            if n["nameWithOwner"] in SKIP_REPOS or n["isFork"]:
                continue
            repos += 1
            edges = [e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED]
            tot = sum(e["size"] for e in edges)
            for e in edges if tot else []:
                name = e["node"]["name"]
                shares[name] = shares.get(name, 0) + e["size"] / tot
                colors[name] = e["node"]["color"] or "#8b949e"
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    s = sum(shares.values()) or 1
    langs = sorted(([k, colors[k], v * 100 / s] for k, v in shares.items()), key=lambda x: -x[2])
    return {"total": total, "since": created.year, "commits": commits, "prs": prs, "reviews": reviews,
            "repos": repos, "last_year": cal["totalContributions"], "langs": langs, "calendar": calendar,
            "levels": levels}


def demo_data():
    """Dados falsos só para pré-visualizar o visual localmente."""
    rnd = random.Random(7)
    end = date.today()
    start = end - timedelta(days=end.weekday() + 1 + 52 * 7)
    weeks, d = [], start
    while d <= end:
        wk = []
        for _ in range(7):
            if d > end:
                break
            weekday = d.weekday() < 5
            base = rnd.random()
            n = 0 if base < (0.18 if weekday else 0.6) else int(rnd.expovariate(1 / (7 if weekday else 3)))
            wk.append((d.isoformat(), min(n, 40)))
            d += timedelta(days=1)
        weeks.append(wk)
    langs = [["C#", "#178600", 46.0], ["TypeScript", "#3178c6", 30.5], ["Python", "#3572A5", 10.2],
             ["JavaScript", "#f1e05a", 7.1], ["SQL", "#e38c00", 6.2]]
    return {"total": 4210, "since": 2019, "commits": 3380, "prs": 312, "reviews": 145, "repos": 38,
            "last_year": sum(c for w in weeks for _, c in w), "langs": langs, "calendar": weeks,
            "levels": {ds: min(4, -(-c // 5)) for w in weeks for ds, c in w}}


# ------------------------------------------------------------------ cálculos
def streaks(calendar):
    days = [c for w in calendar for _, c in w]
    best = cur = 0
    for c in days:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    current = 0
    for c in reversed(days[:-1] if days and days[-1] == 0 else days):  # hoje ainda pode estar vazio
        if not c:
            break
        current += 1
    return current, best


def fmt(n):
    return f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------ cards
def stats_card(d):
    cur, best = streaks(d["calendar"])
    tiles = [
        (fmt(d["total"]), "contribuições", f"desde {d['since']}", BLUE),
        (fmt(d["commits"]), "commits", "públicos + privados", PURPLE),
        (fmt(d["prs"]), "PRs abertos", "incluindo privados", GREEN),
        (f"{cur}d", "sequência atual", f"recorde do ano: {best}d", AMBER),
    ]
    H, gap = 150, 16
    tw = (W - gap * 3) / 4
    out = []
    for i, (num, lab, sub, c) in enumerate(tiles):
        x = i * (tw + gap)
        g = (panel(x, 0, tw, H) + f'<rect x="{x + 20}" y="0" width="38" height="3" rx="1.5" fill="{c}"/>'
             + text(x + 20, 72, num, 40, TEXT, SANS, 800, "start", 'letter-spacing="-1"')
             + text(x + 20, 102, lab.upper(), 11, c, MONO, 700, "start", 'letter-spacing="1.5"')
             + text(x + 20, 124, sub, 11.5, MUTED, MONO))
        out.append(fade_in(g, 0.1 + i * 0.12, 10))
    return svg(W, H, "\n".join(out), "Estatísticas: " + "; ".join(f"{t[0]} {t[1]}" for t in tiles))


def langs_card(d, limit=6):
    langs = [l for l in d["langs"] if l[2] >= 1][:limit]  # o resto cai em "Outras"
    other = 100 - sum(p for _, _, p in langs)
    if other > 0.5:
        langs = langs + [["Outras", DIM, other]]
    H = 150
    body = [panel(0, 0, W, H), text(24, 36, "LINGUAGENS MAIS USADAS", 11, MUTED, MONO, 700, "start", 'letter-spacing="1.5"'),
            text(W - 24, 36, f"{d['repos']} repositórios analisados", 11, DIM, MONO, 500, "end")]
    bx, bw, by = 24, W - 48, 56
    body.append(f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7"/></clipPath>')
    x, segs = bx, []
    for i, (name, color, pct) in enumerate(langs):
        w = bw * pct / 100
        segs.append(f'<rect x="{x:.1f}" y="{by}" width="0" height="14" fill="{color}">'
                    f'<animate attributeName="width" from="0" to="{w:.1f}" dur=".6s" begin="{0.1 + i * 0.12:.2f}s" '
                    f'fill="freeze"/></rect>')
        x += w
    body.append(f'<g clip-path="url(#bar)"><rect x="{bx}" y="{by}" width="{bw}" height="14" fill="{PANEL2}"/>'
                + "".join(segs) + "</g>")
    cols = 4
    for i, (name, color, pct) in enumerate(langs):
        cx = 24 + (i % cols) * ((W - 48) / cols)
        cy = 100 + (i // cols) * 26
        body.append(fade_in(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{color}"/>'
                            + text(cx + 18, cy, name, 13, TEXT, SANS, 600)
                            + text(cx + 18 + len(name) * 7.6 + 8, cy, f"{pct:.1f}%", 12, MUTED, MONO),
                            0.3 + i * 0.08, 4))
    H = 100 + ((len(langs) - 1) // cols) * 26 + 30
    body[0] = panel(0, 0, W, H)
    return svg(W, H, "\n".join(body), "Linguagens: " + ", ".join(f"{n} {p:.1f}%" for n, _, p in langs))


def heatmap_card(d):
    cal = d["calendar"]
    cell, gap = 12, 3
    x0, y0 = 48, 66
    H = y0 + 7 * (cell + gap) + 46
    body = [panel(0, 0, W, H),
            text(24, 30, f"{fmt(d['last_year'])} CONTRIBUIÇÕES NO ÚLTIMO ANO", 11, MUTED, MONO, 700, "start",
                 'letter-spacing="1.5"')]
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        body.append(text(x0 - 8, y0 + i * (cell + gap) + 10, lab, 10, MUTED, MONO, 500, "end"))
    last_month = None
    for wi, week in enumerate(cal):
        x = x0 + wi * (cell + gap)
        first = date.fromisoformat(week[0][0])
        if first.month != last_month and wi < len(cal) - 2:
            last_month = first.month
            if wi > 0 or first.day <= 7:
                body.append(text(x, y0 - 8, MONTHS[first.month - 1], 10, MUTED, MONO, 500))
        for ds, c in week:
            dd = date.fromisoformat(ds)
            row = (dd.weekday() + 1) % 7  # domingo no topo, igual ao GitHub
            delay = 0.02 * wi
            body.append(f'<rect x="{x}" y="{y0 + row * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" '
                        f'fill="{HEAT[d["levels"][ds]]}" opacity="0"><title>{ds}: {c}</title>'
                        f'<animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{delay:.2f}s" '
                        f'fill="freeze"/></rect>')
    lx = W - 24 - 5 * (cell + gap) - 70
    body.append(text(lx - 6, H - 16, "menos", 10, MUTED, MONO, 500, "end"))
    for i, c in enumerate(HEAT):
        body.append(f'<rect x="{lx + i * (cell + gap)}" y="{H - 26}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>')
    body.append(text(lx + 5 * (cell + gap) + 4, H - 16, "mais", 10, MUTED, MONO, 500))
    return svg(W, H, "\n".join(body), f"{d['last_year']} contribuições no último ano")


def heatmap_3d(d):
    """Skyline 3D do calendário: a altura de cada dia é proporcional às contribuições."""
    cal = d["calendar"]
    mx = max((c for w in cal for _, c in w), default=1) or 1
    a, c_ = 11.2, 1.9       # vetor da semana (para a direita, subindo de leve)
    b, dd_ = 6.4, 5.6       # vetor do dia da semana (para frente/esquerda)
    hmax = 74.0
    ox, oy = 26 + 7 * b, len(cal) * c_ + hmax + 22
    tops = HEAT

    def shade(hexc, f):
        h = hexc.lstrip("#")
        r, g, bb = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return "#%02x%02x%02x" % (int(r * f), int(g * f), int(bb * f))

    def pt(w, r, h=0.0):
        return ox + w * a - r * b, oy - w * c_ + r * dd_ - h

    P = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    cells = []
    for wi, week in enumerate(cal):
        for ds, c in week:
            cells.append(((date.fromisoformat(ds).weekday() + 1) % 7, wi, c, ds))
    cells.sort(key=lambda t: (t[0], t[1]))  # de trás para frente, da esquerda para a direita
    g = .14  # vão entre as colunas
    polys = []
    for row, wi, c, ds in cells:
        h = 1.5 + (c / mx) ** 0.8 * hmax if c else 1.5
        top = tops[d["levels"][ds]]
        w0, w1, r0, r1 = wi + g, wi + 1 - g, row + g, row + 1 - g
        t = [pt(w0, r0, h), pt(w1, r0, h), pt(w1, r1, h), pt(w0, r1, h)]
        front = [pt(w0, r1, h), pt(w1, r1, h), pt(w1, r1), pt(w0, r1)]
        right = [pt(w1, r0, h), pt(w1, r1, h), pt(w1, r1), pt(w1, r0)]
        delay = 0.1 + wi * 0.018
        polys.append(
            f'<g opacity="0"><title>{ds}: {c}</title>'
            f'<animate attributeName="opacity" from="0" to="1" dur=".3s" begin="{delay:.2f}s" fill="freeze"/>'
            f'<polygon points="{P(front)}" fill="{shade(top, .62)}"/>'
            f'<polygon points="{P(right)}" fill="{shade(top, .45)}"/>'
            f'<polygon points="{P(t)}" fill="{top}"/></g>')
    H = max(int(pt(0, 7)[1] + 26), 240)
    cur, best = streaks(cal)
    busiest = max(((ds, c) for w in cal for ds, c in w), key=lambda t: t[1], default=("", 0))
    bd = date.fromisoformat(busiest[0]) if busiest[0] else None
    ndays = sum(len(w) for w in cal)
    info = [
        ("MELHOR DIA", f"{busiest[1]} contribuições", f"{bd.day:02d}/{bd.month:02d}/{bd.year}" if bd else "-"),
        ("SEQUÊNCIA", f"{cur} {'dia' if cur == 1 else 'dias'}", f"recorde: {best} {'dia' if best == 1 else 'dias'}"),
        ("MÉDIA", f"{d['last_year'] / max(1, ndays):.1f} por dia", "no último ano"),
    ]
    body = [panel(0, 0, W, H),
            text(24, 30, "CONTRIBUIÇÕES EM 3D", 11, MUTED, MONO, 700, "start", 'letter-spacing="1.5"'),
            "".join(polys)]
    for i, (k, v, sub) in enumerate(info):
        y = 50 + i * 62
        body.append(fade_in(text(W - 26, y, k, 10.5, BLUE, MONO, 700, "end", 'letter-spacing="1.5"')
                            + text(W - 26, y + 24, v, 19, TEXT, SANS, 750, "end")
                            + text(W - 26, y + 42, sub, 11, MUTED, MONO, 500, "end"), 1.0 + i * .15, 6))
    return svg(W, H, "\n".join(body),
               f"Contribuições do último ano em 3D: {d['last_year']} no total, melhor dia com {busiest[1]}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        data = demo_data()
    else:
        tok = os.environ.get("GH_TOKEN")
        if not tok:
            sys.exit("GH_TOKEN não definido. Use --demo para pré-visualizar com dados de exemplo.")
        data = collect(tok)
    for name, fn in [("stats.svg", stats_card), ("langs.svg", langs_card), ("heatmap.svg", heatmap_card),
                     ("heatmap-3d.svg", heatmap_3d)]:
        (OUT / name).write_text(fn(data), encoding="utf-8")
        print("ok", name)
