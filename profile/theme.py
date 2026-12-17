"""Paletas, fontes e helpers de SVG usados por todos os geradores.

A paleta ativa vem de `THEME` em config.py (ou da variável de ambiente PROFILE_THEME).
"""
import os
from html import escape

import config as C

# Cada paleta: fundo/painéis, texto, 4 acentos (o 1º é a cor principal), escala do heatmap e cores de sintaxe
PALETTES = {
    "cdb": {  # tokens do CDB Design System: preto, rosa #E8005A como acento único
        "BG": "#0A0A0A", "PANEL": "#111111", "PANEL2": "#1A1A1A", "BORDER": "#222222",
        "TEXT": "#FFFFFF", "BODY": "#A6A6A6", "MUTED": "#888888", "DIM": "#4A4A4A",
        "ACCENTS": ["#E8005A", "#FF1A6C", "#2ECC71", "#FFAA00"], "NAME_MID": "#FF7AA8",
        "HEAT": ["#1A1A1A", "#4A0020", "#8F0038", "#E8005A", "#FF7AA8"],
    },
    "azul": {  # azul elétrico
        "BG": "#0b0f14", "PANEL": "#0f1620", "PANEL2": "#131c28", "BORDER": "#1f2b3a",
        "TEXT": "#e6edf3", "BODY": "#b4c0cc", "MUTED": "#7d8a99", "DIM": "#4a5869",
        "ACCENTS": ["#4f8cff", "#a179dc", "#3ddc97", "#f5b942"], "NAME_MID": "#bcd3ff",
        "HEAT": ["#1b2533", "#1f4f96", "#2c6fe0", "#4f8cff", "#9cc2ff"],
    },
    "dotnet": {  # roxo .NET com ciano
        "BG": "#0d0b14", "PANEL": "#13101d", "PANEL2": "#1a1628", "BORDER": "#2a2340",
        "TEXT": "#ece8f7", "BODY": "#bdb5d4", "MUTED": "#8a82a3", "DIM": "#564f6e",
        "ACCENTS": ["#9b6bff", "#4cc9f0", "#3ddc97", "#ff7ab6"], "NAME_MID": "#d6c6ff",
        "HEAT": ["#1f1a2e", "#3b2a6e", "#5b3fc0", "#8b5cff", "#c4a8ff"],
    },
    "terminal": {  # verde fósforo
        "BG": "#070b09", "PANEL": "#0b120e", "PANEL2": "#101a14", "BORDER": "#1b2c22",
        "TEXT": "#dcf7e8", "BODY": "#a9c9b7", "MUTED": "#6f8f7d", "DIM": "#41584b",
        "ACCENTS": ["#3ddc97", "#5eead4", "#a3e635", "#f5b942"], "NAME_MID": "#b5f5d6",
        "HEAT": ["#14201a", "#145c3a", "#1e8f5a", "#3ddc97", "#a7f3d0"],
    },
    "sunset": {  # laranja quente com rosa
        "BG": "#110c0a", "PANEL": "#18110e", "PANEL2": "#211813", "BORDER": "#33241c",
        "TEXT": "#f7ece6", "BODY": "#d2bdb1", "MUTED": "#9a8579", "DIM": "#5f4d43",
        "ACCENTS": ["#ff8a3d", "#ff5f8f", "#ffd166", "#2ec4b6"], "NAME_MID": "#ffc9a3",
        "HEAT": ["#261b16", "#6b3216", "#b8531c", "#ff8a3d", "#ffc58f"],
    },
    "synthwave": {  # ciano e rosa neon
        "BG": "#0a0a16", "PANEL": "#0f0f20", "PANEL2": "#15152b", "BORDER": "#252545",
        "TEXT": "#eaeaff", "BODY": "#b7b7d9", "MUTED": "#8080a8", "DIM": "#4b4b70",
        "ACCENTS": ["#22d3ee", "#f472b6", "#a78bfa", "#facc15"], "NAME_MID": "#f0abfc",
        "HEAT": ["#18182c", "#164e63", "#0e8fae", "#22d3ee", "#f0abfc"],
    },
    "claro": {  # fundo claro, combina com o GitHub no modo claro
        "BG": "#ffffff", "PANEL": "#f6f8fa", "PANEL2": "#eef1f5", "BORDER": "#d0d7de",
        "TEXT": "#1f2328", "BODY": "#424a53", "MUTED": "#59636e", "DIM": "#8c959f",
        "ACCENTS": ["#2563eb", "#7c3aed", "#059669", "#d97706"], "NAME_MID": "#1e40af",
        "HEAT": ["#e8ecf1", "#bfd3fb", "#7aa5f5", "#3b74ec", "#1d4ed8"],
        "LIGHT": True,
    },
}

THEME = os.environ.get("PROFILE_THEME") or getattr(C, "THEME", "cdb")
P = PALETTES[THEME]

BG, PANEL, PANEL2, BORDER = P["BG"], P["PANEL"], P["PANEL2"], P["BORDER"]
TEXT, BODY, MUTED, DIM = P["TEXT"], P["BODY"], P["MUTED"], P["DIM"]
ACCENTS = P["ACCENTS"]
BLUE, PURPLE, GREEN, AMBER = ACCENTS          # nomes antigos: 1º = cor principal
NAME_MID = P["NAME_MID"]
HEAT = P["HEAT"]
LIGHT = P.get("LIGHT", False)
RED, YELLOW, OK = "#ff5f57", "#febc2e", "#28c840"  # bolinhas da janela

# Sintaxe do card "Sobre" (estilo VS Code)
SYN = ({"kw": "#7c3aed", "type": "#0e7490", "str": "#b45309", "num": "#047857", "prop": "#1d4ed8",
        "punc": MUTED, "comment": "#6a737d"} if LIGHT else
       {"kw": "#c586c0", "type": "#4ec9b0", "str": "#ce9178", "num": "#b5cea8", "prop": "#9cdcfe",
        "punc": MUTED, "comment": "#6a9955"})

SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code','Fira Code',Consolas,'SF Mono',Menlo,monospace"


def esc(s) -> str:
    return escape(str(s), quote=True)


def svg(w, h, body, title="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"<title>{esc(title)}</title>\n"
        + (f"<defs>{defs}</defs>\n" if defs else "")
        + f"{body}\n</svg>\n"
    )


def text(x, y, s, size=16, fill=TEXT, font=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def panel(x, y, w, h, r=14, fill=None, stroke=None):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
            f'fill="{fill or PANEL}" stroke="{stroke or BORDER}"/>')


def fade_in(body, delay=0.0, dy=8, dur=0.5):
    """Envolve um bloco numa entrada suave (SMIL roda dentro do <img> do GitHub)."""
    return (
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="{dur}s" begin="{delay:.2f}s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" dur="{dur}s" '
        f'begin="{delay:.2f}s" fill="freeze"/>{body}</g>'
    )


def mono_width(s, size):
    """Largura aproximada de texto monoespaçado."""
    return len(s) * size * 0.6


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines
