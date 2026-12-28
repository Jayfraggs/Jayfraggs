"""Generate dark/light pure SVG hero banner, section headers, project cards, and footer (stdlib only)."""

from __future__ import annotations

import html
from pathlib import Path

ASSETS_DIR = Path("assets")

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
        "muted": "#8B949E",
        "accent": "#3DDC97",
        "accent_soft": "#123228",
        "glow_opacity": "0.22",
        "dot_color": "#30363D",
        "dot_opacity": "0.65",
        "badge_text": "#3DDC97",
        "cat_colors": {
            "blue": "#58A6FF",
            "purple": "#BC8CFF",
            "teal": "#3DDC97",
            "amber": "#E3B341",
            "coral": "#FF7B72",
            "cyan": "#39C5CF",
            "indigo": "#8C9EFF",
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
        "badge_text": "#0B7A52",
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
        "tags": ["Python 3.11+", "Hatch", "pytest", "13 CI workflows"],
        "proof": "331 test funcs",
        "proof_sub": "Claude · OpenCode · Codex · Gemini",
    },
    {
        "slug": "obsidian-mcp",
        "name": "obsidian-mcp",
        "category": "MCP SERVER",
        "color": "purple",
        "status": "v0.3.1",
        "desc": "Lets Claude and other LLM apps read, search, and manage Obsidian notes and Kanban boards.",
        "lang": "Python",
        "tags": ["FastMCP", "FastAPI", "Watchdog", "Web UI"],
        "proof": "101 MCP tools",
        "proof_sub": "7 Kanban tools · 312 test funcs",
    },
    {
        "slug": "obsidian-link-exploder-main",
        "name": "obsidian-link-exploder-main",
        "category": "OBSIDIAN PLUGIN",
        "color": "indigo",
        "status": "unreleased",
        "desc": "Turns an Obsidian note's links into a visual canvas with folder groups, filters, and layouts.",
        "lang": "TypeScript",
        "tags": ["TypeScript", "Rollup", "Jest", "Obsidian API"],
        "proof": "Decoupled canvas",
        "proof_sub": "extends benhughes/obsidian-link-exploder",
    },
    {
        "slug": "md2site",
        "name": "md2site",
        "category": "CLI COMPILER",
        "color": "blue",
        "status": "v1.0.0 · PyPI",
        "desc": "Turns a folder of Markdown files into an offline-ready docs website and catches broken links.",
        "lang": "Python",
        "tags": ["markdown-it-py", "Jinja2", "Watchdog", "GitHub Pages"],
        "proof": "581 test funcs",
        "proof_sub": "93 test files · 5 CI workflows",
    },
    {
        "slug": "shanefaux-framework",
        "name": "shanefaux-framework",
        "category": "VISION ML",
        "color": "coral",
        "status": "unreleased",
        "desc": "Fact-checks viral photo and video claims using geometry, physics, forensics, and vision ML.",
        "lang": "Python",
        "tags": ["OpenCV", "NumPy", "SAM 2.1", "Depth Anything"],
        "proof": "Offline models",
        "proof_sub": "SHA-locked · 152 test funcs",
    },
    {
        "slug": "Moises-without-the-noises",
        "name": "Moises-without-the-noises",
        "category": "AUDIO ML",
        "color": "amber",
        "status": "unreleased",
        "desc": "Splits songs into vocals, drums, bass, and instruments so musicians can loop and practice.",
        "lang": "Python",
        "tags": ["Demucs", "Whisper", "FastAPI", "Web Audio · Electron"],
        "proof": "4/6-stem sep",
        "proof_sub": "htdemucs · 299 test funcs",
    },
    {
        "slug": "stepsolver",
        "name": "stepsolver",
        "category": "SYMBOLIC MATH",
        "color": "cyan",
        "status": "v0.2.0",
        "desc": "Solves algebra and calculus expressions with checked step-by-step explanations and graphs.",
        "lang": "Python",
        "tags": ["Python 3.12+", "SymPy", "Poetry", "mypy"],
        "proof": "622 test funcs",
        "proof_sub": "8 CLI subcommands · SVG graphs",
    },
]

SECTIONS = [
    ("projects", "01", "FEATURED PROJECTS", "Selected tools, MCP servers, and applied-ML builds", "terminal"),
    ("stack", "02", "TECH STACK", "Languages, frameworks, ML models, and automation tools", "layers"),
    ("catalog", "03", "OPEN-SOURCE CATALOG", "Auto-synced repository count, stats, and recent updates", "grid"),
    ("activity", "04", "ACTIVITY & METRICS", "Contribution snake, language breakdown, and public feed", "pulse"),
    ("connect", "05", "CONNECT", "Open to internships and open-source collaboration", "mail"),
]


