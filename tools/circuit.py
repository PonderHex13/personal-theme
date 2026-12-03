#!/usr/bin/env python3
"""Generate templates/web/circuit.svg: a seamless, tileable circuit-board pattern.

Traces run on a grid with 45-degree turns, in single lines and parallel buses,
out of chips and small components, ending in pads and vias. The tile wraps
around (a torus), so edges line up when repeated.

Usage: tools/circuit.py [seed]   (then ./build.py)
"""
import random
import sys
from pathlib import Path

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7
R = random.Random(SEED)
N, C = 56, 14            # grid cells per side, cell size in px
W = N * C                # tile size
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

occ = set()              # occupied cells (wrapped)
diag = set()             # diagonal edges used, to stop X-crossings
traces, pads, vias, shapes = [], [], [], []


def wrap(p):
    return (p[0] % N, p[1] % N)


def free(a, b, taken):
    """Can a trace step from a to b?"""
    wb = wrap(b)
    if wb in occ or wb in taken:
        return False
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx and dy:  # diagonal: the crossing diagonal must not exist
        cross = frozenset((wrap((a[0] + dx, a[1])), wrap((a[0], a[1] + dy))))
        if cross in diag:
            return False
    return True


def commit(path):
    for a, b in zip(path, path[1:]):
        occ.add(wrap(b))
        dx, dy = b[0] - a[0], b[1] - a[1]
        if dx and dy:
            diag.add(frozenset((wrap(a), wrap(b))))
    occ.add(wrap(path[0]))


def px(p):
    return (p[0] * C + C / 2, p[1] * C + C / 2)


def run(starts, d0, max_len, wiggle=True, max_dev=1):
    """Walk one or more parallel lanes together; returns their paths."""
    lanes = [[s] for s in starts]
    if any(wrap(s) in occ for s in starts):
        return None
    d, since_turn = d0, 0
    for _ in range(max_len):
        if wiggle and since_turn > 2 and R.random() < 0.18:
            nd = d + R.choice((-1, 1))
            if abs(((nd - d0 + 4) % 8) - 4) <= max_dev:
                d, since_turn = nd % 8, 0
        dx, dy = DIRS[d]
        nxt = [(l[-1][0] + dx, l[-1][1] + dy) for l in lanes]
        taken = set()
        ok = True
        for l, n in zip(lanes, nxt):
            if not free(l[-1], n, taken):
                ok = False
                break
            taken.add(wrap(n))
        if not ok:
            break
        for l, n in zip(lanes, nxt):
            l.append(n)
        since_turn += 1
    if len(lanes[0]) < 4:
        return None
    for l in lanes:
        commit(l)
    return lanes


def finish(lanes):
    for l in lanes:
        traces.append(l)
        end = px(l[-1])
        (vias if R.random() < 0.35 else pads).append(end)


def chip(x0, y0, w, h, label):
    """A chip body with pins; launches buses out of its sides."""
    cells = {(x, y) for x in range(x0 - 1, x0 + w + 1) for y in range(y0 - 1, y0 + h + 1)}
    if any(wrap(c) in occ for c in cells):
        return
    occ.update(wrap(c) for c in cells)  # body + pin ring; pins are freed when routed
    shapes.append(("chip", x0 * C + 2, y0 * C + 2, w * C - 4, h * C - 4, label))
    sides = [  # (pin cells, outward direction index)
        ([(x0 + i, y0 - 1) for i in range(w)], 6),
        ([(x0 + i, y0 + h) for i in range(w)], 2),
        ([(x0 - 1, y0 + i) for i in range(h)], 4),
        ([(x0 + w, y0 + i) for i in range(h)], 0),
    ]
    for pins, d in sides:
        for p in pins:
            shapes.append(("pin", *px(p), d))
        i = 0
        while i < len(pins):
            k = R.choice((1, 2, 3, 4))
            group = pins[i:i + k]
            if R.random() < 0.8:
                # free the pin cells for the walk, then route outward
                for p in group:
                    occ.discard(wrap(p))
                lanes = run(group, d, R.randint(6, 26))
                if lanes:
                    finish(lanes)
                else:
                    for p in group:
                        occ.add(wrap(p))
            i += k


def component(x, y, horizontal):
    """A two-pad part (resistor/capacitor) with a trace from each pad."""
    a, b = ((x, y), (x + 3, y)) if horizontal else ((x, y), (x, y + 3))
    body = [a, b] + ([(x + 1, y), (x + 2, y)] if horizontal else [(x, y + 1), (x, y + 2)])
    if any(wrap(c) in occ for c in body):
        return
    for c in body:
        occ.add(wrap(c))
    shapes.append(("part", *px(a), *px(b)))
    for p, d in ((a, 4 if horizontal else 6), (b, 0 if horizontal else 2)):
        occ.discard(wrap(p))
        lanes = run([p], d, R.randint(4, 14), max_dev=2)
        if lanes:
            traces.append(lanes[0])
            pads.append(px(lanes[0][-1]))
        occ.add(wrap(p))


