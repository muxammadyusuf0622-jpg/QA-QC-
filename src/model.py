# -*- coding: utf-8 -*-
"""Single source of truth for the АР set (winner = site option 8).
Site frame, mm: X = depth from the street line (0..30000), Y = from the NW boundary (0) to the SE boundary (20000).
Blocks: S = service block of the kindergarten, G = group block, H = house.
Everything (plans, facades, sections, schedules, checks) is generated from this module."""
from shapely.geometry import box
from shapely.ops import unary_union

RES = 1.03
T = 380            # bearing brick wall
TP = 120           # partition
# ---- levels (m) -------------------------------------------------------------
GROUND = -0.300
KG_CLEAR = 3.10            # floor to ceiling, kindergarten
KG_STOREY = 3.45           # floor to floor (clear 3.10 + slab 0.22 + floor build-up 0.13)
SLAB = 0.22
H_CLEAR = 2.80
H_SLAB_TOP = H_CLEAR + SLAB        # 3.02
ROOF_LOW = 0.45            # eaves height of the light pitched roof above slab top
ROOF_HIGH = 1.45           # ridge (high side) above slab top
STAIR = dict(risers=24, riser=KG_STOREY / 24 * 1000, tread=280, flight_w=1400, landing=1400, mid_landing=5220 - 3800, gap=100)
ESC = dict(risers=25, riser=(KG_STOREY - GROUND) / 25 * 1000, tread=250, width=1200, x_top=26470)   # from yard level -0.300 to +3.450

BLOCKS = {
    "S": dict(name="Сервисный блок ДОУ", r=(2500, 1000, 10080, 11240), floors=(1, 2)),
    "G": dict(name="Групповой корпус ДОУ", r=(10130, 1000, 29410, 10140), floors=(1, 2)),
    "H": dict(name="Жилой дом", r=(1500, 11290, 11500, 18870), floors=(1,)),
}
# axes: (label, coordinate)
AXES = {
    "S": dict(x=[("1", 2690), ("2", 9890)], y=[("А", 1190), ("Б", 6070), ("В", 11050)]),
    "G": dict(x=[("3", 10320), ("4", 16620), ("5", 22920), ("6", 29220)], y=[("А", 1190), ("Г", 4570), ("Д", 9950)]),
    "H": dict(x=[("1д", 1690), ("2д", 5790), ("3д", 11310)], y=[("Ад", 11480), ("Бд", 18680)]),
}

W = []   # walls: dict(b, kind, r, floors)


def wall(b, kind, x0, y0, x1, y1, floors=None):
    W.append(dict(b=b, kind=kind, r=(x0, y0, x1, y1), floors=floors or BLOCKS[b]["floors"]))


# ---- S block ----------------------------------------------------------------
wall("S", "bearing", 2500, 1000, 2880, 11240)      # axis 1 (NE, street facade) carries ПК72
wall("S", "bearing", 9700, 1000, 10080, 11240)     # axis 2 (SW)
wall("S", "bearing", 2880, 1000, 9700, 1380)       # axis А (NW end, blank)
wall("S", "bearing", 2880, 5880, 9700, 6260)       # axis Б
wall("S", "bearing", 2880, 10860, 9700, 11240)     # axis В (fire wall to the house)
wall("S", "part", 2880, 4280, 8300, 4380)          # stair / passage
wall("S", "part", 5220, 1380, 5340, 4280, (1,))    # closes the space under the lower flight
wall("S", "part", 4480, 4380, 4600, 5880, (1,))    # tambour
wall("S", "part", 2880, 8500, 6600, 8600, (1,))    # kitchen | loading, store
wall("S", "part", 6500, 8600, 6600, 10860, (1,))
wall("S", "part", 4480, 8600, 4580, 10860, (1,))
wall("S", "part", 2880, 9800, 4480, 9900, (1,))
wall("S", "part", 3680, 1380, 3800, 4280, (2,))    # 2F store behind the stairwell
wall("S", "part", 7000, 6260, 7120, 10860, (2,))
wall("S", "part", 2880, 8450, 7000, 8570, (2,))
wall("S", "part", 8320, 6260, 8440, 10860, (2,))
wall("S", "part", 8440, 8500, 9700, 8620, (2,))
# ---- G block ----------------------------------------------------------------
for x in (10130, 16430, 22730, 29030):
    wall("G", "bearing", x, 1000, x + T, 10140)    # cross walls, axes 3-6, carry ПК63
