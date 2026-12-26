import json, os, random, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CONFIG = json.loads((ROOT / "profile-config.json").read_text(encoding="utf-8"))
ALLOWED = {"gpt","claude","gemini","deepseek","grok","qwen","kimi","glm","doubao"}
lineup = CONFIG["lineup"]
if not (1 <= len(lineup) <= 5 and len(set(lineup)) == len(lineup) and set(lineup) <= ALLOWED):
    raise ValueError("Select one to five distinct characters from the gallery")
MODES = {
    "pixel-basic": ("hero-v7-basic-base.svg", "profile-v9-basic.svg", "{ch}-basic-v9.svg"),
    "pixel-meme": ("hero-v6-meme-base.svg", "profile-v9-meme.svg", "{ch}-meme-v9.svg"),
    "illustration-basic": ("hero-v7-basic-base.svg", "profile-v2-illustration-basic.svg", "{ch}-illustration-basic-v2.svg"),
    "illustration-meme": ("hero-v6-meme-base.svg", "profile-v2-illustration-meme.svg", "{ch}-illustration-meme-v2.svg"),
}
marker = "<!-- CHARACTERS -->"
TOP_EFFECT = "<!-- TOP_SPARKS_START --><defs><clipPath id=\"navi-top-spark-clip\"><rect x=\"340\" y=\"7\" width=\"101\" height=\"180\"/></clipPath><linearGradient id=\"navi-top-trail\" x1=\"0\" y1=\"0\" x2=\"1\" y2=\"1\"><stop stop-color=\"var(--accent)\" stop-opacity=\"0\"/><stop offset=\".8\" stop-color=\"var(--accent)\" stop-opacity=\".65\"/><stop offset=\"1\" stop-color=\"#f2d3a6\" stop-opacity=\".95\"/></linearGradient></defs><style>.navi-top-glint{transform-box:fill-box;transform-origin:center;animation:naviTopGlint 4.6s ease-in-out infinite}.navi-top-glint.b{animation-delay:-1.4s}.navi-top-glint.c{animation-delay:-3s}@keyframes naviTopGlint{0%,100%{opacity:.18;transform:scale(.72)}50%{opacity:.85;transform:scale(1.08)}}.navi-top-streak{animation:naviTopStreak 8s linear infinite}@keyframes naviTopStreak{0%,14%{opacity:0;transform:translate(-13px,-30px)}18%{opacity:.9}34%{opacity:.62}42%,100%{opacity:0;transform:translate(26px,82px)}}.navi-top-dust{animation:naviTopDust 6s ease-in-out infinite}@keyframes naviTopDust{0%,100%{opacity:.20;transform:translate(0,0)}50%{opacity:.72;transform:translate(5px,-7px)}}@media(prefers-reduced-motion:reduce){.navi-top-streak{display:none}.navi-top-glint,.navi-top-dust{animation:none;opacity:.6}}</style><g clip-path=\"url(#navi-top-spark-clip)\" aria-hidden=\"true\"><g class=\"navi-top-glint\"><path d=\"M394 29q.9 5.1 6 6-5.1.9-6 6-.9-5.1-6-6 5.1-.9 6-6Z\" fill=\"var(--accent)\"/><circle cx=\"394\" cy=\"35\" r=\"9\" stroke=\"var(--accent)\" fill=\"none\" stroke-opacity=\".15\"/></g><g class=\"navi-top-glint b\"><path d=\"M425 91q.6 3.4 4 4-3.4.6-4 4-.6-3.4-4-4 3.4-.6 4-4Z\" fill=\"var(--accent)\"/></g><g class=\"navi-top-glint c\"><path d=\"M368 145q.8 4.2 5 5-4.2.8-5 5-.8-4.2-5-5 4.2-.8 5-5Z\" fill=\"var(--accent)\"/></g><g class=\"navi-top-dust\" fill=\"var(--accent)\"><circle cx=\"359\" cy=\"18\" r=\"1.4\"/><circle cx=\"415\" cy=\"17\" r=\"1.1\"/><circle cx=\"407\" cy=\"65\" r=\"1.6\"/><circle cx=\"381\" cy=\"89\" r=\".9\"/><circle cx=\"432\" cy=\"138\" r=\"1.3\"/><circle cx=\"390\" cy=\"170\" r=\"1.8\"/><circle cx=\"350\" cy=\"116\" r=\"1.2\"/></g><path d=\"M347 150Q375 175 435 164\" stroke=\"var(--accent)\" stroke-opacity=\".20\" fill=\"none\" stroke-dasharray=\"2 6\"/><g class=\"navi-top-streak\"><path d=\"M369 26L398 70\" stroke=\"url(#navi-top-trail)\" stroke-width=\"1.7\" stroke-linecap=\"round\"/><path d=\"M398 65q.9 4.1 5 5-4.1.9-5 5-.9-4.1-5-5 4.1-.9 5-5Z\" fill=\"#f2d3a6\"/><circle cx=\"398\" cy=\"70\" r=\"2\" fill=\"var(--accent)\"/></g></g><!-- TOP_SPARKS_END -->"
MANIFEST = json.loads((ASSETS / "characters" / "animation-manifest.json").read_text(encoding="utf-8"))
def fmt(x):
    return str(int(x)) if int(x)==x else str(x)
