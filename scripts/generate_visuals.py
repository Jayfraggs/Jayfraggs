"""Generate mobile-first dark/light pure SVG hero banner, section headers, project cards, and footer.

Uses a 640px-wide viewBox with stacked layouts and large typography so text stays crisp
and readable on 375px phone screens as well as desktop (nearly 2x larger than 1200px SVGs).
"""

from __future__ import annotations

import html
import textwrap
from pathlib import Path

ASSETS_DIR = Path("assets")
VW = 640

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "bg_deep": "#090D12",
        "surface": "#161B22",
        "surface_elev": "#131922",
        "chip_bg": "#1C2430",
        "border": "#30363D",
        "border_soft": "#21262D",
        "text": "#E6EDF3",
        "muted": "#9AA4B2",
        "accent": "#3DDC97",
        "accent_soft": "#123228",
        "glow_opacity": "0.24",
        "dot_color": "#30363D",
        "dot_opacity": "0.65",
        "cat_colors": {
            "blue": "#58A6FF",
            "purple": "#BC8CFF",
            "teal": "#3DDC97",
            "amber": "#E3B341",
            "coral": "#FF7B72",
            "cyan": "#39C5CF",
            "indigo": "#9BAEFF",
        },
        "cat_bgs": {
            "blue": "#122136",
            "purple": "#241938",
            "teal": "#102C23",
            "amber": "#2D230E",
            "coral": "#321818",
            "cyan": "#0F292D",
            "indigo": "#1A203A",
        },
    },
    "light": {
        "bg": "#FFFFFF",
        "bg_deep": "#F6F8FA",
        "surface": "#F6F8FA",
        "surface_elev": "#FFFFFF",
        "chip_bg": "#EFF2F5",
        "border": "#D0D7DE",
        "border_soft": "#E1E6EC",
        "text": "#1F2328",
        "muted": "#59636E",
        "accent": "#0B7A52",
        "accent_soft": "#E2F4EC",
        "glow_opacity": "0.14",
        "dot_color": "#C2CBD4",
        "dot_opacity": "0.65",
        "cat_colors": {
            "blue": "#0969DA",
            "purple": "#8250DF",
            "teal": "#0B7A52",
            "amber": "#9A6700",
            "coral": "#CF222E",
            "cyan": "#0E7490",
            "indigo": "#4338CA",
        },
        "cat_bgs": {
            "blue": "#E8F2FC",
            "purple": "#F2ECFC",
            "teal": "#E3F4EC",
            "amber": "#FBF3DF",
            "coral": "#FDECEB",
            "cyan": "#E5F4F7",
            "indigo": "#ECEEFE",
        },
    },
}

LANG_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#E6C82E",
}

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, &quot;Liberation Mono&quot;, monospace"
SANS = "-apple-system, &quot;Segoe UI&quot;, Roboto, Helvetica, Arial, sans-serif"