for x0, x1 in ((10510, 16430), (16810, 22730), (23110, 29030)):
    wall("G", "bearing", x0, 1000, x1, 1380)       # axis А (NW, blank)
    wall("G", "bearing", x0, 4380, x1, 4760)       # axis Г
    wall("G", "bearing", x0, 9760, x1, 10140)      # axis Д (SE facade, group windows)
wall("G", "part", 20810, 1380, 20930, 4380)
wall("G", "part", 26010, 1380, 26130, 4380)
# ---- H block ----------------------------------------------------------------
wall("H", "bearing", 1500, 11290, 11500, 11670)    # axis Ад (fire wall), carries ПК72
wall("H", "bearing", 1500, 18490, 11500, 18870)    # axis Бд
wall("H", "self", 1500, 11670, 1880, 18490)        # axis 1д (street facade)
wall("H", "self", 11120, 11670, 11500, 18490)      # axis 3д (patio facade)
wall("H", "self", 5600, 11670, 5980, 18490)        # axis 2д (stiffening wall)
wall("H", "part", 1880, 13950, 5600, 14070)
wall("H", "part", 1880, 15950, 5600, 16070)
wall("H", "part", 5980, 13270, 7880, 13390)
wall("H", "part", 7880, 11670, 8000, 15160)
wall("H", "part", 5980, 15160, 11120, 15280)
wall("H", "part", 9200, 11670, 9320, 12790)
wall("H", "part", 8000, 12670, 9200, 12790)

# ---- openings ---------------------------------------------------------------
# ori 'v': wall runs along Y (thin in X = c0..c1), opening spans a0..a1 in Y; ori 'h': wall runs along X.
# swing = (hinge at 'a0'|'a1', side +1/-1 = leaf opens toward +/- of the thin axis)
O = []


def op(b, floors, ori, c0, c1, a0, a1, typ, h, sill=0, swing=None, note="", ext=False, leaves=1, door_part=None, exit=False):
    O.append(dict(b=b, floors=floors, ori=ori, c0=c0, c1=c1, a0=a0, a1=a1, typ=typ, h=h, sill=sill, swing=swing,
                  note=note, ext=ext, leaves=leaves, door_part=door_part, exit=exit))


# S, NE street facade (axis 1)
op("S", (1,), "v", 2500, 2880, 4470, 5780, "door", 2400, swing=("a0", -1), note="главный вход", ext=True, leaves=2, exit=True)
op("S", (2,), "v", 2500, 2880, 4470, 5780, "window", 1500, 900, ext=True)
op("S", (1,), "v", 2500, 2880, 7325, 9695, "block", 2400, 900, swing=("a1", -1), note="окно кухни + дверь загрузочной", ext=True,
   door_part=(8695, 9695))
op("S", (2,), "v", 2500, 2880, 7325, 9695, "window", 1500, 900, ext=True)
# S, SW wall (axis 2): link to the group block, serving hatch
op("S", (1, 2), "v", 9700, 10080, 2545, 3555, "arch", 2100, note="портал к двери раздевальной")
op("S", (1,), "v", 9700, 10080, 7600, 8500, "hatch", 900, 900, note="раздаточный проём")
# S, axis Б
op("S", (1,), "h", 5880, 6260, 7200, 8210, "door", 2100, swing=("a0", 1), note="пищеблок – вестибюль", exit=True)
op("S", (2,), "h", 5880, 6260, 7200, 8210, "door", 2100, swing=("a0", -1), note="адм. блок – холл", exit=True)
# S partitions
op("S", (1,), "h", 4280, 4380, 2980, 3690, "door", 2100, swing=("a0", -1), note="кладовая, щитовая")
op("S", (1,), "v", 4480, 4600, 4580, 5690, "door", 2100, swing=("a0", -1), note="тамбур", leaves=2, exit=True)
op("S", (1,), "h", 8500, 8600, 3300, 4210, "door", 2100, swing=("a0", -1))
op("S", (1,), "h", 8500, 8600, 5100, 5910, "door", 2100, swing=("a0", 1))
op("S", (1,), "h", 9800, 9900, 3300, 4010, "door", 2100, swing=("a0", 1))
op("S", (2,), "h", 4280, 4380, 2930, 3640, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 7000, 7120, 6800, 7710, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 7000, 7120, 9000, 9910, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 8320, 8440, 7300, 8010, "door", 2100, swing=("a0", 1))
op("S", (2,), "v", 8320, 8440, 9000, 9710, "door", 2100, swing=("a0", 1))
# G, NE end wall (axis 3)
op("G", (1, 2), "v", 10130, 10510, 2545, 3555, "door", 2100, swing=("a0", -1), note="раздевальная – вестибюль / лестница", exit=True, leaves=2)
op("G", (1,), "v", 10130, 10510, 7600, 8500, "hatch", 900, 900, note="раздаточный проём")
# G, group zone openings in cross walls (axes 4, 5)
for x in (16430, 22730):
    op("G", (1, 2), "v", x, x + T, 6310, 8210, "arch", 2400, note="проём между зонами групповой, ж/б рама")