def _ruler_ticks(x_start: int, x_end: int, y_base: int, accent: str, step: int = 12) -> str:
    parts = []
    idx = 0
    for x in range(x_start, x_end + 1, step):
        if idx % 10 == 0:
            y1, op, sw = y_base - 18, "0.80", "1.5"
        elif idx % 5 == 0:
            y1, op, sw = y_base - 11, "0.48", "1"
        else:
            y1, op, sw = y_base - 6, "0.22", "1"
        parts.append(
            f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y_base}" stroke="{accent}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
        idx += 1
    return "\n    ".join(parts)


def _icon_path(kind: str, color: str) -> str:
    if kind == "terminal":
        return (
            f'<rect x="2" y="4" width="20" height="16" rx="3" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<path d="M6.5 9.5L10 12l-3.5 2.5M12 15h5" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "layers":
        return (
            f'<path d="M12 3L3 8l9 5 9-5-9-5z" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M3 12.5l9 5 9-5M3 17l9 5 9-5" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "grid":
        return (
            f'<rect x="3" y="3" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<rect x="14" y="3" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<rect x="3" y="14" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<rect x="14" y="14" width="7" height="7" rx="1.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        )
    if kind == "pulse":
        return f'<path d="M2 12h4l2.5-6 4 12 2.5-6h7" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    return (
        f'<rect x="3" y="5" width="18" height="14" rx="2.5" fill="none" stroke="{color}" stroke-width="1.8"/>'
        f'<path d="M3.5 7l8.5 6 8.5-6" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def make_hero(theme_name: str, t: dict) -> str:
    ticks = _ruler_ticks(56, 1144, 300, t["accent"], 12)
    bars = [16, 28, 22, 38, 30, 44, 26, 48, 34, 52, 40, 36, 56, 46, 62, 50, 42, 66, 58, 70]
    bar_svg = []
    for i, h in enumerate(bars):
        bx = 788 + i * 16
        by = 240 - h
        op = "0.90" if i >= 16 else ("0.58" if i >= 10 else "0.32")
        bar_svg.append(
            f'<rect x="{bx}" y="{by}" width="10" height="{h}" rx="2" fill="{t["accent"]}" fill-opacity="{op}"/>'
        )
    bars_str = "\n    ".join(bar_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="Jayfraggs — Folajimi Olabode. Agent tooling, applied ML, fullstack dev, automation, Class of 2029.">
  <title>Jayfraggs — Folajimi Olabode</title>
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_deep']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <radialGradient id="glow-{theme_name}" cx="78%" cy="42%" r="48%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow-l-{theme_name}" cx="16%" cy="20%" r="40%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.1" fill="{t['dot_color']}" fill-opacity="{t['dot_opacity']}"/>
    </pattern>
  </defs>
  <style>
    .chip {{ font-family: {MONO}; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; fill: {t['accent']}; }}
    .name {{ font-family: {MONO}; font-size: 66px; font-weight: 700; letter-spacing: -0.03em; fill: {t['text']}; }}
    .formal {{ font-family: {SANS}; font-size: 22px; font-weight: 400; fill: {t['muted']}; }}
    .prompt {{ font-family: {MONO}; font-size: 18px; font-weight: 700; fill: {t['accent']}; }}
    .tag {{ font-family: {MONO}; font-size: 17px; fill: {t['text']}; opacity: 0; }}
    .tag1 {{ animation: c1 16s infinite; }}
    .tag2 {{ animation: c2 16s infinite; }}
    .tag3 {{ animation: c3 16s infinite; }}
    .tag4 {{ animation: c4 16s infinite; }}
    .pulse {{ animation: p 2.4s ease-in-out infinite; }}
    .panel-title {{ font-family: {MONO}; font-size: 11px; letter-spacing: 0.06em; fill: {t['muted']}; }}
    .stat-k {{ font-family: {MONO}; font-size: 10px; letter-spacing: 0.08em; fill: {t['muted']}; }}
    .stat-v {{ font-family: {MONO}; font-size: 28px; font-weight: 700; fill: {t['text']}; }}
    .stat-accent {{ font-family: {MONO}; font-size: 28px; font-weight: 700; fill: {t['accent']}; }}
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
  <rect x="0.5" y="0.5" width="1199" height="319" rx="14" fill="url(#bg-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <rect x="1" y="1" width="1198" height="318" rx="14" fill="url(#dots-{theme_name})" opacity="0.55"/>
  <rect x="1" y="1" width="1198" height="318" rx="14" fill="url(#glow-{theme_name})"/>
  <rect x="1" y="1" width="1198" height="318" rx="14" fill="url(#glow-l-{theme_name})"/>
  <rect x="0" y="34" width="4" height="252" rx="2" fill="{t['accent']}"/>

  <!-- Status pill -->
  <rect x="56" y="42" width="356" height="28" rx="14" fill="{t['accent_soft']}" stroke="{t['accent']}" stroke-opacity="0.45" stroke-width="1"/>
  <circle cx="74" cy="56" r="4.5" fill="{t['accent']}" class="pulse"/>
  <text x="88" y="60" class="chip">OPEN TO INTERNSHIPS &amp; OSS · CLASS OF 2029</text>

  <!-- Identity block -->
  <text x="56" y="148" class="name">Jayfraggs</text>
  <text x="58" y="184" class="formal">Folajimi Olabode  ·  AI Engineering, Tooling &amp; Fullstack</text>

  <!-- Terminal tagline box -->
  <rect x="56" y="210" width="664" height="44" rx="8" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="74" y="238" class="prompt">&#x203A;</text>
  <text x="96" y="238" class="tag tag1">Agent tooling, MCP servers &amp; developer infrastructure</text>
  <text x="96" y="238" class="tag tag2">Applied ML — offline vision forensics &amp; audio stems</text>
  <text x="96" y="238" class="tag tag3">Fullstack apps &amp; deterministic automation workflows</text>
  <text x="96" y="238" class="tag tag4">Measured, tested, honest limits · branching into robotics</text>

  <!-- Right telemetry snapshot panel -->
  <rect x="764" y="42" width="380" height="214" rx="12" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1"/>
  <line x1="764" y1="74" x2="1144" y2="74" stroke="{t['border_soft']}" stroke-width="1"/>
  <circle cx="786" cy="58" r="4" fill="#FF5F56"/>
  <circle cx="802" cy="58" r="4" fill="#FFBD2E"/>
  <circle cx="818" cy="58" r="4" fill="{t['accent']}"/>
  <text x="836" y="62" class="panel-title">jayfraggs // telemetry.snap</text>

  <text x="788" y="102" class="stat-k">PUBLIC REPOS</text>
  <text x="788" y="132" class="stat-v">10</text>
  <text x="968" y="102" class="stat-k">FEATURED</text>
  <text x="968" y="132" class="stat-accent">7</text>
  <text x="788" y="158" class="stat-k">TEST FUNCS (6 REPOS)</text>
  <text x="788" y="182" class="stat-k" style="font-size:15px;font-weight:700;fill:{t['text']};">2,297+</text>
  <text x="968" y="158" class="stat-k">CONTRIBS / YR</text>
  <text x="968" y="182" class="stat-k" style="font-size:15px;font-weight:700;fill:{t['text']};">514</text>
  <g aria-hidden="true">
    {bars_str}
  </g>

  <!-- Caliper ruler -->
  <g aria-hidden="true">
    <line x1="56" y1="300" x2="1144" y2="300" stroke="{t['border']}" stroke-width="1"/>
    {ticks}
  </g>
</svg>
"""


def make_section(slug: str, num: str, title: str, subtitle: str, icon: str, theme_name: str, t: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 64" width="1200" height="64" role="img" aria-label="{html.escape(title)} — {html.escape(subtitle)}">
  <title>{html.escape(title)}</title>
  <defs>
    <linearGradient id="sb-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['surface']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="rule-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.9"/>
      <stop offset="35%" stop-color="{t['border']}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.1"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="1199" height="63" rx="10" fill="url(#sb-{slug}-{theme_name})" stroke="{t['border_soft']}" stroke-width="1"/>
  <rect x="0" y="14" width="4" height="36" rx="2" fill="{t['accent']}"/>
  <g transform="translate(22, 20)" aria-hidden="true">
    {_icon_path(icon, t['accent'])}
  </g>
  <text x="60" y="38" style="font-family:{MONO};font-size:13px;font-weight:700;fill:{t['accent']};letter-spacing:0.06em;">{num} //</text>
  <text x="114" y="39" style="font-family:{MONO};font-size:21px;font-weight:700;fill:{t['text']};letter-spacing:0.04em;">{html.escape(title)}</text>
  <text x="1174" y="38" text-anchor="end" style="font-family:{SANS};font-size:14px;fill:{t['muted']};">{html.escape(subtitle)}</text>
  <line x1="22" y1="54" x2="1178" y2="54" stroke="url(#rule-{slug}-{theme_name})" stroke-width="1.2"/>
</svg>
"""


def make_project_card(p: dict, theme_name: str, t: dict) -> str:
    cat_fg = t["cat_colors"][p["color"]]
    cat_bg = t["cat_bgs"][p["color"]]
    lang_col = LANG_COLORS.get(p["lang"], t["accent"])

    cat_w = max(112, len(p["category"]) * 8 + 26)
    status_x = 32 + cat_w + 10
    status_w = max(86, len(p["status"]) * 7 + 22)

    # Render stack chips along bottom left
    cx = 32
    chips_svg = []
    for tag in p["tags"]:
        tw = len(tag) * 7.2 + 22
        chips_svg.append(
            f'<rect x="{cx:.0f}" y="102" width="{tw:.0f}" height="24" rx="12" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>'
            f'<text x="{cx + tw / 2:.1f}" y="118" text-anchor="middle" style="font-family:{MONO};font-size:11.5px;fill:{t["muted"]};">{html.escape(tag)}</text>'
        )
        cx += tw + 8

    # Language dot at far right bottom or next to chips
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 144" width="1200" height="144" role="img" aria-label="{html.escape(p['name'])} — {html.escape(p['desc'])} ({html.escape(p['proof'])})">
  <title>{html.escape(p['name'])}</title>
  <rect x="0.5" y="0.5" width="1199" height="143" rx="12" fill="{t['surface_elev']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="0" y="18" width="4" height="108" rx="2" fill="{cat_fg}"/>

  <!-- Category & status pills -->
  <rect x="32" y="18" width="{cat_w}" height="22" rx="11" fill="{cat_bg}" stroke="{cat_fg}" stroke-opacity="0.45" stroke-width="1"/>
  <text x="{32 + cat_w / 2:.1f}" y="33" text-anchor="middle" style="font-family:{MONO};font-size:10.5px;font-weight:700;letter-spacing:0.06em;fill:{cat_fg};">{html.escape(p['category'])}</text>

  <rect x="{status_x}" y="18" width="{status_w}" height="22" rx="11" fill="{t['chip_bg']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="{status_x + status_w / 2:.1f}" y="33" text-anchor="middle" style="font-family:{MONO};font-size:10.5px;fill:{t['muted']};">{html.escape(p['status'])}</text>

  <!-- Repo name & description -->
  <text x="32" y="68" style="font-family:{MONO};font-size:24px;font-weight:700;fill:{t['text']};">{html.escape(p['name'])}</text>
  <text x="32" y="92" style="font-family:{SANS};font-size:15.5px;fill:{t['muted']};">{html.escape(p['desc'])}</text>

  <!-- Chips -->
  {"".join(chips_svg)}

  <!-- Right metric panel -->
  <line x1="900" y1="22" x2="900" y2="122" stroke="{t['border_soft']}" stroke-width="1"/>
  <circle cx="932" cy="40" r="5" fill="{lang_col}"/>
  <text x="945" y="44" style="font-family:{MONO};font-size:12px;font-weight:600;fill:{t['muted']};">{html.escape(p['lang'])}</text>
  <text x="926" y="84" style="font-family:{MONO};font-size:24px;font-weight:700;fill:{cat_fg};">{html.escape(p['proof'])}</text>
  <text x="926" y="110" style="font-family:{SANS};font-size:12.5px;fill:{t['muted']};">{html.escape(p['proof_sub'])}</text>
</svg>
"""


def make_footer(theme_name: str, t: dict) -> str:
    ticks = _ruler_ticks(56, 1144, 24, t["accent"], 12)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 84" width="1200" height="84" role="img" aria-label="Measured, tested, shipped — Jayfraggs">
  <title>Jayfraggs Footer</title>
  <defs>
    <radialGradient id="fg-{theme_name}" cx="50%" cy="100%" r="55%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.5" y="0.5" width="1199" height="83" rx="12" fill="{t['bg_deep']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <rect x="1" y="1" width="1198" height="82" rx="12" fill="url(#fg-{theme_name})"/>
  <line x1="56" y1="24" x2="1144" y2="24" stroke="{t['border']}" stroke-width="1"/>
  <g aria-hidden="true">
    {ticks}
  </g>
  <text x="600" y="58" text-anchor="middle" style="font-family:{MONO};font-size:12px;letter-spacing:0.14em;fill:{t['muted']};">MEASURED  ·  TESTED  ·  SHIPPED  —  JAYFRAGGS (FOLAJIMI OLABODE)</text>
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
    print(f"Generated {len(svgs)} SVG assets ({total:,} bytes total = {total / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
