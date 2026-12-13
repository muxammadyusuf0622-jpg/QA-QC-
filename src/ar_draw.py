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


def draw_house_stair(sp, fl, off, sc, stage):
    """Place reserved for the stair to the future 2nd storey (not built now)."""
    ox, oy = off
    q = M.HSTAIR["zone"]
    rect(sp, q[0] + ox, q[1] + oy, q[2] + ox, q[3] + oy, "AR_STAIRS", lt="DASH", ltscale=sc / 12)
    line(sp, (q[0] + ox, q[1] + oy), (q[2] + ox, q[3] + oy), "AR_STAIRS", lt="DASH", ltscale=sc / 12)
    ym = (q[1] + q[3]) / 2 + oy
    pline(sp, [(q[2] - 200 + ox, ym), (q[0] + 200 + ox, ym), (q[0] + 500 + ox, ym + 150), (q[0] + 200 + ox, ym), (q[0] + 500 + ox, ym - 150)], "AR_STAIRS")
    text(sp, "место лестницы (след. этап)", ((q[0] + q[2]) / 2 + ox + 3 * sc, (q[1] + q[3]) / 2 - 2.2 * sc + oy), h=1.2 * sc, layer="AR_STAIRS")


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
            e2 = ext + EX(sides, b, sx)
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
                        line(sp, (q[0] + 300 * k + ox, q[1] + oy), (q[0] + 300 * k + ox, q[3] + oy), "AR_STAIRS")
                else:
                    for k in (1, 2):
                        line(sp, (q[0] + ox, q[1] + 300 * k + oy), (q[2] + ox, q[1] + 300 * k + oy), "AR_STAIRS")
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


KG_SIDES = {"G": dict(x="bottom", y="left", dx=["bottom", "top"], dy=["left", "right"], ex={"left": 1700, "bottom": 1200})}
H_SIDES = {"H": dict(x="bottom", y="left", dx=["bottom", "top"], dy=["left", "right"], ex={"left": 1400, "bottom": 1200})}
KG_INNER = [("v", 1850, [4380, 7940, 8060, 9940, 10060, 11810, 12190, 13940, 14060, 15940, 16060, 19620]),
            ("v", 5900, [4380, 5940, 6060, 7940, 8060, 9940, 10060, 11810, 12190, 13940, 14060, 15940, 16060, 17940, 18060, 19620]),
            ("v", 9000, [4380, 11810, 12190, 19620]),
            ("h", 19300, [380, 3620, 4000, 6420, 6800, 12820]), ("h", 8350, [380, 2200, 2320, 3620])]
KG_POS1 = {101: (9800, 13300), 102: (9800, 10700), 112: (2970, 9600), 103: (4900, 13100), 104: (4900, 10900), 105: (4900, 17000), 106: (4900, 15000),
           107: (4600, 18650), 108: (4900, 7000), 109: (4900, 9000), 110: (4600, 5050), 113: (1350, 14850), 114: (1100, 13250), 115: (1000, 10900),
           116: (1400, 8950), 111: (2300, 18300), 117: (2300, 6300)}
H_INNER = [("v", 26400, [2590, 8210, 8590, 11010, 11390, 17410]), ("v", 29100, [2590, 8210, 8590, 11010, 11390, 17410]),
           ("h", 16700, [23380, 26940, 27060, 29620]), ("h", 3000, [23380, 26940, 27060, 29620]), ("h", 10700, [23380, 27940, 28060, 29620])]
H_POS = {1: (24900, 10050), 2: (24500, 16000), 3: (28000, 12900), 4: (28550, 9850), 5: (24000, 4100), 6: (28150, 5400)}


# =============================================================================
# heights, facades, sections, roofs (gable roofs, ridge along Y for both blocks)
# =============================================================================
SLOPE = math.tan(math.radians(M.PITCH))
GR = M.GROUND * 1000
EAVE = 300          # top of the wall plate above the slab
OVH = {"G": (0, 500), "H": (500, 0)}          # eaves overhang at x-low / x-high (0 on the street line and on the plot boundary)
GOV = {"G": (300, 0), "H": (300, 300)}        # gable overhang at y-low / y-high (0 on the SE boundary: fire-wall parapet)


def nfl(b, stage=1):
    return 1


def storey(b):
    return (M.H_STOREY if b == "H" else M.KG_STOREY) * 1000


