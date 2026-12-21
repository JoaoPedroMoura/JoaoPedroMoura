"""Gera os SVGs estáticos do perfil (header, títulos, cards de sobre/projetos/destaques, rodapé).

Uso: python profile/gen_assets.py
"""
import json
import os
import re
import urllib.request
from pathlib import Path

import config as C
from theme import (ACCENTS, AMBER, BG, BLUE, BODY, BORDER, DIM, GREEN, MONO, MUTED, NAME_MID, OK, PANEL, PANEL2,
                   RED, SANS, SYN, TEXT, YELLOW, esc, fade_in, mono_width, panel, svg, text, wrap)

OUT = Path(__file__).parent
W = 880


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("ok", name)


# ------------------------------------------------------------------ header
def header():
    H = 250
    defs = f"""
<linearGradient id="hg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{PANEL2}"/><stop offset="1" stop-color="{BG}"/>
</linearGradient>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{TEXT}"/><stop offset=".55" stop-color="{NAME_MID}"/><stop offset="1" stop-color="{BLUE}"/>
</linearGradient>
<pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse">
  <path d="M22 0H0V22" fill="none" stroke="{BORDER}" stroke-width=".6" opacity=".55"/>
</pattern>
<radialGradient id="glow" cx=".85" cy=".2" r=".6">
  <stop offset="0" stop-color="{BLUE}" stop-opacity=".28"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
</radialGradient>
<clipPath id="win"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>"""

    body = [f'<g clip-path="url(#win)">',
            f'<rect width="{W}" height="{H}" fill="url(#hg)"/>',
            f'<rect width="{W}" height="{H}" fill="url(#grid)"/>',
            f'<rect width="{W}" height="{H}" fill="url(#glow)"/>',
            # barra de título
            f'<rect width="{W}" height="38" fill="{PANEL}"/>',
            f'<line x1="0" y1="38" x2="{W}" y2="38" stroke="{BORDER}"/>']
    for i, c in enumerate([RED, YELLOW, OK]):
        body.append(f'<circle cx="{22 + i * 20}" cy="19" r="6" fill="{c}" opacity=".85"/>')
    body.append(text(W / 2, 24, f"~/{C.USER.lower()}", 12.5, MUTED, MONO, 500, "middle"))

    # chaves flutuando à direita
    for x, y, s, sz, d in [(760, 120, "{ }", 64, 0), (690, 205, "</>", 30, 1.2), (820, 210, "=>", 26, 2.1),
                           (640, 95, "λ", 28, .6)]:
        body.append(
            f'<g opacity=".16">{text(x, y, s, sz, BLUE, MONO, 700, "middle")}'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="6s" '
            f'begin="{d}s" repeatCount="indefinite"/></g>')

    # linha 1: comando + nome
    body.append(fade_in(
        text(32, 78, "$", 15, GREEN, MONO, 700) + text(50, 78, "whoami", 15, TEXT, MONO, 500), 0.1, 4))
    body.append(fade_in(text(32, 132, C.NAME, 46, "url(#name)", SANS, 800, "start", 'letter-spacing="-1.2"'), 0.35))
    body.append(fade_in(text(34, 160, f"◆ {C.LOCATION}", 13, MUTED, MONO, 500), 0.55, 4))

    # linha 2: comando + papéis sendo digitados em loop
    body.append(fade_in(
        text(32, 200, "$", 15, GREEN, MONO, 700) + text(50, 200, "cat role.txt", 15, TEXT, MONO, 500), 0.7, 4))

    slot, n = 3.6, len(C.ROLES)
    T = slot * n
    size, x0, y = 16, 32, 228
    for i, role in enumerate(C.ROLES):
        w = mono_width(role, size) + 4
        a, b = i / n, (i + 1) / n
        t_typed = a + (b - a) * 0.40
        t_hold = a + (b - a) * 0.85
        kt = [0, a, t_typed, t_hold, b, 1]
        # remove keyTimes duplicados nos extremos
        widths = [0, 0, w, w, 0, 0]
        pairs = []
        for k, v in zip(kt, widths):
            if pairs and abs(pairs[-1][0] - k) < 1e-9:
                pairs[-1] = (k, v)
            else:
                pairs.append((k, v))
        kts = ";".join(f"{k:.4f}" for k, _ in pairs)
        vals = ";".join(f"{v:.1f}" for _, v in pairs)
        body.append(
            f'<clipPath id="r{i}"><rect x="{x0}" y="{y - 18}" width="0" height="26">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{kts}" dur="{T}s" begin="1s" '
            f'repeatCount="indefinite"/></rect></clipPath>'
            f'<g clip-path="url(#r{i})">{text(x0, y, role, size, BLUE, MONO, 600)}</g>')
        # cursor acompanhando a digitação deste papel
        xs = ";".join(f"{x0 + v:.1f}" for _, v in pairs)
        op = ";".join("1" if a - 1e-9 <= k < b - 1e-9 else "0" for k, _ in pairs)
        body.append(
            f'<rect x="{x0}" y="{y - 15}" width="9" height="19" fill="{BLUE}" opacity="0">'
            f'<animate attributeName="x" values="{xs}" keyTimes="{kts}" dur="{T}s" begin="1s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{op}" keyTimes="{kts}" dur="{T}s" begin="1s" '
            f'calcMode="discrete" repeatCount="indefinite"/></rect>')
    body.append('</g>')
    body.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{BORDER}"/>')
    return svg(W, H, "\n".join(body), f"{C.NAME} — {C.ROLES[0]}", defs)


