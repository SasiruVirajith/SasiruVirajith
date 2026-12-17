"""Shared design tokens and SVG helpers for the profile assets.

The look follows the portfolio site: soft grey paper, one electric cobalt accent, a lime
highlighter, deep ink type set in Inter Tight, and small labels in JetBrains Mono.

Both fonts live in tools/fonts (SIL Open Font License). Each SVG embeds a subset holding
only the characters it uses, so GitHub renders the real typeface. Text is measured from the
font files themselves, so layout is exact. Needs:  pip install fonttools brotli
"""
import base64
import io
import re
from functools import lru_cache
from html import escape, unescape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS = Path(__file__).resolve().parent / "fonts"
SANS, MONO = "InterTight", "JetBrainsMono"
STACKS = {
    SANS: "'Inter Tight', system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif",
    MONO: "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
}

# Brand colors, the same in both themes.
ACCENT = "#2b36ff"       # electric cobalt
ACCENT_DEEP = "#0d1080"
ACCENT_SOFT = "#b8bdff"
LIME = "#d4ff3a"
DARK = "#07080d"
INK = "#0b0c12"

# Light sits on GitHub's white page, dark on its #0d1117 page.
THEMES = {
    "light": dict(
        name="light", panel="#e6e8ee", panel_2="#eceef3", ink=INK, ink_2="#2f323c",
        muted="#5f6473", faint="#80849a", line="#dcdfe6", accent=ACCENT, link=ACCENT,
        chip="#eceef3", chip_line="#dcdfe6", empty="#eceef3",
        heat=["#b8bdff", "#7c83ff", ACCENT, ACCENT_DEEP],
    ),
    "dark": dict(
        name="dark", panel=DARK, panel_2="#10121b", ink="#f2f3f7", ink_2="#d5d8e2",
        muted="#9aa0b4", faint="#6e7489", line="#22263a", accent="#8c93ff", link="#8c93ff",
        chip="#161925", chip_line="#22263a", empty="#161925",
        heat=["#232a6b", "#3640c8", "#5a63ff", "#a9aeff"],
    ),
}


# ---------------------------------------------------------------------------
# Fonts: measuring and embedding
# ---------------------------------------------------------------------------
@lru_cache(maxsize=None)
def _source(family):
    return (FONTS / f"{family}.woff2").read_bytes()


@lru_cache(maxsize=None)
def _metrics(family, weight):
    """Advance widths (in em) for every mapped character at one weight."""
    font = TTFont(io.BytesIO(_source(family)))
    axis = font["fvar"].axes[0]
    font = instancer.instantiateVariableFont(font, {"wght": max(axis.minValue, min(axis.maxValue, weight))})
    upm = font["head"].unitsPerEm
    hmtx = font["hmtx"]
    return {chr(cp): hmtx[name][0] / upm for cp, name in font.getBestCmap().items()}


def text_width(content, size, weight=450, tracking=0.0, mono=False):
    """Rendered width in px. `tracking` is in em, like CSS letter-spacing."""
    adv = _metrics(MONO if mono else SANS, weight)
    return sum(adv.get(ch, 0.55) for ch in content) * size + tracking * size * max(len(content) - 1, 0)


def fit(content, size, weight, max_width, tracking=0.0, floor=10):
    """Largest size (down from `size`) at which the text fits `max_width`."""
    while size > floor and text_width(content, size, weight, tracking) > max_width:
        size -= 1
    return size


def wrap(content, size, max_width, weight=450, tracking=0.0, mono=False):
    rows, row = [], ""
    for word in content.split(" "):
        trial = f"{row} {word}" if row else word
        if not row or text_width(trial, size, weight, tracking, mono) <= max_width:
            row = trial
        else:
            rows.append(row)
            row = word
    return rows + [row] if row else rows


@lru_cache(maxsize=None)
def _subset(family, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt", "tnum"]
    opts.name_IDs, opts.notdef_outline, opts.hinting = [], True, False
    font = TTFont(io.BytesIO(_source(family)))
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[ord(c) for c in chars])
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return base64.b64encode(out.getvalue()).decode()