def clear_h(b):
    return (M.H_CLEAR if b == "H" else M.KG_CLEAR) * 1000


def slab_top(b, stage=1):
    return clear_h(b) + M.SLAB * 1000


def ridge_x(b):
    r = M.BLOCKS[b]["r"]
    return (r[0] + r[2]) / 2


def roof_z(b, x):
    """Top of the roof covering at plan coordinate x (ridge along Y)."""
    r = M.BLOCKS[b]["r"]
    return slab_top(b) + EAVE + ((r[2] - r[0]) / 2 - abs(x - ridge_x(b))) * SLOPE


def eave_z(b):
    return slab_top(b) + EAVE


def roof_hi(b, stage=1):
    return roof_z(b, ridge_x(b))


def floor_z(b, fl):
    return 0.0


def slab_holes(b, axis, coord):
    """Opening left in the house slab for the future stair."""
    if b != "H":
        return []
    q = M.HSTAIR["zone"]
    if axis == "x" and q[1] < coord < q[3]:
        return [(q[0], q[2])]
    if axis == "y" and q[0] < coord < q[2]:
        return [(q[1], q[3])]
    return []


VIEWS = {  # u = horizontal coordinate of the view, depth = sorting distance, ori = orientation of the walls seen frontally
    "SE": dict(u=lambda x, y: -x, depth=lambda r: -r[3], ori="h", face=lambda o, r: o["c1"] == r[3], rng=lambda r: (-r[2], -r[0]), title="Юго-восточный фасад (со стороны соседнего участка)"),
    "NW": dict(u=lambda x, y: x, depth=lambda r: r[1], ori="h", face=lambda o, r: o["c0"] == r[1], rng=lambda r: (r[0], r[2]), title="Северо-западный фасад (со стороны проезда)"),
    "NE": dict(u=lambda x, y: -y, depth=lambda r: r[0], ori="v", face=lambda o, r: o["c0"] == r[0], rng=lambda r: (-r[3], -r[1]), title="Северо-восточный фасад (со стороны улицы)"),
    "SW": dict(u=lambda x, y: y, depth=lambda r: -r[2], ori="v", face=lambda o, r: o["c1"] == r[2], rng=lambda r: (r[1], r[3]), title="Юго-западный фасад"),
}


def thin_marks(zs, dmin, prio=(0.0,)):
    """Drop level marks closer than dmin; prio levels always stay."""
    zs = sorted(set(zs))
    keep = [z for z in zs if z in prio]
    for z in zs:
        if all(abs(z - k) >= dmin for k in keep):
            keep.append(z)
    return sorted(keep)


def _poly(sp, pts, off, layer, lw=None, fill=None, pattern=None, scale=1, angle=0):
    q = [(u + off[0], z + off[1]) for u, z in pts]
    if fill is not None:
        hatch_poly(sp, q, solid=True, color=fill, layer="AR_HATCH")
    if pattern:
        hatch_poly(sp, q, pattern=pattern, scale=scale, angle=angle, layer="AR_HATCH")
    if lw:
        pline(sp, q, layer, close=True, lw=lw)
    else:
        pline(sp, q, layer, close=True)


