#!/usr/bin/env python3
"""Generate the FORGE blueprint drawings: isometric wireframes of a graphics card,
a water-cooled PC and a circuit board, for the blueprint band on forge/web/index.html.

Each drawing is written to forge/web/blueprint/<name>.svg and inlined into index.html
between the <!-- blueprint:start --> and <!-- blueprint:end --> markers, so the page's
CSS variables (--bp-ink, --bp-ink2, --bp-label, --bp-bg) colour it. Standalone, the
SVGs fall back to steel blue on graphite.

Coordinates are mm in 3D: x along the object, y up, z across; faces x = 0, z = 0 and
the top face the viewer.
Usage: tools/blueprint.py
"""
import math
from pathlib import Path

COS, SIN = math.cos(math.radians(30)), math.sin(math.radians(30))
LAYERS = ("body", "parts", "fans", "fine", "tube", "fit", "dim", "label")


class Drawing:
    def __init__(self, scale=1.0, font=16):
        self.S = scale
        self.font = font
        self.L = {k: [] for k in LAYERS}
        self.pts = []

    # ---- projection ----
    def iso(self, x, y, z):
        return ((z - x) * COS * self.S, (-(x + z) * SIN - y) * self.S)

    # ---- primitives (screen space) ----
    def path(self, layer, pts, close=False, extra=""):
        self.pts.extend(pts)
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
        self.L[layer].append(f"<path d='{d}'{extra}/>")

    # ---- 3D ----
    def p3(self, layer, pts3, close=False, extra=""):
        self.path(layer, [self.iso(*p) for p in pts3], close, extra)

    def box3(self, layer, x0, y0, z0, x1, y1, z1, extra=""):
        c = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0)
        for a in range(3):
            for i in (0, 1):
                for j in (0, 1):
                    p, q = [0, 0, 0], [0, 0, 0]
                    o = [b for b in range(3) if b != a]
                    p[o[0]] = q[o[0]] = i
                    p[o[1]] = q[o[1]] = j
                    q[a] = 1
                    self.p3(layer, [c(*p), c(*q)], extra=extra)

    def circle3(self, layer, c, r, u=(1, 0, 0), v=(0, 0, 1), n=48, extra=""):
        pts = [tuple(c[k] + r * (math.cos(t) * u[k] + math.sin(t) * v[k]) for k in range(3))
               for t in (2 * math.pi * i / n for i in range(n))]
        self.p3(layer, pts, close=True, extra=extra)

    def cyl3(self, layer, cx, cz, y0, y1, r, extra=""):
        self.circle3(layer, (cx, y0, cz), r, extra=extra)
        self.circle3(layer, (cx, y1, cz), r, extra=extra)
        k = r / math.sqrt(2)
        for dx, dz in ((k, -k), (-k, k)):
            self.p3(layer, [(cx + dx, y0, cz + dz), (cx + dx, y1, cz + dz)], extra=extra)

    def fan3(self, c, r, u=(1, 0, 0), v=(0, 0, 1), blades=9):
        self.circle3("fans", c, r + 3, u, v)
        self.circle3("fans", c, r, u, v, extra=" stroke-opacity='.6'")
        self.circle3("fans", c, r * 0.3, u, v, 28)
        self.circle3("fine", c, r * 0.12, u, v, 16)
        for b in range(blades):
            a0 = 2 * math.pi * b / blades
            pts = []
            for i in range(10):
                f = i / 9
                rr = r * (0.3 + 0.66 * f)
                a = a0 + 0.75 * f
                pts.append(tuple(c[k] + rr * (math.cos(a) * u[k] + math.sin(a) * v[k]) for k in range(3)))
            self.p3("fans", pts)

    def tube(self, pts, rad=7):
        """Hollow hard-line tube through screen points, with rounded bends and end fittings."""
        self.pts.extend(pts)
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(1, len(pts) - 1):
            (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
            l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
            r1, r2 = min(rad, l1 / 2), min(rad, l2 / 2)
            p1 = (bx - (bx - ax) / l1 * r1, by - (by - ay) / l1 * r1)
            p2 = (bx + (cx - bx) / l2 * r2, by + (cy - by) / l2 * r2)
            d += f" L{p1[0]:.1f} {p1[1]:.1f} Q{bx:.1f} {by:.1f} {p2[0]:.1f} {p2[1]:.1f}"
        d += f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
        self.L["tube"].append(d)
        for e in (pts[0], pts[-1]):
            self.L["fit"].append(f"<circle cx='{e[0]:.1f}' cy='{e[1]:.1f}' r='3.6'/>")

    # ---- annotation (screen space) ----
    def label(self, at, text, dx, dy):
        x, y = at
        tx, ty = x + dx, y + dy
        right = dx > 0
        self.pts += [(x, y), (tx + (len(text) * self.font * 0.62 + 16) * (1 if right else -1), ty - 10), (tx, ty + 10)]
        self.L["label"].append(
            f"<circle cx='{x:.1f}' cy='{y:.1f}' r='2'/>"
            f"<path d='M{x:.1f} {y:.1f} L{tx:.1f} {ty:.1f} L{tx + (12 if right else -12):.1f} {ty:.1f}'/>"
            f"<text x='{tx + (16 if right else -16):.1f}' y='{ty + self.font * 0.3:.1f}' text-anchor='{'start' if right else 'end'}'>{text}</text>")

    def dim(self, a, b, off, text):
        """Linear dimension between screen points a and b, offset perpendicular by off px."""
        (ax, ay), (bx, by) = a, b
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L, (bx - ax) / L
        A = (ax + nx * off, ay + ny * off)
        B = (bx + nx * off, by + ny * off)
        s = 1 if off > 0 else -1
        for p, q in ((a, A), (b, B)):  # extension lines
            self.path("dim", [(p[0] + nx * 6 * s, p[1] + ny * 6 * s), (q[0] + nx * 8 * s, q[1] + ny * 8 * s)])
        self.path("dim", [A, B])
        ux, uy = (bx - ax) / L, (by - ay) / L
        for p in (A, B):  # architectural ticks
            self.path("dim", [(p[0] - (ux + nx) * 5, p[1] - (uy + ny) * 5), (p[0] + (ux + nx) * 5, p[1] + (uy + ny) * 5)])
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90 or ang < -90:
            ang += 180
        tx, ty = mx + nx * 12 * s, my + ny * 12 * s
        self.pts.append((tx, ty))
        self.L["dim"].append(f"<text x='{tx:.1f}' y='{ty:.1f}' text-anchor='middle' dominant-baseline='middle' "
                             f"transform='rotate({ang:.1f} {tx:.1f} {ty:.1f})'>{text}</text>")

    # ---- output ----
    def svg(self, aria, pad=28):
        xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
        vx, vy = min(xs) - pad, min(ys) - pad
        vw, vh = max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad
        j = "".join
        L = self.L
        tube = ""
        if L["tube"]:
            d = " ".join(L["tube"])
            tube = f"<path class='t1' d='{d}'/><path class='t2' d='{d}'/><g class='ft'>{j(L['fit'])}</g>"
        return f"""<svg class='bp-drawing' preserveAspectRatio='xMidYMid meet' xmlns='http://www.w3.org/2000/svg' viewBox='{vx:.0f} {vy:.0f} {vw:.0f} {vh:.0f}' role='img' aria-label='{aria}' font-family='monospace' font-size='{self.font}'>
<style>
.bp-drawing{{--i:var(--bp-ink,#5596B5);--i2:var(--bp-ink2,#808B93);--l:var(--bp-label,#808B93);--b:var(--bp-bg,#0C0E10)}}
.bp-drawing .k{{fill:none;stroke:var(--i);stroke-linecap:round;stroke-linejoin:round}}
.bp-drawing .d{{stroke:var(--i2)}}
.bp-drawing .t1{{stroke-width:6}}
.bp-drawing .t2{{stroke:var(--b);stroke-width:3}}
.bp-drawing .ft{{fill:var(--b);stroke-width:1.4}}
.bp-drawing .lb{{stroke:var(--l);stroke-opacity:.7}}
.bp-drawing .lb circle{{fill:var(--l)}}
.bp-drawing text{{fill:var(--l);stroke:var(--b);stroke-width:6px;stroke-opacity:1;paint-order:stroke;letter-spacing:.08em}}
</style>
<g class='k'>
<g stroke-width='1.4'>{j(L['body'])}</g>
<g stroke-width='1' stroke-opacity='.8'>{j(L['parts'])}</g>
<g stroke-width='.9' stroke-opacity='.6'>{j(L['fans'])}</g>
<g stroke-width='.8' stroke-opacity='.45'>{j(L['fine'])}</g>
{tube}
<g class='d' stroke-width='1'>{j(L['dim'])}</g>
<g class='lb' stroke-width='.9'>{j(L['label'])}</g>
</g>
</svg>
"""


# =====================================================================
# drawings
# =====================================================================
def gpu():
    d = Drawing(1.25)
    L, W, TOP = 300, 120, 46
    d.box3("body", 0, 0, 0, L, 1.6, W)
    d.box3("fine", 2, -3, 2, L - 2, 0, W - 2, extra=" stroke-dasharray='2 4'")
    fx0, fx1 = 42, 132
    d.p3("body", [(fx0, 0, 0), (fx0, -9, 0), (fx1, -9, 0), (fx1, 0, 0)])
    for i in range(int((fx1 - fx0) / 3.2)):
        x = fx0 + 2 + i * 3.2
        if abs(x - 63) >= 2.5:
            d.p3("fine", [(x, -1.5, 0), (x, -7.5, 0)])
    d.box3("body", 6, 4, 4, L - 4, TOP, W - 2)
    for i in range(46):
        x = 12 + i * 6.2
        d.p3("fine", [(x, 6, 4), (x, TOP - 10, 4)])
    d.p3("parts", [(6, TOP - 8, 4), (L - 4, TOP - 8, 4)])
    for x in (56, 150, 244):
        d.fan3((x, TOP, W / 2 + 1), 40)
    d.box3("parts", 196, TOP, W - 18, 222, TOP + 7, W - 6)
    for i in range(6):
        x = 199 + i * 3.6
        d.p3("fine", [(x, TOP + 7, W - 15), (x, TOP + 7, W - 9)])
    d.p3("body", [(0, -2, -12), (0, 40, -12), (0, 40, W + 6), (0, -2, W + 6)], close=True)
    d.p3("body", [(0, 40, W + 6), (-10, 40, W + 6), (-10, 40, W - 6)])
    for z0, w in ((8, 18), (32, 18), (56, 18), (80, 15)):
        d.p3("parts", [(0, 8, z0), (0, 16, z0), (0, 16, z0 + w), (0, 10, z0 + w), (0, 8, z0 + w - 2)], close=True)
    for i in range(7):
        z = 8 + i * 15
        d.p3("fine", [(0, 24, z), (0, 35, z)], extra=" stroke-width='3' stroke-opacity='.35'")
    d.label(d.iso(150, TOP, W / 2 + 1), "AXIAL FAN 3x", 150, -110)
    d.label(d.iso(209, TOP + 7, W - 12), "12V-2x6", 120, -60)
    d.label(d.iso(0, 12, 44), "DP 1.4 / HDMI 2.1", 70, 75)
    d.label(d.iso(95, -6, 0), "PCIe x16", -70, 95)
    d.label(d.iso(L - 60, 20, 4), "FIN STACK", 110, 60)
    d.dim(d.iso(L, -9, 0), d.iso(0, -9, -12), 40, "300 MM")
    return d.svg("Isometric wireframe of a triple-fan graphics card")


def pc():
    d = Drawing(0.85, font=24)
    L, H, D = 460, 470, 230
    d.box3("body", 0, 0, 0, L, H, D)
    for fx in (25, L - 25):
        for fz in (20, D - 20):
            d.box3("body", fx - 14, -10, fz - 8, fx + 14, 0, fz + 8)
    d.p3("body", [(0, 14, 14), (0, H - 14, 14), (L, H - 14, 14), (L, 14, 14)], close=True, extra=" stroke-dasharray='2 4'")
    for i in range(8):
        y = 150 + i * 36
        d.p3("body", [(0, y, 40), (0, y, D - 40)], extra=" stroke-opacity='.5'")
    d.circle3("body", (0, H - 40, D / 2), 8, (0, 1, 0), (0, 0, 1), 20)
    d.box3("parts", 0, 0, 0, L, 110, D)
    d.p3("parts", [(130, 160, D - 12), (L - 25, 160, D - 12), (L - 25, H - 25, D - 12), (130, H - 25, D - 12)], close=True)
    for i in range(6):
        y = 175 + i * 10
        d.p3("fine", [(140, y, D - 12), (200 + i * 6, y, D - 12), (215 + i * 6, y + 15, D - 12)])
    for i in range(4):
        x = 330 + i * 11
        d.box3("parts", x, 320, D - 40, x + 5, H - 45, D - 12)
    d.box3("parts", 220, 320, D - 36, 290, 395, D - 12)
    d.circle3("parts", (255, 357, D - 36), 22, (1, 0, 0), (0, 1, 0), 32)
    d.box3("parts", 140, 225, 70, 410, 262, D - 12)
    d.box3("parts", L - 22, 330, 60, L, 440, D - 50)
    d.fan3((L - 8, 330, 110), 48, (0, 1, 0), (0, 0, 1), 7)
    d.box3("parts", 50, H - 40, 25, L - 20, H - 14, 175)
    for i in range(18):
        x = 70 + i * 20
        d.p3("fine", [(x, H - 14, 30), (x, H - 14, 170)])
    for i in range(3):
        d.fan3((105 + i * 125, H - 46, 100), 56, (1, 0, 0), (0, 0, 1), 7)
    d.cyl3("parts", 75, 70, 110, 135, 30)
    d.cyl3("parts", 75, 70, 135, 340, 26)
    T = lambda pts: d.tube([d.iso(*p) for p in pts])
    T([(98, 122, 70), (120, 122, 70), (120, 244, 70), (140, 244, 70)])
    T([(160, 262, 95), (160, 300, 95), (240, 300, 95), (240, 357, 95), (240, 357, D - 36)])
    T([(272, 357, D - 36), (272, 357, 150), (272, 410, 150), (440, 410, 150), (440, H - 40, 150)])
    T([(440, H - 40, 45), (440, 395, 45), (75, 395, 45), (75, 340, 45)])
    d.label(d.iso(L - 20, H - 25, 175), "RAD 360", 50, -40)
    d.label(d.iso(255, 380, D - 36), "CPU", 90, -60)
    d.label(d.iso(300, 244, 70), "GPU", -190, 70)
    d.label(d.iso(75, 240, 70), "RES", 170, 10)
    d.label(d.iso(75, 122, 44), "PUMP", 170, 50)
    d.label(d.iso(L / 2, 70, 0), "PSU", -140, 60)
    d.dim(d.iso(L, -10, 0), d.iso(0, -10, 0), 30, "460 MM")
    return d.svg("Isometric wireframe of a water-cooled desktop PC")


# ---- circuit board layout, in board mm: u along, v across (v = 0 is the front edge) ----
BW, BH = 170, 110
SOC = (62, 34, 40, 40)
RAM = [(116, 22, 24, 18), (116, 70, 24, 18)]
USB = (126, BH - 7, 15, 10)


def board_traces():
    t = []
    sx, sy, sw, sh = SOC
    for i in range(8):                                   # SoC -> RAM, two buses
        y = sy + 4 + i * 2.2
        t.append([(sx + sw, y), (106 - i * 0.6, y), (112, 26 + i * 1.6 - 4), (116, 26 + i * 1.6 - 4)])
        y2 = sy + sh - 4 - i * 2.2
        t.append([(sx + sw, y2), (106 - i * 0.6, y2), (112, 84 - i * 1.6 + 4), (116, 84 - i * 1.6 + 4)])
    for i in range(4):                                   # SoC -> USB-C, 45-degree bus
        x, xt = sx + sw - 6 - i * 3, 138 - i * 3
        ya = 77 + i * 2.2
        yh = ya + 5
        t.append([(x, sy + sh), (x, ya), (x + 5, yh), (xt - 4, yh), (xt, yh + 4), (xt, BH - 7)])
    for i in range(10):                                  # SoC -> GPIO header
        x0, xt = sx + 4 + i * 3.4, 14 + i * 4.06
        yh = 26 - i * 1.4
        t.append([(x0, sy), (x0, yh + 3), (x0 - 3, yh), (xt + 3, yh), (xt, yh - 3), (xt, 9.5)])
    for i in range(5):                                   # SoC -> left side (VRM area)
        y = sy + 10 + i * 4
        t.append([(sx, y), (sx - 10 - i * 2, y), (sx - 16 - i * 2, y + 6)])
    return t


def gpio_pins():
    return [(14 + i * 4.06, 3.5 + r * 4) for i in range(20) for r in (0, 1)]


def board():
    d = Drawing(2.3)
    T = 1.6
    # board in x (length) / z (depth): board (u, v) -> (x = u, z = v)
    P = lambda u, v, y=T: (u, y, v)
    d.box3("body", 0, 0, 0, BW, T, BH)
    for u, v in ((5, 5), (BW - 5, 5), (5, BH - 5), (BW - 5, BH - 5)):
        d.circle3("parts", P(u, v), 2.6, n=20)
        d.circle3("fine", P(u, v), 4, n=24)
    for tr in board_traces():
        d.p3("fine", [P(u, v) for u, v in tr], extra=" stroke-opacity='.9'")
        d.circle3("fine", P(*tr[-1]), 0.8, n=10)
    sx, sy, sw, sh = SOC
    d.box3("body", sx, T, sy, sx + sw, T + 3, sy + sh)
    d.box3("parts", sx + 9, T + 3, sy + 9, sx + sw - 9, T + 4.2, sy + sh - 9)
    for x, y, w, h in RAM:
        d.box3("parts", x, T, y, x + w, T + 2, y + h)
    for i in range(6):                                    # VRM inductors
        u = 14 + i * 8
        d.box3("parts", u, T, 82, u + 6, T + 5, 88)
    for u, v in ((20, 60), (28, 60), (36, 60), (150, 50), (150, 60)):  # caps
        d.cyl3("parts", u, v, T, T + 6, 2.2)
    x, y, w, h = USB
    d.box3("body", x, T, y, x + w, T + 3.2, y + h)
    for u, v in gpio_pins():                              # header pins
        d.p3("fine", [P(u, v), P(u, v, T + 6)], extra=" stroke-opacity='.8'")
    d.box3("parts", 12, T, 1.5, 12 + 19 * 4.06 + 4, T + 2.5, 9.5)
    d.label(d.iso(*P(sx + sw / 2, sy + sh / 2, T + 4)), "SoC", -170, -90)
    d.label(d.iso(*P(128, 31, T + 2)), "LPDDR5", 120, -70)
    d.label(d.iso(*P(30, 85, T + 5)), "VRM", 60, 70)
    d.label(d.iso(*P(133, BH - 2, T + 3)), "USB-C", 100, 40)
    d.label(d.iso(*P(40, 5, T + 6)), "GPIO 2x20", 150, 90)
    d.dim(d.iso(BW, 0, 0), d.iso(0, 0, 0), 45, "170 MM")
    return d.svg("Isometric wireframe of a circuit board")


SLIDES = (("gpu", gpu, "Graphics card"), ("pc", pc, "Water-cooled PC"), ("board", board, "Circuit board"))


def main():
    root = Path(__file__).resolve().parent.parent / "forge/web"
    (root / "blueprint").mkdir(exist_ok=True)
    figs = []
    for i, (name, draw, caption) in enumerate(SLIDES, 1):
        svg = draw()
        (root / "blueprint" / f"{name}.svg").write_text(svg)
        figs.append(f"<figure class='bp-slide'>{svg}<figcaption><b>FIG. {i:02d}</b>{caption}</figcaption></figure>\n")
        print(f"wrote blueprint/{name}.svg")
    page = root / "index.html"
    html = page.read_text()
    start, end = "<!-- blueprint:start -->\n", "<!-- blueprint:end -->"
    a, b = html.index(start) + len(start), html.index(end)
    page.write_text(html[:a] + "".join(figs) + html[b:])
    print("updated index.html")


if __name__ == "__main__":
    main()