for mode, (base_name, output, pattern) in MODES.items():
    base = (ASSETS / base_name).read_text(encoding="utf-8")
    assert base.count(marker) == 1
    cell = 900 / len(lineup)
    preferred = 1.32 if mode == "pixel-basic" else 1.15 if mode == "illustration-basic" else 1.10
    half_widths = [MANIFEST["characters"][ch][mode]["max_half_width"] for ch in lineup]
    limits = [(cell / 2 - 4) / max(1, half_widths[0]), (cell / 2 - 4) / max(1, half_widths[-1])]
    limits += [(cell - 6) / max(1, a+b) for a,b in zip(half_widths, half_widths[1:])]
    scale = min(preferred, *limits)
    placements = [(cell*(i+.5)-88*scale, 450-218*scale, scale) for i in range(len(lineup))]
    # Preserve the artwork and move only the ground plane down for the taller sprites.
    base = base.replace('height="385" viewBox="0 0 900 385"','height="469" viewBox="0 0 900 469"',1).replace('cy="362"','cy="446"').replace('id="navi-streak-field"><rect x="20" y="194" width="860" height="166"','id="navi-streak-field"><rect x="20" y="194" width="860" height="250"')
    before, after = base.split(marker)
    after = '<g transform="translate(0 84)">' + after.rsplit('</svg>',1)[0] + '</g></svg>'
    base = before + TOP_EFFECT + marker + after
    groups = []
    for ch,(x,y,s) in zip(lineup, placements):
        raw = (ASSETS / "characters" / pattern.format(ch=ch)).read_text(encoding="utf-8")
        inner = raw[raw.index(">")+1:raw.rindex("</svg>")]
        groups.append(f'<g transform="translate({fmt(x)} {fmt(y)}) scale({fmt(s)})">{inner}</g>')
    (ASSETS / output).write_text(base.replace(marker,"".join(groups)), encoding="utf-8")
requested = os.environ.get("MODE","random")
if requested == "random":
    requested = CONFIG.get("appearance","random")
if requested == "random":
    rng = random.SystemRandom()
    style = "illustration" if rng.random() < float(CONFIG.get("illustration_probability",.5)) else "pixel"
    motion = "meme" if CONFIG.get("meme_enabled",True) and rng.random() < float(CONFIG.get("meme_probability",.35)) else "basic"
    requested = f"{style}-{motion}"
requested = {"basic":"pixel-basic","meme":"pixel-meme"}.get(requested,requested)
if requested not in MODES:
    raise ValueError("Invalid appearance")
if not CONFIG.get("meme_enabled",True):
    requested = requested.replace("-meme","-basic")
hero_asset = MODES[requested][1]
readme = ROOT / "README.md"
s = readme.read_text(encoding="utf-8")
pattern = r'(?<=<!-- profile-appearance:start -->\n).*?(?=\n<!-- profile-appearance:end -->)'
replacement = f'<picture>\n <source media="(prefers-color-scheme: dark)" srcset="assets/{hero_asset}">\n <img src="assets/{hero_asset}" alt="navichans — my little lab" width="100%">\n</picture>'
new, count = re.subn(pattern, replacement, s, flags=re.S)
if count != 1:
    raise RuntimeError("README appearance markers missing or duplicated")
readme.write_text(new, encoding="utf-8")
print(f"Appearance: {requested}")