def draw_facade(sp, view, blocks=None, off=(0, 0), sc=100, names=True):
    V = VIEWS[view]
    ox, oy = off
    blocks = sorted(blocks or M.BLOCKS, key=lambda b: -V["depth"](M.BLOCKS[b]["r"]))   # far -> near
    umin = min(V["rng"](M.BLOCKS[b]["r"])[0] for b in blocks); umax = max(V["rng"](M.BLOCKS[b]["r"])[1] for b in blocks)
    line(sp, (umin - 2500 + ox, GR + oy), (umax + 2500 + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        u0, u1 = V["rng"](r)
        ez, rz = eave_z(b), roof_hi(b)
        if V["ori"] == "h":      # gable end: roof profile
            um = V["u"](ridge_x(b), 0)
            par = 450 if (b == "G" and view == "SE") else 0
            body = [(u0, GR), (u1, GR), (u1, ez + par), (um, rz + par), (u0, ez + par)]
            _poly(sp, body, off, "AR_WALLS_BEARING", lw=50, fill=255)
            oa, ob = OVH[b] if view == "NW" else OVH[b][::-1]
            if par:
                oa = ob = 0
                pline(sp, [(u0 + ox, ez + par + 60 + oy), (um + ox, rz + par + 60 + oy), (u1 + ox, ez + par + 60 + oy)], "AR_ROOF", lw=50)
            pr = [(u0 - oa, ez - oa * SLOPE), (um, rz), (u1 + ob, ez - ob * SLOPE)]
            pline(sp, [(u + ox, z + oy) for u, z in pr], "AR_ROOF", lw=70)
            pline(sp, [(u + ox, z - 150 + oy) for u, z in pr], "AR_ROOF")
            line(sp, (u0 + ox, slab_top(b) + oy), (u1 + ox, slab_top(b) + oy), "AR_THIN")
            if not par:
                sp.add_circle((um + ox, (ez + rz) / 2 + oy), 250, dxfattribs={"layer": "AR_OPENINGS"})   # attic vent
        else:                    # eaves side: roof slope seen frontally
            ga, gb = GOV[b] if view == "SW" else GOV[b][::-1]
            near_low = (view == "NE")
            ov = OVH[b][0] if near_low else OVH[b][1]
            body = [(u0, GR), (u1, GR), (u1, ez), (u0, ez)]
            _poly(sp, body, off, "AR_WALLS_BEARING", lw=50, fill=255)
            rp = [(u0 - ga, ez - ov * SLOPE), (u1 + gb, ez - ov * SLOPE), (u1 + gb, rz), (u0 - ga, rz)]
            _poly(sp, rp, off, "AR_ROOF", lw=35, fill=255, pattern="LINE", scale=sc * 0.9, angle=90)
            line(sp, (u0 - ga + ox, ez - ov * SLOPE - 120 + oy), (u1 + gb + ox, ez - ov * SLOPE - 120 + oy), "AR_ROOF", lw=50)   # gutter
            if b == "G":      # fire-wall parapet on the SE boundary seen from the side
                pa = u0 if view == "NE" else u1 - 380
                _poly(sp, [(pa, ez), (pa + 380, ez), (pa + 380, rz + 450), (pa, rz + 450)], off, "AR_WALLS_BEARING", lw=50, fill=255)
            if b == "G" and view == "SW":      # playground paving raised to the door thresholds
                line(sp, (u0 + ox, M.PG_LEVEL * 1000 + oy), (u1 + ox, M.PG_LEVEL * 1000 + oy), "AR_WALLS_BEARING", lw=70)
                text(sp, "покрытие площадки у корпуса −0,020", ((u0 + u1) / 2 + ox, M.PG_LEVEL * 1000 - 2.2 * sc + oy), h=1.5 * sc)
        # plinth
        pl = [(u0, GR), (u1, GR), (u1, 0), (u0, 0)]
        hatch_poly(sp, [(u + ox, z + oy) for u, z in pl], pattern="AR-B816", scale=sc * 0.012, layer="AR_HATCH")
        line(sp, (u0 + ox, oy), (u1 + ox, oy), "AR_THIN")
        # openings on the visible face
        nop = 0
        for o in M.O:
            if o["b"] != b or o["ori"] != V["ori"] or not V["face"](o, r) or not o["ext"]:
                continue
            nop += 1
            ua, ub = sorted((V["u"](o["a0"], o["a0"]), V["u"](o["a1"], o["a1"])))
            door = o["typ"] == "door"
            z0 = 0 if door else o["sill"]; z1 = o["h"] if door else o["sill"] + o["h"]
            _poly(sp, [(ua, z0), (ub, z0), (ub, z1), (ua, z1)], off, "AR_OPENINGS", lw=35, fill=254)
            if not door:
                n = max(1, round((ub - ua) / 1000))
                for i in range(1, n):
                    line(sp, (ua + (ub - ua) * i / n + ox, z0 + oy), (ua + (ub - ua) * i / n + ox, z1 + oy), "AR_OPENINGS")
                if z1 - z0 > 1000:
                    line(sp, (ua + ox, z1 - 450 + oy), (ub + ox, z1 - 450 + oy), "AR_OPENINGS")
            else:
                for k in range(o["leaves"]):
                    w_ = (ub - ua) / o["leaves"]
                    rect(sp, ua + k * w_ + 100 + ox, z0 + 100 + oy, ua + (k + 1) * w_ - 100 + ox, z1 - 100 + oy, "AR_OPENINGS")
            text(sp, o["mark"], ((ua + ub) / 2 + ox, z1 + 2.2 * sc + oy), h=1.6 * sc, color=5)
        # porches seen in this view
        for pb_, q, lab, kind in M.PORCH:
            if pb_ != b:
                continue
            if V["ori"] == "v":
                near = (q[2] <= r[0] + 1) if view == "NE" else (q[0] >= r[2] - 1)
                ua, ub = sorted((V["u"](0, q[1]), V["u"](0, q[3])))
            else:
                near = (q[3] <= r[1] + 1) if view == "NW" else (q[1] >= r[3] - 1)
                ua, ub = sorted((V["u"](q[0], 0), V["u"](q[2], 0)))
            if near:
                if kind == "ramp":
                    _poly(sp, [(ua, GR), (ub, GR), (ub, -20)], off, "AR_STAIRS", fill=255)
                    pline(sp, [(ua + ox, GR + 900 + oy), (ub + ox, 880 + oy)], "AR_STAIRS")
                else:
                    _poly(sp, [(ua, GR), (ub, GR), (ub, -20), (ua, -20)], off, "AR_STAIRS", fill=255)
                    line(sp, (ua + ox, -160 + oy), (ub + ox, -160 + oy), "AR_STAIRS")
        if names:
            t = M.BLOCKS[b]["name"] + ("" if nop else " — глухая стена (без проёмов)")
            text(sp, t, ((u0 + u1) / 2 + ox, GR - (4 + 3.2 * blocks.index(b)) * sc + oy), h=1.9 * sc)
    zs = [0.0] + [v for b in blocks for v in (eave_z(b), roof_hi(b))]
    marks = thin_marks(zs, 3.0 * sc)
    line(sp, (umin - 2400 + ox, GR + oy), (umin - 600 + ox, GR + oy), "AR_THIN")
    level_mark(sp, (umin - 1200 + ox, GR + oy), GR / 1000, s=sc, h=2.0, left=True)
    prev = -1e9; sh = 0
    for z in marks:
        sh = (0 if sh else 17 * sc) if z - prev < 8 * sc else 0
        prev = z
        line(sp, (umax + 700 + ox, z + oy), (umax + 2600 + sh + ox, z + oy), "AR_THIN")
        level_mark(sp, (umax + 2000 + sh + ox, z + oy), z / 1000, s=sc, h=2.0)
    return umin, umax


def cut_walls(axis, coord, b, fl=1):
    out = []
    for w in M.W:
        if w["b"] != b:
            continue
        x0, y0, x1, y1 = w["r"]
        if axis == "x" and y0 < coord < y1:
            out.append((x0, x1, w))
        if axis == "y" and x0 < coord < x1:
            out.append((y0, y1, w))
    return out


def draw_section(sp, axis, coord, blocks, off=(0, 0), sc=100, name="1-1"):
    """axis 'x': cut plane Y=coord, horizontal = X (roof profile).  axis 'y': cut plane X=coord, horizontal = Y."""
    ox, oy = off
    umin, umax = 1e9, -1e9
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        u0, u1 = (r[0], r[2]) if axis == "x" else (r[1], r[3])
        lo, hi = (r[1], r[3]) if axis == "x" else (r[0], r[2])
        if not (lo < coord < hi):
            continue
        umin, umax = min(umin, u0), max(umax, u1)
        clear = clear_h(b); zc = clear; st = slab_top(b)
        gf = [(u0 + M.T, -150), (u1 - M.T, -150), (u1 - M.T, 0), (u0 + M.T, 0)]
        hatch_poly(sp, [(u + ox, z + oy) for u, z in gf], pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
        line(sp, (u0 + M.T + ox, oy), (u1 - M.T + ox, oy), "AR_WALLS_BEARING", lw=35)
        line(sp, (u0 + M.T + ox, -150 + oy), (u1 - M.T + ox, -150 + oy), "AR_THIN")
        ori = "v" if axis == "x" else "h"
        cw = cut_walls(axis, coord, b)
        for a0, a1, w in cw:
            outer = (a0 == u0 or a1 == u1)
            zb = GR - 1200 if w["kind"] != "part" else 0
            zt = zc if w["kind"] == "part" else (st + EAVE if outer else st)
            if outer and axis == "y" and w["kind"] != "part":      # gable wall rises to the roof
                zt = roof_z(b, coord) + (450 if (b == "G" and a1 == u1) else -150)
            segs = [(zb, zt)]
            for o in M.O:
                if o["b"] == b and o["ori"] == ori and o["c0"] == a0 and o["a0"] < coord < o["a1"]:
                    s0 = o["sill"] if o["typ"] == "window" else 0
                    s1 = o["sill"] + o["h"] if o["typ"] == "window" else o["h"]
                    segs = [(zb, s0), (s1, zt)]
                    _poly(sp, [(a0, s1), (a1, s1), (a1, s1 + 220), (a0, s1 + 220)], off, "AR_COLUMNS", fill=251)
                    if o["typ"] == "window":
                        line(sp, ((a0 + a1) / 2 + ox, s0 + oy), ((a0 + a1) / 2 + ox, s1 + oy), "AR_OPENINGS", lw=35)
                    text(sp, o["mark"], ((a0 + a1) / 2 + ox + (6 * sc if a0 == u0 else -6 * sc if a1 == u1 else 5 * sc), (s0 + s1) / 2 + oy), h=1.6 * sc, color=5, rot=90)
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
            if w["kind"] != "part":      # strip footing with pad (schematic, see КЖ)
                la = 0 if a0 == u0 and ((axis == "x" and b == "G") or (axis == "y" and b == "G" and False)) else 310
                lb = 0 if a1 == u1 and ((axis == "x" and b == "H") or (axis == "y" and b == "G")) else 310
                fp = [(a0 - la, GR - 1500), (a1 + lb, GR - 1500), (a1 + lb, GR - 1200), (a0 - la, GR - 1200)]
                _poly(sp, fp, off, "AR_WALLS_BEARING", lw=35, pattern="AR-CONC", scale=sc * 0.012)
        # slab (with the opening for the future house stair)
        holes = sorted(slab_holes(b, axis, coord))
        edges = [u0 + 130] + [v for hh in holes for v in hh] + [u1 - 130]
        for k in range(0, len(edges), 2):
            _poly(sp, [(edges[k], zc), (edges[k + 1], zc), (edges[k + 1], zc + 220), (edges[k], zc + 220)], off, "AR_WALLS_BEARING", lw=35, fill=252)
        for h0, h1 in holes:
            rect(sp, h0 + ox, zc + 220 + oy, h1 + ox, zc + 260 + oy, "AR_STAIRS")
            text(sp, "проём под лестницу (этап 2), закрыт щитом", ((h0 + h1) / 2 + ox, zc + 6 * sc + oy), h=1.3 * sc, layer="AR_STAIRS")
        # insulation over the slab (cold attic)
        line(sp, (u0 + M.T + ox, zc + 220 + 200 + oy), (u1 - M.T + ox, zc + 220 + 200 + oy), "AR_THIN", lt="DASH", ltscale=sc / 10)
        # room numbers
        for rm in M.rooms(b, 1):
            for q in rm["rects"]:
                qa, qb = (q[0], q[2]) if axis == "x" else (q[1], q[3])
                la, lb = (q[1], q[3]) if axis == "x" else (q[0], q[2])
                if la < coord < lb and qb - qa > 1000:
                    text(sp, str(rm["num"]), ((qa + qb) / 2 + ox, 1500 + oy), h=2.2 * sc)
                    sp.add_circle(((qa + qb) / 2 + ox, 1500 + oy), 2.8 * sc, dxfattribs={"layer": "AR_TEXT"})
        # roof
        ez, rz = eave_z(b), roof_hi(b)
        if axis == "x":
            um = ridge_x(b); oa, ob = OVH[b]
            pr = [(u0 - oa, ez - oa * SLOPE), (um, rz), (u1 + ob, ez - ob * SLOPE)]
            pline(sp, [(u + ox, z + oy) for u, z in pr], "AR_ROOF", lw=70)
            pline(sp, [(u + ox, z - 200 + oy) for u, z in pr], "AR_ROOF")
            # wall plates, ridge post, posts and struts on the inner bearing walls
            inner = [((a0 + a1) / 2) for a0, a1, w in cw if w["kind"] != "part" and a0 != u0 and a1 != u1]
            for uu in sorted(set(inner + [um])):
                zr = roof_z(b, uu) - 200
                if any(abs(uu - i) < 1 for i in inner) or b == "H":
                    rect(sp, uu - 50 + ox, st + oy, uu + 50 + ox, zr + oy, "AR_ROOF")
            if b == "G":      # ridge carried by struts from the posts on axes 2 and 3
                for i in inner:
                    line(sp, (i + ox, st + 100 + oy), (um + ox, rz - 300 + oy), "AR_ROOF")
            for uu in (u0 + 190, u1 - 190):
                rect(sp, uu - 90 + ox, st + EAVE - 180 + oy, uu + 90 + ox, st + EAVE + oy, "AR_ROOF")
            for side, uu, ov in ((-1, u0, oa), (1, u1, ob)):      # gutters
                gx = uu + side * ov
                sp.add_arc((gx + side * 70 + ox, ez - ov * SLOPE - 60 + oy), 70, 180, 360, dxfattribs={"layer": "AR_ROOF"})
        else:
            zr = roof_z(b, coord)
            ga, gb = GOV[b]
            pline(sp, [(u0 - ga + ox, zr + oy), (u1 + gb + ox, zr + oy)], "AR_ROOF", lw=70)
            pline(sp, [(u0 - ga + ox, zr - 200 + oy), (u1 + gb + ox, zr - 200 + oy)], "AR_ROOF")
            if abs(coord - ridge_x(b)) > 200:
                line(sp, (u0 - ga + ox, rz + oy), (u1 + gb + ox, rz + oy), "AR_ROOF")
            n = max(3, round((u1 - u0) / 3000))
            for i in range(1, n):
                uu = u0 + (u1 - u0) * i / n
                line(sp, (uu + ox, st + oy), (uu + ox, zr - 200 + oy), "AR_ROOF")
        text(sp, M.BLOCKS[b]["name"], ((u0 + u1) / 2 + ox, GR - 2300 + oy), h=2.0 * sc)
        # axes under the section
        axl = M.AXES[b]["x"] if axis == "x" else M.AXES[b]["y"]
        for lab, a in axl:
            line(sp, (a + ox, GR - 2800 + oy), (a + ox, GR - 3600 + oy), "AR_AXES")
            axis_bubble(sp, (a + ox, GR - 3600 - 3.5 * sc + oy), lab, 3.5 * sc, h=2.4 * sc)
        chain(sp, [a + ox for _, a in axl], GR - 2800 + oy, GR - 3100 + oy, sc, True)
        if u0 == umin:
            chain(sp, [z + oy for z in (GR, 0, clear, clear + 220)], u0 + ox, u0 - 900 + ox, sc, False, min_seg=200)
    line(sp, (umin - 2500 + ox, GR + oy), (umin + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    line(sp, (umax + ox, GR + oy), (umax + 3500 + ox, GR + oy), "AR_WALLS_BEARING", lw=70)
    zs = sorted(set([GR, 0.0] + [v for b in blocks for v in (clear_h(b), slab_top(b), eave_z(b), roof_hi(b))]))
    prev = -1e9; sh = 0
    for z in zs:
        sh = (0 if sh else 12 * sc) if z - prev < 8 * sc else 0
        prev = z
        line(sp, (umax + 700 + ox, z + oy), (umax + 2600 + sh + ox, z + oy), "AR_THIN")
        level_mark(sp, (umax + 2000 + sh + ox, z + oy), z / 1000, s=sc, h=2.0)
    if "G" in blocks and axis == "x":
        line(sp, (umax + ox, M.PG_LEVEL * 1000 + oy), (umax + 3500 + ox, M.PG_LEVEL * 1000 + oy), "AR_WALLS_BEARING", lw=50)
        text(sp, "площадка −0,020", (umax + 1900 + ox, M.PG_LEVEL * 1000 - 2.4 * sc + oy), h=1.5 * sc)
    return umin, umax


def _arrow(sp, a, b, off, sc):
    (ax, ay), (bx, by) = a, b
    ox, oy = off
    pline(sp, [(ax + ox, ay + oy), (bx + ox, by + oy)], "AR_TEXT", lw=35)
    dx, dy = (bx - ax), (by - ay); L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
    hatch_poly(sp, [(bx + ox, by + oy), (bx - dx * 4 * sc - dy * 1.2 * sc + ox, by - dy * 4 * sc + dx * 1.2 * sc + oy),
                    (bx - dx * 4 * sc + dy * 1.2 * sc + ox, by - dy * 4 * sc - dx * 1.2 * sc + oy)], solid=True, color=7, layer="AR_TEXT")


def draw_roof(sp, off=(0, 0), sc=200, blocks=None):
    ox, oy = off
    for b in (blocks or M.BLOCKS):
        d = M.BLOCKS[b]
        x0, y0, x1, y1 = d["r"]
        xm = ridge_x(b)
        oa, ob = OVH[b]; ga, gb = GOV[b]
        ex0, ex1, ey0, ey1 = x0 - oa, x1 + ob, y0 - ga, y1 + gb
        hatch_poly(sp, [(ex0 + ox, ey0 + oy), (ex1 + ox, ey0 + oy), (ex1 + ox, ey1 + oy), (ex0 + ox, ey1 + oy)], pattern="LINE", scale=sc * 1.2, angle=0, layer="AR_HATCH")
        rect(sp, ex0 + ox, ey0 + oy, ex1 + ox, ey1 + oy, "AR_ROOF", lw=35)
        rect(sp, x0 + ox, y0 + oy, x1 + ox, y1 + oy, "AR_WALLS_BEARING", lt="DASH", ltscale=sc / 8)
        line(sp, (xm + ox, ey0 + oy), (xm + ox, ey1 + oy), "AR_ROOF", lw=70)                    # ridge
        for xe, ov, sg in ((ex0, oa, 1), (ex1, ob, -1)):                                      # gutters and downpipes (inside the wall line where there is no overhang)
            xg = xe + (0 if ov else sg * 190)
            pline(sp, [(xg + ox, ey0 + oy), (xg + ox, ey1 + oy)], "AR_ROOF", lw=100, color=5)
            for yy in (y0 + 500, y1 - 500):
                sp.add_circle((xg + ox, yy + oy), 1.2 * sc, dxfattribs={"layer": "AR_ROOF", "color": 5})
        if b == "G":                                                                          # fire-wall parapet on the SE boundary
            hatch_poly(sp, [(x0 + ox, y1 - 380 + oy), (x1 + ox, y1 - 380 + oy), (x1 + ox, y1 + oy), (x0 + ox, y1 + oy)], solid=True, color=253, layer="AR_HATCH")
            rect(sp, x0 + ox, y1 - 380 + oy, x1 + ox, y1 + oy, "AR_WALLS_BEARING", lw=35)
        for k, ya in enumerate(((y0 * 3 + y1) / 4, (y0 + y1 * 3) / 4)):
            _arrow(sp, (xm - 600, ya), (x0 + 1200, ya), off, sc)
            _arrow(sp, (xm + 600, ya), (x1 - 1200, ya), off, sc)
        for cx in ((x0 + xm) / 2, (xm + x1) / 2):
            cy = (y0 + y1) / 2
            hatch_poly(sp, [(cx - 11 * sc + ox, cy - 6 * sc + oy), (cx + 11 * sc + ox, cy - 6 * sc + oy), (cx + 11 * sc + ox, cy + 6 * sc + oy), (cx - 11 * sc + ox, cy + 6 * sc + oy)],
                       solid=True, color=255, layer="AR_HATCH")
            text(sp, f"i = {fm(SLOPE * 100, 1)} % ({M.PITCH:g}°)", (cx + ox, cy + 2.5 * sc + oy), h=2.0 * sc)
            text(sp, f"карниз {fm(eave_z(b) / 1000, 3)}", (cx + ox, cy - 2.5 * sc + oy), h=2.0 * sc)
        cy = y0 + (y1 - y0) * 0.5
        text(sp, f"конёк {fm(roof_hi(b) / 1000, 3)}", (xm + 3 * sc + ox, y0 + 12 * sc + oy), h=2.0 * sc, rot=90)
        text(sp, d["name"], (xm + 3 * sc + ox, y1 - 14 * sc + oy), h=2.2 * sc, rot=90)
        for ya in (y0 + 2500,) + ((y1 - 2500,) if b == "G" else ()):                          # attic hatch / vents
            rect(sp, xm + 900 + ox, ya + oy, xm + 1500 + ox, ya + 600 + oy, "AR_ROOF")
            line(sp, (xm + 900 + ox, ya + oy), (xm + 1500 + ox, ya + 600 + oy), "AR_ROOF")
        chain(sp, [x0 + ox, xm + ox, x1 + ox], y0 + oy, y0 - 6 * sc + oy, sc, True)
        chain(sp, [y0 + oy, y1 + oy], x1 + ox, x1 + (8 if b == "G" else 5) * sc + ox, sc, False)
