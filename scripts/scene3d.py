"""3D contribution city and fish tank cards.

Adapted from the github-profile-alive guide by @sudoengineer.ai (CC BY-NC 4.0,
github.com/Yadavbalbir/sudoengineer-resources): same idea, redrawn to match this profile (black and indigo, Inter and JetBrains Mono embedded), light enough to commit
daily, and with a static twin of every animation for prefers-reduced-motion.

Reads data/contributions.json through the build_cards module that calls build(B).
"""
import datetime as dt
import math
from collections import deque
from xml.sax.saxutils import escape

CW, CH = 1200, 720  # city card


def _grid(days):
    """(date, count) list -> cells (col, row, count, date); GitHub weeks start on Sunday."""
    first = days[0][0]
    start = first - dt.timedelta(days=first.isoweekday() % 7)
    cells = [((d - start).days // 7, d.isoweekday() % 7, v, d) for d, v in days]
    return cells, max(c for c, *_ in cells) + 1


def _streaks(days):
    seq = [v for _, v in days]
    best = run = 0
    for v in seq:
        run = run + 1 if v else 0
        best = max(best, run)
    i = len(seq) - 1
    if seq[i] == 0:  # today may not have started yet
        i -= 1
    cur = 0
    while i >= 0 and seq[i] > 0:
        cur += 1; i -= 1
    return best, cur


def build(B):
    days = [(dt.date.fromisoformat(d["date"]), d["count"]) for d in B.DATA["days"]]
    cells, n = _grid(days)
    return [city(B, days, cells, n), fish(B, days, cells, n)]


# ---------------------------------------------------------------------------------------------
def _tx(B, c, x, y, t, key, size, fill, anchor="start", inner="", extra=""):
    c.chars[key].update(t)
    fam, wt, _ = B.FONTS[key]
    return (f'<text x="{x}" y="{y}" font-family="{B.STACK[fam]}" font-weight="{wt}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(t)}{inner}</text>')


def city(B, days, cells, n):
    IND, HI, CY = B.INDIGO, B.INDIGO_HI, B.CYAN
    TEXT, T2, MUT = B.TEXT, B.TEXT2, B.MUTED
    st = B.DATA["stats"]
    best, cur = _streaks(days)
    total = sum(v for _, v in days)
    active = sum(1 for _, v in days if v)
    c = B.Card("city", CW, CH, "Animated 3D city of my GitHub contributions over the last 12 months, one building per day, "
               "with commits, pull requests, issues and my most used languages.", delay=0)
    c.frame(rx=10)
    M, S = [], []  # motion / still variants; the shared parts go to both

    def both(x): M.append(x); S.append(x)

    c.defs.append('<radialGradient id="sky" cx="30%" cy="22%" r="85%"><stop offset="0" stop-color="#14163a"/>'
                  '<stop offset=".6" stop-color="#05050f"/><stop offset="1" stop-color="#000"/></radialGradient>'
                  f'<radialGradient id="halo"><stop offset="0" stop-color="{HI}" stop-opacity=".55"/>'
                  f'<stop offset="1" stop-color="{HI}" stop-opacity="0"/></radialGradient>')
    both(f'<rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="10" fill="url(#sky)"/>')

    # stars: still ones in both, a few twinkling in the motion variant
    for i in range(46):
        sx, sy, r = (i * 211 + 37) % CW, (i * 97 + 11) % 330, .8 + (i % 3) * .45
        both(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fff" opacity=".28"/>')
        if i % 3 == 0:
            M.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fff"><animate attributeName="opacity" '
                     f'values=".1;.9;.1" dur="{2.5 + i % 6 * .7:.1f}s" begin="{i % 7 * .4:.1f}s" repeatCount="indefinite"/></circle>')

    wx, wy, dx, dy = 11.2, 6.5, -11.2, 6.5
    ox, oy, HMAX = 236, 292, 150
    mx = max(v for _, _, v, _ in cells) or 1
    P = lambda col, row, h=0.0: (ox + col * wx + row * dx, oy + col * wy + row * dy - h)
    pts = lambda ps, rel: " ".join(f"{round(a - rel[0])},{round(b - rel[1])}" for a, b in ps)
    order = sorted(cells, key=lambda e: (e[0] + e[1], e[0]))

    def faces(col, row, h, rel):
        A, Bq, C, D = P(col, row, h), P(col + 1, row, h), P(col + 1, row + 1, h), P(col, row + 1, h)
        b, cc, dd = P(col + 1, row), P(col + 1, row + 1), P(col, row + 1)
        return pts([A, Bq, C, D], rel), pts([Bq, C, cc, b], rel), pts([D, C, cc, dd], rel)

    def hue(col): return 238 - col / max(n - 1, 1) * 50  # indigo -> cyan, left to right

    # flat days first (they never cover anything), then buildings back to front
    empty_defs = False
    for col, row, v, d in order:
        if v:
            continue
        px, py = P(col, row)
        if not empty_defs:
            t, a, b = faces(col, row, 2.0, (px, py))
            c.defs.append(f'<g id="e"><polygon points="{t}" fill="currentColor"/>'
                          f'<polygon points="{a}" fill="currentColor"/><polygon points="{a}" fill="#000" fill-opacity=".25"/>'
                          f'<polygon points="{b}" fill="currentColor"/><polygon points="{b}" fill="#000" fill-opacity=".45"/></g>')
            empty_defs = True
        both(f'<use href="#e" x="{px:.0f}" y="{py:.0f}" color="hsl({hue(col):.0f},58%,24%)"/>')
    peak_xy = None
    peak_date = max(days, key=lambda e: e[1])[0]
    LOOP, RIP = 5.0, 5.2
    maxcnt = max(v for _, _, v, _ in cells)
    for col, row, v, d in order:
        if not v:
            continue
        h = 7 + (HMAX - 7) * (v / mx) ** .5
        lvl = 1 if v < 3 else 2 if v < 6 else 3 if v < 10 else 4
        rel = P(col, row)  # building origin: its back corner on the ground
        top, left, right = faces(col, row, h, rel)
        hh = hue(col); lt = 40 + 6 * lvl
        poly = (f'<polygon points="{top}" fill="hsl({hh:.0f},72%,{lt}%)"/>'
                f'<polygon points="{left}" fill="hsl({hh:.0f},72%,{lt - 13}%)"/>'
                f'<polygon points="{right}" fill="hsl({hh:.0f},72%,{lt - 24}%)"/>')
        tr = f'translate({rel[0]:.1f} {rel[1]:.1f})'
        beg = .5 + col * .035
        p = .03 + col / max(n - 1, 1) * .8
        kt = f"0;{p:.3f};{p + .07:.3f};{p + .14:.3f};1"
        M.append(f'<g transform="{tr}"><g transform="scale(1 0)"><animateTransform attributeName="transform" type="scale" '
                 f'values="1 0;1 1" begin="{beg:.2f}s" dur=".7s" fill="freeze"/>'
                 f'<g><animateTransform attributeName="transform" type="scale" values="1 1;1 1;1 1.16;1 1;1 1" keyTimes="{kt}" '
                 f'dur="{LOOP}s" begin="{RIP}s" repeatCount="indefinite"/>{poly}</g></g></g>')
        S.append(f'<g transform="{tr}">{poly}</g>')
        if d == peak_date:
            px, py = P(col + .5, row + .5, h)
            peak_xy = (px, py, beg, v, d)

    if peak_xy:
        px, py, beg, v, d = peak_xy
        label = f"busiest day · {d.day} {d:%b %Y}"
        wbox = 36 + B.tw(label, "m500", 16)
        left = px > 600
        lx = px - wbox - 30 if left else px + 30
        ly = py - 70
        halo = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{{r}}" fill="url(#halo)">{{a}}</circle>')
        inner = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{HI}"/>'
                 f'<path d="M{px:.1f} {py:.1f} L{lx + (wbox if left else 0):.1f} {ly + 28:.1f}" stroke="{HI}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                 f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{wbox:.0f}" height="56" rx="8" fill="#0a0a0a" stroke="{B.BORDER}"/>'
                 + _tx(B, c, f"{lx + 16:.1f}", f"{ly + 23:.1f}", label, "m500", 16, HI)
                 + _tx(B, c, f"{lx + 16:.1f}", f"{ly + 46:.1f}", f"{v} contributions", "i600", 18, TEXT))
        pulse = halo.format(r=26, a='<animate attributeName="r" values="18;34;18" dur="2s" repeatCount="indefinite"/>')
        M.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{beg + 1.4:.2f}s" dur=".5s" fill="freeze"/>{pulse}{inner}</g>')
        S.append(halo.format(r=26, a="") + inner)

    # headline: big number counts up, then the lines under it
    def countup(x, y, value, begin, key, size, fill, anchor="start"):
        steps = max(2, min(14, value + 1))
        frames = []
        for k in range(steps):
            v = round(value * (1 - (1 - k / (steps - 1)) ** 3))
            t = begin + k * .07
            nxt = f'<set attributeName="opacity" to="0" begin="{t + .07:.2f}s"/>' if k < steps - 1 else ""
            frames.append(_tx(B, c, x, y, f"{v:,}", key, size, fill, anchor, extra=' opacity="0"',
                              inner=f'<set attributeName="opacity" to="1" begin="{t:.2f}s"/>{nxt}'))
        return "".join(frames), _tx(B, c, x, y, f"{value:,}", key, size, fill, anchor)

    def appear(inner, begin, dy=10):
        return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>{inner}</g>')

    def pair(inner, begin, dy=10):
        M.append(appear(inner, begin, dy)); S.append(inner)

    both(_tx(B, c, 48, 66, "year in code", "m500", 20, HI))
    m, s = countup(48, 140, total, .4, "i800", 64, TEXT); M.append(m); S.append(s)
    pair(_tx(B, c, 48, 180, f"contributions in the last 12 months  ·  {active} active days", "i400", 22, T2), 1.2, 6)

    # six tiles
    tiles = [("commits", st["commits"], "12 months"), ("pull requests", st["prs"], "12 months"),
             ("issues", st["issues"], "12 months"), ("contributed to", st["contributed_to"], "repositories"),
             ("best streak", best, "days in a row"), ("current streak", cur, "days")]
    x0, y0, tw_, th, gap = 822, 64, 166, 104, 16
    for i, (label, val, sub) in enumerate(tiles):
        x, y = x0 + (i % 2) * (tw_ + gap), y0 + (i // 2) * (th + gap)
        b = 1.0 + i * .15
        inner = (f'<rect x="{x}" y="{y}" width="{tw_}" height="{th}" rx="10" fill="#0a0a0a" stroke="{B.BORDER}"/>'
                 + _tx(B, c, x + 18, y + 30, label, "i600", 17, T2)
                 + _tx(B, c, x + 18, y + 92, sub, "m500", 14, MUT))
        pair(inner, b, 8)
        m, s = countup(x + 18, y + 71, val, b + .3, "i800", 36, HI if i < 2 else TEXT)
        M.append(m); S.append(s)

    # languages
    langs = B.DATA["languages"]
    totb = sum(l["bytes"] for l in langs) or 1
    top = langs[:5]
    rest = totb - sum(l["bytes"] for l in top)
    short = {"Jupyter Notebook": "Jupyter"}
    parts = [(short.get(l["name"], l["name"]), l["bytes"], l["color"]) for l in top] + ([("Other", rest, "#52525b")] if rest > 0 else [])
    cx, cy, R = 902, 606, 54
    circ = 2 * math.pi * R
    pair(_tx(B, c, x0, cy - 92, "Most used languages", "i600", 20, TEXT)
         + _tx(B, c, x0 + 348, cy - 92, "by code size", "m500", 14, MUT, "end"), 2.0, 6)
    segM, segS, acc = [], [], 0.0
    for i, (nm, size, color) in enumerate(parts):
        ln = size / totb * circ
        b = 2.2 + i * .18
        segM.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{color}" stroke-width="18" stroke-dasharray="0 {circ:.1f}" '
                    f'stroke-dashoffset="{-acc:.1f}"><animate attributeName="stroke-dasharray" from="0 {circ:.1f}" '
                    f'to="{max(ln - 2, .5):.1f} {circ:.1f}" begin="{b:.2f}s" dur=".6s" fill="freeze"/></circle>')
        segS.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{color}" stroke-width="18" '
                    f'stroke-dasharray="{max(ln - 2, .5):.1f} {circ:.1f}" stroke-dashoffset="{-acc:.1f}"/>')
        acc += ln
        ly = cy - 60 + i * 28
        lab = (f'<circle cx="{x0 + 170}" cy="{ly - 6}" r="6" fill="{color}"/>'
               + _tx(B, c, x0 + 186, ly, nm, "i400", 18, TEXT)
               + _tx(B, c, x0 + 348, ly, f"{size / totb * 100:.1f}%", "m500", 16, T2, "end"))
        pair(lab, b, 4)
    M.append(f'<g transform="rotate(-90 {cx} {cy})"><g>{"".join(segM)}<animateTransform attributeName="transform" type="rotate" '
             f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="48s" begin="3.5s" repeatCount="indefinite"/></g></g>')
    S.append(f'<g transform="rotate(-90 {cx} {cy})">{"".join(segS)}</g>')
    both(_tx(B, c, cx, cy + 8, str(len(langs)), "i800", 22, TEXT, "middle") + _tx(B, c, cx, cy + 26, "languages", "m500", 12, T2, "middle"))

    both(_tx(B, c, 48, CH - 32, f"one building per day  ·  taller means more contributions  ·  updated {B.DATA['generated'][:10]}",
             "m500", 15, MUT))
    c.smil("".join(M), "".join(S))
    return c.render()


# ---------------------------------------------------------------------------------------------
def fish(B, days, cells, n):
    IND, HI = B.INDIGO, B.INDIGO_HI
    PITCH, SZ, GX, GY = 15, 12, 34, 70
    W = GX * 2 + n * PITCH - (PITCH - SZ)
    H = GY + 7 * PITCH - (PITCH - SZ) + 52
    total = sum(v for _, v in days)
    grid = {(col, row): v for col, row, v, _ in cells}
    empty = {k for k, v in grid.items() if v == 0}
    active = len(grid) - len(empty)
    c = B.Card("fish", W, H, "Fish tank on my contribution graph: a fish swims through the empty days and eats the food in them. "
               "Days with contributions stay.", delay=0)
    c.frame(rx=10)
    M, S = [], []

    def both(x): M.append(x); S.append(x)

    ctr = lambda col, row: (GX + col * PITCH + SZ / 2, GY + row * PITCH + SZ / 2)
    SPEED, SCALE = 68.0, 1.3

    def route(start):
        left = set(empty)
        cur = min(left, key=lambda e: math.dist(ctr(*e), start))
        out = [cur]; left.discard(cur)
        while left:
            seen, q, found = {cur: None}, deque([cur]), None
            while q:
                node = q.popleft()
                if node in left:
                    found = node; break
                a, b = node
                for nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if nb in empty and nb not in seen:
                        seen[nb] = node; q.append(nb)
            if found is None:
                found = min(left, key=lambda e: math.dist(ctr(*e), ctr(*cur))); hop = [found]
            else:
                hop, node = [], found
                while node != cur:
                    hop.append(node); node = seen[node]
                hop.reverse()
            for h in hop:
                out.append(h); left.discard(h)
            cur = found
        return out

    def smooth(points, rc=6.5):
        def qlen(a, b, c_):
            tot, prev = 0.0, a
            for i in range(1, 13):
                t = i / 12
                p = ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c_[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c_[1])
                tot += math.dist(prev, p); prev = p
            return tot
        d = [f"M{points[0][0]:.0f} {points[0][1]:.0f}"]
        at, pos, dist = [0.0], points[0], 0.0
        for i in range(1, len(points)):
            v = points[i]
            if i == len(points) - 1:
                dist += math.dist(pos, v); d.append(f"L{v[0]:.0f} {v[1]:.0f}"); at.append(dist); break
            a, b = points[i - 1], points[i + 1]
            lin, lout = math.dist(a, v), math.dist(v, b)
            if lin == 0 or lout == 0:
                at.append(dist); continue
            r = min(rc, lin / 2, lout / 2)
            p1 = (v[0] + (a[0] - v[0]) / lin * r, v[1] + (a[1] - v[1]) / lin * r)
            p2 = (v[0] + (b[0] - v[0]) / lout * r, v[1] + (b[1] - v[1]) / lout * r)
            dist += math.dist(pos, p1); d.append(f"L{p1[0]:.0f} {p1[1]:.0f}")
            ql = qlen(p1, v, p2); at.append(dist + ql / 2); dist += ql
            d.append(f"Q{v[0]:.0f} {v[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"); pos = p2
        return " ".join(d), dist, at

    entry = (-50.0, GY + 3 * PITCH + SZ / 2)
    order = route(entry) if empty else []
    path, L, at = smooth([entry] + [ctr(*e) for e in order] + [(W + 50.0, ctr(*order[-1])[1] if order else entry[1])])
    move = L / SPEED
    T = move + 2.5
    eaten = {}
    for i, e in enumerate(order):
        eaten.setdefault(e, at[i + 1] / SPEED / T)
    back = (move + .4) / T

    c.defs.append('<linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbbf24"/>'
                  '<stop offset="1" stop-color="#f97316"/></linearGradient>'
                  '<radialGradient id="tank" cx="25%" cy="0%" r="110%"><stop offset="0" stop-color="#12143a"/>'
                  '<stop offset=".7" stop-color="#05050f"/><stop offset="1" stop-color="#000"/></radialGradient>')
    both(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="url(#tank)"/>')

    # bubbles rise in the motion variant only
    for i in range(9):
        x = 40 + (i * 97) % (W - 80)
        M.append(f'<circle cx="{x}" cy="{H + 10}" r="{1.6 + i % 3}" fill="none" stroke="#c7d2fe" stroke-opacity=".3">'
                 f'<animate attributeName="cy" values="{H + 10};-10" dur="{7 + i % 4 * 1.5}s" begin="{i * .9:.1f}s" repeatCount="indefinite"/></circle>')

    nz = sorted(v for v in grid.values() if v)
    q = [nz[max(int(len(nz) * f) - 1, 0)] if nz else 1 for f in (.25, .5, .75)]
    lv = lambda v: 1 if v <= q[0] else 2 if v <= q[1] else 3 if v <= q[2] else 4
    cols = [B.mix(IND, "#000000", t) for t in (.35, .6, .85)] + [HI]
    for (col, row), v in sorted(grid.items()):
        x, y = GX + col * PITCH, GY + row * PITCH
        fill = f'fill="{cols[lv(v) - 1]}"' if v else 'fill="#fff" fill-opacity=".06"'
        both(f'<rect x="{x}" y="{y}" width="{SZ}" height="{SZ}" rx="2.5" {fill}/>')
    FOOD = "#a5f3fc"
    # food dots are grouped three at a time so each group needs one animation, not three
    items = sorted(eaten.items(), key=lambda kv: kv[1])
    for i in range(0, len(items), 3):
        grp = items[i:i + 3]
        k = grp[len(grp) // 2][1]
        g = min(back + sum(col for (col, _), _ in grp) / len(grp) / n * .06, .985)
        dots = "".join(f'<circle cx="{ctr(col, row)[0]:.1f}" cy="{ctr(col, row)[1]:.1f}" r="1.9" fill="{FOOD}"/>' for (col, row), _ in grp)
        S.append(dots)
        M.append(f'<g>{dots}<animate attributeName="opacity" values="1;1;0;0;1;1" '
                 f'keyTimes="0;{k:.3f};{k + .002:.3f};{g:.3f};{min(g + .01, .995):.3f};1" dur="{T:.1f}s" repeatCount="indefinite"/></g>')

    motion = (f'path="{path}" rotate="auto" keyPoints="0;1;1" keyTimes="0;{move / T:.4f};1" calcMode="linear" '
              f'dur="{T:.1f}s" repeatCount="indefinite"')
    fishbody = ('<polygon points="-21,0 -32,-10 -28,0 -32,10" fill="#f97316"><animateTransform attributeName="transform" type="rotate" '
                'values="-14 -21 0;14 -21 0;-14 -21 0" dur=".7s" repeatCount="indefinite"/></polygon>'
                '<path d="M-15 -6 Q-10 -15 -3 -6 Z M-15 6 Q-10 15 -3 6 Z" fill="#f97316"/>'
                '<ellipse cx="-10" cy="0" rx="12" ry="8" fill="url(#fb)"/>'
                '<circle cx="-5" cy="0" r="2.6" fill="#fff"/><circle cx="-4.4" cy="0" r="1.3" fill="#000"/>'
                '<polygon points="-2,0 2.5,-1 2.5,1" fill="#431407"><animate attributeName="points" '
                'values="-2,0 2.5,-1 2.5,1;-3,0 2.5,-4.5 2.5,4.5;-2,0 2.5,-1 2.5,1" dur=".45s" repeatCount="indefinite"/></polygon>')
    M.append(f'<g><g transform="scale({SCALE})">{fishbody}</g><animateMotion {motion}/></g>')
    # resting fish for reduced motion: parked at the right edge of the tank, mouth open to the left
    still_fish = fishbody.replace('<animateTransform attributeName="transform" type="rotate" values="-14 -21 0;14 -21 0;-14 -21 0" dur=".7s" repeatCount="indefinite"/>', "")
    still_fish = still_fish.replace('<animate attributeName="points" values="-2,0 2.5,-1 2.5,1;-3,0 2.5,-4.5 2.5,4.5;-2,0 2.5,-1 2.5,1" dur=".45s" repeatCount="indefinite"/>', "")
    S.append(f'<g transform="translate({W - GX - 6} {H - 26}) scale({SCALE})">{still_fish}</g>')

    both(_tx(B, c, GX, 38, "fish tank", "m500", 18, HI))
    both(_tx(B, c, W - GX, 38, "the fish only eats empty days. the commits stay.", "m500", 15, B.MUTED, "end"))
    both(_tx(B, c, GX, H - 20, f"{active} active days  ·  {total:,} contributions  ·  {len(empty)} empty days of fish food", "m500", 15, B.TEXT2))
    c.smil("".join(M), "".join(S))
    return c.render()
