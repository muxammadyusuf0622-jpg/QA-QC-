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


for fl in (1, 2):
    # ---- group room
    it("G", fl, "counter", 10510, 7450, 11110, 8650, "раздат. стол")
    for x in (11900, 14000):
        for y in (6200, 8100):
            table4("G", fl, x, y, "стол 4-м")
    it("G", fl, "desk", 15300, 9150, 16400, 9750, "стол восп.")
    for x in (17500, 19300, 21100):
        table4("G", fl, x, 8000, "стол 4-м")
    it("G", fl, "carpet", 18200, 5300, 21200, 7500, "ковёр, игровая зона 3,0×2,2")
    it("G", fl, "shelf", 19000, 4760, 19800, 5160, "стеллаж")
    it("G", fl, "shelf", 19800, 4760, 20600, 5160, "игрушки")
    for i, r in enumerate([(28380, 4860, 29030, 6310), (28380, 6360, 29030, 7810), (28380, 7860, 29030, 9310),
                           (24800, 4760, 26250, 5410), (23110, 4860, 23760, 6310), (23110, 8210, 23760, 9660),
                           (24600, 6400, 26050, 7050), (24600, 7050, 26050, 7700), (26100, 6400, 27550, 7050)]):
        it("G", fl, "bed3", *r, label="К3")
    # ---- changing room: 25 lockers 300x350, benches, drying cabinet
    for i in range(19):
        it("G", fl, "locker", 10620 + i * 300, 1380, 10920 + i * 300, 1730)
    for i in range(6):
        it("G", fl, "locker", 11500 + i * 300, 4030, 11800 + i * 300, 4380)
    it("G", fl, "bench", 11500, 2700, 13000, 3000, "скамья")
    it("G", fl, "bench", 13400, 2700, 14900, 3000, "скамья")
    it("G", fl, "cab", 10560, 3830, 11360, 4330, "суш. шкаф")
    # ---- medical room (GF) / specialist's room (2F)
    if fl == 1:
        it("G", fl, "bed", 17250, 1380, 19150, 2080, "кушетка")
        it("G", fl, "desk", 18610, 3100, 19210, 4300, "стол врача")
        it("G", fl, "basin", 16810, 3930, 17210, 4330, san=True)
        it("G", fl, "cab", 17400, 3930, 18200, 4380, "мед. шкаф")
    else:
        it("G", fl, "desk", 17250, 1380, 18650, 2080, "стол")
        it("G", fl, "table", 18410, 3100, 19210, 4300, "стол занятий")
        it("G", fl, "cab", 17400, 3930, 18200, 4380, "шкаф")
    # ---- pantry
    it("G", fl, "sink", 19330, 1380, 20830, 1980, "мойка 3-секц.", san=True)
    it("G", fl, "cab", 19330, 2100, 19730, 3100, "шкаф")
    it("G", fl, "table", 20300, 2100, 20900, 3200, "стол")
    # ---- store for beds and toys
    it("G", fl, "shelf", 21020, 1380, 22730, 1780, "стеллажи")
    it("G", fl, "shelf", 21020, 1900, 21420, 4200, "")
    # ---- toilet / washroom (child-height fixtures)
    for i in range(4):
        x = 23160 + i * 800
        it("G", fl, "cabin", x, 1380, x + 800, 2380, san=True)
        it("G", fl, "wc", x + 225, 1420, x + 575, 1870, san=True)
    for x in (23200, 23600, 25300, 25700, 26100):
        it("G", fl, "basin", x, 4030, x + 400, 4380, san=True)
    it("G", fl, "shower", 26000, 2500, 26800, 3300, "поддон", san=True)
    it("G", fl, "sink", 26400, 1380, 26800, 1880, "слив", san=True)
    it("G", fl, "rack", 23110, 2600, 23260, 3900, "", san=True)
    # ---- staff room
    it("G", fl, "table", 28230, 1380, 29030, 2580, "стол")
    it("G", fl, "sofa", 26920, 1900, 27620, 3300, "диван")
    for i in range(3):
        it("G", fl, "locker", 28530, 2700 + i * 300, 29030, 3000 + i * 300)

# ---- S ground floor
it("S", 1, "bench", 5700, 5530, 7100, 5880, "скамья")
it("S", 1, "shelf", 2880, 1380, 3280, 3400, "стеллаж")
it("S", 1, "cab", 3500, 1380, 5100, 1680, "ЩР")
it("S", 1, "wc", 2900, 6500, 3550, 6860, san=True)
it("S", 1, "basin", 2880, 6900, 3230, 7250, san=True)
for i in range(3):
    it("S", 1, "locker", 5950, 6260 + i * 330, 6300, 6590 + i * 330)