PROJECTS = [
    {
        "slug": "caliper",
        "name": "caliper",
        "category": "AGENT TOOLING",
        "color": "teal",
        "status": "2.0.0rc1 · beta.1",
        "desc": "Helps AI coding agents profile, benchmark, and speed up slow code with real measurements.",
        "lang": "Python",
        "tags": ["Python 3.11+", "pytest", "13 CI"],
        "proof": "331 test funcs",
    },
    {
        "slug": "obsidian-mcp",
        "name": "obsidian-mcp",
        "category": "MCP SERVER",
        "color": "purple",
        "status": "v0.3.1",
        "desc": "Lets Claude and other LLM apps read, search, and manage Obsidian notes and Kanban boards.",
        "lang": "Python",
        "tags": ["FastMCP", "FastAPI", "Watchdog"],
        "proof": "101 MCP tools",
    },
    {
        "slug": "obsidian-link-exploder-main",
        "name": "obsidian-link-exploder-main",
        "category": "OBSIDIAN PLUGIN",
        "color": "indigo",
        "status": "unreleased",
        "desc": "Turns an Obsidian note's links into a visual canvas with folder groups, filters, and layouts.",
        "lang": "TypeScript",
        "tags": ["TypeScript", "Rollup", "Jest"],
        "proof": "Decoupled canvas",
    },
    {
        "slug": "md2site",
        "name": "md2site",
        "category": "CLI COMPILER",
        "color": "blue",
        "status": "v1.0.0 · PyPI",
        "desc": "Turns a folder of Markdown files into an offline-ready docs website and catches broken links.",
        "lang": "Python",
        "tags": ["markdown-it-py", "Jinja2", "Pages"],
        "proof": "581 test funcs",
    },
    {
        "slug": "shanefaux-framework",
        "name": "shanefaux-framework",
        "category": "VISION ML",
        "color": "coral",
        "status": "unreleased",
        "desc": "Fact-checks viral photo and video claims using geometry, physics, forensics, and vision ML.",
        "lang": "Python",
        "tags": ["OpenCV", "SAM 2.1", "Depth"],
        "proof": "152 test funcs",
    },
    {
        "slug": "Moises-without-the-noises",
        "name": "Moises-without-the-noises",
        "category": "AUDIO ML",
        "color": "amber",
        "status": "unreleased",
        "desc": "Splits songs into vocals, drums, bass, and instruments so musicians can loop and practice.",
        "lang": "Python",
        "tags": ["Demucs", "Whisper", "FastAPI"],
        "proof": "299 test funcs",
    },
    {
        "slug": "stepsolver",
        "name": "stepsolver",
        "category": "SYMBOLIC MATH",
        "color": "cyan",
        "status": "v0.2.0",
        "desc": "Solves algebra and calculus expressions with checked step-by-step explanations and graphs.",
        "lang": "Python",
        "tags": ["SymPy", "Poetry", "mypy"],
        "proof": "622 test funcs",
    },
]

SECTIONS = [
    ("projects", "01", "FEATURED PROJECTS", "Selected tools, MCP servers, and applied-ML builds", "terminal"),
    ("stack", "02", "TECH STACK", "Languages, frameworks, ML models, and automation tools", "layers"),
    ("catalog", "03", "OPEN-SOURCE CATALOG", "Auto-synced repository count, stats, and updates", "grid"),
    ("activity", "04", "ACTIVITY & METRICS", "Contribution snake, language breakdown, and feed", "pulse"),
    ("connect", "05", "CONNECT", "Open to internships and open-source collaboration", "mail"),
]


def _ruler_ticks(x_start: int, x_end: int, y_base: int, accent: str, step: int = 12) -> str:
    parts = []
    idx = 0
    for x in range(x_start, x_end + 1, step):
        if idx % 10 == 0:
            y1, op, sw = y_base - 14, "0.85", "1.6"
        elif idx % 5 == 0:
            y1, op, sw = y_base - 9, "0.50", "1.1"
        else:
            y1, op, sw = y_base - 5, "0.24", "1"
        parts.append(
            f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y_base}" stroke="{accent}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
        idx += 1
    return "\n    ".join(parts)


