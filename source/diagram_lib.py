"""Drawing helpers shared by the overview diagrams.

Cards size themselves to their text; text is wrapped by an average glyph width,
so editing a label never means moving coordinates by hand.
"""
import textwrap
from html import escape

BG, CARD, CARD2, LINE, LINE2 = "#0E1116", "#151A22", "#1A1F29", "#2A3140", "#3A4358"
INK, MUTE, LIME, VIO = "#F2F4F8", "#8B94A7", "#D6FF3D", "#9D9DD6"
LIME_FILL, VIO_FILL = "rgba(214,255,61,0.04)", "rgba(157,157,214,0.05)"
HEAD = "'Space Grotesk','Inter',sans-serif"
BODY = "'Inter',sans-serif"
MONO = "'JetBrains Mono',ui-monospace,monospace"

out = []


def raw(s, at=None):
    if at is None:
        out.append(s)
    else:
        out.insert(at, s)


def mark():
    """Index to insert a background shape under everything drawn after it."""
    return len(out)


def rect(x, y, w, h, stroke=LINE, fill=CARD, rx=12, dash=None, sw=1, at=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>', at)


def text(x, y, s, size=12.5, fill=MUTE, font=BODY, weight=400, anchor="start", ls=0):
    extra = f' letter-spacing="{ls}"' if ls else ""
    raw(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def label(x, y, s, fill=MUTE):
    text(x, y, s.upper(), size=10, fill=fill, font=MONO, ls=1.4)


def wrap(s, w, size, mono=False):
    per = size * (0.61 if mono else 0.535)
    return textwrap.wrap(s, max(8, int(w / per)), break_long_words=False)


def para(x, y, s, w, size=12.5, fill=MUTE, lh=None, font=BODY, mono=False):
    lh = lh or round(size * 1.42)
    for ln in wrap(s, w, size, mono):
        text(x, y, ln, size=size, fill=fill, font=font)
        y += lh
    return y


def card(x, y, w, lab=None, title=None, body=None, mono=None, foot=None,
         stroke=LINE, fill=CARD, lab_fill=MUTE, foot_fill=LIME, dash=None):
    """A card whose height follows its content. Returns the y just below it."""
    at = mark()
    cy = y + 22
    if lab:
        label(x + 14, cy, lab, lab_fill)
        cy += 20
    if title:
        for ln in wrap(title, w - 28, 15):
            text(x + 14, cy + 2, ln, size=15, fill=INK, font=HEAD, weight=700)
            cy += 20
        cy += 2
    if mono:
        cy = para(x + 14, cy, mono, w - 28, size=11, fill=INK, font=MONO, mono=True, lh=17)
        cy += 2
    if body:
        cy = para(x + 14, cy, body, w - 28)
    if foot:
        cy += 2
        for ln in wrap(foot.upper(), w - 28, 9.5, mono=True):
            text(x + 14, cy, ln, size=9.5, fill=foot_fill, font=MONO, ls=1.1)
            cy += 15
    h = cy - y - 2
    rect(x, y, w, h, stroke=stroke, fill=fill, dash=dash, at=at)
    return y + h


def _marker(color):
    return "arl" if color == LIME else ("arv" if color == VIO else "arm")


def arrow(x1, y1, x2, y2, color=LIME, dash=None, sw=1.4):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    raw(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" marker-end="url(#{_marker(color)})"{d}/>')


def path(d, color=LIME, dash=None, sw=1.4):
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" marker-end="url(#{_marker(color)})"{dd}/>')


def chain(x, y, items, hi=()):
    """A row of small step boxes joined by arrows. Returns the right edge."""
    for i, s in enumerate(items):
        w = round(len(s) * 6.3 + 14)
        rect(x, y, w, 26, stroke=(LIME if i in hi else LINE2), fill=CARD2, rx=7)
        text(x + w / 2, y + 17, s, size=10.5, fill=INK, font=MONO, anchor="middle")
        x += w
        if i < len(items) - 1:
            arrow(x + 2, y + 13, x + 12, y + 13, color=MUTE, sw=1.1)
            x += 14
    return x


def save(path_, W, H, aria):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(aria)}">
<defs>
  <linearGradient id="inside" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="rgba(214,255,61,0.05)"/><stop offset="0.55" stop-color="rgba(157,157,214,0.03)"/><stop offset="1" stop-color="rgba(157,157,214,0.015)"/></linearGradient>
  <marker id="arl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{LIME}"/></marker>
  <marker id="arm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{MUTE}"/></marker>
  <marker id="arv" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{VIO}"/></marker>
</defs>
{chr(10).join(s for s in out if s)}
</svg>
'''
    open(path_, "w").write(svg)
    print(f"{path_}: {W}x{H}")
