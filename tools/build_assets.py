"""Builds the light and dark SVGs used by README.md.

Edit the content below, then run:  python tools/build_assets.py
"""
import base64
from html import escape
from pathlib import Path

import ribbon
from design import DARK, HEADER_H, INK, LIME, THEMES, arrow, disc, fit, header, lines, svg, text, text_width, wrap

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
NAME = "Sasiru Virajith."
PLACE = "COLOMBO, SRI LANKA"
INTRO = ["Co-founder of Opti5 Labs. Software engineering undergraduate at Westminster (IIT).",
         "I work across full-stack development and AI, with a growing focus on data science."]

EMAIL = "virajithsasiru@gmail.com"
LINKS = [  # (file slug, label, glyph, primary)
    ("email", "Email me", "mail", True),
    ("linkedin", "LinkedIn", "linkedin", False),
    ("website", "sasiru.com", "globe", False),
]
LINK_URLS = {"email": f"mailto:{EMAIL}",
             "linkedin": "https://www.linkedin.com/in/sasiru-virajith/",
             "website": "https://sasiru.com/"}

PROJECTS = [  # slug, name, year, event, hook, what it does, stack
    ("optilearn", "OptiLearn", "2026", "Gemma 4 Good Hackathon",
     "One teacher’s laptop becomes an AI tutor for the whole room, with no internet.",
     "Gemma 4 runs locally through Ollama. Students join the laptop’s hotspot from any browser, "
     "with no app or login. The teacher speaks, Whisper transcribes, and every student reads along "
     "in their own language.",
     "Python / FastAPI / React / Ollama"),
    ("world-cup-predictor", "World Cup 2026 Predictor", "2026", "Machine learning",
     "My model picks Argentina. The bookmakers pick Spain.",
     "Gradient boosting trained on 25,000+ international results going back to 1872, using Elo-style "
     "ratings, form and head to head. The official 48-team draw is then played out thousands of times.",
     "Python / scikit-learn / Streamlit"),
    ("opticonvo", "OptiConvo", "2025", "Cursor Colombo Buildathon",
     "Rehearse the hard conversation before it happens. 1st place, technical track.",
     "Fourteen personas, from a VC to an angry customer, each a live avatar that talks back with "
     "voice and lip-sync. Sliders set mood and hostility, and replies stream a sentence at a time.",
     "TypeScript / Next.js / Fastify / WebRTC"),
    ("medusa", "Medusa", "2026", "IBM Bob Hackathon",
     "AI tools hand you fixes, not proof. Medusa makes every fix earn its place.",
     "IBM Bob and IBM Granite diagnose each bug without seeing each other’s answer. Both fixes race "
     "in a gVisor sandbox against a failing test and the repo’s own suite. The most tests passed wins.",
     "Python / FastAPI / Next.js / gVisor"),
]

SITES = {"optilearn": "opti-learn.com", "opticonvo": "opticonvo.vercel.app"}
REPOS = {"optilearn": "https://github.com/SasiruVirajith/OptiLearn",
         "world-cup-predictor": "https://github.com/SasiruVirajith/fifa-world-cup-2026-predictor",
         "opticonvo": "https://github.com/SasiruVirajith/OptiConvo",
         "medusa": "https://github.com/Opti5-Labs/medusa"}

# Everything that shows up in my own repos, my open-source PRs and the team projects I worked on
# (OptiLearn, OptiConvo, Medusa, OrziveX), found from each repo's languages and dependency files.
STACK = [
    ("Languages", ["Python", "TypeScript", "JavaScript", "Java", "C++", "SQL", "HTML", "CSS", "Sass", "Liquid", "Bash", "PowerShell"]),
    ("Frontend", ["React", "Next.js", "Vite", "Tailwind CSS", "Three.js", "React Three Fiber", "Motion", "GSAP", "Radix UI", "Zustand", "TanStack Query", "React Router", "Recharts", "Konva", "Mermaid", "Bootstrap", "Electron", "PWA"]),
    ("Backend & APIs", ["Node.js", "FastAPI", "Fastify", "Spring Boot", "Pydantic", "Zod", "Swagger", "Shopify", "LiveKit", "Resend", "Cal.com"]),
    ("AI & LLMs", ["PyTorch", "Hugging Face", "Sentence Transformers", "Unsloth", "llama.cpp", "LangChain", "LlamaIndex", "Gemini", "Amazon Bedrock", "Vertex AI", "Groq", "FAISS", "Qdrant", "OpenCV", "PaddlePaddle"]),
    ("Data science & ML", ["pandas", "NumPy", "SciPy", "Polars", "scikit-learn", "XGBoost", "LightGBM", "statsmodels", "PyMC", "Stable-Baselines3", "NetworkX", "Plotly", "Dash", "Streamlit", "Jupyter"]),
    ("Data eng & MLOps", ["MLflow", "DVC", "BentoML", "Prefect", "Feast", "Evidently", "Great Expectations", "Apache Kafka", "Apache Spark", "dbt", "DuckDB"]),
    ("Databases", ["PostgreSQL", "Supabase", "Redis", "SQLite", "Neo4j"]),
    ("Cloud & DevOps", ["Cloudflare Workers", "Vercel", "AWS", "Google Cloud", "Docker", "GitHub Actions", "Codecov"]),
    ("Testing & tooling", ["pytest", "Vitest", "Playwright", "Ruff", "mypy", "ESLint", "Prettier", "pre-commit", "Maven", "npm", "Git", "GitHub"]),
]