it("S", 1, "sink", 2880, 7400, 3480, 8450, "мойка 2-секц.", san=True)
it("S", 1, "table", 3550, 7380, 4750, 7980, "стол загот.")
it("S", 1, "stove", 4800, 7380, 5650, 8180, "плита 4-к.")
it("S", 1, "stove", 5700, 7380, 6400, 8180, "жар. шкаф")
it("S", 1, "basin", 6450, 6260, 6850, 6610, "", san=True)
it("S", 1, "counter", 9100, 7550, 9700, 8450, "раздача")
it("S", 1, "table", 6700, 7700, 8200, 8300, "стол произв.")
it("S", 1, "lift", 8590, 6380, 9550, 7260, "подъёмник")
it("S", 1, "sink", 7000, 10260, 8200, 10860, "мойка кух. пос.", san=True)
it("S", 1, "shelf", 8300, 10460, 9300, 10860, "сушка")
it("S", 1, "fridge", 6600, 8700, 7200, 9300, "хол.")
it("S", 1, "table", 9100, 8800, 9700, 10000, "стол хол.")
it("S", 1, "shelf", 4600, 10460, 6400, 10860, "стеллаж")
it("S", 1, "fridge", 5900, 9500, 6500, 10100, "хол.")
it("S", 1, "fridge", 4580, 9500, 5180, 10400, "ларь")
it("S", 1, "cab", 2900, 8650, 3250, 9100, "весы")
it("S", 1, "shelf", 2880, 9900, 3230, 10860, "ларь")
it("S", 1, "shelf", 4080, 10300, 4480, 10860, "")
# ---- S first floor (stage 2)
it("S", 2, "bench", 4800, 5530, 6300, 5880, "скамья")
it("S", 2, "shelf", 2880, 1500, 3230, 3400, "стеллаж")
it("S", 2, "desk", 3000, 6900, 3700, 8300, "стол")
it("S", 2, "chair", 3750, 7400, 4200, 7850)
it("S", 2, "cab", 4000, 6260, 4800, 6710, "шкаф")
it("S", 2, "cab", 4800, 6260, 5600, 6710, "шкаф")
it("S", 2, "table", 4700, 7400, 5900, 8200, "стол совещ.")
it("S", 2, "sofa", 3000, 10160, 4900, 10860, "диван")
it("S", 2, "cab", 2900, 8700, 3500, 9900, "шкаф")
it("S", 2, "table", 4300, 8700, 5500, 9400, "стол")
it("S", 2, "fridge", 5900, 10360, 6400, 10860, "хол.")
it("S", 2, "basin", 6600, 10460, 7000, 10810, san=True)
it("S", 2, "lift", 8590, 6380, 9550, 7260, "подъёмник")
it("S", 2, "counter", 9300, 7600, 9700, 8500, "раздача")
it("S", 2, "stove", 8440, 9030, 9040, 9280, "ст. м.")
it("S", 2, "wc", 9050, 10300, 9700, 10660, san=True)
it("S", 2, "basin", 8440, 10510, 8840, 10860, san=True)
it("S", 2, "locker", 9200, 9020, 9700, 9320)
it("S", 2, "locker", 9200, 9320, 9700, 9620)
# ---- house, ground floor
it("H", 1, "bed", 2300, 11670, 3900, 13670, "кровать 1,6×2,0")
it("H", 1, "cab", 1880, 11670, 2280, 12070, "")
it("H", 1, "cab", 3920, 11670, 4320, 12070, "")
it("H", 1, "cab", 4400, 11670, 5600, 12270, "шкаф 1,2×0,6")
it("H", 1, "bed", 7600, 11670, 9500, 12570, "кровать 0,9×1,9")
it("H", 1, "bed", 10220, 12100, 11120, 14000, "кровать 0,9×1,9")
it("H", 1, "desk", 8700, 13480, 9900, 14080, "стол")
it("H", 1, "cab", 7600, 12650, 8200, 13250, "шкаф")
it("H", 1, "shower", 1880, 14120, 2680, 14920, "душ", san=True)
it("H", 1, "wc", 2850, 14130, 3210, 14780, san=True)
it("H", 1, "basin", 2700, 14910, 3100, 15260, san=True)
it("H", 1, "cab", 5000, 15400, 5600, 16500, "шкаф")
it("H", 1, "counter", 5980, 11670, 7480, 12270, "мойка, плита")
it("H", 1, "counter", 5980, 12270, 6580, 13400, "столешница")
it("H", 1, "fridge", 5980, 13450, 6580, 14100, "хол.")
table4("H", 1, 8000, 14900, "стол обеденный 1,6×0,9", w=1600, d=900, n=3)
it("H", 1, "sofa", 6600, 17590, 8800, 18490, "диван 2,2×0,9")
it("H", 1, "sofa", 5980, 16600, 6780, 17400, "кресло")
it("H", 1, "table", 7200, 16700, 8200, 17300, "столик")
it("H", 1, "cab", 10670, 17400, 11120, 18400, "ТВ")
# ---- house, first floor (stage 2)
it("H", 2, "bed", 1900, 11670, 3800, 12570, "кровать 0,9×1,9")
it("H", 2, "desk", 4400, 11670, 5600, 12270, "стол")
it("H", 2, "cab", 1880, 13300, 2480, 14000, "шкаф")
it("H", 2, "shelf", 1880, 14120, 2280, 15260, "полки")
it("H", 2, "shelf", 2400, 14860, 3500, 15260, "штанга")
it("H", 2, "bath", 5980, 11670, 7480, 12370, "ванна", san=True)
it("H", 2, "wc", 7050, 12500, 7410, 13150, san=True)
it("H", 2, "basin", 5980, 12600, 6380, 13100, san=True)
it("H", 2, "stove", 6950, 13600, 7480, 14200, "ст. м.")
it("H", 2, "bed", 7600, 11670, 9500, 12570, "кровать 0,9×1,9")
it("H", 2, "desk", 10020, 11670, 11120, 12270, "стол")
it("H", 2, "cab", 7600, 12650, 8200, 13250, "шкаф")
it("H", 2, "bed", 7300, 16490, 8900, 18490, "кровать 1,6×2,0")
it("H", 2, "cab", 6880, 18090, 7280, 18490, "")
it("H", 2, "cab", 8920, 18090, 9320, 18490, "")
it("H", 2, "cab", 9300, 14200, 11100, 14800, "шкаф 1,8×0,6")
it("H", 2, "sofa", 10300, 17500, 11100, 18300, "кресло")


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
    for fl in (1, 2):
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