# ------------------------------------------------------------------ títulos de seção
def title(num, label, hint):
    H = 46
    body = [
        text(0, 30, f"// {num:02d}", 14, BLUE, MONO, 700),
        text(58, 31, label, 22, TEXT, SANS, 750, "start", 'letter-spacing="-.3"'),
    ]
    lx = 58 + len(label) * 12.2 + 18
    body.append(f'<line x1="{lx}" y1="25" x2="{W}" y2="25" stroke="{BORDER}" stroke-dasharray="3 5">'
                f'<animate attributeName="x2" from="{lx}" to="{W}" dur="1s" fill="freeze"/></line>')
    body.append(f'<rect x="{W - mono_width(hint, 11) - 18}" y="13" width="{mono_width(hint, 11) + 18}" height="24" '
                f'rx="12" fill="{BG}" stroke="{BORDER}"/>')
    body.append(text(W - 9, 29, hint, 11, MUTED, MONO, 500, "end"))
    return svg(W, H, "\n".join(body), f"{num:02d} {label}")


# ------------------------------------------------------------------ sobre (objeto C#)
def about_card():
    lines = []
    kw, ty, st, nu, pu, cm, pr = (SYN[k] for k in ("kw", "type", "str", "num", "punc", "comment", "prop"))

    def tok(s, c):
        return f'<tspan fill="{c}">{esc(s)}</tspan>'

    lines.append(tok("var ", kw) + tok("me", pr) + tok(" = ", pu) + tok("new ", kw) + tok("Developer", ty))
    lines.append(tok("{", pu))
    for k, v in C.ABOUT.items():
        pre = "    " + f'{tok(k, pr)}{tok(" = ", pu)}'
        if isinstance(v, list):
            items = tok(", ", pu).join(tok(f'"{x}"', st) for x in v)
            val = tok("[", pu) + items + tok("]", pu)
        elif isinstance(v, int):
            val = tok(str(v), nu)
        else:
            val = tok(f'"{v}"', st)
        lines.append(pre + val + tok(",", pu))
    lines.append(tok("};", pu))
    lines.append("")
    lines.append(tok("// ", cm) + tok("escrevo código de produção de dia e construo produtos de noite.", cm))

    lh, top = 23, 66
    H = top + len(lines) * lh + 18
    body = [panel(0, 0, W, H), f'<rect x="1" y="1" width="{W - 2}" height="36" rx="14" fill="{PANEL2}"/>',
            f'<rect x="1" y="22" width="{W - 2}" height="15" fill="{PANEL2}"/>',
            f'<line x1="0" y1="37" x2="{W}" y2="37" stroke="{BORDER}"/>',
            f'<rect x="16" y="9" width="120" height="28" rx="6" fill="{PANEL}" stroke="{BORDER}"/>',
            text(28, 28, "Me.cs", 12.5, TEXT, MONO, 600),
            f'<circle cx="122" cy="23" r="3.5" fill="{BLUE}"/>']
    for i, ln in enumerate(lines):
        y = top + i * lh
        num = text(34, y, str(i + 1), 13, DIM, MONO, 400, "end")
        row = (f'<text x="56" y="{y}" font-family="{MONO}" font-size="14" xml:space="preserve">{ln}</text>'
               if ln else "")
        body.append(fade_in(num + row, 0.1 + i * 0.07, 0, 0.35))
    # cursor piscando na última linha
    y = top + (len(lines) - 1) * lh
    body.append(f'<rect x="{56 + mono_width("// escrevo código de produção de dia e construo produtos de noite.", 14) + 4}" '
                f'y="{y - 13}" width="8" height="17" fill="{BLUE}"><animate attributeName="opacity" '
                f'values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    alt = f"{C.ABOUT['Name']}, {C.ABOUT['Role']}. " + ", ".join(
        f"{k}: {', '.join(v) if isinstance(v, list) else v}" for k, v in C.ABOUT.items() if k not in ("Name", "Role"))
    return svg(W, H, "\n".join(body), alt)


