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
    # lift shaft symbol
    q = M.LIFT["cabin"]
    rect(sp, q[0] + ox, q[1] + oy, q[2] + ox, q[3] + oy, "AR_STAIRS")
    L(q[0], q[1], q[2], q[3]); L(q[0], q[3], q[2], q[1])
    # external escape stair (built at stage 2): landing over the отмостка at +3,450, flight along the SW fence
    e = M.ESC
    if stage == 2:
        l = e["landing"]
        rect(sp, l[0] + ox, l[1] + oy, l[2] + ox, l[3] + oy, "AR_STAIRS", lt="DASH" if fl == 1 else None)
        yb = e["y_top"] + 2 * e["tread"]
        for i in range(3):
            y = e["y_top"] + i * e["tread"]
            L(e["x0"], y, e["x1"], y)
        L(e["x0"], e["y_top"], e["x0"], yb + 200); L(e["x1"], e["y_top"], e["x1"], yb + 200)
        xm = (e["x0"] + e["x1"]) / 2
        pline(sp, [(e["x0"] - 150 + ox, yb + 130 + oy), (xm - 120 + ox, yb + 130 + oy), (xm - 40 + ox, yb + 330 + oy), (xm + 40 + ox, yb - 70 + oy),
                   (xm + 120 + ox, yb + 130 + oy), (e["x1"] + 150 + ox, yb + 130 + oy)], "AR_STAIRS")
        text(sp, "наружная лестница (этап 2), вниз во двор: 25×150, b = 1,0 м — см. листы 3, 24" if fl == 2 else
             "площадка наружной лестницы на отм. +3,450 (пунктир) — см. лист 13", (30250 + ox, 11000 + oy), h=1.5 * sc, layer="AR_STAIRS", align="MIDDLE_LEFT")