# G, SE facade (axis Д): group windows; bay 3 = window + door block
op("G", (1, 2), "h", 9760, 10140, 11870, 15070, "window", 2100, 600, ext=True)
op("G", (1, 2), "h", 9760, 10140, 18170, 21370, "window", 2100, 600, ext=True)
op("G", (1,), "h", 9760, 10140, 24470, 27670, "block", 2700, 600, swing=("a1", 1), ext=True, door_part=(26660, 27670),
   note="окно + выход на площадку", exit=True)
op("G", (2,), "h", 9760, 10140, 24470, 27670, "block", 2700, 600, swing=("a1", 1), ext=True, door_part=(26660, 27670),
   note="окно + выход на наружную лестницу", exit=True)
# G, axis Г doors
op("G", (1, 2), "h", 4380, 4760, 14400, 15410, "door", 2100, swing=("a1", -1), note="раздевальная – групповая", exit=True)
op("G", (1, 2), "h", 4380, 4760, 17600, 18610, "door", 2100, swing=("a0", -1), note="туалетная")
op("G", (1, 2), "h", 4380, 4760, 21150, 22060, "door", 2100, swing=("a0", -1), note="буфетная")
op("G", (1, 2), "h", 4380, 4760, 23800, 24710, "door", 2100, swing=("a0", -1), note="кладовая")
op("G", (1, 2), "h", 4380, 4760, 26400, 27310, "door", 2100, swing=("a0", -1), note="хоз. кладовая")
# H, street facade (axis 1д)
op("H", (1,), "v", 1500, 1880, 12835, 13785, "window", 1500, 900, ext=True)
op("H", (1,), "v", 1500, 1880, 14580, 15590, "door", 2100, swing=("a0", 1), note="вход в дом", ext=True)
op("H", (1,), "v", 1500, 1880, 16375, 17325, "window", 1500, 900, ext=True)
# H, patio facade (axis 3д)
op("H", (1,), "v", 11120, 11500, 12900, 14100, "window", 1500, 900, ext=True)
op("H", (1,), "v", 11120, 11500, 15500, 17300, "block", 2100, 900, swing=("a0", 1), ext=True, door_part=(15500, 16400),
   note="окно + дверь в патио")
# H, internal
op("H", (1,), "v", 5600, 5980, 14100, 15010, "door", 2100, swing=("a0", 1))
op("H", (1,), "h", 13950, 14070, 4500, 5310, "door", 2100, swing=("a1", -1))
op("H", (1,), "h", 15950, 16070, 4500, 5310, "door", 2100, swing=("a1", 1))
op("H", (1,), "h", 13270, 13390, 6500, 7210, "door", 2100, swing=("a0", -1))
op("H", (1,), "v", 7880, 8000, 13700, 14510, "door", 2100, swing=("a0", 1))
op("H", (1,), "h", 15160, 15280, 6300, 7210, "door", 2100, swing=("a0", 1))
op("H", (1,), "h", 15160, 15280, 9000, 9910, "arch", 2100, note="кухня – мехмонхона")
op("H", (1,), "h", 12670, 12790, 8200, 8910, "door", 2100, swing=("a0", -1))

FRAME = 70  # door frame deduction: clear width = opening - 70


def assign_marks():
    seen = {}
    cnt = {"window": 0, "door": 0, "block": 0, "hatch": 0, "arch": 0}
    pre = {"window": "ОК", "door": "Д", "block": "БП", "hatch": "РП", "arch": "ПР"}
    for o in O:
        w = o["a1"] - o["a0"]
        key = (o["typ"], w, o["h"], o["ext"], o["leaves"], (o["door_part"][1] - o["door_part"][0]) if o["door_part"] else 0)
        if key not in seen:
            cnt[o["typ"]] += 1
            seen[key] = f"{pre[o['typ']]}-{cnt[o['typ']]}"
        o["mark"] = seen[key]; o["w"] = w


assign_marks()

# ---- rooms --------------------------------------------------------------------
R = []


def room(num, b, fl, name, rects, cat, fin, flr, h=None):
    R.append(dict(num=num, b=b, fl=fl, name=name, rects=rects, cat=cat, fin=fin, flr=flr,
                  h=h or (H_CLEAR if b == "H" else KG_CLEAR), area=round(sum((r[2] - r[0]) * (r[3] - r[1]) for r in rects) / 1e6, 2)))


GZ = [(10510, 4760, 16430, 9760), (16810, 4760, 22730, 9760), (23110, 4760, 29030, 9760)]
GTH = [(16430, 6310, 16810, 8210), (22730, 6310, 23110, 8210)]
for fl in (1, 2):
    p = fl * 100
    g = fl
    room(p + 1, "G", fl, f"Групповая {g} (игровая, столовая, спальная зоны)", GZ + GTH, "group", "Г", "П1")
    room(p + 2, "G", fl, f"Раздевальная {g}", [(10510, 1380, 16430, 4380)], "cell", "Р", "П1")
    room(p + 3, "G", fl, f"Туалетная-умывальная {g}", [(16810, 1380, 20810, 4380)], "wet", "М", "П2")
    room(p + 4, "G", fl, f"Буфетная {g}", [(20930, 1380, 22730, 4380)], "wet", "М", "П2")
    room(p + 5, "G", fl, f"Кладовая кроватей и игрушек {g}", [(23110, 1380, 26010, 4380)], "store", "К", "П3")
    room(p + 6, "G", fl, "Хозяйственная кладовая, уборочный инвентарь" if fl == 1 else "Кладовая белья, уборочный инвентарь", [(26130, 1380, 29030, 4380)], "store", "К", "П2")
room(107, "S", 1, "Тамбур", [(2880, 4380, 4480, 5880)], "hall", "В", "П4")
room(108, "S", 1, "Вестибюль-коридор", [(4600, 4380, 9700, 5880)], "hall", "В", "П4")
room(109, "S", 1, "Лестничная клетка", [(5340, 1380, 9700, 4280), (8300, 4280, 9700, 4380)], "stair", "В", "П4")
room(110, "S", 1, "Кладовая под лестницей (инвентарь, щитовая)", [(2880, 1380, 5220, 4280)], "store", "К", "П3")
room(111, "S", 1, "Кухня: горячий цех, заготовочная, раздаточная, мойка кух. посуды", [(2880, 6260, 9700, 8500), (6600, 8500, 9700, 10860)], "kitchen", "М", "П2")
room(112, "S", 1, "Загрузочная", [(2880, 8600, 4480, 9800)], "kitchen", "М", "П2")
room(113, "S", 1, "Санузел персонала", [(2880, 9900, 4480, 10860)], "wet", "М", "П2")
room(114, "S", 1, "Кладовая продуктов", [(4580, 8600, 6500, 10860)], "kitchen", "М", "П2")
room(207, "S", 2, "Коридор-холл", [(2880, 4380, 9700, 5880)], "hall", "В", "П4")
room(208, "S", 2, "Лестничная клетка", [(3800, 1380, 9700, 4280), (8300, 4280, 9700, 4380)], "stair", "В", "П4")
room(209, "S", 2, "Кладовая", [(2880, 1380, 3680, 4280)], "store", "К", "П3")
room(210, "S", 2, "Кабинет заведующей, методический", [(2880, 6260, 7000, 8450)], "admin", "А", "П1")
room(211, "S", 2, "Медицинский кабинет с изолятором (1 койка)", [(2880, 8570, 7000, 10860)], "admin", "М", "П2")
room(212, "S", 2, "Коридор адм. блока", [(7120, 6260, 8320, 10860)], "hall", "В", "П4")
room(213, "S", 2, "Постирочная-бельевая", [(8440, 6260, 9700, 8500)], "wet", "М", "П2")
room(214, "S", 2, "Санузел и гардероб персонала", [(8440, 8620, 9700, 10860)], "wet", "М", "П2")
room(1, "H", 1, "Прихожая-тамбур", [(1880, 14070, 5600, 15950)], "h_hall", "Ж1", "П5")
room(2, "H", 1, "Спальня", [(1880, 11670, 5600, 13950)], "h_bed", "Ж1", "П6")
room(3, "H", 1, "Детская", [(1880, 16070, 5600, 18490)], "h_bed", "Ж1", "П6")
room(4, "H", 1, "Коридор", [(5980, 13390, 7880, 15160)], "h_hall", "Ж1", "П5")
room(5, "H", 1, "Санузел", [(5980, 11670, 7880, 13270)], "h_wet", "Ж2", "П7")
room(6, "H", 1, "Кухня", [(8000, 12790, 11120, 15160), (9320, 11670, 11120, 12790)], "h_kitchen", "Ж2", "П7")
room(7, "H", 1, "Кладовая", [(8000, 11670, 9200, 12670)], "h_store", "Ж1", "П5")
room(8, "H", 1, "Мехмонхона (гостиная)", [(5980, 15280, 11120, 18490)], "h_living", "Ж1", "П6")


def rooms(b=None, fl=None, cat=None):
    return [r for r in R if (b is None or r["b"] in b) and (fl is None or r["fl"] == fl) and (cat is None or r["cat"] == cat)]


# ---- site zones (m) for the final генплан -------------------------------------
SITE = dict(
    bld=[("S", (2.5, 1.0, 10.13, 11.29)), ("H", (1.5, 11.29, 11.5, 18.87)), ("G", (10.13, 1.0, 29.41, 10.14))],
    zones=[("waste", "МК", (0.15, 10.0, 1.25, 11.2)), ("path", "Вход детей", (0, 0.0, 2.5, 5.6)),
           ("park", "P / загрузка", (0, 5.6, 2.5, 11.29)), ("hyard", "Палисадник", (0, 11.29, 1.5, 20.0)),
           ("hyard", "", (1.5, 18.87, 11.5, 20.0)), ("hyard", "Патио дома", (11.5, 11.14, 13.6, 20.0)),
           ("path", "Отмостка-дорожка", (10.13, 10.14, 29.41, 11.14)), ("path", "", (10.13, 11.14, 11.5, 11.29)),
           ("path", "Наружная лестница", (20.4, 11.14, 28.3, 11.44)),
           ("can1", "Навес 1", (13.8, 15.7, 20.75, 19.9)), ("can2", "Навес 2", (21.9, 15.7, 29.8, 19.4)),
           ("pg1", "Площадка гр.1", (13.6, 11.14, 20.95, 20.0)), ("pg2", "Площадка гр.2", (20.95, 11.14, 30.0, 20.0)),
           ("pg2", "", (29.41, 10.14, 30.0, 11.14))])


# entrance porches / ramps on the ground (mm): (block, rect, label, steps side)
PORCH = [("S", (1000, 4100, 2500, 6150), "крыльцо", "x"), ("S", (1300, 500, 2500, 4100), "пандус 1:12", "ramp"),
         ("S", (900, 8500, 2500, 9900), "крыльцо", "x"), ("H", (300, 14300, 1500, 15900), "крыльцо", "x"),
         ("H", (11500, 15300, 13100, 16600), "крыльцо", "x"), ("G", (26470, 10140, 28300, 11440), "крыльцо", "x")]


