#!/usr/bin/env python3
"""Generate templates/web/pc.svg: an isometric wireframe of a water-cooled desktop PC.

Coordinates are in mm-ish 3D units: x = front -> back, y = up, z = glass side -> back side.
The glass side panel (z = 0) and front (x = 0) face the viewer.
Usage: tools/pc.py   (then ./build.py)
"""
import math
from pathlib import Path

COS, SIN = math.cos(math.radians(30)), math.sin(math.radians(30))
S = 0.62  # scale


def P(x, y, z):
    return ((z - x) * COS * S, (-(x + z) * SIN - y) * S)


layers = {"case": [], "parts": [], "fans": [], "tube": [], "fit": [], "label": [], "dim": []}
allpts = []


def poly(layer, pts3, close=False, extra=""):
    pts = [P(*p) for p in pts3]
    allpts.extend(pts)
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
    layers[layer].append(f"<path d='{d}'{extra}/>")


def box(layer, x0, y0, z0, x1, y1, z1, extra=""):
    c = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0)
    for a in range(3):
        for i in (0, 1):
            for j in (0, 1):
                p, q = [0, 0, 0], [0, 0, 0]
                o = [b for b in range(3) if b != a]
                p[o[0]] = q[o[0]] = i
                p[o[1]] = q[o[1]] = j
                q[a] = 1
                poly(layer, [c(*p), c(*q)], extra=extra)


def circle(layer, c, r, u, v, n=48, extra=""):
    pts = [tuple(c[k] + r * (math.cos(t) * u[k] + math.sin(t) * v[k]) for k in range(3))
           for t in (2 * math.pi * i / n for i in range(n))]
    poly(layer, pts, close=True, extra=extra)