def draw_house_stair(sp, fl, off, sc, stage):
    h = M.HSTAIR
    ox, oy = off
    lt = "DASH" if stage == 1 else None

    def L(x0, y0, x1, y1):
        line(sp, (x0 + ox, y0 + oy), (x1 + ox, y1 + oy), "AR_STAIRS", lt=lt, ltscale=sc / 12)
    xa, xb = h["x_run"]
    for (ya, yb) in (h["y1"], h["y2"]):
        for i in range(9):
            L(xb - i * h["tread"], ya, xb - i * h["tread"], yb)
        L(xa, ya, xb, ya); L(xa, yb, xb, yb)
    L(h["x_mid"][0], h["y1"][0], xa, h["y1"][0])
    ym = (h["y1"][0] + h["y1"][1]) / 2 if fl == 1 else (h["y2"][0] + h["y2"][1]) / 2
    L(xb + 150, ym, xa + 200, ym)
    if fl == 1:
        pline(sp, [(xa + 450 + ox, ym - 100 + oy), (xa + 200 + ox, ym + oy), (xa + 450 + ox, ym + 100 + oy)], "AR_STAIRS")
    else:
        pline(sp, [(xb - 100 + ox, ym - 100 + oy), (xb + 150 + ox, ym + oy), (xb - 100 + ox, ym + 100 + oy)], "AR_STAIRS")
    text(sp, ("вверх" if fl == 1 else "вниз") + ("; этап 2" if stage == 1 else ""), (h["x_land"][0] + 450 + ox, ym + 250 + oy), h=1.6 * sc, layer="AR_STAIRS")
    text(sp, "18×172; 240", ((xa + xb) / 2 + ox, h["y1"][1] + 50 + oy), h=1.3 * sc, layer="AR_STAIRS")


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
        small = min(w, h) < 13 * sc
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
    if "H" in blocks:
        draw_house_stair(sp, fl, off, sc, stage)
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
            if b not in blocks:
                x0, y0, x1, y1 = d["r"]
                rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, "AR_THIN", lt="DASH", ltscale=sc / 6)
                text(sp, d["name"], ((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy), h=2.2 * sc, layer="AR_THIN")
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
KG_INNER = [("h", 1800, [10510, 16430, 16810, 19210, 19330, 20900, 21020, 22730, 23110, 26800, 26920, 29030]),
            ("h", 8650, [10510, 16430, 16810, 22730, 23110, 29030]),
            ("v", 11700, [1380, 4380, 4760, 9760]),
            ("v", 5750, [1380, 4280, 4380, 5880, 6260, 7260, 7380, 8500, 8600, 10860]),
            ("h", 8750, [2880, 4480, 4580, 6500, 6600, 9700]),
            ("v", 4300, [8600, 9800, 9900, 10860]), ("h", 5500, [2880, 4480, 4600, 9700])]
KG_INNER2 = KG_INNER[:3] + [("v", 4250, [1380, 4280, 4380, 5880, 6260, 8450, 8570, 10860]), ("h", 10450, [2880, 7000, 7120, 8320, 8440, 9700]),
                            ("h", 1800, [2880, 3680, 3800, 9700])]
KG_POS1 = {108: (3620, 4980), 109: (7300, 4900), 110: (9000, 2900), 111: (3900, 2900), 112: (7500, 9600), 113: (3300, 9450), 114: (3180, 10480),
           115: (5540, 9800), 116: (5050, 6960), 117: (3300, 6800), 118: (9070, 6820),
           101: (13550, 7300), 102: (15600, 2700), 103: (18010, 3100), 104: (20115, 3100), 105: (21875, 3100), 106: (25300, 3100), 107: (27975, 3100)}
KG_POS2 = {208: (6000, 5350), 209: (9000, 2900), 210: (3280, 3900), 211: (5300, 7050), 212: (5300, 9850), 213: (7720, 9300), 214: (8900, 8600),
           215: (9070, 9900), 216: (9070, 6820),
           201: (13550, 7300), 202: (15600, 2700), 203: (18010, 3100), 204: (20115, 3100), 205: (21875, 3100), 206: (25300, 3100), 207: (27975, 3100)}
H_INNER = [("h", 11850, [1880, 5600, 5980, 7480, 7600, 11120]), ("h", 18250, [5980, 11120]),
           ("v", 2300, [11670, 14000, 14120, 15260, 15380, 18490]), ("v", 10700, [11670, 14080, 14200, 18490])]
H_INNER2 = H_INNER + [("v", 6400, [14320, 15380, 15500, 18490]), ("h", 14900, [5980, 8700, 8820, 11120])]
H_POS = {1: (4250, 15750), 2: (3740, 12900), 3: (9400, 12900), 4: (2740, 14700), 5: (6800, 13000), 6: (9300, 17300)}
H_POS2 = {7: (4250, 15750), 8: (3740, 12900), 9: (2740, 14700), 10: (6800, 13000), 11: (9400, 12900), 12: (6800, 14850), 13: (9900, 16500)}

# =============================================================================
# heights, facades, sections, roofs
# =============================================================================
SLOPE = math.tan(math.radians(6.0))
ROOF = {"G": dict(axis="y", low=+1), "S": dict(axis="x", low=-1), "H": dict(axis="y", low=+1)}
GR = M.GROUND * 1000
EAVE = 450


def nfl(b, stage):
    return min(stage, len(M.BLOCKS[b]["floors"]))


def storey(b):
    return (M.H_STOREY if b == "H" else M.KG_STOREY) * 1000


def slab_top(b, stage):
    clear = M.H_CLEAR if b == "H" else M.KG_CLEAR
    return (nfl(b, stage) - 1) * storey(b) + (clear + M.SLAB) * 1000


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
    return 0.0 if fl == 1 else storey(b)


def slab_holes(b, axis, coord, fl, n):
    """Openings in the floor slab above floor fl along the section line (stair wells, lift shaft)."""
    if fl >= n:
        return []
    out = []
    if b == "H":
        h = M.HSTAIR
        if axis == "x" and h["y1"][0] < coord < h["y2"][1]:
            out.append((h["x_mid"][0], h["x_run"][1]))
        if axis == "y" and h["x_mid"][0] < coord < h["x_run"][1]:
            out.append((h["y1"][0], h["y2"][1]))
    if b == "S":
        q = M.LIFT["r"]
        if axis == "x" and q[1] < coord < q[3]:
            out.append((q[0], q[2]))
        if axis == "y" and q[0] < coord < q[2]:
            out.append((q[1], q[3]))
        if axis == "x" and 1380 < coord < 4280:
            out.append((3800, 8300))
    return out


VIEWS = {  # name: (u-function, depth-function(block rect)->distance, wall ori, face selector)
    "SE": dict(u=lambda x, y: -x, depth=lambda r: -r[3], ori="h", face=lambda o, r: o["c1"] == r[3], rng=lambda r: (-r[2], -r[0]), title="Фасад 6–1 (юго-восточный, дворовый)"),
    "NW": dict(u=lambda x, y: x, depth=lambda r: r[1], ori="h", face=lambda o, r: o["c0"] == r[1], rng=lambda r: (r[0], r[2]), title="Фасад 1–6 (северо-западный, вдоль границы; высокие окна)"),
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
    # external escape stair (stage 2)
    if stage == 2 and view in ("SE", "SW"):
        e = M.ESC
        l = e["landing"]
        zt = M.KG_STOREY * 1000
        n = e["risers"]
        if view == "SE":      # flight seen frontally, landing in profile along the facade
            ua, ub = -l[2], -l[0]
            pline(sp, [(ua + ox, zt + oy), (ub + ox, zt + oy)], "AR_STAIRS", lw=50)
            pline(sp, [(ua + ox, zt - 150 + oy), (ub + ox, zt - 150 + oy)], "AR_STAIRS")
            pline(sp, [(ua + ox, zt + 1200 + oy), (ub + ox, zt + 1200 + oy)], "AR_STAIRS")
            pline(sp, [(ua - 150 + ox, zt + 2550 + oy), (ub + 150 + ox, zt + 2650 + oy)], "AR_ROOF", lw=35)
            for i in range(n + 1):
                z = zt - i * e["riser"]
                line(sp, (-e["x1"] + ox, z + oy), (-e["x0"] + ox, z + oy), "AR_STAIRS")
            for x in (e["x1"], e["x0"], l[0] + 60):
                line(sp, (-x + ox, GR + oy), (-x + ox, zt + 2600 + oy), "AR_STAIRS")
            text(sp, "нар. лестница", (-(e["x0"] + e["x1"]) / 2 + 900 + ox, zt + 3050 + oy), h=1.4 * sc)
        else:                 # SW view: flight in profile, running away from the facade
            pts = [(l[1], zt), (e["y_top"], zt)]
            for i in range(n):
                y = e["y_top"] + i * e["tread"]
                pts += [(y, zt - (i + 1) * e["riser"])]
                if i < n - 1:
                    pts += [(y + e["tread"], zt - (i + 1) * e["riser"])]
            yb = e["y_top"] + (n - 1) * e["tread"]
            pline(sp, [(u + ox, z + oy) for u, z in pts], "AR_STAIRS", lw=35)
            pline(sp, [(l[1] + ox, zt + 1200 + oy), (e["y_top"] + ox, zt + 1200 + oy), (yb + ox, GR + 1200 + oy)], "AR_STAIRS")
            pline(sp, [(l[1] - 100 + ox, zt + 2650 + oy), (e["y_top"] + ox, zt + 2600 + oy), (yb + 300 + ox, GR + 2650 + oy)], "AR_ROOF", lw=35)
            for y in (e["y_top"], e["y_top"] + 12 * e["tread"]):
                line(sp, (y + ox, GR + oy), (y + ox, zt - (0 if y == e["y_top"] else 12 * e["riser"]) + oy), "AR_STAIRS")
            text(sp, "наружная лестница 25×150, навес (на переднем плане)", (e["y_top"] + 3000 + ox, zt + 3900 + oy), h=1.4 * sc)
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
                fbu = storey(b) - clear - 220
                zb = (GR - 1200 if w["kind"] != "part" else 0) if fl == 1 else zf - fbu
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
            # slab over this floor (with stair / lift openings)
            holes = sorted(slab_holes(b, axis, coord, fl, n))
            edges = [u0 + 130] + [v for hh in holes for v in hh] + [u1 - 130]
            for k in range(0, len(edges), 2):
                sl = [(edges[k], zc), (edges[k + 1], zc), (edges[k + 1], zc + 220), (edges[k], zc + 220)]
                hatch_poly(sp, [(u + ox, z + oy) for u, z in sl], solid=True, color=252, layer="AR_HATCH")
                pline(sp, [(u + ox, z + oy) for u, z in sl], "AR_WALLS_BEARING", close=True, lw=35)
            if fl < n:
                zn = floor_z(b, fl + 1)
                edges = [u0 + M.T] + [v for hh in holes for v in hh] + [u1 - M.T]
                for k in range(0, len(edges), 2):
                    fb = [(edges[k], zc + 220), (edges[k + 1], zc + 220), (edges[k + 1], zn), (edges[k], zn)]
                    hatch_poly(sp, [(u + ox, z + oy) for u, z in fb], pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
                    line(sp, (edges[k] + ox, zn + oy), (edges[k + 1] + ox, zn + oy), "AR_WALLS_BEARING", lw=35)
            # lift in section
            q = M.LIFT["r"]; cb = M.LIFT["cabin"]
            if b == "S" and axis == "x" and q[1] < coord < q[3]:
                for xx in (cb[0], cb[2]):
                    line(sp, (xx + ox, zf + oy), (xx + ox, zc + oy), "AR_STAIRS", lt="DASH", ltscale=sc / 8)
                if n == 2:
                    rect(sp, cb[0] + ox, zf + 900 + oy, cb[2] + ox, zf + 1900 + oy, "AR_STAIRS", lw=35)
                    line(sp, (cb[0] + ox, zf + 900 + oy), (cb[2] + ox, zf + 1900 + oy), "AR_STAIRS")
                if fl == 1:
                    text(sp, "подъёмник 100 кг" if n == 2 else "шахта (подъёмник — этап 2)", ((cb[0] + cb[2]) / 2 + ox, zf + 1750 + oy), h=1.1 * sc, layer="AR_STAIRS")
            # house stair in section (flight 1 cut along, flight 2 beyond)
            hs = M.HSTAIR
            if b == "H" and axis == "x" and hs["y1"][0] < coord < hs["y2"][1] and fl == 1 and n == 2:
                xb_, xa_ = hs["x_run"][1], hs["x_run"][0]
                p1 = [(xb_, 0)]; p2 = [(xa_, 9 * hs["riser"])]
                for i in range(9):
                    p1 += [(xb_ - i * hs["tread"], (i + 1) * hs["riser"])]
                    if i < 8: p1 += [(xb_ - (i + 1) * hs["tread"], (i + 1) * hs["riser"])]
                    p2 += [(xa_ + i * hs["tread"], (10 + i) * hs["riser"])]
                    if i < 8: p2 += [(xa_ + (i + 1) * hs["tread"], (10 + i) * hs["riser"])]
                p1 += [(hs["x_mid"][0], 9 * hs["riser"])]
                pline(sp, [(u + ox, z + oy) for u, z in p1], "AR_STAIRS", lw=50)
                pline(sp, [(u + ox, z + oy) for u, z in p2], "AR_STAIRS")
                pline(sp, [(xb_ + ox, 900 + oy), (xa_ + ox, 9 * hs["riser"] + 900 + oy)], "AR_STAIRS")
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
    zs = thin_marks(zs, 4.2 * sc, prio=(0.0,) + tuple(floor_z(b, 2) for b in blocks if nfl(b, stage) == 2))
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
        e = M.ESC; l = e["landing"]
        rect(sp, l[0] - 150 + ox, l[1] + oy, 30000 + ox, l[3] + 150 + oy, "AR_ROOF", lt="DASH", ltscale=sc / 6)
        rect(sp, e["x0"] - 150 + ox, l[3] + oy, 30000 + ox, e["y_top"] + 24 * e["tread"] + 300 + oy, "AR_ROOF", lt="DASH", ltscale=sc / 6)
        text(sp, "навес наружной лестницы", (e["x0"] - 2 * sc + ox, 14500 + oy), h=1.8 * sc, rot=90)
    # house roof drainage on its own strip: gutter - 2 downpipes - tray along the SE boundary - outlet to the street
    hx0, hy0, hx1, hy1 = M.BLOCKS["H"]["r"]
    pline(sp, [(hx1 - 400 + ox, hy1 + 300 + oy), (hx1 - 400 + ox, 19600 + oy), (300 + ox, 19600 + oy)], "AR_ROOF", color=5, lt="DASH", ltscale=sc / 8)
    pline(sp, [(hx0 + 400 + ox, hy1 + 300 + oy), (hx0 + 400 + ox, 19600 + oy)], "AR_ROOF", color=5, lt="DASH", ltscale=sc / 8)
    hatch_poly(sp, [(300 + ox, 19600 + oy), (300 + 4 * sc + ox, 19600 + 1.2 * sc + oy), (300 + 4 * sc + ox, 19600 - 1.2 * sc + oy)], solid=True, color=5, layer="AR_ROOF")
    text(sp, "лоток 200×150, i = 0,005 → выпуск в уличный арык", (6500 + ox, 19600 - 2.6 * sc + oy), h=1.6 * sc, color=5)