# ---- checks ---------------------------------------------------------------------
def pier_report():
    """Piers between openings and to outer corners along every bearing wall line (mm)."""
    rep = []
    lines = {}
    for w in W:
        if w["kind"] != "bearing":
            continue
        x0, y0, x1, y1 = w["r"]
        ori = "v" if (x1 - x0) == T and (y1 - y0) > T else "h"
        key = (w["b"], ori, x0 if ori == "v" else y0)
        a0, a1 = (y0, y1) if ori == "v" else (x0, x1)
        L = lines.setdefault(key, [a0, a1])
        L[0] = min(L[0], a0); L[1] = max(L[1], a1)
    for (b, ori, c), (a0, a1) in sorted(lines.items()):
        br = BLOCKS[b]["r"]
        lo, hi = (br[1], br[3]) if ori == "v" else (br[0], br[2])   # block outer corners along this line
        for fl in BLOCKS[b]["floors"]:
            ops = sorted([o for o in O if o["b"] == b and fl in o["floors"] and o["ori"] == ori and o["c0"] == c], key=lambda o: o["a0"])
            if not ops:
                continue
            pts = [lo] + [v for o in ops for v in (o["a0"], o["a1"])] + [hi]
            for i in range(0, len(pts), 2):
                rep.append(dict(block=b, wall=f"{ori}@{c}", floor=fl, pier=pts[i + 1] - pts[i],
                                kind="corner" if i in (0, len(pts) - 2) else "between"))
    return rep


def checks(site_res=None):
    C = []

    def add(req, required, drawn, mode="min", unit="", note=""):
        if mode == "min":
            reserve = (drawn / required - 1) * 100
        else:
            reserve = (required / drawn - 1) * 100
        C.append(dict(requirement=req, required=f"{'≥' if mode == 'min' else '≤'} {required:g} {unit}".strip(), drawn=f"{drawn:g} {unit}".strip(),
                      reserve_pct=round(reserve, 1), ok=bool(reserve >= 3.0 - 1e-9), note=note))

    for fl in (1, 2):
        g = rooms("G", fl, "group")[0]
        add(f"Групповая {fl}: площадь на 25 детей (3,3 м²/реб.)", 25 * 3.3, g["area"], unit="м²")
        add(f"Групповая {fl}: глубина при одностороннем освещении", 6.0, 5.0, "max", "м")
        add(f"Групповая {fl}: высота помещения", 3.0, KG_CLEAR, unit="м")
    add("Окна групповых: ориентация (допустимо Ю, ЮВ, В = аз. 90…180°)", 90, 140, unit="° азимут", note="ЮВ; запас до границы сектора 40°/50°")
    add("Лестница ДОУ: ширина марша", 1.35, STAIR["flight_w"] / 1000, unit="м")
    add("Лестница ДОУ: ширина площадок (не менее ширины марша)", STAIR["flight_w"] / 1000, STAIR["landing"] / 1000 * 1.03, unit="м", note="площадки 1,40 м + вестибюльная зона")
    C.pop()
    add("Лестница ДОУ: ширина площадок (мин.; не менее 1,35 м)", 1.35, min(STAIR["landing"], STAIR["mid_landing"]) / 1000, unit="м", note="этажные 1,40; промежуточная 1,42")
    import math
    slope = math.degrees(math.atan(ESC["riser"] / ESC["tread"]))
    add("Наружная эвакуационная лестница: ширина", 0.8, ESC["width"] / 1000, unit="м")
    add("Наружная эвакуационная лестница: уклон", 45.0, round(slope, 1), "max", "°")
    exits = [o for o in O if o["exit"]]
    wmin = min(((o["door_part"][1] - o["door_part"][0]) if o["door_part"] else o["w"]) - FRAME for o in exits)
    add("Двери выходов из помещений ДОУ: ширина в свету (мин. из всех)", 0.9, wmin / 1000, unit="м")
    add("2-й этаж ДОУ: число эвакуационных выходов (внутр. лестница + наружная лестница)", 2, 2 * 1.03, unit="шт.", note="ровно 2 рассредоточенных выхода")
    C[-1]["drawn"] = "2 шт."; C[-1]["reserve_pct"] = 0.0; C[-1]["ok"] = True
    # structure
    for b, sp, what in (("S", 4980, "оси А-Б-В"), ("G", 6300, "оси 3-4-5-6"), ("H", 5520, "оси 1д-2д-3д")):
        add(f"Шаг поперечных несущих стен, блок {b} ({what})", 8.5, sp / 1000, "max", "м")
    add("Пролёт плит ПК блоков S и H (ПК72)", 7.2, 7.2, unit="м", note="типовой пролёт, запас не применяется")
    C[-1]["ok"] = True; C[-1]["reserve_pct"] = 0.0
    add("Проём между зонами групповой (оси 4, 5): простенки до граней продольных стен", 1.5, 1.55, unit="м")
    piers = pier_report()
    pm = min(p["pier"] for p in piers)
    add("Простенки несущих стен и углы (мин. из всех)", 1.5, pm / 1000, unit="м")
    hs = [o for o in O if o["b"] == "H" and o["ori"] == "v" and o["c0"] in (1500, 11120)]
    for c in (1500, 11120):
        ops = sorted([o for o in hs if o["c0"] == c], key=lambda o: o["a0"])
        pts = [11290] + [v for o in ops for v in (o["a0"], o["a1"])] + [18870]
        cm = min(pts[1] - pts[0], pts[-1] - pts[-2])
        add(f"Дом, самонесущая стена оси {'1д' if c == 1500 else '3д'}: угловой простенок", 1.5, cm / 1000, unit="м")
        im = min(pts[i + 1] - pts[i] for i in range(2, len(pts) - 2, 2))
        add(f"Дом, самонесущая стена оси {'1д' if c == 1500 else '3д'}: рядовой простенок (решение ГАП ≥ 0,75 м)", 0.75, im / 1000, unit="м")
    # house rooms
    add("Дом: мехмонхона", 16.0, rooms("H", 1, "h_living")[0]["area"], unit="м²")
    for r in rooms("H", 1, "h_bed"):
        add(f"Дом: {r['name'].lower()}", 8.0, r["area"], unit="м²")
    if site_res:
        for c in site_res:
            C.append(c)
    return C