def fan(c, r, u, v):
    circle("fans", c, r, u, v)
    circle("fans", c, r * 0.28, u, v, 24)
    for b in range(7):
        a0 = 2 * math.pi * b / 7
        pts = []
        for i in range(9):
            f = i / 8
            rr = r * (0.28 + 0.62 * f)
            a = a0 + 0.9 * f
            pts.append(tuple(c[k] + rr * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
        poly("fans", pts)


def cylinder(layer, cx, cz, y0, y1, r):
    XZ = ((1, 0, 0), (0, 0, 1))
    circle(layer, (cx, y0, cz), r, *XZ)
    circle(layer, (cx, y1, cz), r, *XZ)
    k = r / math.sqrt(2)  # silhouette points in isometric view
    for dx, dz in ((k, -k), (-k, k)):
        poly(layer, [(cx + dx, y0, cz + dz), (cx + dx, y1, cz + dz)])


def tube(pts3, rad=7):
    """Hard-line tubing: projected polyline with rounded bends, drawn hollow."""
    pts = [P(*p) for p in pts3]
    allpts.extend(pts)
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        r1, r2 = min(rad, l1 / 2), min(rad, l2 / 2)
        p1 = (bx - (bx - ax) / l1 * r1, by - (by - ay) / l1 * r1)
        p2 = (bx + (cx - bx) / l2 * r2, by + (cy - by) / l2 * r2)
        d += f" L{p1[0]:.1f} {p1[1]:.1f} Q{bx:.1f} {by:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    d += f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    layers["tube"].append(d)
    for e in (pts[0], pts[-1]):
        layers["fit"].append(f"<circle cx='{e[0]:.1f}' cy='{e[1]:.1f}' r='3.6'/>")


def label(p3, text, dx, dy):
    x, y = P(*p3)
    tx, ty = x + dx, y + dy
    allpts.append((tx + (len(text) * 7 if dx > 0 else -len(text) * 7), ty))
    layers["label"].append(
        f"<circle cx='{x:.1f}' cy='{y:.1f}' r='2'/>"
        f"<path d='M{x:.1f} {y:.1f} L{tx:.1f} {ty:.1f} L{tx + (12 if dx > 0 else -12):.1f} {ty:.1f}'/>"
        f"<text x='{tx + (16 if dx > 0 else -16):.1f}' y='{ty + 4:.1f}' text-anchor='{'start' if dx > 0 else 'end'}'>{text}</text>")


# ---- case ----
L, H, D = 460, 470, 230
box("case", 0, 0, 0, L, H, D)
for fx in (25, L - 25):  # feet
    for fz in (20, D - 20):
        box("case", fx - 14, -10, fz - 8, fx + 14, 0, fz + 8)
poly("case", [(0, 14, 14), (0, H - 14, 14), (L, H - 14, 14), (L, 14, 14)], close=True,
     extra=" stroke-dasharray='2 4'")  # glass panel frame
poly("case", [(0, H - 14, 14), (0, H - 14, D - 14)])
for i in range(8):  # front mesh slots
    y = 150 + i * 36
    poly("case", [(0, y, 40), (0, y, D - 40)], extra=" stroke-opacity='.5'")
circle("case", (0, H - 40, D / 2), 8, (0, 1, 0), (0, 0, 1), 20)  # power button
circle("case", (0, H - 40, D / 2), 3, (0, 1, 0), (0, 0, 1), 12)
for i, w in enumerate((10, 10, 14)):  # front io
    z = D / 2 - 55 - i * 20
    poly("case", [(0, H - 46, z), (0, H - 34, z), (0, H - 34, z - w), (0, H - 46, z - w)], close=True)

# ---- inside ----
box("parts", 0, 0, 0, L, 110, D)  # PSU shroud
poly("parts", [(80, 110, 0), (80, 0, 0)], extra=" stroke-opacity='.4'")
poly("parts", [(130, 160, D - 12), (L - 25, 160, D - 12), (L - 25, H - 25, D - 12), (130, H - 25, D - 12)],
     close=True)  # motherboard
for i in range(6):  # motherboard traces, for fun
    y = 175 + i * 10
    poly("parts", [(140, y, D - 12), (200 + i * 6, y, D - 12), (215 + i * 6, y + 15, D - 12)],
         extra=" stroke-opacity='.45'")
for i in range(4):  # RAM
    x = 330 + i * 11
    box("parts", x, 320, D - 40, x + 5, H - 45, D - 12)
box("parts", 220, 320, D - 36, 290, 395, D - 12)  # CPU block
circle("parts", (255, 357, D - 36), 22, (1, 0, 0), (0, 1, 0), 32)
box("parts", 140, 225, 70, 410, 262, D - 12)  # GPU (water block)
for i in range(5):
    x = 170 + i * 45
    poly("parts", [(x, 262, 80), (x + 25, 262, 80)], extra=" stroke-opacity='.5'")
box("parts", L - 22, 330, 60, L, 440, D - 50)  # rear IO area
fan((L - 8, 330, 110), 48, (0, 1, 0), (0, 0, 1))  # rear exhaust

# radiator on top with 3 fans under it
box("parts", 50, H - 40, 25, L - 20, H - 14, 175)
for i in range(18):
    x = 70 + i * 20
    poly("parts", [(x, H - 14, 30), (x, H - 14, 170)], extra=" stroke-opacity='.35'")
for i in range(3):
    fan((105 + i * 125, H - 46, 100), 56, (1, 0, 0), (0, 0, 1))

# reservoir + pump combo on the shroud
cylinder("parts", 75, 70, 110, 135, 30)    # pump
cylinder("parts", 75, 70, 135, 340, 26)    # reservoir
circle("parts", (75, 300, 70), 26, (1, 0, 0), (0, 0, 1), 32, extra=" stroke-dasharray='3 3'")  # coolant level

# ---- hard-line loop: pump -> GPU -> CPU -> radiator -> reservoir ----
tube([(98, 122, 70), (120, 122, 70), (120, 244, 70), (140, 244, 70)])
tube([(160, 262, 95), (160, 300, 95), (240, 300, 95), (240, 357, 95), (240, 357, D - 36)])
tube([(272, 357, D - 36), (272, 357, 150), (272, 410, 150), (440, 410, 150), (440, H - 40, 150)])
tube([(440, H - 40, 45), (440, 395, 45), (100, 395, 45), (75, 395, 45), (75, 340, 45)])

# ---- labels ----
label((L - 20, H - 25, 175), "RAD 360", 40, -30)
label((255, 380, D - 36), "CPU", 70, -50)
label((300, 244, 70), "GPU", -150, 60)
label((75, 240, 70), "RES", 140, 10)
label((75, 122, 44), "PUMP", 150, 40)
label((L - 8, 330, 110), "EXHAUST", -70, -150)
label((L / 2, 70, 0), "PSU", -110, 50)

# dimension line under the front edge
a, b = (0, -30, 0), (L, -30, 0)
poly("dim", [(0, -12, 0), (0, -40, 0)])
poly("dim", [(L, -12, 0), (L, -40, 0)])
poly("dim", [a, b])
mx, my = P(L / 2, -30, 0)
layers["dim"].append(f"<text x='{mx - 40:.1f}' y='{my + 34:.1f}' text-anchor='middle'>460 MM</text>")

xs, ys = [p[0] for p in allpts], [p[1] for p in allpts]
pad = 24
vx, vy = min(xs) - pad, min(ys) - pad
vw, vh = max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad + 10

j = "".join
svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vx:.0f} {vy:.0f} {vw:.0f} {vh:.0f}' role='img' aria-label='Wireframe of a water-cooled desktop PC' font-family='monospace' font-size='12'>
<g fill='none' stroke='$accent' stroke-linecap='round' stroke-linejoin='round'>
<g stroke-width='1.4'>{j(layers['case'])}</g>
<g stroke-width='1' stroke-opacity='.75'>{j(layers['parts'])}</g>
<g stroke-width='.9' stroke-opacity='.55'>{j(layers['fans'])}</g>
<path d='{' '.join(layers['tube'])}' stroke='$accent_alt' stroke-width='6'/>
<path d='{' '.join(layers['tube'])}' stroke='$bg' stroke-width='3'/>
<g fill='$bg' stroke='$accent_alt' stroke-width='1.4'>{j(layers['fit'])}</g>
<g stroke='$muted' stroke-width='1'>{j(layers['dim'])}</g>
<g stroke='$fg' stroke-width='.9' stroke-opacity='.7'>{j(layers['label'])}</g>
</g>
<style>text{{fill:$fg;stroke:$bg;stroke-width:5px;stroke-opacity:1;paint-order:stroke;letter-spacing:.08em}}</style>
</svg>
"""
dest = Path(__file__).resolve().parent.parent / "templates/web/pc.svg"
dest.write_text(svg)
print(f"wrote {dest.name}: viewBox {vw:.0f}x{vh:.0f}")
