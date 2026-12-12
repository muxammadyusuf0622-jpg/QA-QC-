# -*- coding: utf-8 -*-
"""Drawing generators (plans, roofs, floors, facades, sections) driven by model.py."""
import math
from shapely.geometry import box, LineString
from shapely.ops import unary_union
from sheetlib import *
import model as M
import furniture as FU


def fm(v, n=2):
    return f"{v:.{n}f}".replace(".", ",")


def wall_geom(blocks, fl, kinds):
    ws = [box(*w["r"]) for w in M.W if w["b"] in blocks and fl in w["floors"] and w["kind"] in kinds]
    if not ws:
        return None
    g = unary_union(ws)
    ops = [box(*((o["c0"], o["a0"], o["c1"], o["a1"]) if o["ori"] == "v" else (o["a0"], o["c0"], o["a1"], o["c1"])))
           for o in M.O if o["b"] in blocks and fl in o["floors"]]
    if ops:
        g = g.difference(unary_union(ops))
    return g


def outline(sp, geom, off, layer, lw):
    for g in getattr(geom, "geoms", [geom]):
        if g.geom_type != "Polygon":
            continue
        for ring in [g.exterior] + list(g.interiors):
            pline(sp, [(x + off[0], y + off[1]) for x, y in ring.coords], layer, lw=lw)


def shift(geom, off):
    from shapely import affinity
    return affinity.translate(geom, off[0], off[1])


def draw_opening(sp, o, off, sc, marks=True):
    v = o["ori"] == "v"

    def P(c, a):
        return (c + off[0], a + off[1]) if v else (a + off[0], c + off[1])
    c0, c1, a0, a1 = o["c0"], o["c1"], o["a0"], o["a1"]
    cm = (c0 + c1) / 2

    def win(b0, b1):
        for c in (c0, cm - 25, cm + 25, c1):
            line(sp, P(c, b0), P(c, b1), "AR_OPENINGS")
        line(sp, P(c0, b0), P(c1, b0), "AR_OPENINGS"); line(sp, P(c0, b1), P(c1, b1), "AR_OPENINGS")

    def door(b0, b1, swing, leaves):
        hinge, side = swing
        L = (b1 - b0) / leaves
        c = c1 if side > 0 else c0
        hs = [(b0, 1)] if hinge == "a0" else [(b1, -1)]
        if leaves == 2:
            hs = [(b0, 1), (b1, -1)]
        for h, d in hs:
            tip = P(c + side * L, h)
            line(sp, P(c, h), tip, "AR_OPENINGS", lw=35)
            hp = P(c, h)
            end = P(c, h + d * L)
            a_tip = math.degrees(math.atan2(tip[1] - hp[1], tip[0] - hp[0]))
            a_end = math.degrees(math.atan2(end[1] - hp[1], end[0] - hp[0]))
            s, e = a_tip, a_end
            if (e - s) % 360 > 180:
                s, e = e, s
            sp.add_arc(hp, L, s, e, dxfattribs={"layer": "AR_OPENINGS"})
        line(sp, P(c0, b0), P(c1, b0), "AR_OPENINGS"); line(sp, P(c0, b1), P(c1, b1), "AR_OPENINGS")
    t = o["typ"]
    if t == "window":
        win(a0, a1)
    elif t == "door":
        door(a0, a1, o["swing"], o["leaves"])
    elif t == "block":
        d0, d1 = o["door_part"]
        if d0 > a0: win(a0, d0)
        if d1 < a1: win(d1, a1)
        door(d0, d1, o["swing"], 1)
    elif t == "hatch":
        win(a0, a1)
    elif t == "arch":
        for c in (c0, c1):
            line(sp, P(c, a0), P(c, a1), "AR_OPENINGS", lt="DASH")
    if marks:
        br = M.BLOCKS[o["b"]]["r"]
        lo, hi = (br[0], br[2]) if v else (br[1], br[3])
        if c0 == lo:
            d = c1 + 2.6 * sc
        elif c1 == hi:
            d = c0 - 2.6 * sc
        else:
            d = c1 + 2.6 * sc
        text(sp, o["mark"], P(d, (a0 + a1) / 2), h=1.7 * sc, rot=90 if v else 0, layer="AR_TEXT", color=5)


def draw_stairs(sp, fl, off, sc, stage):
    st = M.STAIR
    ox, oy = off
    # internal stair (S block): lower flight Y 2880..4280 from X 8300 down to 5220, upper flight Y 1380..2780
    def L(x0, y0, x1, y1, **kw):
        line(sp, (x0 + ox, y0 + oy), (x1 + ox, y1 + oy), "AR_STAIRS", **kw)
    for i in range(12):
        x = 8300 - i * st["tread"]
        if fl == 1 and x < 6300:
            continue
        L(x, 2880, x, 4280)
    for i in range(12):
        x = 5220 + i * st["tread"]
        if fl == 1:
            continue
        L(x, 1380, x, 2780)
    L(5220, 2780, 8300, 2780); L(5220, 2880, 8300, 2880)
    if fl == 1:
        L(6200, 2880, 6450, 4280)   # break line
        L(8200, 3580, 6500, 3580)
        pline(sp, [(6750 + ox, 3480 + oy), (6500 + ox, 3580 + oy), (6750 + ox, 3680 + oy)], "AR_STAIRS")
        text(sp, "вверх", (7500 + ox, 3760 + oy), h=1.8 * sc, layer="AR_STAIRS")
        text(sp, "колясочная (под маршем)", (6900 + ox, 2080 + oy), h=1.6 * sc, layer="AR_TEXT")
    else:
        L(3940, 1380, 3940, 4280) if False else None
        L(8200, 2080, 5350, 2080); L(5350, 2080, 5350, 3580); L(5350, 3580, 8200, 3580)
        pline(sp, [(7950 + ox, 3480 + oy), (8200 + ox, 3580 + oy), (7950 + ox, 3680 + oy)], "AR_STAIRS") if False else None
        pline(sp, [(5600 + ox, 1980 + oy), (5350 + ox, 2080 + oy), (5600 + ox, 2180 + oy)], "AR_STAIRS") if False else None
        pline(sp, [(7950 + ox, 3480 + oy), (8200 + ox, 3580 + oy), (7950 + ox, 3680 + oy)], "AR_STAIRS")
        text(sp, "вниз", (7300 + ox, 2260 + oy), h=1.8 * sc, layer="AR_STAIRS")
        text(sp, "+1,725", (4650 + ox, 3300 + oy), h=1.6 * sc, layer="AR_STAIRS")
    # external escape stair along the SE facade of G (built at stage 2)
    e = M.ESC
    if stage == 2:
        x_top = e["x_top"]
        lt = "DASH" if fl == 1 else None
        rect(sp, x_top + ox, 10140 + oy, 27700 + ox, 11740 + oy, "AR_STAIRS", lt=lt)
        n = e["risers"] - 1
        for i in range(n + 1):
            x = x_top - i * e["tread"]
            L(x, 10190, x, 11390, lt=lt)
        L(x_top, 10190, x_top - n * e["tread"], 10190, lt=lt); L(x_top, 11390, x_top - n * e["tread"], 11390, lt=lt)
        if fl == 2:
            L(x_top - 200, 10790, x_top - n * e["tread"] + 300, 10790)
            xe = x_top - n * e["tread"] + 300
            pline(sp, [(xe + 250 + ox, 10690 + oy), (xe + ox, 10790 + oy), (xe + 250 + ox, 10890 + oy)], "AR_STAIRS")
            text(sp, "наружная лестница, вниз; 25×150; b = 1200; навес", (23000 + ox, 11630 + oy), h=1.5 * sc, layer="AR_STAIRS")
        else:
            text(sp, "наружная лестница со 2 эт. (над площадкой, пунктир)", (23000 + ox, 11630 + oy), h=1.5 * sc, layer="AR_STAIRS")