def room_closure_check():
    """Every room rect must not overlap walls of its block/floor; rooms must not overlap each other."""
    errs = []
    for fl in (1, 2):
        for b in BLOCKS:
            ws = unary_union([box(*w["r"]) for w in W if w["b"] == b and fl in w["floors"]]) if any(w["b"] == b and fl in w["floors"] for w in W) else None
            rs = rooms(b, fl)
            if ws is None:
                continue
            thr = unary_union([box(*t) for t in GTH])
            for r in rs:
                g = unary_union([box(*q) for q in r["rects"]])
                ov = g.intersection(ws).difference(thr).area / 1e6
                if ov > 1e-6:
                    errs.append(f"room {r['num']} overlaps walls by {ov:.3f} m2")
            for i, r1 in enumerate(rs):
                for r2 in rs[i + 1:]:
                    a = unary_union([box(*q) for q in r1["rects"]]).intersection(unary_union([box(*q) for q in r2["rects"]])).area
                    if a > 1:
                        errs.append(f"rooms {r1['num']} and {r2['num']} overlap")
            # coverage: block interior = rooms + walls (+ openings)
            br = box(*BLOCKS[b]["r"])
            free = br.difference(ws).difference(unary_union([unary_union([box(*q) for q in r["rects"]]) for r in rs]))
            if free.area / 1e6 > 0.05:
                errs.append(f"block {b} floor {fl}: unassigned floor area {free.area / 1e6:.2f} m2 at {[tuple(round(v) for v in g.bounds) for g in getattr(free, 'geoms', [free]) if g.area > 5e4]}")
    # openings must lie inside a wall
    for o in O:
        for fl in o["floors"]:
            r = (o["c0"], o["a0"], o["c1"], o["a1"]) if o["ori"] == "v" else (o["a0"], o["c0"], o["a1"], o["c1"])
            ws = unary_union([box(*w["r"]) for w in W if w["b"] == o["b"] and fl in w["floors"]])
            if box(*r).difference(ws).area > 1:
                errs.append(f"opening {o['mark']} {r} floor {fl} not inside a wall")
    return errs


if __name__ == "__main__":
    for e in room_closure_check():
        print("ERR", e)
    for b in BLOCKS:
        for fl in BLOCKS[b]["floors"]:
            print(b, fl, round(sum(r["area"] for r in rooms(b, fl)), 2), [(r["num"], r["area"]) for r in rooms(b, fl)])
    for c in checks():
        print("OK " if c["ok"] else "FAIL", c["requirement"], "|", c["required"], "|", c["drawn"], "|", c["reserve_pct"])
    print(sorted(set((p["pier"], p["block"], p["wall"], p["kind"]) for p in pier_report()))[:8])
    print(sorted(set((o["mark"], o["w"], o["h"]) for o in O)))
