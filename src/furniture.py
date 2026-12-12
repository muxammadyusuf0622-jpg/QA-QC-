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
    if fl == 1:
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
        it("G", fl, "locker", 16080, 2000 + i * 300, 16430, 2300 + i * 300)
    it("G", fl, "bench", 11500, 2700, 13000, 3000, "скамья")
    it("G", fl, "bench", 13400, 2700, 14900, 3000, "скамья")
    it("G", fl, "cab", 10560, 3830, 11360, 4330, "суш. шкаф")
    # ---- toilet / washroom (child-height fixtures)
    for i in range(4):
        x = 16860 + i * 800
        it("G", fl, "cabin", x, 1380, x + 800, 2380, san=True)
        it("G", fl, "wc", x + 225, 1420, x + 575, 1870, san=True)
    for i in range(5):
        it("G", fl, "basin", 18750 + i * 400, 4030, 19150 + i * 400, 4380, san=True)
    it("G", fl, "shower", 16810, 2480, 17610, 3280, "поддон", san=True)
    it("G", fl, "rack", 20660, 2500, 20810, 4000, "", san=True)
    # ---- pantry
    it("G", fl, "sink", 21000, 1380, 22500, 1980, "мойка 3-секц.", san=True)
    it("G", fl, "cab", 20930, 2100, 21330, 3100, "шкаф")
    it("G", fl, "table", 22130, 2100, 22730, 3100, "стол")
    # ---- stores
    it("G", fl, "shelf", 23110, 1380, 26010, 1780, "стеллажи")
    it("G", fl, "shelf", 23110, 1900, 23510, 4200, "")
    it("G", fl, "shelf", 26130, 1380, 28000, 1780, "стеллажи")
    it("G", fl, "sink", 28530, 1380, 29030, 1880, "слив", san=True)
    it("G", fl, "cab", 28430, 3000, 29030, 3600, "шкаф инв.")

# ---- S ground floor
it("S", 1, "bench", 5400, 5530, 6900, 5880, "скамья")
it("S", 1, "shelf", 2880, 1380, 3280, 3400, "стеллаж")
it("S", 1, "cab", 3500, 1380, 5100, 1680, "ЩР")
it("S", 1, "sink", 2880, 6300, 3480, 7500, "мойка 2-секц.", san=True)
it("S", 1, "table", 3550, 6260, 4750, 6860, "стол загот.")
it("S", 1, "stove", 4800, 6260, 5650, 7060, "плита 4-к.")
it("S", 1, "stove", 5700, 6260, 6550, 7060, "жар. шкаф")
it("S", 1, "basin", 8300, 6260, 8700, 6610, "", san=True)
it("S", 1, "counter", 9100, 7450, 9700, 8650, "раздача")
it("S", 1, "table", 6000, 7900, 7500, 8500, "стол произв.")
it("S", 1, "sink", 7000, 10260, 8200, 10860, "мойка кух. пос.", san=True)
it("S", 1, "shelf", 8300, 10460, 9300, 10860, "сушка")
it("S", 1, "fridge", 6600, 8700, 7200, 9300, "хол.")
it("S", 1, "table", 9100, 8800, 9700, 10000, "стол хол.")
it("S", 1, "shelf", 4600, 10460, 6400, 10860, "стеллаж")
it("S", 1, "fridge", 5900, 9500, 6500, 10100, "хол.")
it("S", 1, "fridge", 4580, 9500, 5180, 10400, "ларь")
it("S", 1, "cab", 3850, 8650, 4450, 9100, "весы")
it("S", 1, "wc", 2890, 10200, 3250, 10850, san=True)
it("S", 1, "basin", 4080, 10560, 4480, 10860, san=True)
# ---- S first floor (stage 2)
it("S", 2, "bench", 4800, 5530, 6300, 5880, "скамья")
it("S", 2, "shelf", 2880, 1500, 3230, 3400, "стеллаж")
it("S", 2, "desk", 3000, 6900, 3700, 8300, "стол")
it("S", 2, "chair", 3750, 7400, 4200, 7850)
it("S", 2, "cab", 4000, 6260, 4800, 6710, "шкаф")
it("S", 2, "cab", 4800, 6260, 5600, 6710, "шкаф")
it("S", 2, "table", 4700, 7400, 5900, 8200, "стол совещ.")
it("S", 2, "bed", 3000, 10260, 4900, 10860, "кушетка")
it("S", 2, "desk", 2900, 8700, 3500, 9900, "стол врача")
it("S", 2, "cab", 5000, 10460, 5800, 10860, "мед. шкаф")
it("S", 2, "fridge", 5900, 10360, 6400, 10860, "хол.")
it("S", 2, "basin", 6600, 10460, 7000, 10810, san=True)
it("S", 2, "bed", 4300, 8600, 5700, 9200, "койка изолятора")
it("S", 2, "stove", 9100, 6260, 9700, 6860, "стир. маш.")
it("S", 2, "stove", 8440, 6260, 9040, 6860, "сушка")
it("S", 2, "shelf", 9400, 7000, 9700, 8000, "бельё")
it("S", 2, "wc", 9050, 10300, 9700, 10660, san=True)
it("S", 2, "basin", 8440, 10510, 8840, 10860, san=True)
it("S", 2, "locker", 9200, 8620, 9700, 8920)
it("S", 2, "locker", 9200, 8920, 9700, 9220)
it("S", 2, "locker", 9200, 9220, 9700, 9520)
# ---- house
it("H", 1, "bed", 2300, 11670, 3900, 13670, "кровать 1,6×2,0")
it("H", 1, "cab", 1880, 11670, 2280, 12070, "")
it("H", 1, "cab", 3920, 11670, 4320, 12070, "")
it("H", 1, "cab", 4400, 11670, 5600, 12270, "шкаф 1,2×0,6")
it("H", 1, "bed", 1900, 17590, 3800, 18490, "кровать 0,9×1,9")
it("H", 1, "bed", 1980, 16100, 3880, 17000, "кровать 0,9×1,9")
it("H", 1, "desk", 4300, 17890, 5500, 18490, "стол")
it("H", 1, "cab", 4600, 16950, 5600, 17550, "шкаф")
it("H", 1, "cab", 2950, 14070, 4450, 14670, "шкаф 1,5×0,6")
it("H", 1, "bench", 3000, 15600, 3900, 15950, "банкетка")
it("H", 1, "cab", 7380, 14600, 7880, 15160, "стеллаж")
it("H", 1, "bath", 5980, 11670, 7480, 12370, "ванна", san=True)
it("H", 1, "wc", 7500, 11670, 7860, 12320, san=True)
it("H", 1, "basin", 7380, 12870, 7880, 13270, san=True)
it("H", 1, "stove", 5980, 12400, 6430, 13000, "ст. м.")
it("H", 1, "fridge", 9320, 11670, 9920, 12320, "хол.")
it("H", 1, "counter", 9920, 11670, 11120, 12270, "мойка")
it("H", 1, "counter", 10520, 12270, 11120, 14500, "плита, столешница")
it("H", 1, "table", 9000, 13300, 9900, 14000, "стол")
it("H", 1, "shelf", 8000, 11670, 9200, 11920, "полки")
it("H", 1, "sofa", 6600, 17590, 8800, 18490, "диван 2,2×0,9")
it("H", 1, "sofa", 5980, 16500, 6780, 17300, "кресло")
it("H", 1, "table", 7200, 16700, 8200, 17300, "столик")
it("H", 1, "cab", 7300, 15280, 8900, 15730, "ТВ-тумба")
table4("H", 1, 9300, 16750, "стол обеденный 1,6×0,9", w=1600, d=900, n=3)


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
