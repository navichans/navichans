#!/usr/bin/env python3
"""Rebuild the profile's drawing/painting animation from assets/hero-art.jpg.

The reference is never uncovered by a wipe or mask. Each frame contains the
pigment accumulated from actual color stamps on a blank canvas. The line art
is independently traced from the source and animated as individual strokes.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "hero-art.jpg"
MANIFEST = ASSETS / "hero-art-manifest.json"
BASES = [ASSETS / "hero-v7-basic-base.svg", ASSETS / "hero-v6-meme-base.svg"]
START = "<!-- HERO_ART_START -->"
END = "<!-- HERO_ART_END -->"
W, H = 432, 180
N_FRAMES, COLS = 54, 6

def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def fingerprint() -> dict:
    return {"source_sha256": digest(SOURCE), "renderer_sha256": digest(Path(__file__))}

def changed() -> bool:
    if not MANIFEST.exists():
        return True
    try:
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return True
    return any(m.get(k) != v for k, v in fingerprint().items()) or any(
        START not in p.read_text(encoding="utf-8") for p in BASES
    )

def load_source():
    from PIL import Image, ImageOps
    with Image.open(SOURCE) as im:
        im = ImageOps.exif_transpose(im).convert("RGBA")
        bg = Image.new("RGBA", im.size, (243, 236, 224, 255))
        bg.alpha_composite(im)
        return ImageOps.fit(bg.convert("RGB"), (W, H), method=Image.Resampling.LANCZOS)

def segment_regions(source):
    import cv2
    import numpy as np
    ref = np.asarray(source, dtype=np.float32)
    # Segment large contiguous color masses, not a grid of random paint dots.
    # Small islands borrow the closest large region and are painted as details.
    blurred = cv2.GaussianBlur(ref, (0, 0), 4.0)
    lab = cv2.cvtColor(blurred/255., cv2.COLOR_RGB2LAB)
    yy, xx = np.mgrid[:H, :W]
    features = np.dstack((lab, 24.*xx/W, 30.*yy/H)).astype(np.float32)
    cv2.setRNGSeed(1487)
    _, clusters, _ = cv2.kmeans(features.reshape(-1,5), 7, None,
        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 60, .2),
        3, cv2.KMEANS_PP_CENTERS)
    clusters = clusters.reshape(H,W)
    components = []
    for i in range(7):
        n, cc, stats, _ = cv2.connectedComponentsWithStats((clusters == i).astype(np.uint8), connectivity=8)
        for j in range(1,n):
            area = int(stats[j, cv2.CC_STAT_AREA])
            if area >= W*H*.012:
                components.append((area, cc == j))
    components.sort(key=lambda p: -p[0])
    components = components[:9]
    assert components, "No coherent color region"
    labels = np.full((H,W), -1, np.int32)
    for i,(_,mask) in enumerate(components):
        labels[mask] = i
    _, near = cv2.distanceTransformWithLabels((labels < 0).astype(np.uint8),
        cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros(int(near.max())+1, np.int32)
    lut[near[labels >= 0]] = labels[labels >= 0]
    labels = lut[near]
    regions = []
    for i in range(len(components)):
        mask = labels == i
        py, px = np.nonzero(mask)
        if not len(py):
            continue
        color = np.median(blurred[mask], axis=0)
        # Flat local pigment for the block-in: no source texture or edge details.
        regions.append((mask, len(py), float(py.mean()), float(px.mean()), color,
                        (int(px.min()),int(py.min()),int(px.max()),int(py.max()))))
    # Start with the broad background, then work toward the foreground.
    regions.sort(key=lambda a: (a[2], -a[1], a[3]))

    return regions

def trace_lines(source, regions) -> tuple[list[str], int]:
    import cv2
    import numpy as np
    gray = cv2.cvtColor(np.asarray(source), cv2.COLOR_RGB2GRAY)
    # Two scales: first retain structural contours, then a restrained detail pass.
    tracks = []
    for sigma, lo, hi, minlen in ((1.5, 24, 65, 18), (.65, 48, 110, 9)):
        blur = cv2.GaussianBlur(gray, (0, 0), sigma)
        edges = cv2.Canny(blur, lo, hi, L2gradient=True)
        contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for contour in contours:
            length = cv2.arcLength(contour, False)
            if length < minlen:
                continue
            points = cv2.approxPolyDP(contour, .8 if sigma > 1 else .53, False).reshape(-1, 2)
            if len(points) < 3:
                continue
            extent = np.ptp(points, axis=0)
            if max(extent) < 5:
                continue
            # A Canny contour often surrounds a one-pixel edge; remove the
            # return trace by keeping the longest run before it doubles back.
            tracks.append((float(length), (0 if sigma > 1 else 1), points))
    tracks.sort(key=lambda p: (p[1], -p[0]))
    occupied = np.zeros((H, W), dtype=np.uint8)
    accepted = []
    for length, scale, pts in tracks:
        if len(accepted) >= 94:
            break
        mask = np.zeros_like(occupied)
        cv2.polylines(mask, [pts.astype(np.int32)], False, 255, 1)
        pixels = mask > 0
        count = np.count_nonzero(pixels)
        if not count or np.count_nonzero(pixels & (occupied > 0)) / count > .5:
            continue
        occupied = cv2.bitwise_or(occupied, cv2.dilate(mask, np.ones((3, 3), np.uint8)))
        # Associate each continuous contour with the area it actually occupies.
        region_id = max(range(len(regions)), key=lambda i:
                        int(np.count_nonzero(pixels & regions[i][0])))
        accepted.append((region_id, length, scale, pts))

    # Complete one coherent local group before moving on. Within each region,
    # draw the structural outlines first, then nearby smaller contour details.
    ordered = []
    used_regions = 0
    for region_id in range(len(regions)):
        group = [a for a in accepted if a[0] == region_id]
        if not group:
            continue
        used_regions += 1
        previous = None
        for scale in (0, 1):
            pending = [a for a in group if a[2] == scale]
            while pending:
                if previous is None:
                    idx = max(range(len(pending)), key=lambda i: pending[i][1])
                else:
                    def travel(i):
                        p = pending[i][3]
                        return min(float(np.linalg.norm(p[0]-previous)),
                                   float(np.linalg.norm(p[-1]-previous)))
                    idx = min(range(len(pending)), key=lambda i: travel(i) - .06*pending[i][1])
                rid, length, level, pts = pending.pop(idx)
                if previous is not None and np.linalg.norm(pts[-1]-previous) < np.linalg.norm(pts[0]-previous):
                    pts = pts[::-1]
                previous = pts[-1]
                ordered.append((rid,length,level,pts))

    # A real pen makes only one stroke at a time. Integer timing prevents
    # rounding overlaps. Long contours receive more time than small details.
    result = []
    if not ordered:
        return result,0
    weights = [math.sqrt(max(1.,a[1])) for a in ordered]
    rest = 18
    budget = 3050 - rest*max(0,used_regions-1)
    minimum = 18
    spare = max(0,budget-minimum*len(ordered))
    lengths = [minimum+int(spare*w/sum(weights)) for w in weights]
    cursor = 100
    last_region = ordered[0][0]
    for (region_id,length,scale,pts),duration in zip(ordered,lengths):
        if region_id != last_region:
            cursor += rest
        last_region = region_id
        begin = cursor
        cursor += duration
        assert cursor <= 3150
        d = "M" + " L".join(f"{int(x)} {int(y)}" for x, y in pts)
        result.append(
            f'<path d="{d}" data-region="{region_id}" pathLength="1" stroke-dasharray="1 1" '
            f'visibility="hidden" stroke-dashoffset="1" stroke-width="{.75 if scale == 0 else .48}">'
            f'<set attributeName="visibility" to="visible" begin="{begin/1000:.3f}s" fill="freeze"/>'
            f'<animate attributeName="stroke-dashoffset" from="1" to="0" '
            f'begin="{begin/1000:.3f}s" dur="{duration/1000:.3f}s" fill="freeze"/></path>'
        )
    return result,used_regions

def paint_frames(source, regions):
    import cv2
    import numpy as np
    from PIL import Image
    rng = random.Random(1487)
    ref = np.asarray(source, dtype=np.float32)
    canvas = np.empty_like(ref)
    canvas[:] = (243, 236, 224)
    frames = []
    serial = 0

    # Use the identical contiguous color regions as the drawing pass.

    def snapshot():
        frames.append(Image.fromarray(np.clip(canvas, 0, 255).astype("uint8"), "RGB"))

    def stamping(x, y, angle, radius, half_len, color, opacity, mask):
        nonlocal serial
        dx, dy = math.cos(angle), math.sin(angle)
        ex, ey = abs(dx)*half_len+radius+2, abs(dy)*half_len+radius+2
        x0,x1 = max(0,int(x-ex)),min(W-1,int(x+ex))
        y0,y1 = max(0,int(y-ey)),min(H-1,int(y+ey))
        gx,gy = np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        ax,ay = gx+.5-x,gy+.5-y
        u,v = ax*dx+ay*dy,-ax*dy+ay*dx
        q = np.maximum(0,np.abs(u)-half_len*.72)
        distance = np.cbrt(q**3+np.abs(v)**3)
        taper = 1-.17*np.minimum(1,np.abs(u)/max(1,half_len+radius))
        edge = np.clip((radius*taper-distance)*1.3+.6,0,1)
        grain = .9+.1*((gx*73856093 ^ gy*19349663 ^ serial*83492791)&255)/255.
        a = (opacity*edge*grain*mask[y0:y1+1,x0:x1+1])[...,None]
        patch = canvas[y0:y1+1,x0:x1+1]
        patch += (color-patch)*a
        serial += 1

    def points_for(mask, box, spacing, margin=0):
        # Neighboring strokes are laid consecutively, like a brush sweep.
        x0,y0,x1,y1 = box
        py0,py1 = max(0,y0-margin),min(H-1,y1+margin)
        px0,px1 = max(0,x0-margin),min(W-1,x1+margin)
        out = []
        for row,y in enumerate(range(py0,py1+1,spacing)):
            xs = list(range(px0,px1+1,spacing))
            if row%2: xs.reverse()
            for x in xs:
                if mask[y,x] or (margin and mask[max(0,y-margin):y+margin+1,
                                                  max(0,x-margin):x+margin+1].any()):
                    out.append((x,y))
        return out

    def allot(total, minimum):
        # A visible frame never needs to combine two different regions.
        weights = np.array([a[1] for a in regions],dtype=float)
        exact = (total-minimum*len(regions))*weights/weights.sum()
        counts = np.floor(exact).astype(int)+minimum
        for i in np.argsort(-(exact-np.floor(exact)))[:total-int(counts.sum())]:
            counts[i] += 1
        return counts

    wash_colors = cv2.GaussianBlur(ref, (0,0), 13.)
    blocked_colors = cv2.GaussianBlur(ref, (0,0), 5.0)

    def underpaint():
        # Cover the entire canvas with a muted, broad color/value wash first.
        # This is deposited pigment, not an opacity preview of the reference.
        mask = np.ones((H,W),dtype=bool)
        earth = np.array([205.,181.,172.], dtype=np.float32)
        for y in range(0,H,12):
            xs=list(range(0,W,15))
            if (y//12)%2: xs.reverse()
            for x in xs:
                color=wash_colors[y,x]*.72+earth*.28
                stamping(x+.5,y+.5,(rng.random()-.5)*.45,14.8,22.,color,.77,mask)
        snapshot()

    def block_in(reg, nframes):
        mask,_,_,_,color,box = reg
        pts = points_for(mask,box,5,5)
        k=1
        for j,(x,y) in enumerate(pts):
            # Lay in local midtones without reducing them to hard, flat shapes.
            # The wash already carries the values/colors of unfinished regions.
            local = color*.36 + blocked_colors[y,x]*.64
            stamping(x+.5,y+.5,(rng.random()-.5)*.32,6.6,11.,
                     local,.79,mask)
            while k<=nframes and (j+1)*nframes>=k*len(pts):
                snapshot()
                k+=1

    shade = cv2.GaussianBlur(ref,(0,0),2.8)
    mid = cv2.GaussianBlur(ref,(0,0),.95)
    def gradients(colors):
        gray = cv2.cvtColor(colors,cv2.COLOR_RGB2GRAY)
        return (cv2.Sobel(gray,cv2.CV_32F,1,0,ksize=3)/4,
                cv2.Sobel(gray,cv2.CV_32F,0,1,ksize=3)/4)
    passes = [(shade, gradients(shade), 4.8,5,.92),
              (mid, gradients(mid),2.1,2,.94),
              (ref, gradients(ref),.85,1,.99)]

    def detail(reg, nframes, stage_ids):
        mask,_,_,_,_,box = reg
        tasks = []
        # Advance the whole painting from large value shapes to smaller strokes
        # in rounds, keeping adjacent strokes local and avoiding blank regions.
        for stage in stage_ids:
            colors,(gx,gy),radius,spacing,opacity=passes[stage]
            pts=points_for(mask,box,spacing)
            if not pts: continue
            for j,(x,y) in enumerate(pts):
                tasks.append((stage,colors,gx,gy,radius,opacity,x,y,
                              (1./len(pts))*(.36,.40,.24)[stage]))
        length=sum(t[-1] for t in tasks)
        progress=0.
        k=1
        for stage,colors,gx,gy,radius,opacity,x,y,weight in tasks:
            vx,vy=float(gx[y,x]),float(gy[y,x])
            angle=math.atan2(vx,-vy) if math.hypot(vx,vy)>3 else 0.
            angle+=(rng.random()-.5)*.2
            rad=radius*(.9+rng.random()*.2)
            stamping(x+.5,y+.5,angle,rad,radius*(1.5 if stage<2 else .75),
                     colors[y,x],opacity,mask)
            progress+=weight
            while k<=nframes and progress>=k*length/nframes-1e-10:
                snapshot()
                k+=1
        while k<=nframes:
            snapshot()
            k+=1

    snapshot()
    underpaint()
    base_frames=13
    for region,n in zip(regions,allot(base_frames,1)):
        block_in(region,int(n))
    # Every area receives its midtones/shadows before any final accents.
    # A second pass adds smaller forms globally, and a third resolves details.
    for stage_ids,total in [((0,),12),((1,),13),((2,),14)]:
        for region,n in zip(regions,allot(total,1)):
            detail(region,int(n),stage_ids)
    assert len(frames)==N_FRAMES
    assert len({f.tobytes() for f in frames})>=2
    return frames,serial,len(regions),base_frames

def jpeg64(im, quality: int) -> str:
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True, subsampling=2)
    return base64.b64encode(buf.getvalue()).decode("ascii")

def render_art(source) -> tuple[str,dict]:
    from PIL import Image
    region_list = segment_regions(source)
    ink, line_regions = trace_lines(source, region_list)
    frames, strokes, regions, base_frames = paint_frames(source, region_list)
    atlas = Image.new("RGB", (COLS*W, math.ceil(len(frames)/COLS)*H))
    for i, frame in enumerate(frames):
        atlas.paste(frame, (i%COLS*W, i//COLS*H))
    final = jpeg64(frames[-1], 92)
    # Keep the complete README SVG below the browser/GitHub size budget,
    # regardless of the new image's complexity. Final still is higher quality.
    budget = max(180_000, 465_000-len(final)-sum(map(len,ink)))
    data = ""
    for q in (64,56,48,40,34,28,22,16):
        data = jpeg64(atlas, q)
        if len(data) <= budget:
            break
    if len(data) > budget:
        # Reduce only intermediate spatial sampling, retaining 54 true frames.
        small_w, small_h = 324, 135
        atlas = Image.new("RGB", (COLS*small_w, math.ceil(len(frames)/COLS)*small_h))
        for i, frame in enumerate(frames):
            atlas.paste(frame.resize((small_w,small_h), Image.Resampling.LANCZOS),
                        (i%COLS*small_w, i//COLS*small_h))
        data = jpeg64(atlas, 28)
    if len(data) > budget:
        raise RuntimeError("Artwork is too complex for the embedded SVG budget")
    xv = ";".join(str(-W*(i%COLS)) for i in range(N_FRAMES))
    yv = ";".join(str(-H*(i//COLS)) for i in range(N_FRAMES))
    css = ('<style>.navi-paint-pencil{animation:navi-pencil-fade 9.00s linear both}'
           '@keyframes navi-pencil-fade{0%,35%{opacity:.95}54%{opacity:.65}78%{opacity:.16}100%{opacity:0}}'
           '@media(prefers-reduced-motion:reduce){.navi-paint-atlas,.navi-paint-pencil{display:none!important}'
           '.navi-paint-final{visibility:visible!important}}</style>')
    result = (css+'<defs><clipPath id="navi-painted-panel"><rect x="447" y="13" width="434" height="176"/>'
              '</clipPath></defs><g clip-path="url(#navi-painted-panel)">'
              '<svg x="447" y="13" width="434" height="176" viewBox="0 0 432 180" preserveAspectRatio="xMidYMid slice">'
              '<rect width="432" height="180" fill="#f3ece0"/>'
              f'<image class="navi-paint-atlas" width="{COLS*W}" height="{math.ceil(N_FRAMES/COLS)*H}" x="0" y="0" '
              f'preserveAspectRatio="none" href="data:image/jpeg;base64,{data}">'
              f'<animate attributeName="x" values="{xv}" calcMode="discrete" begin="3.15s" dur="5.85s" fill="freeze"/>'
              f'<animate attributeName="y" values="{yv}" calcMode="discrete" begin="3.15s" dur="5.85s" fill="freeze"/></image>'
              f'<image class="navi-paint-final" x="0" y="0" width="432" height="180" visibility="hidden" href="data:image/jpeg;base64,{final}">'
              '<set attributeName="visibility" to="visible" begin="9.00s" fill="freeze"/></image>'
              '<g fill="none" stroke="#5d586b" stroke-linecap="round" stroke-linejoin="round" class="navi-paint-pencil">'
              + "".join(ink) + '</g></svg></g>')
    return result, {"painted_frames": len(frames), "pigment_strokes": strokes, "line_paths": len(ink),
                    "line_regions": line_regions, "line_strokes_nonoverlapping": True, "paint_regions": regions, "base_color_frames": base_frames, "underpaint_frames": 1, "refinement_rounds": 3, "complete_at_seconds": 9.0, "line_stage_seconds": 3.15, "paint_stage_seconds": 5.85,
                    "artwork_svg_bytes": len(result.encode())}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.check_only:
        print("true" if changed() else "false")
        return
    if not (changed() or args.force):
        print("Artwork unchanged.")
        return
    art, stats = render_art(load_source())
    import xml.etree.ElementTree as ET
    for p in BASES:
        s = p.read_text(encoding="utf-8")
        assert s.count(START) == 1 and s.count(END) == 1, f"Invalid artwork markers: {p.name}"
        a, b = s.index(START)+len(START), s.index(END)
        new = s[:a]+art+s[b:]
        ET.fromstring(new)
        p.write_text(new, encoding="utf-8")
    manifest = {**fingerprint(), **stats}
    MANIFEST.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(manifest))

if __name__ == "__main__":
    main()