SYMB = {"wc": "У", "basin": "Р", "locker": "", "chair": "", "bed3": "К3"}


def draw_furniture(sp, blocks, fl, off, sc):
    ox, oy = off
    for f in FU.F:
        if f["b"] not in blocks or f["fl"] != fl:
            continue
        x0, y0, x1, y1 = f["r"]
        lay = "AR_SANITARY" if f["san"] else "AR_FURNITURE"
        k = f["kind"]
        if k == "carpet":
            rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, lay, lt="DASH")
        elif k == "cabin":
            pline(sp, [(x0 + ox, y0 + oy), (x0 + ox, y1 + oy)], lay); pline(sp, [(x1 + ox, y0 + oy), (x1 + ox, y1 + oy)], lay)
        elif k == "wc":
            cx, cy = (x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy
            sp.add_ellipse((cx, cy), major_axis=((x1 - x0) / 2, 0) if (x1 - x0) > (y1 - y0) else (0, (y1 - y0) / 2),
                           ratio=min(x1 - x0, y1 - y0) / max(x1 - x0, y1 - y0), dxfattribs={"layer": lay})
        elif k == "basin":
            rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, lay)
            sp.add_circle(((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy), min(x1 - x0, y1 - y0) * 0.3, dxfattribs={"layer": lay})
        elif k == "chair":
            rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, lay)
        else:
            rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, lay)
            if k in ("bed", "bed3", "sofa", "bath", "shower"):
                line(sp, (x0 + ox, y0 + oy), (x1 + ox, y1 + oy), lay)
            if k in ("stove", "fridge"):
                line(sp, (x0 + ox, y0 + oy), (x1 + ox, y1 + oy), lay); line(sp, (x0 + ox, y1 + oy), (x1 + ox, y0 + oy), lay)
        if f["label"]:
            w, h = x1 - x0, y1 - y0
            th = 1.25 * sc
            rot = 90 if h > w * 1.3 else 0
            L = max(w, h)
            s = f["label"]
            if len(s) * th * 0.62 > L * 1.6 and k != "carpet":
                s = s[:max(3, int(L * 1.6 / (th * 0.62)))]
            text(sp, s, ((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy), h=th, rot=rot, layer=lay)


def EX(sides, b, side):
    return (sides[b].get("ex") or {}).get(side, 0)


def draw_axes(sp, blocks, off, sc, sides):
    """sides: dict block -> dict(x='bottom'|'top'|None, y='left'|'right'|None)"""
    ox, oy = off
    r = 3.5 * sc
    ext = 19 * sc
    for b in blocks:
        bx0, by0, bx1, by1 = M.BLOCKS[b]["r"]
        sx, sy = sides[b].get("x"), sides[b].get("y")
        for lab, x in M.AXES[b]["x"]:
            if not sx: continue
            e2 = ext + (2.2 * r if (b == "G" and lab == "3") else 0) + EX(sides, b, sx)
            ya, yb = (by0 - e2, by1 + 2 * sc) if sx == "bottom" else (by0 - 2 * sc, by1 + e2)
            line(sp, (x + ox, ya + oy), (x + ox, yb + oy), "AR_AXES", lt="AXIS", ltscale=sc / 8)
            axis_bubble(sp, (x + ox, (ya - r if sx == "bottom" else yb + r) + oy), lab, r, h=2.6 * sc)
        for lab, y in M.AXES[b]["y"]:
            if not sy: continue
            e3 = ext + EX(sides, b, sy)
            xa, xb = (bx0 - e3, bx1 + 2 * sc) if sy == "left" else (bx0 - 2 * sc, bx1 + e3)
            line(sp, (xa + ox, y + oy), (xb + ox, y + oy), "AR_AXES", lt="AXIS", ltscale=sc / 8)
            axis_bubble(sp, ((xa - r if sy == "left" else xb + r) + ox, y + oy), lab, r, h=2.6 * sc)


def facade_pts(b, fl, ori, c0):
    ops = sorted([o for o in M.O if o["b"] == b and fl in o["floors"] and o["ori"] == ori and o["c0"] == c0], key=lambda o: o["a0"])
    return [v for o in ops for v in (o["a0"], o["a1"])]


def draw_dims(sp, blocks, fl, off, sc, sides):
    ox, oy = off
    d1, d2, d3 = 6 * sc, 12 * sc, 0
    for b in blocks:
        bx0, by0, bx1, by1 = M.BLOCKS[b]["r"]
        sx, sy = sides[b].get("x"), sides[b].get("y")
        ax = [x for _, x in M.AXES[b]["x"]]; ay = [y for _, y in M.AXES[b]["y"]]
        for side in (sides[b].get("dx") or []):
            # chain of openings + axes along X on bottom/top
            k = -1 if side == "bottom" else 1
            yb = (by0 if side == "bottom" else by1) + k * EX(sides, b, side)
            c0 = by0 if side == "bottom" else by1 - M.T
            pts = facade_pts(b, fl, "h", c0)
            if pts:
                chain(sp, [v + ox for v in [bx0] + pts + [bx1]], yb + oy, yb + oy + k * d1, sc, True)
            chain(sp, [v + ox for v in ax], yb + oy, yb + oy + k * (d2 if pts else d1), sc, True)
            chain(sp, [bx0 + ox, bx1 + ox], yb + oy, yb + oy + k * ((d2 if pts else d1) + 6 * sc), sc, True)
        for side in (sides[b].get("dy") or []):
            k = -1 if side == "left" else 1
            xb = (bx0 if side == "left" else bx1) + k * EX(sides, b, side)
            c0 = bx0 if side == "left" else bx1 - M.T
            pts = facade_pts(b, fl, "v", c0)
            if pts:
                chain(sp, [v + oy for v in [by0] + pts + [by1]], xb + ox, xb + ox + k * d1, sc, False)
            chain(sp, [v + oy for v in ay], xb + ox, xb + ox + k * (d2 if pts else d1), sc, False)
            chain(sp, [by0 + oy, by1 + oy], xb + ox, xb + ox + k * ((d2 if pts else d1) + 6 * sc), sc, False)


def inner_dims(sp, lines, off, sc):
    """lines: list of ('h'|'v', fixed coordinate, [coords]) drawn inside rooms."""
    ox, oy = off
    for ori, c, pts in lines:
        if ori == "h":
            chain(sp, [p + ox for p in pts], c + oy, c + oy, sc, True, min_seg=390)
        else:
            chain(sp, [p + oy for p in pts], c + ox, c + ox, sc, False, min_seg=390)


def room_labels(sp, blocks, fl, off, sc, full=True, pos=None):
    ox, oy = off
    for r in M.rooms(blocks, fl):
        big = max(r["rects"], key=lambda q: (q[2] - q[0]) * (q[3] - q[1]))
        cx, cy = (big[0] + big[2]) / 2, (big[1] + big[3]) / 2
        if pos and r["num"] in pos:
            cx, cy = pos[r["num"]]
        w, h = big[2] - big[0], big[3] - big[1]
        num = str(r["num"])
        rr = 2.6 * sc
        small = min(w, h) < 7.5 * sc
        yc = cy if small else cy + 1.6 * sc
        sp.add_circle((cx + ox, yc + oy), rr, dxfattribs={"layer": "AR_TEXT"})
        text(sp, num, (cx + ox, yc + oy), h=(2.0 if len(num) < 3 else 1.7) * sc)
        if not small:
            text(sp, fm(r["area"]), (cx + ox, cy + oy - 3.0 * sc), h=2.0 * sc)
            line(sp, (cx - 4 * sc + ox, cy - 4.5 * sc + oy), (cx + 4 * sc + ox, cy - 4.5 * sc + oy), "AR_TEXT")
        if full and w > 45 * sc and h > 30 * sc:
            text(sp, r["name"].split(" (")[0], (cx + ox, cy + oy + 6.5 * sc), h=2.0 * sc)


def draw_plan(sp, blocks, fl, off=(0, 0), sc=100, stage=2, furniture=False, marks=True, dims=True, labels=True, sides=None,
              inner=None, floors=False, others=True, label_pos=None, names=True):
    ox, oy = off
    bw = wall_geom(blocks, fl, ("bearing", "self"))
    pw = wall_geom(blocks, fl, ("part",))
    if bw is not None:
        hatch_shapely(sp, shift(bw, off), pattern="ANSI31", scale=sc * 0.28, layer="AR_HATCH")
        outline(sp, bw, off, "AR_WALLS_BEARING", 50)
    if pw is not None:
        pw = pw.difference(bw) if bw is not None else pw
        hatch_shapely(sp, shift(pw, off), solid=True, color=253, layer="AR_HATCH")
        outline(sp, pw, off, "AR_PARTITIONS", 30)
    # RC cores at bearing wall crossings
    for b in blocks:
        xs = [x for _, x in M.AXES[b]["x"]]; ys = [y for _, y in M.AXES[b]["y"]]
        for x in xs:
            for y in ys:
                if bw is not None and bw.contains(box(x - 150, y - 150, x + 150, y + 150)):
                    rect(sp, x - 190 + ox, y - 190 + oy, x + 190 + ox, y + 190 + oy, "AR_COLUMNS", lw=35)
                    hatch_poly(sp, [(x - 190 + ox, y - 190 + oy), (x + 190 + ox, y - 190 + oy), (x + 190 + ox, y + 190 + oy), (x - 190 + ox, y + 190 + oy)],
                               solid=True, color=251, layer="AR_COLUMNS")
    for o in M.O:
        if o["b"] in blocks and fl in o["floors"]:
            draw_opening(sp, o, off, sc, marks)
    if "S" in blocks:
        draw_stairs(sp, fl, off, sc, stage)
    if fl == 1:
        for b, q, lab, kind in M.PORCH:
            if b in blocks:
                rect(sp, q[0] + ox, q[1] + oy, q[2] + ox, q[3] + oy, "AR_STAIRS")
                if kind == "ramp":
                    line(sp, (q[0] + ox, q[1] + oy), (q[2] + ox, q[3] + oy), "AR_STAIRS")
                    text(sp, lab, ((q[0] + q[2]) / 2 + ox - 1.5 * sc, (q[1] + q[3]) / 2 + oy), h=1.5 * sc, rot=90, layer="AR_STAIRS")
                elif kind == "x":
                    for k in (1, 2):
                        xx = (q[0] + 300 * k) if q[0] < 5000 else (q[2] - 300 * k)
                        line(sp, (xx + ox, q[1] + oy), (xx + ox, q[3] + oy), "AR_STAIRS")
                else:
                    for k in (1, 2):
                        line(sp, (q[0] + ox, q[3] - 300 * k + oy), (q[2] + ox, q[3] - 300 * k + oy), "AR_STAIRS")
    if others:   # adjacent blocks as thin outlines
        for b, d in M.BLOCKS.items():
            if b not in blocks and (fl in d["floors"] or True):
                x0, y0, x1, y1 = d["r"]
                rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, "AR_THIN", lt="DASH", ltscale=sc / 6)
                text(sp, d["name"] + (" (1 эт., кровля)" if (fl == 2 and b == "H") else ""), ((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy), h=2.2 * sc, layer="AR_THIN")
    if floors:
        pats = {"П1": ("ANSI37", 3.0), "П2": ("ANGLE", 0.9), "П3": ("AR-CONC", 0.05), "П4": ("NET", 3.0), "П5": ("NET", 3.0), "П6": ("ANSI37", 3.0), "П7": ("ANGLE", 0.9)}
        for r in M.rooms(blocks, fl):
            pat, ps = pats[r["flr"]]
            for q in r["rects"]:
                hatch_poly(sp, [(q[0] + ox, q[1] + oy), (q[2] + ox, q[1] + oy), (q[2] + ox, q[3] + oy), (q[0] + ox, q[3] + oy)], pattern=pat, scale=ps * sc, layer="AR_HATCH")
            big = max(r["rects"], key=lambda q: (q[2] - q[0]) * (q[3] - q[1]))
            cx, cy = (big[0] + big[2]) / 2 + ox, (big[1] + big[3]) / 2 + oy
            hatch_poly(sp, [(cx - 5 * sc, cy - 3 * sc), (cx + 5 * sc, cy - 3 * sc), (cx + 5 * sc, cy + 3 * sc), (cx - 5 * sc, cy + 3 * sc)], solid=True, color=255, layer="AR_HATCH")
            rect(sp, cx - 5 * sc, cy - 3 * sc, cx + 5 * sc, cy + 3 * sc, "AR_TEXT")
            text(sp, r["flr"], (cx, cy), h=2.6 * sc)
    if furniture:
        draw_furniture(sp, blocks, fl, off, sc)
    if labels and not floors:
        room_labels(sp, blocks, fl, off, sc, full=names, pos=label_pos)
    if sides:
        draw_axes(sp, blocks, off, sc, sides)
        if dims:
            draw_dims(sp, blocks, fl, off, sc, sides)
    if inner:
        inner_dims(sp, inner, off, sc)


KG_SIDES = {"S": dict(x="bottom", y="left", dx=["bottom"], dy=["left"], ex={"left": 1400}),
            "G": dict(x="bottom", y="right", dx=["bottom", "top"], dy=["right"], ex={"top": 1500})}
H_SIDES = {"H": dict(x="bottom", y="left", dx=["bottom"], dy=["left", "right"], ex={"left": 1300, "right": 1100})}
KG_INNER = [("h", 1800, [10510, 16430, 16810, 20810, 20930, 22730, 23110, 26010, 26130, 29030]),
            ("h", 8650, [10510, 16430, 16810, 22730, 23110, 29030]),
            ("v", 11700, [1380, 4380, 4760, 9760]),
            ("v", 5750, [1380, 4280, 4380, 5880, 6260, 8500, 8600, 10860]),
            ("h", 6700, [2880, 9700]), ("h", 10720, [2880, 4480, 4580, 6500, 6600, 9700]), ("v", 4300, [8600, 9800, 9900, 10860]),
            ("h", 4480, [2880, 4480, 4600, 9700])]
KG_INNER2 = KG_INNER[:3] + [("v", 4250, [1380, 4280, 4380, 5880, 6260, 8450, 8570, 10860]), ("h", 10450, [2880, 7000, 7120, 8320, 8440, 9700]),
                            ("h", 1800, [2880, 3680, 3800, 9700])]
KG_POS1 = {108: (7700, 5400), 111: (7600, 7500), 114: (5540, 9500), 112: (3500, 9250), 113: (3500, 10280), 110: (3900, 2900), 109: (9000, 3000),
           107: (3680, 5480), 101: (13550, 7300), 102: (12400, 3750), 103: (18810, 3100), 104: (21830, 3100), 105: (24560, 3100), 106: (27580, 3100)}
KG_POS2 = {207: (7300, 5350), 208: (9000, 3000), 209: (3450, 3800), 210: (5300, 7050), 211: (5700, 9850), 212: (7720, 9300), 213: (9070, 7500), 214: (9070, 9900),
           201: (13550, 7300), 202: (12400, 3750), 203: (18810, 3100), 204: (21830, 3100), 205: (24560, 3100), 206: (27580, 3100)}
H_INNER = [("h", 11850, [1880, 5600, 5980, 7880, 8000, 9200]), ("h", 18100, [1880, 5600, 5980, 11120]),
           ("v", 2300, [11670, 13950, 14070, 15950, 16070, 18490]), ("v", 10700, [11670, 15160, 15280, 18490]), ("v", 6500, [11670, 13270, 13390, 15160])]
H_POS = {1: (3740, 15250), 2: (3740, 13100), 3: (3740, 17400), 4: (6930, 14500), 5: (6930, 12700), 6: (9300, 14200), 7: (8600, 12250), 8: (8200, 16900)}

# =============================================================================
# heights, facades, sections, roofs
# =============================================================================
SLOPE = math.tan(math.radians(6.0))
ROOF = {"G": dict(axis="y", low=+1), "S": dict(axis="x", low=-1), "H": dict(axis="y", low=+1)}
GR = M.GROUND * 1000
EAVE = 450


def nfl(b, stage):
    return 1 if b == "H" else stage


def slab_top(b, stage):
    if b == "H":
        return (M.H_CLEAR + M.SLAB) * 1000
    return (nfl(b, stage) - 1) * M.KG_STOREY * 1000 + (M.KG_CLEAR + M.SLAB) * 1000


def roof_z(b, stage, x, y):
    """Top of roof covering at plan point."""
    x0, y0, x1, y1 = M.BLOCKS[b]["r"]
    r = ROOF[b]
    if r["axis"] == "y":
        d = (y1 - y) if r["low"] > 0 else (y - y0)
    else:
        d = (x1 - x) if r["low"] > 0 else (x - x0)
    return slab_top(b, stage) + EAVE + d * SLOPE


def roof_hi(b, stage):
    x0, y0, x1, y1 = M.BLOCKS[b]["r"]
    return slab_top(b, stage) + EAVE + ((y1 - y0) if ROOF[b]["axis"] == "y" else (x1 - x0)) * SLOPE


def floor_z(b, fl):
    return 0.0 if fl == 1 else M.KG_STOREY * 1000


VIEWS = {  # name: (u-function, depth-function(block rect)->distance, wall ori, face selector)
    "SE": dict(u=lambda x, y: -x, depth=lambda r: -r[3], ori="h", face=lambda o, r: o["c1"] == r[3], rng=lambda r: (-r[2], -r[0]), title="Фасад 6–1 (юго-восточный, дворовый)"),
    "NW": dict(u=lambda x, y: x, depth=lambda r: r[1], ori="h", face=lambda o, r: o["c0"] == r[1], rng=lambda r: (r[0], r[2]), title="Фасад 1–6 (северо-западный, глухой, вдоль границы)"),
    "NE": dict(u=lambda x, y: -y, depth=lambda r: r[0], ori="v", face=lambda o, r: o["c0"] == r[0], rng=lambda r: (-r[3], -r[1]), title="Фасад Бд–А (северо-восточный, уличный)"),
    "SW": dict(u=lambda x, y: y, depth=lambda r: -r[2], ori="v", face=lambda o, r: o["c1"] == r[2], rng=lambda r: (r[1], r[3]), title="Фасад А–Бд (юго-западный)"),
}


def thin_marks(zs, dmin, prio=(0.0, 3450.0)):
    """Drop level marks closer than dmin; floor levels (prio) always stay."""
    zs = sorted(set(zs))
    keep = [z for z in zs if z in prio]
    for z in zs:
        if all(abs(z - k) >= dmin for k in keep):
            keep.append(z)
    return sorted(keep)


def draw_facade(sp, view, stage, off=(0, 0), sc=100):
    V = VIEWS[view]
    ox, oy = off
    blocks = sorted(M.BLOCKS, key=lambda b: -V["depth"](M.BLOCKS[b]["r"]))   # far -> near
    umin = min(V["rng"](M.BLOCKS[b]["r"])[0] for b in blocks); umax = max(V["rng"](M.BLOCKS[b]["r"])[1] for b in blocks)
    line(sp, (umin - 3000 + ox, GR + oy), (umax + 3000 + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        u0, u1 = V["rng"](r)
        st = slab_top(b, stage)
        gable = (ROOF[b]["axis"] == "y") == (V["ori"] == "v")
        if gable:      # roof slope seen in profile
            if ROOF[b]["axis"] == "y":
                za = roof_z(b, stage, r[0], r[1]); zb = roof_z(b, stage, r[0], r[3])
                ua, ub = V["u"](0, r[1]), V["u"](0, r[3])
            else:
                za = roof_z(b, stage, r[0], r[1]); zb = roof_z(b, stage, r[2], r[1])
                ua, ub = V["u"](r[0], 0), V["u"](r[2], 0)
            if ua > ub:
                ua, ub, za, zb = ub, ua, zb, za
            body = [(u0, GR), (u1, GR), (u1, zb + 150), (u0, za + 150)]
            roofl = [(u0 - (300 if za < zb else 0), za), (u1 + (300 if zb < za else 0), zb)]
        else:
            low_side = (ROOF[b]["axis"] == "y" and ((view == "SE") == (ROOF[b]["low"] > 0))) or \
                       (ROOF[b]["axis"] == "x" and ((view == "SW") == (ROOF[b]["low"] > 0)))
            top = st if low_side else roof_hi(b, stage) + 300
            body = [(u0, GR), (u1, GR), (u1, top), (u0, top)]
            roofl = None
            if low_side:
                rz0, rz1 = st + EAVE - 300 * SLOPE, roof_hi(b, stage)
                rp = [(u0 - 150, rz0), (u1 + 150, rz0), (u1 + 150, rz1), (u0 - 150, rz1)]
                hatch_poly(sp, [(u + ox, z + oy) for u, z in rp], solid=True, color=255, layer="AR_HATCH")
                hatch_poly(sp, [(u + ox, z + oy) for u, z in rp], pattern="LINE", scale=sc * 0.9, angle=90, layer="AR_HATCH")
                pline(sp, [(u + ox, z + oy) for u, z in rp], "AR_ROOF", close=True, lw=35)
                zb_ = [(u0, st), (u1, st), (u1, rz0), (u0, rz0)]
                hatch_poly(sp, [(u + ox, z + oy) for u, z in zb_], solid=True, color=255, layer="AR_HATCH")
                pline(sp, [(u + ox, z + oy) for u, z in zb_], "AR_ROOF", close=True)
        hatch_poly(sp, [(u + ox, z + oy) for u, z in body], solid=True, color=255, layer="AR_HATCH")
        pline(sp, [(u + ox, z + oy) for u, z in body], "AR_WALLS_BEARING", close=True, lw=50)
        if roofl:
            pline(sp, [(roofl[0][0] + ox, roofl[0][1] + 150 + oy), (roofl[1][0] + ox, roofl[1][1] + 150 + oy)], "AR_ROOF", lw=70)
        # plinth
        pl = [(u0, GR), (u1, GR), (u1, 0), (u0, 0)]
        hatch_poly(sp, [(u + ox, z + oy) for u, z in pl], pattern="AR-B816", scale=sc * 0.012, layer="AR_HATCH")
        line(sp, (u0 + ox, oy), (u1 + ox, oy), "AR_THIN")
        for f in range(1, nfl(b, stage)):
            line(sp, (u0 + ox, floor_z(b, f + 1) - 130 + oy), (u1 + ox, floor_z(b, f + 1) - 130 + oy), "AR_THIN")
        # openings on the visible face
        for o in M.O:
            if o["b"] != b or o["ori"] != V["ori"] or not V["face"](o, r) or not o["ext"]:
                continue
            for fl in o["floors"]:
                if fl > nfl(b, stage):
                    continue
                zf = floor_z(b, fl)
                ua, ub = sorted((V["u"](o["a0"], o["a0"]), V["u"](o["a1"], o["a1"])))
                parts = [(ua, ub, o["sill"] if o["typ"] != "door" else 0, o["typ"])]
                if o["typ"] == "block":
                    da, db = sorted((V["u"](o["door_part"][0], o["door_part"][0]), V["u"](o["door_part"][1], o["door_part"][1])))
                    parts = [(da, db, 0, "door")]
                    if da > ua + 1: parts.append((ua, da, o["sill"], "window"))
                    if db < ub - 1: parts.append((db, ub, o["sill"], "window"))
                for pa, pb, sill, typ in parts:
                    z0 = zf + sill; z1 = zf + (o["h"] if typ == "door" or o["typ"] != "block" else o["h"])
                    if o["typ"] != "block" and typ != "door":
                        z1 = zf + sill + o["h"]
                    if o["typ"] == "block":
                        z1 = zf + o["h"]
                    hatch_poly(sp, [(pa + ox, z0 + oy), (pb + ox, z0 + oy), (pb + ox, z1 + oy), (pa + ox, z1 + oy)], solid=True, color=254, layer="AR_HATCH")
                    rect(sp, pa + ox, z0 + oy, pb + ox, z1 + oy, "AR_OPENINGS", lw=35)
                    if typ == "window":
                        n = max(1, round((pb - pa) / 1000))
                        for i in range(1, n):
                            line(sp, (pa + (pb - pa) * i / n + ox, z0 + oy), (pa + (pb - pa) * i / n + ox, z1 + oy), "AR_OPENINGS")
                        line(sp, (pa + ox, z1 - 450 + oy), (pb + ox, z1 - 450 + oy), "AR_OPENINGS")
                    else:
                        rect(sp, pa + 100 + ox, z0 + 100 + oy, pb - 100 + ox, z1 - 100 + oy, "AR_OPENINGS")
                text(sp, o["mark"], ((ua + ub) / 2 + ox, zf + o["sill"] + o["h"] + (250 if o["typ"] != "block" else -o["sill"] + 250) + oy), h=1.6 * sc, color=5)
        text(sp, M.BLOCKS[b]["name"], ((u0 + u1) / 2 + ox, GR - (4 + 3.2 * blocks.index(b)) * sc + oy), h=1.9 * sc)
    # external stair on the yard facade
    if view == "SE" and stage == 2:
        e = M.ESC
        xt = e["x_top"]; nt = e["risers"] - 1
        pts = [(-27700, 3450), (-xt, 3450)]
        for i in range(e["risers"]):
            x = xt - i * e["tread"]
            pts += [(-x, 3450 - (i + 1) * e["riser"])]
            if i < e["risers"] - 1:
                pts += [(-(x - e["tread"]), 3450 - (i + 1) * e["riser"])]
        pline(sp, [(u + ox, z + oy) for u, z in pts], "AR_STAIRS", lw=35)
        pline(sp, [(-27700 + ox, 3450 + 1200 + oy), (-xt + ox, 3450 + 1200 + oy), (-(xt - nt * e["tread"]) + ox, 1200 + GR + oy)], "AR_STAIRS")
        pline(sp, [(-27800 + ox, 3450 + 2600 + oy), (-(xt - nt * e["tread"]) + ox, 2700 + GR + oy)], "AR_ROOF")
        for x in (27650, xt, xt - 12 * e["tread"]):
            line(sp, (-x + ox, GR + oy), (-x + ox, 3450 - (0 if x >= xt else 12 * e["riser"]) + oy), "AR_STAIRS")
        text(sp, "нар. лестница, навес", (-22900 + ox, 3300 + oy), h=1.4 * sc)
    # level marks on the right
    marks = thin_marks([0.0, slab_top("G", stage), roof_hi("G", stage) + 300, roof_hi("H", stage) + 300], 3.0 * sc, prio=(0.0, slab_top("G", stage)))
    line(sp, (umin - 2900 + ox, GR + oy), (umin - 600 + ox, GR + oy), "AR_THIN")
    level_mark(sp, (umin - 1200 + ox, GR + oy), GR / 1000, s=sc, h=2.0, left=True)
    for z in marks:
        line(sp, (umax + 500 + ox, z + oy), (umax + 2600 + ox, z + oy), "AR_THIN")
        level_mark(sp, (umax + 2000 + ox, z + oy), z / 1000, s=sc, h=2.0)


def cut_walls(axis, coord, b, fl):
    out = []
    for w in M.W:
        if w["b"] != b or fl not in w["floors"]:
            continue
        x0, y0, x1, y1 = w["r"]
        if axis == "x" and y0 < coord < y1:
            out.append((x0, x1, w))
        if axis == "y" and x0 < coord < x1:
            out.append((y0, y1, w))
    return out


def draw_section(sp, axis, coord, blocks, stage, off=(0, 0), sc=100, name="1-1"):
    """axis 'x': cut plane Y=coord, horizontal = X.  axis 'y': cut plane X=coord, horizontal = Y."""
    ox, oy = off
    umin, umax = 1e9, -1e9
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        u0, u1 = (r[0], r[2]) if axis == "x" else (r[1], r[3])
        lo, hi = (r[1], r[3]) if axis == "x" else (r[0], r[2])
        if not (lo < coord < hi):
            continue
        umin, umax = min(umin, u0), max(umax, u1)
        n = nfl(b, stage)
        clear = (M.H_CLEAR if b == "H" else M.KG_CLEAR) * 1000
        # ground floor slab on grade
        gf = [(u0 + M.T, -150), (u1 - M.T, -150), (u1 - M.T, 0), (u0 + M.T, 0)]
        hatch_poly(sp, [(u + ox, z + oy) for u, z in gf], pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
        line(sp, (u0 + M.T + ox, oy), (u1 - M.T + ox, oy), "AR_WALLS_BEARING", lw=35)
        line(sp, (u0 + M.T + ox, -150 + oy), (u1 - M.T + ox, -150 + oy), "AR_THIN")
        for fl in range(1, n + 1):
            zf = floor_z(b, fl); zc = zf + clear
            for a0, a1, w in cut_walls(axis, coord, b, fl):
                zb = (GR - 1200 if w["kind"] != "part" else 0) if fl == 1 else zf - 130
                zt = zc + (M.SLAB * 1000 if w["kind"] != "part" and (a0 == u0 or a1 == u1) else 0)
                if w["kind"] == "part":
                    zt = zc
                segs = [(zb, zt)]
                ori = "v" if axis == "x" else "h"
                for o in M.O:
                    if o["b"] == b and fl in o["floors"] and o["ori"] == ori and o["c0"] == a0 and o["a0"] < coord < o["a1"]:
                        s0 = zf + (o["sill"] if not (o["typ"] == "block" and o["door_part"][0] < coord < o["door_part"][1]) else 0)
                        s1 = zf + (o["sill"] + o["h"] if o["typ"] in ("window", "hatch") else o["h"])
                        segs = [(zb, s0), (s1, zt)]
                        rect(sp, a0 + ox, s1 + oy, a1 + ox, s1 + 220 + oy, "AR_COLUMNS")
                        hatch_poly(sp, [(a0 + ox, s1 + oy), (a1 + ox, s1 + oy), (a1 + ox, s1 + 220 + oy), (a0 + ox, s1 + 220 + oy)], solid=True, color=251, layer="AR_COLUMNS")
                        if o["typ"] in ("window", "block"):
                            line(sp, ((a0 + a1) / 2 + ox, s0 + oy), ((a0 + a1) / 2 + ox, s1 + oy), "AR_OPENINGS", lw=35)
                        text(sp, o["mark"], ((a0 + a1) / 2 + ox + (6 * sc if a0 == u0 else -6 * sc if a1 == u1 else 0), (s0 + s1) / 2 + oy), h=1.6 * sc, color=5, rot=90)
                for z0, z1 in segs:
                    if z1 - z0 < 1:
                        continue
                    pts = [(a0 + ox, z0 + oy), (a1 + ox, z0 + oy), (a1 + ox, z1 + oy), (a0 + ox, z1 + oy)]
                    if w["kind"] == "part":
                        hatch_poly(sp, pts, solid=True, color=253, layer="AR_HATCH")
                        pline(sp, pts, "AR_PARTITIONS", close=True)
                    else:
                        hatch_poly(sp, pts, pattern="ANSI31", scale=sc * 0.28, layer="AR_HATCH")
                        pline(sp, pts, "AR_WALLS_BEARING", close=True, lw=50)
                if fl == 1 and w["kind"] != "part":      # strip footing with pad (schematic, see КЖ)
                    fp = [(a0 - 310 + ox, GR - 1500 + oy), (a1 + 310 + ox, GR - 1500 + oy), (a1 + 310 + ox, GR - 1200 + oy), (a0 - 310 + ox, GR - 1200 + oy)]
                    hatch_poly(sp, fp, pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
                    pline(sp, fp, "AR_WALLS_BEARING", close=True, lw=35)
            # slab over this floor
            sl = [(u0 + 130, zc), (u1 - 130, zc), (u1 - 130, zc + 220), (u0 + 130, zc + 220)]
            hatch_poly(sp, [(u + ox, z + oy) for u, z in sl], solid=True, color=252, layer="AR_HATCH")
            pline(sp, [(u + ox, z + oy) for u, z in sl], "AR_WALLS_BEARING", close=True, lw=35)
            if fl < n:
                fb = [(u0 + M.T, zc + 220), (u1 - M.T, zc + 220), (u1 - M.T, zc + 350), (u0 + M.T, zc + 350)]
                hatch_poly(sp, [(u + ox, z + oy) for u, z in fb], pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
                line(sp, (u0 + M.T + ox, zc + 350 + oy), (u1 - M.T + ox, zc + 350 + oy), "AR_WALLS_BEARING", lw=35)
            # room names
            for rm in M.rooms(b, fl):
                for q in rm["rects"]:
                    qa, qb = (q[0], q[2]) if axis == "x" else (q[1], q[3])
                    la, lb = (q[1], q[3]) if axis == "x" else (q[0], q[2])
                    if la < coord < lb and qb - qa > 1200:
                        text(sp, str(rm["num"]), ((qa + qb) / 2 + ox, zf + 1500 + oy), h=2.2 * sc)
                        sp.add_circle(((qa + qb) / 2 + ox, zf + 1500 + oy), 2.8 * sc, dxfattribs={"layer": "AR_TEXT"})
        # roof
        st = slab_top(b, stage)
        if (ROOF[b]["axis"] == "y") == (axis == "y"):
            pa = (u0, roof_z(b, stage, r[0], r[1]) if axis == "y" else roof_z(b, stage, r[0], r[1]))
            pb = (u1, roof_z(b, stage, r[2], r[3]) if ROOF[b]["axis"] == "x" else roof_z(b, stage, r[0], r[3]))
            if ROOF[b]["axis"] == "x":
                pa = (u0, roof_z(b, stage, r[0], r[1]))
            lo_u = u0 if pa[1] < pb[1] else u1
            ext = 300
            pa2 = (pa[0] - (ext if pa[1] < pb[1] else 0), pa[1] - (ext * SLOPE if pa[1] < pb[1] else 0))
            pb2 = (pb[0] + (ext if pb[1] < pa[1] else 0), pb[1] - (ext * SLOPE if pb[1] < pa[1] else 0))
            pline(sp, [(pa2[0] + ox, pa2[1] + oy), (pb2[0] + ox, pb2[1] + oy)], "AR_ROOF", lw=70)
            pline(sp, [(pa2[0] + ox, pa2[1] - 150 + oy), (pb2[0] + ox, pb2[1] - 150 + oy)], "AR_ROOF")
            hi_u, hi_z = (u1, pb[1]) if pb[1] > pa[1] else (u0, pa[1])
            # brick parapet (fire wall) on the high side, knee wall on the low side
            k = M.T if hi_u == u0 else -M.T
            pp = [(hi_u, st), (hi_u + k, st), (hi_u + k, hi_z + 300), (hi_u, hi_z + 300)]
            hatch_poly(sp, [(u + ox, z + oy) for u, z in pp], pattern="ANSI31", scale=sc * 0.28, layer="AR_HATCH")
            pline(sp, [(u + ox, z + oy) for u, z in pp], "AR_WALLS_BEARING", close=True, lw=50)
            for i in range(1, 5):
                uu = u0 + (u1 - u0) * i / 5
                zr = pa[1] + (pb[1] - pa[1]) * (uu - u0) / (u1 - u0) - 150
                line(sp, (uu + ox, st + oy), (uu + ox, zr + oy), "AR_ROOF")
        else:
            zr = roof_z(b, stage, coord, coord)
            pline(sp, [(u0 - 100 + ox, zr + oy), (u1 + 100 + ox, zr + oy)], "AR_ROOF", lw=70)
            pline(sp, [(u0 - 100 + ox, zr - 150 + oy), (u1 + 100 + ox, zr - 150 + oy)], "AR_ROOF")
            for uu in (u0 + 190, u1 - 190):
                line(sp, (uu + ox, st + oy), (uu + ox, zr - 150 + oy), "AR_ROOF")
        text(sp, M.BLOCKS[b]["name"], ((u0 + u1) / 2 + ox, GR - 2300 + oy), h=2.0 * sc)
        # axes under the section
        for lab, a in (M.AXES[b]["x"] if axis == "x" else M.AXES[b]["y"]):
            line(sp, (a + ox, GR - 2800 + oy), (a + ox, GR - 3600 + oy), "AR_AXES")
            axis_bubble(sp, (a + ox, GR - 3600 - (3.5 + (7.2 if lab == "3" else 0)) * sc + oy), lab, 3.5 * sc, h=2.4 * sc)
            if lab == "3":
                line(sp, (a + ox, GR - 3600 + oy), (a + ox, GR - 3600 - 7.2 * sc + oy), "AR_AXES")
        axs = [a for _, a in (M.AXES[b]["x"] if axis == "x" else M.AXES[b]["y"])]
        chain(sp, [a + ox for a in axs], GR - 2800 + oy, GR - 3100 + oy, sc, True)
        # height chain on the left of each block
        zs = [GR, 0]
        for fl in range(1, n + 1):
            zs += [floor_z(b, fl), floor_z(b, fl) + clear, floor_z(b, fl) + clear + 220]
        if u0 == umin:
            chain(sp, [z + oy for z in zs], u0 + ox, u0 - 900 + ox, sc, False, min_seg=200)
    line(sp, (umin - 2500 + ox, GR + oy), (umin + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    line(sp, (umax + ox, GR + oy), (umax + 3500 + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    zs = sorted(set([GR, 0.0] + [v for b in blocks for v in ([floor_z(b, f) for f in range(1, nfl(b, stage) + 1)] +
                                                              [floor_z(b, f) + (M.H_CLEAR if b == "H" else M.KG_CLEAR) * 1000 for f in range(1, nfl(b, stage) + 1)] +
                                                              [slab_top(b, stage), roof_hi(b, stage) + 300])]))
    zs = thin_marks(zs, 4.2 * sc)
    for z in zs:
        line(sp, (umax + 400 + ox, z + oy), (umax + 2600 + ox, z + oy), "AR_THIN")
        level_mark(sp, (umax + 2000 + ox, z + oy), z / 1000, s=sc, h=2.0)
    return umin, umax


def draw_roof(sp, stage, off=(0, 0), sc=200):
    ox, oy = off
    for b, d in M.BLOCKS.items():
        x0, y0, x1, y1 = d["r"]
        r = ROOF[b]
        rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, "AR_WALLS_BEARING", lw=50)
        # roof edge with eaves overhang on the low side
        ex0, ey0, ex1, ey1 = x0, y0, x1, y1
        if r["axis"] == "y":
            ey1 += 300
            gut = [(x0, y1 + 300), (x1, y1 + 300)]; dps = [(x0 + 400, y1 + 300), (x1 - 400, y1 + 300)]
            arrow = [((x0 + x1) / 2, y0 + 1500), ((x0 + x1) / 2, y1 - 1500)]
            par = [[(x0, y0 + 380), (x1, y0 + 380)]]
        else:
            ex0 -= 300
            gut = [(x0 - 300, y0), (x0 - 300, y1)]; dps = [(x0 - 300, y0 + 400), (x0 - 300, y1 - 400)]
            arrow = [(x1 - 1500, (y0 + y1) / 2), (x0 + 1500, (y0 + y1) / 2)]
            par = [[(x1 - 380, y0), (x1 - 380, y1)]]
        rect(sp, ex0 + ox, ey0 + oy, ex1 + ox, ey1 + oy, "AR_ROOF", lw=35)
        hatch_poly(sp, [(ex0 + ox, ey0 + oy), (ex1 + ox, ey0 + oy), (ex1 + ox, ey1 + oy), (ex0 + ox, ey1 + oy)], pattern="LINE", scale=sc * 1.2,
                   angle=90 if r["axis"] == "y" else 0, layer="AR_HATCH")
        pline(sp, [(p[0] + ox, p[1] + oy) for p in gut], "AR_ROOF", lw=70, color=5)
        for p in dps:
            sp.add_circle((p[0] + ox, p[1] + oy), 1.2 * sc, dxfattribs={"layer": "AR_ROOF", "color": 5})
        for pr in par:
            pline(sp, [(p[0] + ox, p[1] + oy) for p in pr], "AR_WALLS_BEARING", lw=35)
        (ax, ay), (bx, by) = arrow
        pline(sp, [(ax + ox, ay + oy), (bx + ox, by + oy)], "AR_TEXT", lw=35)
        dx, dy = (bx - ax), (by - ay); L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
        hatch_poly(sp, [(bx + ox, by + oy), (bx - dx * 4 * sc - dy * 1.2 * sc + ox, by - dy * 4 * sc + dx * 1.2 * sc + oy),
                        (bx - dx * 4 * sc + dy * 1.2 * sc + ox, by - dy * 4 * sc - dx * 1.2 * sc + oy)], solid=True, color=7, layer="AR_TEXT")
        cx, cy = (ax + bx) / 2 + ox, (ay + by) / 2 + oy
        hatch_poly(sp, [(cx - 16 * sc, cy - 7 * sc), (cx + 16 * sc, cy - 7 * sc), (cx + 16 * sc, cy + 7 * sc), (cx - 16 * sc, cy + 7 * sc)], solid=True, color=255, layer="AR_HATCH")
        text(sp, d["name"], (cx, cy + 4 * sc), h=2.2 * sc)
        text(sp, f"i = 10,5 % (6°); {nfl(b, stage)} эт.", (cx, cy), h=2.0 * sc)
        text(sp, f"конёк {fm(roof_hi(b, stage) / 1000, 3)}; карниз {fm((slab_top(b, stage) + EAVE) / 1000, 3)}", (cx, cy - 4 * sc), h=2.0 * sc)
        for (xa, ya) in [(x0 + 1200, y0 + 900)] + ([(x0 + 5000, y0 + 900), (x0 + 11000, y0 + 900)] if b == "G" else []):
            rect(sp, xa + ox, ya + oy, xa + 600 + ox, ya + 600 + oy, "AR_ROOF")
            line(sp, (xa + ox, ya + oy), (xa + 600 + ox, ya + 600 + oy), "AR_ROOF")
        chain(sp, [x0 + ox, x1 + ox], y0 + oy, y0 - 4 * sc + oy, sc, True)
        chain(sp, [y0 + oy, y1 + oy], x1 + ox, x1 + 5 * sc + ox, sc, False)
    if stage == 2:
        rect(sp, 20400 + ox, 10140 + oy, 27800 + ox, 11540 + oy, "AR_ROOF", lt="DASH", ltscale=sc / 6)
        text(sp, "навес наружной лестницы", (24300 + ox, 12100 + oy), h=1.8 * sc)