def _icon_path(kind: str, color: str) -> str:
    if kind == "terminal":
        return (
            f'<rect x="2" y="4" width="20" height="16" rx="3" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M6.5 9.5L10 12l-3.5 2.5M12 15h5" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "layers":
        return (
            f'<path d="M12 3L3 8l9 5 9-5-9-5z" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M3 12.5l9 5 9-5M3 17l9 5 9-5" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "grid":
        return (
            f'<rect x="3" y="3" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<rect x="14" y="3" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<rect x="3" y="14" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<rect x="14" y="14" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="2"/>'
        )
    if kind == "pulse":
        return f'<path d="M2 12h4l2.5-6 4 12 2.5-6h7" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    return (
        f'<rect x="3" y="5" width="18" height="14" rx="2.5" fill="none" stroke="{color}" stroke-width="2"/>'
        f'<path d="M3.5 7l8.5 6 8.5-6" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def make_hero(theme_name: str, t: dict) -> str:
    ticks = _ruler_ticks(28, 612, 344, t["accent"], 12)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} 364" width="{VW}" height="364" role="img" aria-label="Jayfraggs — Folajimi Olabode. Agent tooling, applied ML, fullstack dev, automation, Class of 2029.">
  <title>Jayfraggs — Folajimi Olabode</title>
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_deep']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <radialGradient id="glow-{theme_name}" cx="85%" cy="18%" r="55%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.1" fill="{t['dot_color']}" fill-opacity="{t['dot_opacity']}"/>
    </pattern>
  </defs>
  <style>
    .chip {{ font-family: {MONO}; font-size: 13px; font-weight: 700; letter-spacing: 0.05em; fill: {t['accent']}; }}
    .name {{ font-family: {MONO}; font-size: 62px; font-weight: 700; letter-spacing: -0.03em; fill: {t['text']}; }}
    .formal {{ font-family: {SANS}; font-size: 21px; font-weight: 500; fill: {t['muted']}; }}
    .prompt {{ font-family: {MONO}; font-size: 19px; font-weight: 700; fill: {t['accent']}; }}
    .tag {{ font-family: {MONO}; font-size: 18px; font-weight: 500; fill: {t['text']}; opacity: 0; }}
    .tag1 {{ animation: c1 16s infinite; }}
    .tag2 {{ animation: c2 16s infinite; }}
    .tag3 {{ animation: c3 16s infinite; }}
    .tag4 {{ animation: c4 16s infinite; }}
    .pulse {{ animation: p 2.4s ease-in-out infinite; }}
    .sk {{ font-family: {MONO}; font-size: 12px; font-weight: 600; letter-spacing: 0.05em; fill: {t['muted']}; }}
    .sv {{ font-family: {MONO}; font-size: 29px; font-weight: 700; fill: {t['text']}; }}
    .sa {{ font-family: {MONO}; font-size: 29px; font-weight: 700; fill: {t['accent']}; }}
    @keyframes c1 {{ 0%, 22% {{ opacity: 1; }} 25%, 97% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
    @keyframes c2 {{ 0%, 22% {{ opacity: 0; }} 25%, 47% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes c3 {{ 0%, 47% {{ opacity: 0; }} 50%, 72% {{ opacity: 1; }} 75%, 100% {{ opacity: 0; }} }}
    @keyframes c4 {{ 0%, 72% {{ opacity: 0; }} 75%, 97% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes p {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .tag, .pulse {{ animation: none; }}
      .tag {{ opacity: 0; }}
      .tag1 {{ opacity: 1; }}
    }}
  </style>
  <rect x="0.5" y="0.5" width="{VW - 1}" height="363" rx="14" fill="url(#bg-{theme_name})" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{VW - 2}" height="362" rx="14" fill="url(#dots-{theme_name})" opacity="0.55"/>
  <rect x="1" y="1" width="{VW - 2}" height="362" rx="14" fill="url(#glow-{theme_name})"/>
  <rect x="0" y="28" width="5" height="308" rx="2.5" fill="{t['accent']}"/>

  <!-- Status pill -->
  <rect x="28" y="26" width="420" height="32" rx="16" fill="{t['accent_soft']}" stroke="{t['accent']}" stroke-opacity="0.5" stroke-width="1.2"/>
  <circle cx="48" cy="42" r="5" fill="{t['accent']}" class="pulse"/>
  <text x="64" y="47" class="chip">OPEN TO INTERNSHIPS &amp; OSS · 2029</text>

  <!-- Identity -->
  <text x="28" y="122" class="name">Jayfraggs</text>
  <text x="30" y="156" class="formal">Folajimi Olabode · AI, Tooling &amp; Fullstack</text>

  <!-- Tagline terminal bar -->
  <rect x="28" y="178" width="584" height="46" rx="10" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1.2"/>
  <text x="46" y="207" class="prompt">&#x203A;</text>
  <text x="68" y="207" class="tag tag1">Agent tooling, MCP servers &amp; dev infra</text>
  <text x="68" y="207" class="tag tag2">Applied ML — vision forensics &amp; audio</text>
  <text x="68" y="207" class="tag tag3">Fullstack apps &amp; automation workflows</text>
  <text x="68" y="207" class="tag tag4">Tested &amp; measured · branching to robotics</text>

  <!-- Stacked full-width telemetry strip (big readable KPIs on mobile!) -->
  <rect x="28" y="242" width="584" height="78" rx="10" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1.2"/>
  <line x1="174" y1="256" x2="174" y2="306" stroke="{t['border_soft']}" stroke-width="1.2"/>
  <line x1="320" y1="256" x2="320" y2="306" stroke="{t['border_soft']}" stroke-width="1.2"/>
  <line x1="466" y1="256" x2="466" y2="306" stroke="{t['border_soft']}" stroke-width="1.2"/>

  <text x="101" y="268" text-anchor="middle" class="sk">REPOS</text>
  <text x="101" y="302" text-anchor="middle" class="sv">10</text>
  <text x="247" y="268" text-anchor="middle" class="sk">FEATURED</text>
  <text x="247" y="302" text-anchor="middle" class="sa">7</text>
  <text x="393" y="268" text-anchor="middle" class="sk">TEST FUNCS</text>
  <text x="393" y="302" text-anchor="middle" class="sv">2.3k+</text>
  <text x="539" y="268" text-anchor="middle" class="sk">CONTRIBS/YR</text>
  <text x="539" y="302" text-anchor="middle" class="sa">526</text>

  <!-- Caliper ruler -->
  <g aria-hidden="true">
    <line x1="28" y1="344" x2="612" y2="344" stroke="{t['border']}" stroke-width="1"/>
    {ticks}
  </g>
</svg>
"""


def make_section(slug: str, num: str, title: str, subtitle: str, icon: str, theme_name: str, t: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} 82" width="{VW}" height="82" role="img" aria-label="{html.escape(title)} — {html.escape(subtitle)}">
  <title>{html.escape(title)}</title>
  <defs>
    <linearGradient id="sb-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['surface']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="rule-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="{t['border']}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.1"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{VW - 1}" height="81" rx="12" fill="url(#sb-{slug}-{theme_name})" stroke="{t['border_soft']}" stroke-width="1.2"/>
  <rect x="0" y="14" width="5" height="54" rx="2.5" fill="{t['accent']}"/>
  <g transform="translate(22, 18) scale(1.15)" aria-hidden="true">
    {_icon_path(icon, t['accent'])}
  </g>
  <text x="64" y="38" style="font-family:{MONO};font-size:16px;font-weight:700;fill:{t['accent']};letter-spacing:0.05em;">{num} //</text>
  <text x="128" y="40" style="font-family:{MONO};font-size:24px;font-weight:700;fill:{t['text']};letter-spacing:0.03em;">{html.escape(title)}</text>
  <text x="64" y="64" style="font-family:{SANS};font-size:16px;fill:{t['muted']};">{html.escape(subtitle)}</text>
  <line x1="22" y1="74" x2="618" y2="74" stroke="url(#rule-{slug}-{theme_name})" stroke-width="1.4"/>
</svg>
"""


def make_project_card(p: dict, theme_name: str, t: dict) -> str:
    cat_fg = t["cat_colors"][p["color"]]
    cat_bg = t["cat_bgs"][p["color"]]
    lang_col = LANG_COLORS.get(p["lang"], t["accent"])

    cat_w = max(132, len(p["category"]) * 10 + 28)
    status_x = 28 + cat_w + 10
    status_w = max(106, len(p["status"]) * 8.6 + 24)

    # Wrap description cleanly to max 2 readable lines (~48 chars/line at 19.5px on 584px width)
    desc_lines = textwrap.wrap(p["desc"], width=48)[:2]
    desc_svg = "\n  ".join(
        f'<text x="28" y="{118 + idx * 26}" style="font-family:{SANS};font-size:19.5px;fill:{t["muted"]};">{html.escape(line)}</text>'
        for idx, line in enumerate(desc_lines)
    )

    name_size = 27 if len(p["name"]) > 22 else 32

    # Bottom row: prominent proof pill on left + clean stack chips on right
    proof_w = max(148, len(p["proof"]) * 9.5 + 30)
    cx = 28 + proof_w + 12
    chips_svg = []
    for tag in p["tags"]:
        tw = len(tag) * 8.8 + 24
        if cx + tw > VW - 24:
            break
        chips_svg.append(
            f'<rect x="{cx:.0f}" y="168" width="{tw:.0f}" height="32" rx="16" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}" stroke-width="1.2"/>'
            f'<text x="{cx + tw / 2:.1f}" y="189" text-anchor="middle" style="font-family:{MONO};font-size:13.5px;font-weight:500;fill:{t["muted"]};">{html.escape(tag)}</text>'
        )
        cx += tw + 10

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} 220" width="{VW}" height="220" role="img" aria-label="{html.escape(p['name'])} — {html.escape(p['desc'])} ({html.escape(p['proof'])})">
  <title>{html.escape(p['name'])}</title>
  <rect x="0.5" y="0.5" width="{VW - 1}" height="219" rx="14" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="0" y="20" width="5" height="180" rx="2.5" fill="{cat_fg}"/>

  <!-- Top row: category pill + status pill + language -->
  <rect x="28" y="20" width="{cat_w}" height="28" rx="14" fill="{cat_bg}" stroke="{cat_fg}" stroke-opacity="0.5" stroke-width="1.2"/>
  <text x="{28 + cat_w / 2:.1f}" y="39" text-anchor="middle" style="font-family:{MONO};font-size:13px;font-weight:700;letter-spacing:0.05em;fill:{cat_fg};">{html.escape(p['category'])}</text>

  <rect x="{status_x}" y="20" width="{status_w}" height="28" rx="14" fill="{t['chip_bg']}" stroke="{t['border_soft']}" stroke-width="1.2"/>
  <text x="{status_x + status_w / 2:.1f}" y="39" text-anchor="middle" style="font-family:{MONO};font-size:12.5px;font-weight:600;fill:{t['muted']};">{html.escape(p['status'])}</text>

  <circle cx="{VW - 118}" cy="34" r="6" fill="{lang_col}"/>
  <text x="{VW - 104}" y="39" style="font-family:{MONO};font-size:14.5px;font-weight:600;fill:{t['muted']};">{html.escape(p['lang'])}</text>

  <!-- Repo name & 2-line readable description -->
  <text x="28" y="88" style="font-family:{MONO};font-size:{name_size}px;font-weight:700;fill:{t['text']};letter-spacing:-0.02em;">{html.escape(p['name'])}</text>
  {desc_svg}

  <!-- Bottom row: bold proof metric pill + concise stack chips -->
  <rect x="28" y="168" width="{proof_w}" height="32" rx="16" fill="{cat_bg}" stroke="{cat_fg}" stroke-opacity="0.45" stroke-width="1.2"/>
  <text x="{28 + proof_w / 2:.1f}" y="189" text-anchor="middle" style="font-family:{MONO};font-size:14.5px;font-weight:700;fill:{cat_fg};">{html.escape(p['proof'])}</text>
  {"".join(chips_svg)}
</svg>
"""


def make_footer(theme_name: str, t: dict) -> str:
    ticks = _ruler_ticks(28, 612, 24, t["accent"], 12)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} 80" width="{VW}" height="80" role="img" aria-label="Measured, tested, shipped — Jayfraggs">
  <title>Jayfraggs Footer</title>
  <defs>
    <radialGradient id="fg-{theme_name}" cx="50%" cy="100%" r="55%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{VW - 1}" height="79" rx="12" fill="{t['bg_deep']}" stroke="{t['border_soft']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="{VW - 2}" height="78" rx="12" fill="url(#fg-{theme_name})"/>
  <line x1="28" y1="24" x2="612" y2="24" stroke="{t['border']}" stroke-width="1"/>
  <g aria-hidden="true">
    {ticks}
  </g>
  <text x="320" y="56" text-anchor="middle" style="font-family:{MONO};font-size:13.5px;font-weight:600;letter-spacing:0.10em;fill:{t['muted']};">MEASURED · TESTED · SHIPPED — JAYFRAGGS</text>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name, tokens in THEMES.items():
        (ASSETS_DIR / f"banner-{theme_name}.svg").write_text(make_hero(theme_name, tokens), encoding="utf-8")
        (ASSETS_DIR / f"footer-{theme_name}.svg").write_text(make_footer(theme_name, tokens), encoding="utf-8")
        for slug, num, title, sub, icon in SECTIONS:
            (ASSETS_DIR / f"sec-{slug}-{theme_name}.svg").write_text(
                make_section(slug, num, title, sub, icon, theme_name, tokens), encoding="utf-8"
            )
        for proj in PROJECTS:
            (ASSETS_DIR / f"card-{proj['slug']}-{theme_name}.svg").write_text(
                make_project_card(proj, theme_name, tokens), encoding="utf-8"
            )

    svgs = sorted(ASSETS_DIR.glob("*.svg"))
    total = sum(p.stat().st_size for p in svgs)
    print(f"Generated {len(svgs)} mobile-first SVG assets ({total:,} bytes total = {total / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