# ------------------------------------------------------------------ destaques
def count_adrs(fallback):
    token = os.environ.get("GH_TOKEN")
    if not token:
        return fallback
    repo, path = C.ADR_SOURCE
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/contents/{path}",
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            names = [f["name"] for f in json.load(r)]
    except Exception as e:  # sem acesso ao repo não pode derrubar o resto do perfil
        print("aviso: não consegui contar os ADRs:", e)
        return fallback
    return str(sum(1 for n in names if re.match(r"\d{4}-.*\.md$", n) and not n.startswith("0000")))


def highlights():
    items = [(count_adrs(num) if lab == "ADRs" else num, lab, sub, ci) for num, lab, sub, ci in C.HIGHLIGHTS]
    H, n, gap = 150, len(items), 16
    tw = (W - gap * (n - 1)) / n
    body = []
    for i, (num, lab, sub, ci) in enumerate(items):
        c = ACCENTS[ci % len(ACCENTS)]
        x = i * (tw + gap)
        g = [panel(x, 0, tw, H),
             f'<rect x="{x + 20}" y="0" width="38" height="3" rx="1.5" fill="{c}"/>',
             text(x + 20, 72, num, 42, TEXT, SANS, 800, "start", 'letter-spacing="-1"'),
             text(x + 20, 102, lab.upper(), 11.5, c, MONO, 700, "start", 'letter-spacing="1.5"'),
             text(x + 20, 124, sub, 12.5, MUTED, MONO)]
        body.append(fade_in("".join(g), 0.1 + i * 0.12, 10))
    return svg(W, H, "\n".join(body), "; ".join(f"{a} {b} ({c})" for a, b, c, _ in items))


# ------------------------------------------------------------------ cards de projeto
STATUS = {
    "producao": ("EM PRODUÇÃO", GREEN),
    "evolucao": ("NO AR, EM EVOLUÇÃO", GREEN),
    "trabalho": ("NO TRABALHO", BODY),
    "construcao": ("EM CONSTRUÇÃO", AMBER),
}


def project_card(p, i):
    PW, PH = 430, 220
    label, color = STATUS[p["status"]]
    body = [panel(0, 0, PW, PH),
            f'<rect x="1" y="1" width="4" height="{PH - 2}" rx="2" fill="{color}" opacity=".9"/>']
    # selo de status com pulso
    sw = mono_width(label, 10.5) + len(label) + 40
    body.append(f'<rect x="{PW - sw - 18}" y="20" width="{sw}" height="24" rx="12" fill="{color}" fill-opacity=".12" '
                f'stroke="{color}" stroke-opacity=".45"/>')
    body.append(f'<circle cx="{PW - sw - 4}" cy="32" r="3.5" fill="{color}"><animate attributeName="opacity" '
                f'values="1;.25;1" dur="1.8s" repeatCount="indefinite"/></circle>')
    body.append(text(PW - 28, 36, label, 10.5, color, MONO, 700, "end", 'letter-spacing="1"'))

    body.append(text(26, 40, p["tag"], 11.5, MUTED, MONO, 500))
    body.append(text(26, 74, p["name"], 25, TEXT, SANS, 800, "start", 'letter-spacing="-.4"'))
    for j, ln in enumerate(wrap(p["desc"], 52)[:3]):
        body.append(text(26, 104 + j * 20, ln, 13.5, BODY, SANS, 400))

    # chips da stack
    x, y = 26, 176
    for s in p["stack"]:
        cw = mono_width(s, 11) + 18
        if x + cw > PW - 20:
            break
        body.append(f'<rect x="{x}" y="{y}" width="{cw}" height="24" rx="6" fill="{PANEL2}" stroke="{BORDER}"/>')
        body.append(text(x + 9, y + 16, s, 11, TEXT, MONO, 500))
        x += cw + 7
    if p.get("link"):
        body.append(text(PW - 22, 74, "↗", 18, BLUE, SANS, 700, "end"))
    alt = f'{p["name"]} ({label.lower()}): {p["desc"]} Stack: {", ".join(p["stack"])}.'
    return svg(PW, PH, fade_in("\n".join(body), 0.1 + (i % 2) * 0.15, 10), alt)


