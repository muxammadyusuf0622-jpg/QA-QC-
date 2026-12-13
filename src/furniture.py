# -*- coding: utf-8 -*-
"""Furniture and equipment (real sizes, mm) for every room; generated per floor; clash checks against door swings."""
from shapely.geometry import box
import model as M

F = []   # dict(b, fl, kind, r, label, layer)


def it(b, fl, kind, x0, y0, x1, y1, label="", san=False):
    F.append(dict(b=b, fl=fl, kind=kind, r=(x0, y0, x1, y1), label=label, san=san))


def table4(b, fl, x0, y0, label="", w=1200, d=600, n=2):
    """child table with chairs (300x300) on both long sides"""
    it(b, fl, "table", x0, y0, x0 + w, y0 + d, label)
    step = w / n
    for i in range(n):
        cx = x0 + step * (i + 0.5)
        it(b, fl, "chair", cx - 150, y0 - 340, cx + 150, y0 - 40)
        it(b, fl, "chair", cx - 150, y0 + d + 40, cx + 150, y0 + d + 340)


G = "G"


def grp(mirror):
    """Group cell 1 (SE half); mirror=True gives group cell 2 (about the axis Б, Y = 12000)."""
    def P(kind, x0, y0, x1, y1, label="", san=False):
        if mirror:
            y0, y1 = 24000 - y1, 24000 - y0
        it(G, 1, kind, x0, y0, x1, y1, label, san)

    def T(x0, y0):
        if mirror:
            y0 = 24000 - y0 - 600
        table4(G, 1, x0, y0, "стол 4-м")
    # group room: 4 tables (16 seats), 5 three-tier pull-out beds (15 places), play carpet
    for x in (8300, 10300):
        for y in (14800, 16500):
            T(x, y)
    P("bed3", 6900, 14050, 7550, 15500, "К3"); P("bed3", 6900, 17500, 7550, 18950, "К3")
    for x in (7700, 9200, 10700):
        P("bed3", x, 18970, x + 1450, 19620, "К3")
    P("carpet", 7800, 17750, 11800, 18900, "ковёр, игровая зона")
    P("desk", 11700, 14100, 12300, 15200, "стол восп.")
    P("counter", 6900, 15600, 7500, 16400, "раздат.")
    P("shelf", 12400, 18500, 12800, 19500, "стеллаж")
    # changing room: 7 two-tier lockers (14 places), bench
    for i in range(7):
        P("locker", 4050 + i * 300, 12190, 4350 + i * 300, 12540)
    P("bench", 4100, 13640, 5200, 13940, "скамья")
    # washroom
    for y in (16120, 16570, 17020, 17470):
        P("basin", 4000, y, 4350, y + 400, san=True)
    P("shower", 5600, 16080, 6400, 16480, "поддон", san=True)
    P("rack", 5650, 17500, 6400, 17650, "", san=True)
    # boys' toilet
    for x in (4050, 4850):
        P("cabin", x, 14060, x + 800, 15060, san=True); P("wc", x + 225, 14100, x + 575, 14550, san=True)
    P("sink", 5900, 14100, 6350, 14600, "слив", san=True)
    # girls' toilet
    for x in (4000, 5600):
        P("cabin", x, 18720, x + 800, 19620, san=True); P("wc", x + 225, 19130, x + 575, 19580, san=True)


