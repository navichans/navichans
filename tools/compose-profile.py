import json, os, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"
CONFIG=json.loads((ROOT/"profile-config.json").read_text(encoding="utf-8"))
TOP_EFFECT='<!-- TOP_SPARKS_START --><defs><clipPath id="navi-top-spark-clip"><rect x="340" y="7" width="101" height="180"/></clipPath><linearGradient id="navi-top-trail" x1="0" y1="0" x2="1" y2="1"><stop stop-color="var(--accent)" stop-opacity="0"/><stop offset=".8" stop-color="var(--accent)" stop-opacity=".65"/><stop offset="1" stop-color="#f2d3a6" stop-opacity=".95"/></linearGradient></defs><style>.navi-top-glint{transform-box:fill-box;transform-origin:center;animation:naviTopGlint 4.6s ease-in-out infinite}.navi-top-glint.b{animation-delay:-1.4s}.navi-top-glint.c{animation-delay:-3s}@keyframes naviTopGlint{0%,100%{opacity:.18;transform:scale(.72)}50%{opacity:.85;transform:scale(1.08)}}.navi-top-streak{animation:naviTopStreak 8s linear infinite}@keyframes naviTopStreak{0%,14%{opacity:0;transform:translate(-13px,-30px)}18%{opacity:.9}34%{opacity:.62}42%,100%{opacity:0;transform:translate(26px,82px)}}.navi-top-dust{animation:naviTopDust 6s ease-in-out infinite}@keyframes naviTopDust{0%,100%{opacity:.20;transform:translate(0,0)}50%{opacity:.72;transform:translate(5px,-7px)}}@media(prefers-reduced-motion:reduce){.navi-top-streak{display:none}.navi-top-glint,.navi-top-dust{animation:none;opacity:.6}}</style><g clip-path="url(#navi-top-spark-clip)" aria-hidden="true"><g class="navi-top-glint"><path d="M394 29q.9 5.1 6 6-5.1.9-6 6-.9-5.1-6-6 5.1-.9 6-6Z" fill="var(--accent)"/><circle cx="394" cy="35" r="9" stroke="var(--accent)" fill="none" stroke-opacity=".15"/></g><g class="navi-top-glint b"><path d="M425 91q.6 3.4 4 4-3.4.6-4 4-.6-3.4-4-4 3.4-.6 4-4Z" fill="var(--accent)"/></g><g class="navi-top-glint c"><path d="M368 145q.8 4.2 5 5-4.2.8-5 5-.8-4.2-5-5 4.2-.8 5-5Z" fill="var(--accent)"/></g><g class="navi-top-dust" fill="var(--accent)"><circle cx="359" cy="18" r="1.4"/><circle cx="415" cy="17" r="1.1"/><circle cx="407" cy="65" r="1.6"/><circle cx="381" cy="89" r=".9"/><circle cx="432" cy="138" r="1.3"/><circle cx="390" cy="170" r="1.8"/><circle cx="350" cy="116" r="1.2"/></g><path d="M347 150Q375 175 435 164" stroke="var(--accent)" stroke-opacity=".20" fill="none" stroke-dasharray="2 6"/><g class="navi-top-streak"><path d="M369 26L398 70" stroke="url(#navi-top-trail)" stroke-width="1.7" stroke-linecap="round"/><path d="M398 65q.9 4.1 5 5-4.1.9-5 5-.9-4.1-5-5 4.1-.9 5-5Z" fill="#f2d3a6"/><circle cx="398" cy="70" r="2" fill="var(--accent)"/></g></g><!-- TOP_SPARKS_END -->'
def embedded(path,x,y,w,h):
    s=path.read_text(encoding="utf-8")
    start=s.index(">")
    # Keep native viewBox, CSS and all sprite PNG frames exactly as supplied.
    return re.sub(r'<svg\b',f'<svg x="{x:g}" y="{y:g}"',s[:start],count=1).replace('width="144"',f'width="{w:g}"',1).replace('width="128"',f'width="{w:g}"',1).replace('height="180"',f'height="{h:g}"',1).replace('height="160"',f'height="{h:g}"',1)+s[start:]
def compose(mode,lineup):
    base=(ASSETS/"hero-v7-basic-base.svg").read_text(encoding="utf-8")
    base=base.replace('height="385" viewBox="0 0 900 385"','height="469" viewBox="0 0 900 469"',1).replace('cy="362"','cy="446"').replace('id="navi-streak-field"><rect x="20" y="194" width="860" height="166"','id="navi-streak-field"><rect x="20" y="194" width="860" height="250"')
    base=base.replace("V365H22Z","V449H22Z").replace("M27 362C174 357 273 365 390 361S626 357 748 362 837 359 877 362","M27 446C174 441 273 449 390 445S626 441 748 446 837 443 877 446")
    before,after=base.split("<!-- CHARACTERS -->")
    centers=[900*(i+.5)/len(lineup) for i in range(len(lineup))]
    # Adapt the decorative floor lines to the actual lineup count.
    before=re.sub(r'<ellipse\b[^>]*cy="446"[^>]*/>','',before)
    shadows=''.join(f'<ellipse cx="{x:g}" cy="446" rx="38" ry="3" fill="var(--sea)" opacity=".18"/>' for x in centers)
    groups=''.join(embedded(ASSETS/"characters"/f"{ch}-{mode}-v12.svg",x-99,203,198,247.5) for x,ch in zip(centers,lineup))
    ripple=''.join(f'M{x-43:g} 371H{x+43:g}' for x in centers)
    ripple2=''.join(f'M{x-27:g} 377H{x+27:g}' for x in centers)
    after=after.replace('M42 371H137M224 372H314M404 371H498M583 372H668M765 371H851',ripple).replace('M57 377H113M243 378H294M425 377H477M603 378H649M783 377H833',ripple2)
    return before+TOP_EFFECT+shadows+groups+'<g transform="translate(0 84)">'+after.rsplit("</svg>",1)[0]+"</g></svg>"
for mode,lineup in CONFIG["available_modes"].items():
    (ASSETS/f"profile-v12-{mode}.svg").write_text(compose(mode,lineup),encoding="utf-8")
mode=os.environ.get("MODE",CONFIG["appearance"])
if mode not in CONFIG["available_modes"]: raise ValueError("Only completed basic candidates are enabled")
asset=f"profile-v12-{mode}.svg"
readme=ROOT/"README.md"; s=readme.read_text(encoding="utf-8")
replacement=f'<picture>\n <source media="(prefers-color-scheme: dark)" srcset="assets/{asset}">\n <img src="assets/{asset}" alt="navichans — my little lab" width="100%">\n</picture>'
s,n=re.subn(r'(?<=<!-- profile-appearance:start -->\n).*?(?=\n<!-- profile-appearance:end -->)',replacement,s,flags=re.S)
assert n==1
readme.write_text(s,encoding="utf-8")
print("Appearance:",mode)