# ------------------------------------------------------------------ trajetória
def timeline():
    n = len(C.TIMELINE)
    pad, ly = 40, 62
    step = (W - 2 * pad) / (n - 1)
    edu_h = 34 * len(C.EDUCATION) + 46
    H = 200 + edu_h
    body = [panel(0, 0, W, H),
            text(24, 32, "EXPERIÊNCIA", 11, MUTED, MONO, 700, "start", 'letter-spacing="1.5"'),
            f'<line x1="{pad}" y1="{ly}" x2="{W - pad}" y2="{ly}" stroke="{BORDER}" stroke-width="2"/>',
            f'<line x1="{pad}" y1="{ly}" x2="{pad}" y2="{ly}" stroke="{BLUE}" stroke-width="2">'
            f'<animate attributeName="x2" from="{pad}" to="{W - pad}" dur="1.6s" begin=".2s" fill="freeze"/></line>']
    for i, (when, title_, det) in enumerate(C.TIMELINE):
        x = pad + i * step
        last = i == n - 1
        anchor = "start" if i == 0 else "end" if last else "middle"
        dot = (f'<circle cx="{x}" cy="{ly}" r="{7 if last else 5}" fill="{BLUE if last else PANEL2}" '
               f'stroke="{BLUE}" stroke-width="2"/>')
        if last:
            dot += (f'<circle cx="{x}" cy="{ly}" r="7" fill="none" stroke="{BLUE}"><animate attributeName="r" '
                    f'values="7;15" dur="1.8s" repeatCount="indefinite"/><animate attributeName="opacity" '
                    f'values=".8;0" dur="1.8s" repeatCount="indefinite"/></circle>')
        g = [dot, text(x, ly + 32, when, 12, BLUE, MONO, 700, anchor),
             text(x, ly + 56, title_, 15, TEXT, SANS, 750, anchor)]
        for j, ln in enumerate(wrap(det, 24)[:2]):
            g.append(text(x, ly + 78 + j * 17, ln, 12, MUTED, SANS, 400, anchor))
        body.append(fade_in("".join(g), 0.25 + i * 0.3, 6))
    y0 = 200
    body.append(f'<line x1="24" y1="{y0}" x2="{W - 24}" y2="{y0}" stroke="{BORDER}"/>')
    body.append(text(24, y0 + 30, "FORMAÇÃO", 11, MUTED, MONO, 700, "start", 'letter-spacing="1.5"'))
    for i, (when, course, school) in enumerate(C.EDUCATION):
        y = y0 + 60 + i * 34
        body.append(fade_in(text(24, y, when, 12, BLUE, MONO, 700)
                            + text(140, y, course, 14, TEXT, SANS, 650)
                            + text(W - 24, y, school, 13, MUTED, MONO, 500, "end"), 1.6 + i * .15, 4))
    alt = "Trajetória: " + "; ".join(f"{a} {b} ({c})" for a, b, c in C.TIMELINE) + ". Formação: " + "; ".join(
        f"{b}, {c} ({a})" for a, b, c in C.EDUCATION)
    return svg(W, H, "\n".join(body), alt)


# ------------------------------------------------------------------ rodapé
def footer():
    H = 90
    msg = "build passing · atualizado diariamente pelo GitHub Actions"
    body = [panel(0, 0, W, H, 14, PANEL),
            f'<circle cx="30" cy="45" r="6" fill="{GREEN}"><animate attributeName="r" values="6;8;6" dur="2s" '
            f'repeatCount="indefinite"/></circle>',
            text(48, 50, msg, 14, TEXT, MONO, 500),
            text(W - 24, 50, "obrigado pela visita :)", 14, MUTED, MONO, 400, "end")]
    return svg(W, H, "\n".join(body), "Rodapé: perfil atualizado diariamente pelo GitHub Actions")


SECTIONS = [
    (1, "Sobre", "Me.cs"),
    (2, "Em números", "highlights"),
    (3, "Trajetória", "git log --reverse"),
    (4, "Projetos em destaque", "src/projects"),
    (5, "Stack", "dotnet --list-sdks"),
    (6, "Atividade", "git log --since=1y"),
]
SLUG = {1: "about", 2: "numbers", 3: "journey", 4: "projects", 5: "stack", 6: "activity"}

if __name__ == "__main__":
    save("header.svg", header())
    for num, label, hint in SECTIONS:
        save(f"title-{SLUG[num]}.svg", title(num, label, hint))
    save("about.svg", about_card())
    save("highlights.svg", highlights())
    save("timeline.svg", timeline())
    for i, p in enumerate(C.PROJECTS):
        save(f"project-{p['slug']}.svg", project_card(p, i))
    save("footer.svg", footer())