def _font_face(family, css_name, chars):
    lo, hi = (100, 900) if family == SANS else (100, 800)
    return (f"@font-face {{ font-family: '{css_name}'; font-weight: {lo} {hi}; "
            f"src: url(data:font/woff2;base64,{_subset(family, chars)}) format('woff2'); }}")


# ---------------------------------------------------------------------------
# SVG primitives
# ---------------------------------------------------------------------------
def text(x, y, content, size, fill, weight=450, tracking=0.0, anchor="start", mono=False, extra=""):
    """One line of text. Mono text is set uppercase-ready by the caller."""
    cls = ' class="m"' if mono else ""
    ls = f' letter-spacing="{tracking * size:.2f}"' if tracking else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text{cls} x="{_n(x)}" y="{_n(y)}" font-size="{_n(size)}" font-weight="{weight}"{ls}{a} '
            f'fill="{fill}"{extra}>{escape(content)}</text>')


def lines(x, y, rows, size, leading, fill, weight=450, tracking=0.0):
    ls = f' letter-spacing="{tracking * size:.2f}"' if tracking else ""
    spans = "".join(f'<tspan x="{_n(x)}" dy="{0 if i == 0 else _n(leading)}">{escape(r)}</tspan>' for i, r in enumerate(rows))
    return f'<text x="{_n(x)}" y="{_n(y)}" font-size="{_n(size)}" font-weight="{weight}"{ls} fill="{fill}">{spans}</text>'


def arrow(cx, cy, r, color):
    """The portfolio's up-right arrow, centred in a disc of radius r."""
    s = r * 0.42
    return (f'<path d="M{_n(cx - s)} {_n(cy + s)} L{_n(cx + s)} {_n(cy - s)} M{_n(cx - s * 0.55)} {_n(cy - s)} '
            f'H{_n(cx + s)} V{_n(cy + s * 0.55)}" fill="none" stroke="{color}" stroke-width="{_n(r * 0.17)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def disc(cx, cy, r, fill, ink):
    return f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="{fill}"/>' + arrow(cx, cy, r, ink)


HEADER_H = 124


def header(title, t, right=""):
    """Section header shared by every block: one heavy, tight headline ending in a cobalt
    full stop, a quiet note on the right, and a hairline the content hangs from."""
    head, stop = title[:-1], title[-1]
    out = [f'<text x="-2" y="80" font-size="56" font-weight="720" letter-spacing="{-0.045 * 56:.2f}" fill="{t["ink"]}">'
           f'{escape(head)}<tspan fill="{t["accent"]}">{escape(stop)}</tspan></text>',
           f'<rect y="{HEADER_H - 1}" width="1200" height="1" fill="{t["line"]}"/>']
    if right:
        out.append(text(1200, 80, right, 19, t["muted"], 450, 0, "end"))
    return "".join(out)


def svg(width, height, label, body, defs=""):
    """Wraps a body in an accessible SVG and embeds font subsets for the text it uses."""
    used = "".join(unescape(s) for s in re.findall(r"<(?:text|tspan)\b[^>]*>([^<]*)", body))
    chars = "".join(sorted(set(used + " ")))
    faces = _font_face(SANS, "Inter Tight", chars)
    style = f"text {{ font-family: {STACKS[SANS]}; }}"
    if 'class="m"' in body:
        faces += _font_face(MONO, "JetBrains Mono", chars)
        style += f" .m {{ font-family: {STACKS[MONO]}; }}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{_n(width)}" height="{_n(height)}" '
            f'viewBox="0 0 {_n(width)} {_n(height)}" role="img" aria-label="{escape(label)}">\n'
            f"<title>{escape(label)}</title>\n"
            f"<defs>{defs}</defs>\n<style>{faces} {style}</style>\n{body}\n</svg>\n")


def _n(v):
    """Short number formatting for SVG attributes."""
    if isinstance(v, str):
        return v
    return f"{v:.1f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v))