FOOTER_LEAD, FOOTER_ACCENT = "Let’s build", "something good"
FOOTER_LINE = "Open to SE and data internships. I reply within a day."

# ---------------------------------------------------------------------------
# Glyphs (24px grid)
# ---------------------------------------------------------------------------

def glyph(kind, c):
    stroke = f'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "mail":
        return f'<rect x="2" y="4.5" width="20" height="15" rx="3.5" {stroke}/><path d="M3.5 7l8.5 6 8.5-6" {stroke}/>'
    if kind == "linkedin":
        return (f'<rect x="2.5" y="2.5" width="19" height="19" rx="5" {stroke}/>'
                f'<path d="M8 10.5V17M12 17v-6.5M12 13.4c0-1.8 1.1-2.9 2.6-2.9s2.4 1 2.4 2.9V17" {stroke}/>'
                f'<circle cx="8" cy="7.4" r="1.25" fill="{c}"/>')
    if kind == "globe":
        return (f'<circle cx="12" cy="12" r="9.5" {stroke}/>'
                f'<path d="M2.5 12h19M12 2.5c2.6 2.7 3.9 5.9 3.9 9.5s-1.3 6.8-3.9 9.5c-2.6-2.7-3.9-5.9-3.9-9.5s1.3-6.8 3.9-9.5z" {stroke}/>')
    raise ValueError(kind)


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------
def lead_line(x, y, line, t):
    """The intro's first line, with its opening sentence (the role) in full ink."""
    lead, _, rest = line.partition(". ")
    return (f'<text x="{x}" y="{y}" font-size="19" font-weight="450" fill="{t["muted"]}" xml:space="preserve">'
            f'<tspan fill="{t["ink"]}" font-weight="560">{escape(lead)}.</tspan> {escape(rest)}</text>')


def hero(t):
    """The portfolio's opening: the cobalt satin ribbon across the top, the name set big and
    tight beneath it. The ribbon is the site's own artwork through the site's own shader."""
    W, H, P = 1200, 500, 56
    light = t["name"] == "light"
    # Framed like the site: a touch wider than the panel, faded in at the top and out below.
    bx, by, bw, bh = -36, -24, W + 72, 372
    art = base64.b64encode(ribbon.jpeg(ribbon.render(round(bw * 1.3), round(bh * 1.3), t["name"]))).decode()
    defs = f"""
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="36"/></clipPath>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.09" stop-color="#fff"/>
    <stop offset="0.72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="soft-edges" maskContentUnits="userSpaceOnUse"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#fade)"/></mask>"""
    name_size = fit(NAME, 124, 720, W - 2 * P, -0.05)
    body = f"""
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{t['panel']}"/>
  <image href="data:image/jpeg;base64,{art}" x="{bx}" y="{by}" width="{bw}" height="{bh}" preserveAspectRatio="none" mask="url(#soft-edges)"/>
  <text x="{P - 4}" y="394" font-size="{name_size}" font-weight="720" letter-spacing="{-0.05 * name_size:.2f}" fill="{t['ink']}">{escape(NAME[:-1])}<tspan fill="{t['accent']}">{escape(NAME[-1])}</tspan></text>
  <rect x="{P}" y="420" width="{W - 2 * P}" height="1" fill="{t['ink']}" opacity="0.1"/>
  {lead_line(P, 454, INTRO[0], t)}
  {lines(P, 481, INTRO[1:], 19, 27, t['muted'], 450)}
  {text(W - P, 481, PLACE, 14, t['faint'], 500, 0.12, 'end', mono=True)}
</g>
"""
    if not light:
        body += f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="35.5" fill="none" stroke="{t["line"]}"/>'
    alt = f"{NAME} {' '.join(INTRO)} Based in Colombo, Sri Lanka."
    return svg(W, H, alt, body, defs)


LINK_PCT = {}
LINK_ROW = 1200  # the links share the width of the other blocks, so they scale with them
LINK_H = 56