grp(False); grp(True)
# medical room with isolator
it(G, 1, "bed", 500, 18920, 2400, 19620, "кушетка")
it(G, 1, "bed", 2920, 17700, 3620, 19600, "койка изол.")
it(G, 1, "desk", 400, 16200, 1000, 17400, "стол врача")
it(G, 1, "basin", 1200, 16060, 1600, 16460, san=True)
it(G, 1, "cab", 1700, 16060, 2400, 16500, "шкаф")
# office
it(G, 1, "desk", 400, 14100, 1000, 15250, "стол")
it(G, 1, "cab", 1500, 15540, 2200, 15940, "шкаф")
# staff WC
it(G, 1, "wc", 400, 11300, 1050, 11660, san=True)
it(G, 1, "basin", 400, 10200, 800, 10650, san=True)
# store
it(G, 1, "shelf", 400, 8080, 800, 9900, "стеллаж")
it(G, 1, "shelf", 820, 9540, 1380, 9940, "")
# kitchen
it(G, 1, "fridge", 400, 4400, 1000, 5000, "хол.")
it(G, 1, "sink", 400, 5600, 1000, 7100, "мойка 3-секц.", san=True)
it(G, 1, "table", 400, 7200, 1000, 7900, "стол")
it(G, 1, "stove", 2980, 4420, 3600, 5220, "плита")
it(G, 1, "table", 3020, 5400, 3620, 6800, "разд. стол")
it(G, 1, "basin", 1400, 7540, 1800, 7940, san=True)
# ---- house
H = "H"
it(H, 1, "cab", 23420, 10410, 24420, 11010, "вешалка")
it(H, 1, "bath", 28080, 8590, 29580, 9290, "ванна", san=True)
it(H, 1, "wc", 28970, 10300, 29620, 10660, san=True)
it(H, 1, "basin", 29220, 9450, 29620, 9950, san=True)
it(H, 1, "stove", 28100, 10450, 28700, 11010, "ст. м.")
it(H, 1, "fridge", 26340, 2620, 26940, 3220, "хол.")
it(H, 1, "sink", 26340, 3300, 26940, 4100, "мойка", san=True)
it(H, 1, "stove", 26340, 4200, 26940, 4800, "плита")
it(H, 1, "table", 26340, 4900, 26940, 6800, "раб. стол")
it(H, 1, "table", 24100, 4900, 25000, 6500, "стол 0,9×1,6")
for y in (5050, 5950):
    it(H, 1, "chair", 23650, y, 24050, y + 400); it(H, 1, "chair", 25050, y, 25450, y + 400)
it(H, 1, "chair", 24350, 4450, 24750, 4850); it(H, 1, "chair", 24350, 6550, 24750, 6950)
it(H, 1, "sofa", 26040, 13200, 26940, 15400, "диван")
it(H, 1, "cab", 23400, 13600, 23850, 15200, "тумба ТВ")
it(H, 1, "sofa", 25600, 16200, 26400, 17000, "кресло")
it(H, 1, "table", 24700, 14000, 25300, 14900, "стол")
it(H, 1, "bed", 27620, 14000, 29620, 15600, "кровать 1,6×2,0")
it(H, 1, "cab", 29220, 13550, 29620, 13950, ""); it(H, 1, "cab", 29220, 15650, 29620, 16050, "")
it(H, 1, "cab", 28020, 11390, 29620, 11990, "шкаф 1,6×0,6")
it(H, 1, "cab", 28600, 16950, 29600, 17400, "комод")
it(H, 1, "bed", 28720, 2800, 29620, 4700, "кровать 0,9×1,9")
it(H, 1, "bed", 28720, 4800, 29620, 6700, "кровать 0,9×1,9")
it(H, 1, "desk", 27080, 3900, 27680, 5100, "стол")
it(H, 1, "cab", 28020, 7610, 29620, 8210, "шкаф")


def swing_boxes(fl):
    """Rectangles swept by door leaves on a floor."""
    out = []
    for o in M.O:
        if fl not in o["floors"] or not o["swing"]:
            continue
        a0, a1 = o["door_part"] if o["door_part"] else (o["a0"], o["a1"])
        L = (a1 - a0) / o["leaves"]
        side = o["swing"][1]
        c = o["c1"] if side > 0 else o["c0"]
        d0, d1 = (c, c + L) if side > 0 else (c - L, c)
        r = (d0, a0, d1, a1) if o["ori"] == "v" else (a0, d0, a1, d1)
        out.append((o, r))
    return out


def clash_check():
    errs = []
    from shapely.ops import unary_union
    for fl in (1,):
        sw = swing_boxes(fl)
        items = [f for f in F if f["fl"] == fl]
        for f in items:
            fb = box(*f["r"])
            if f["kind"] in ("carpet",):
                continue
            for o, r in sw:
                if fb.intersection(box(*r)).area > 100:
                    errs.append(f"fl{fl} {f['kind']} {f['r']} in swing of {o['mark']} {r}")
            rs = M.rooms(f["b"], fl)
            if not any(unary_union([box(*q) for q in rm["rects"]]).buffer(1).contains(fb) for rm in rs):
                errs.append(f"fl{fl} {f['b']} {f['kind']} {f['r']} not inside a room")
        for i, f1 in enumerate(items):
            if f1["kind"] in ("carpet", "cabin"):
                continue
            for f2 in items[i + 1:]:
                if f2["kind"] in ("carpet", "cabin") or f1["b"] != f2["b"]:
                    continue
                if box(*f1["r"]).intersection(box(*f2["r"])).area > 100:
                    errs.append(f"fl{fl} overlap {f1['kind']} {f1['r']} / {f2['kind']} {f2['r']}")
    return errs


if __name__ == "__main__":
    for e in clash_check():
        print(e)
    print(len(F), "items")