# Chips first so they get space, then parts, then filler buses and traces.
for (w, h), label in [((7, 7), "U1"), ((3, 8), "U2"), ((5, 3), "U3"), ((4, 4), "U4"), ((6, 4), "U5"), ((3, 3), "U6")]:
    for _ in range(40):
        before = len(shapes)
        chip(R.randint(2, N - w - 3), R.randint(2, N - h - 3), w, h, label)
        if len(shapes) != before:
            break
for _ in range(18):
    component(R.randrange(N), R.randrange(N), R.random() < 0.5)
for _ in range(800):
    d = R.randrange(0, 8, 2)  # buses start orthogonal
    x, y = R.randrange(N), R.randrange(N)
    k = R.choice((1, 1, 1, 2, 3, 4, 5))
    ox, oy = DIRS[(d + 2) % 8]
    lanes = run([(x + ox * i, y + oy * i) for i in range(k)], d, R.randint(5, 30),
                max_dev=1 if k > 1 else 3)
    if lanes:
        finish(lanes)

# ---- render ----
f = lambda v: f"{v:g}"
out = []
for t in traces:
    pts = [px(p) for p in t]
    out.append("<path d='M" + " L".join(f"{f(a)} {f(b)}" for a, b in pts) + "'/>")
body = "".join(out)

shape_svg = []
for s in shapes:
    if s[0] == "chip":
        _, x, y, w, h, label = s
        shape_svg.append(f"<rect x='{f(x)}' y='{f(y)}' width='{f(w)}' height='{f(h)}'/>"
                         f"<circle cx='{f(x + 6)}' cy='{f(y + 6)}' r='2'/>")
        shape_svg.append(f"<text x='{f(x + w / 2)}' y='{f(y + h / 2 + 3)}'>{label}</text>")
    elif s[0] == "pin":
        _, cx, cy, d = s
        if d in (0, 4):
            shape_svg.append(f"<rect x='{f(cx - 4)}' y='{f(cy - 2)}' width='8' height='4'/>")
        else:
            shape_svg.append(f"<rect x='{f(cx - 2)}' y='{f(cy - 4)}' width='4' height='8'/>")
    elif s[0] == "part":
        _, ax, ay, bx, by = s
        x, y = min(ax, bx), min(ay, by)
        w, h = (abs(bx - ax), 7) if ay == by else (7, abs(by - ay))
        if ay == by:
            shape_svg.append(f"<rect x='{f(x + 6)}' y='{f(y - 3.5)}' width='{f(w - 12)}' height='7' rx='1'/>")
        else:
            shape_svg.append(f"<rect x='{f(x - 3.5)}' y='{f(y + 6)}' width='7' height='{f(h - 12)}' rx='1'/>")
        pads.extend([(ax, ay), (bx, by)])

tile = (
    f"<g fill='none' stroke='$accent' stroke-width='1.4' stroke-linejoin='round' stroke-opacity='.24'>{body}</g>"
    f"<g fill='$bg' stroke='$accent' stroke-width='1.3' stroke-opacity='.36' font-family='monospace' font-size='9' text-anchor='middle'>"
    + "".join(shape_svg).replace("<text", "<text stroke='none' fill='$accent' fill-opacity='.35'")
    + "</g>"
    f"<g fill='$bg' stroke='$accent' stroke-width='1.3' stroke-opacity='.4'>"
    + "".join(f"<circle cx='{f(x)}' cy='{f(y)}' r='3.2'/>" for x, y in pads)
    + "</g>"
    f"<g fill='$accent' fill-opacity='.32'>"
    + "".join(f"<circle cx='{f(x)}' cy='{f(y)}' r='2.2'/>" for x, y in vias)
    + "</g>"
)
uses = "".join(f"<use href='#t' x='{dx}' y='{dy}'/>"
               for dx in (-W, 0, W) for dy in (-W, 0, W) if dx or dy)
svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{W}' viewBox='0 0 {W} {W}'>"
       f"<g id='t'>{tile}</g>{uses}</svg>\n")
dest = Path(__file__).resolve().parent.parent / "templates/web/circuit.svg"
dest.write_text(svg)
print(f"wrote {dest.name}: {len(traces)} traces, {len(pads)} pads, {len(vias)} vias, seed {SEED}")