def link_cell(label, kind, primary, last, t):
    """One link in the row under the banner, as a cell of a 1200-wide strip. Cells are whole
    percents of the strip wide, so the row scales with the page like every other block and never
    wraps. The primary link is the portfolio's dark pill with a lime arrow, in both themes; the rest are plain
    icon-and-label links, like the site's hero. Returns (svg, percent of the row)."""
    H, size, icon = LINK_H, 20, 24
    light = t["name"] == "light"
    label_w = text_width(label, size, 560, -0.01)
    if primary:
        pad = 22
        # The same button in both themes: ink pill, white label, lime disc. On GitHub's dark
        # page the pill lifts a shade and takes a hairline, so it doesn't sink into the page.
        bg, fg, d_bg, d_fg = INK if light else "#1a1d2b", "#ffffff", LIME, INK
        edge = "" if light else ' stroke="#2e3346" stroke-width="1.5"'
        w = pad + icon + 12 + label_w + 16 + 40 + 8
        body = (f'<rect x="0.75" y="0.75" width="{w - 1.5:.1f}" height="{H - 1.5}" rx="{(H - 1.5) / 2}" fill="{bg}"{edge}/>'
                f'<g transform="translate({pad} {(H - icon) / 2}) scale({icon / 24:.3f})">{glyph(kind, fg)}</g>'
                + text(pad + icon + 12, H / 2 + size * 0.35, label, size, fg, 560, -0.01)
                + disc(w - 8 - 20, H / 2, 20, d_bg, d_fg))
    else:
        w = 18 + icon + 10 + label_w + 4
        body = (f'<g transform="translate(18 {(H - icon) / 2}) scale({icon / 24:.3f})">{glyph(kind, t["ink"])}</g>'
                + text(18 + icon + 10, H / 2 + size * 0.35, label, size, t["ink"], 560, -0.01))
    pct = -(-(w + (0 if last else 22)) // (LINK_ROW / 100))
    return svg(pct * LINK_ROW / 100, H, label, body), int(pct)


def section(title, right, t):
    return svg(1200, HEADER_H, title, header(title, t, right))


LEFT_W, RIGHT_X = 520, 600


def _row_layout(p):
    _, _, _, _, hook, about, _ = p
    hook_rows = wrap(hook, 20, LEFT_W)
    about_rows = wrap(about, 18, 1200 - RIGHT_X)
    return hook_rows, about_rows


def row_height():
    """Shared by every row, so the list keeps one rhythm."""
    bottoms = []
    for p in PROJECTS:
        hook_rows, about_rows = _row_layout(p)
        hook_end = 130 + 28 * (len(hook_rows) - 1) + (46 if p[0] in SITES else 0)
        bottoms += [hook_end, 86 + 28 * (len(about_rows) - 1) + 46]
    return max(bottoms) + 40


def project_row(i, p, t):
    """One entry in the work list, drawn as two halves so each can carry its own link:
    what it is on the left (to the live site, when there is one), how it works on the right
    (to the repo). Side by side in the README they read as one row."""
    slug, name, year, event, hook, about, stack = p
    W, H = 1200, row_height()
    hook_rows, about_rows = _row_layout(p)
    foot = H - 40

    def link(x, label):
        w = text_width(label, 15, 600, 0.08)
        return (text(x, foot, label, 15, t["accent"], 600, 0.08, mono=True)
                + arrow(x + w + 17, foot - 5.5, 12, t["accent"]))

    left = [text(0, 46, f"{i + 1:02d}", 15, t["accent"], 600, 0.08, mono=True),
            text(44, 46, f"{year}  /  {event.upper()}", 15, t["faint"], 500, 0.08, mono=True),
            text(-2, 96, name, 38, t["ink"], 680, -0.03),
            lines(0, 130, hook_rows, 20, 28, t["ink_2"], 480),
            f'<rect y="{H - 1}" width="{RIGHT_X}" height="1" fill="{t["line"]}"/>']
    if slug in SITES:
        left.append(link(0, SITES[slug].upper()))
    x = RIGHT_X
    right = [lines(0, 86, about_rows, 18, 28, t["muted"], 450),
             text(0, foot, stack, 15, t["faint"], 500, 0.02, mono=True),
             link(W - x - 26 - text_width("VIEW REPO", 15, 600, 0.08), "VIEW REPO"),
             f'<rect y="{H - 1}" width="{W - x}" height="1" fill="{t["line"]}"/>']
    site = f" Live at {SITES[slug]}." if slug in SITES else ""
    return (svg(RIGHT_X, H, f"{name}. {hook} {year}, {event}.{site}", "".join(left)),
            svg(W - x, H, f"{about} Built with {stack.replace(' / ', ', ')}. View the repo.", "".join(right)))


def stack(t):
    """The tools, one hairline row per area: label, count, then the tools as plain text."""
    W, x0, size, leading = 1200, 250, 19, 31
    total = sum(len(tools) for _, tools in STACK)
    out = [header("The tools I reach for.", t, f"{total} tools across my repos")]
    y = HEADER_H
    for label, tools in STACK:
        rows, row = [], ""
        for tool in tools:
            trial = f"{row}  /  {tool}" if row else tool
            if row and text_width(trial, size, 480) > W - x0:
                rows.append(row + "  /")
                row = tool
            else:
                row = trial
        rows.append(row)
        base = y + 44
        out.append(text(0, base, label.upper(), 15, t["faint"], 500, 0.08, mono=True))
        out.append(text(196, base, f"{len(tools):02d}", 15, t["accent"], 600, 0.08, mono=True))
        out.append(f'<text x="{x0}" y="{base + 1}" font-size="{size}" font-weight="480" fill="{t["ink_2"]}" style="white-space: pre">'
                   + "".join(f'<tspan x="{x0}" dy="{0 if k == 0 else leading}">{escape(r)}</tspan>' for k, r in enumerate(rows))
                   + "</text>")
        y = base + leading * (len(rows) - 1) + 28
        out.append(f'<rect y="{y - 1}" width="{W}" height="1" fill="{t["line"]}"/>')
    alt = "The tools I reach for. " + " ".join(f"{l}: {', '.join(tools)}." for l, tools in STACK)
    return svg(W, y, alt, "".join(out))


def footer(t, *, animated=True):
    """Bookends the hero like the portfolio's contact block: dark, with a cobalt glow."""
    W, H, P = 1200, 240, 56
    light = t["name"] == "light"
    lead_w = text_width(FOOTER_LEAD + " ", 62, 720, -0.045)
    acc_w = text_width(FOOTER_ACCENT, 62, 720, -0.045)
    gx = P + lead_w
    drift = """
    <animate attributeName="cx" values="0.1;0.28;0.1" dur="12s" repeatCount="indefinite"
             calcMode="spline" keyTimes="0;0.5;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1"/>""" if animated else ""
    defs = f"""
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="36"/></clipPath>
  <radialGradient id="glow" cx="0.1" cy="1.1" r="0.8">{drift}
    <stop offset="0" stop-color="#2b36ff" stop-opacity="0.55"/>
    <stop offset="0.45" stop-color="#0d1080" stop-opacity="0.3"/>
    <stop offset="1" stop-color="{DARK}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="{gx:.0f}" y1="0" x2="{gx + acc_w:.0f}" y2="0">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.35" stop-color="#b9beff"/>
    <stop offset="0.7" stop-color="#6f78ff"/><stop offset="1" stop-color="#4a54ff"/>
  </linearGradient>
"""

    size, label = 19, EMAIL
    bw = 22 + text_width(label, size, 560) + 14 + 36 + 8
    bh, bx, by = 52, W - P - bw, 136
    body = f"""
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{DARK}"/>
  <rect width="{W}" height="{H}" fill="url(#glow)"/>
  <text x="{P - 3}" y="108" font-size="62" font-weight="720" letter-spacing="{-0.045 * 62:.2f}"><tspan fill="#ffffff">{escape(FOOTER_LEAD)} </tspan><tspan fill="url(#ink)">{escape(FOOTER_ACCENT)}</tspan><tspan fill="#6f78ff">.</tspan></text>
  {text(P, 170, FOOTER_LINE, 20, "#ffffff", 450, 0, extra=' fill-opacity="0.6"')}
  <rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="{bh / 2}" fill="{LIME}"/>
  {text(bx + 22, by + bh / 2 + size * 0.35, label, size, INK, 560)}
  {disc(bx + bw - 8 - 18, by + bh / 2, 18, INK, LIME)}
</g>
"""
    if not light:
        body += f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="35.5" fill="none" stroke="{t["line"]}"/>'
    alt = f"Got an idea? {FOOTER_LEAD} {FOOTER_ACCENT}. {FOOTER_LINE} Email {EMAIL}"
    return svg(W, H, alt, body, defs)


def main():
    for d in ("buttons", "projects"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        files = {
            f"hero-{name}.svg": hero(t),
            f"work-{name}.svg": section("Things I’ve shipped.", "Real projects, real repos.", t),
            f"stack-{name}.svg": stack(t),
            f"footer-{name}.svg": footer(t),
            f"footer-{name}-static.svg": footer(t, animated=False),
        }
        for i, p in enumerate(PROJECTS):
            info, repo = project_row(i, p, t)
            files[f"projects/{p[0]}-info-{name}.svg"] = info
            files[f"projects/{p[0]}-repo-{name}.svg"] = repo
        for k, (slug, label, kind, primary) in enumerate(LINKS):
            files[f"buttons/{slug}-{name}.svg"], LINK_PCT[slug] = link_cell(label, kind, primary, k == len(LINKS) - 1, t)
        for path, content in files.items():
            (OUT / path).write_text(content, encoding="utf-8")
    print(f"Wrote assets to {OUT}")


if __name__ == "__main__":
    main()
