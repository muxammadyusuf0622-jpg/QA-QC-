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
# external escape stair (stage 2): perpendicular to the SE facade, along the SW fence, clear of windows and of the отмостка
ESC = dict(risers=25, riser=(KG_STOREY - GROUND) / 25 * 1000, tread=250, width=1000, x0=28850, x1=29950, y_top=11440,
           landing=(26460, 10140, 29950, 11440))
H_STOREY = 3.10            # house floor to floor (clear 2.80 + slab 0.22 + floor 0.08)
HSTAIR = dict(risers=18, riser=H_STOREY / 18 * 1000, tread=240, flight_w=900, landing=900,
              x_mid=(1880, 2780), x_run=(2780, 4700), x_land=(4700, 5600), y1=(16590, 17490), y2=(17590, 18490))
LIFT = dict(r=(8440, 6260, 9700, 7380), cabin=(8590, 6380, 9550, 7260), load="100 кг")

BLOCKS = {
    "S": dict(name="Сервисный блок ДОУ", r=(2500, 1000, 10080, 11240), floors=(1, 2)),
    "G": dict(name="Групповой корпус ДОУ", r=(10130, 1000, 29410, 10140), floors=(1, 2)),
    "H": dict(name="Жилой дом", r=(1500, 11290, 11500, 18870), floors=(1, 2)),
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
wall("S", "bearing", 2880, 1000, 9700, 1380)       # axis А (NW end)
wall("S", "bearing", 2880, 5880, 9700, 6260)       # axis Б
wall("S", "bearing", 2880, 10860, 9700, 11240)     # axis В (fire wall to the house)
wall("S", "part", 2880, 4280, 9700, 4380)          # stair enclosure | hall (doors on both floors)
wall("S", "part", 5220, 1380, 5340, 4280, (1,))    # closes the space under the lower flight
wall("S", "part", 4480, 4380, 4600, 5880, (1,))    # tambour
wall("S", "part", 2880, 7260, 6420, 7380, (1,))    # staff band | kitchen
wall("S", "part", 4380, 6260, 4500, 7260, (1,))    # staff WC | staff changing
wall("S", "part", 6300, 6260, 6420, 7260, (1,))
wall("S", "part", 8320, 6260, 8440, 7500)          # lift shaft
wall("S", "part", 8440, 7380, 9700, 7500)
wall("S", "part", 2880, 8500, 6600, 8600, (1,))    # kitchen | loading, stores
wall("S", "part", 6500, 8600, 6600, 10860, (1,))
wall("S", "part", 4480, 8600, 4580, 10860, (1,))
wall("S", "part", 2880, 9800, 4480, 9900, (1,))
wall("S", "part", 3680, 1380, 3800, 4280, (2,))    # 2F store behind the stairwell
wall("S", "part", 7000, 6260, 7120, 10860, (2,))
wall("S", "part", 2880, 8450, 7000, 8570, (2,))
wall("S", "part", 8320, 7500, 8440, 10860, (2,))
wall("S", "part", 8440, 8900, 9700, 9020, (2,))
# ---- G block ----------------------------------------------------------------
for x in (10130, 16430, 22730, 29030):
    wall("G", "bearing", x, 1000, x + T, 10140)    # cross walls, axes 3-6, carry ПК63
for x0, x1 in ((10510, 16430), (16810, 22730), (23110, 29030)):
    wall("G", "bearing", x0, 1000, x1, 1380)       # axis А (NW, high-level windows only)
    wall("G", "bearing", x0, 4380, x1, 4760)       # axis Г
    wall("G", "bearing", x0, 9760, x1, 10140)      # axis Д (SE facade, group windows)
for x in (19210, 20900, 26800):
    wall("G", "part", x, 1380, x + TP, 4380)
# ---- H block ----------------------------------------------------------------
wall("H", "bearing", 1500, 11290, 11500, 11670)    # axis Ад (fire wall), carries ПК72
wall("H", "bearing", 1500, 18490, 11500, 18870)    # axis Бд
wall("H", "self", 1500, 11670, 1880, 18490)        # axis 1д (street facade)
wall("H", "self", 11120, 11670, 11500, 18490)      # axis 3д (patio facade)
wall("H", "self", 5600, 11670, 5980, 18490)        # axis 2д (stiffening wall)
wall("H", "part", 1880, 14000, 5600, 14120)        # bedroom | hall
wall("H", "part", 3600, 14120, 3720, 15380)        # shower room / wardrobe
wall("H", "part", 1880, 15260, 3600, 15380)
wall("H", "part", 7480, 11670, 7600, 14200)        # kitchen niche (2F bathroom) | room
wall("H", "part", 7600, 14080, 11120, 14200)
wall("H", "part", 5980, 14200, 7480, 14320, (2,))
wall("H", "part", 5980, 15380, 8820, 15500, (2,))
wall("H", "part", 8700, 14200, 8820, 15380, (2,))

# ---- openings ---------------------------------------------------------------
# ori 'v': wall runs along Y (thin in X = c0..c1), opening spans a0..a1 in Y; ori 'h': wall runs along X.
# swing = (hinge at 'a0'|'a1', side +1/-1 = leaf opens toward +/- of the thin axis)
# exit = door on an escape route; grp = door used by a whole group (clear width >= 1.0 m)
O = []


def op(b, floors, ori, c0, c1, a0, a1, typ, h, sill=0, swing=None, note="", ext=False, leaves=1, door_part=None, exit=False, grp=False):
    O.append(dict(b=b, floors=floors, ori=ori, c0=c0, c1=c1, a0=a0, a1=a1, typ=typ, h=h, sill=sill, swing=swing,
                  note=note, ext=ext, leaves=leaves, door_part=door_part, exit=exit or grp, grp=grp))


HW = dict(h=700, sill=2100)     # high-level windows in the NW walls (bottom 2.1 m above the floor)
# S, NE street facade (axis 1)
op("S", (1,), "v", 2500, 2880, 4470, 5780, "door", 2400, swing=("a0", -1), note="главный вход", ext=True, leaves=2, grp=True)
op("S", (2,), "v", 2500, 2880, 4470, 5780, "window", 1500, 900, ext=True)
op("S", (1,), "v", 2500, 2880, 7400, 9695, "block", 2400, 900, swing=("a1", -1), note="окно кухни + дверь загрузочной", ext=True,
   door_part=(8695, 9695))
op("S", (2,), "v", 2500, 2880, 7400, 9695, "window", 1500, 900, ext=True)
# S, NW end wall (axis А): high window of the stair enclosure
op("S", (1, 2), "h", 1000, 1380, 6000, 7200, "window", HW["h"], HW["sill"], ext=True, note="лестничная клетка")
# S, SW wall (axis 2): link to the group block, serving hatches
op("S", (1, 2), "v", 9700, 10080, 2545, 3655, "arch", 2100, note="портал к двери раздевальной")
op("S", (1, 2), "v", 9700, 10080, 7600, 8500, "hatch", 900, 900, note="раздаточный проём")
# S, lift shaft loading door
op("S", (1, 2), "h", 7380, 7500, 8700, 9500, "hatch", 1000, 900, note="дверь шахты подъёмника")
# S, axis Б
op("S", (1,), "h", 5880, 6260, 4650, 5560, "door", 2100, swing=("a1", 1), note="гардероб персонала")
op("S", (1,), "h", 5880, 6260, 7200, 8210, "door", 2100, swing=("a0", 1), note="пищеблок – вестибюль", exit=True)
op("S", (2,), "h", 5880, 6260, 7200, 8210, "door", 2100, swing=("a0", -1), note="адм. блок – холл", exit=True)
# S partitions
op("S", (1,), "h", 4280, 4380, 8445, 9555, "door", 2100, swing=("a0", 1), note="лестничная клетка – вестибюль", leaves=2, grp=True)
op("S", (2,), "h", 4280, 4380, 8445, 9555, "door", 2100, swing=("a0", -1), note="холл – лестничная клетка", leaves=2, grp=True)
op("S", (1,), "h", 4280, 4380, 2980, 3690, "door", 2100, swing=("a0", -1), note="кладовая, щитовая")
op("S", (1,), "v", 4480, 4600, 4580, 5690, "door", 2100, swing=("a0", -1), note="тамбур", leaves=2, grp=True)
op("S", (1,), "v", 4380, 4500, 6360, 7070, "door", 2100, swing=("a0", -1), note="санузел персонала")
op("S", (1,), "h", 8500, 8600, 3300, 4210, "door", 2100, swing=("a0", 1))
op("S", (1,), "h", 8500, 8600, 5100, 5910, "door", 2100, swing=("a0", 1))
op("S", (1,), "h", 9800, 9900, 3300, 4010, "door", 2100, swing=("a0", 1))
op("S", (2,), "h", 4280, 4380, 2930, 3640, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 7000, 7120, 6800, 7710, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 7000, 7120, 9000, 9910, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 8320, 8440, 7650, 8460, "door", 2100, swing=("a0", -1))
op("S", (2,), "v", 8320, 8440, 9300, 10010, "door", 2100, swing=("a0", 1))
# G, NE end wall (axis 3)
op("G", (1, 2), "v", 10130, 10510, 2545, 3655, "door", 2100, swing=("a0", -1), note="раздевальная – лестничная клетка", grp=True, leaves=2)
op("G", (1, 2), "v", 10130, 10510, 7600, 8500, "hatch", 900, 900, note="раздаточный проём")
# G, cross walls (axes 4, 5): group zone openings; door раздевальная - medical room
for x in (16430, 22730):
    op("G", (1, 2), "v", x, x + T, 6310, 8210, "arch", 2400, note="проём между зонами групповой, ж/б рама")
op("G", (1, 2), "v", 16430, 16810, 2545, 3455, "door", 2100, swing=("a0", 1), note="из раздевальной")
# G, NW wall (axis А): high-level windows
for a0, a1 in ((11700, 12900), (14450, 15650), (17200, 18400), (19950, 20850), (23200, 24700), (26965, 27865)):
    op("G", (1, 2), "h", 1000, 1380, a0, a1, "window", HW["h"], HW["sill"], ext=True, note="высокое окно, фрамуга")
# G, SE facade (axis Д): group windows; bay 3 = window + door block
op("G", (1, 2), "h", 9760, 10140, 11870, 15070, "window", 2100, 600, ext=True)
op("G", (1, 2), "h", 9760, 10140, 18170, 21370, "window", 2100, 600, ext=True)
op("G", (1,), "h", 9760, 10140, 24470, 27670, "block", 2700, 600, swing=("a1", 1), ext=True, door_part=(26560, 27670),
   note="окно + выход на площадку", grp=True)
op("G", (2,), "h", 9760, 10140, 24470, 27670, "block", 2700, 600, swing=("a1", 1), ext=True, door_part=(26560, 27670),
   note="окно + выход на наружную лестницу", grp=True)
# G, axis Г doors
op("G", (1, 2), "h", 4380, 4760, 14300, 15410, "door", 2100, swing=("a1", -1), note="раздевальная – групповая", grp=True)
op("G", (1, 2), "h", 4380, 4760, 19400, 20310, "door", 2100, swing=("a0", -1), note="буфетная")
op("G", (1, 2), "h", 4380, 4760, 21860, 22670, "door", 2100, swing=("a0", -1), note="кладовая")
op("G", (1, 2), "h", 4380, 4760, 24220, 25130, "door", 2100, swing=("a0", -1), note="туалетная")
op("G", (1, 2), "h", 4380, 4760, 26950, 27860, "door", 2100, swing=("a0", -1))
# H, street facade (axis 1д)
op("H", (1, 2), "v", 1500, 1880, 12835, 13835, "window", 1500, 900, ext=True)
op("H", (1,), "v", 1500, 1880, 15380, 16390, "door", 2100, swing=("a0", 1), note="вход в дом", ext=True)
op("H", (2,), "v", 1500, 1880, 15380, 16390, "window", 1500, 900, ext=True)
# H, patio facade (axis 3д)
op("H", (1, 2), "v", 11120, 11500, 12835, 13835, "window", 1500, 900, ext=True)
op("H", (1,), "v", 11120, 11500, 15380, 17325, "block", 2100, 900, swing=("a0", 1), ext=True, door_part=(15380, 16290),
   note="окно + дверь в патио")
op("H", (2,), "v", 11120, 11500, 15380, 17325, "window", 1500, 900, ext=True)
# H, internal
op("H", (1, 2), "v", 5600, 5980, 14400, 15310, "door", 2100, swing=("a0", -1))
op("H", (1, 2), "h", 14000, 14120, 4500, 5310, "door", 2100, swing=("a1", -1))
op("H", (1, 2), "v", 3600, 3720, 14300, 15010, "door", 2100, swing=("a0", 1))
op("H", (1, 2), "h", 14080, 14200, 7700, 8510, "door", 2100, swing=("a0", -1))
op("H", (2,), "h", 14200, 14320, 6200, 6910, "door", 2100, swing=("a0", -1))
op("H", (2,), "h", 15380, 15500, 6200, 7010, "door", 2100, swing=("a0", 1))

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
    room(p + 3, "G", fl, "Медицинская комната (место изоляции)" if fl == 1 else "Кабинет логопеда-психолога, методический",
         [(16810, 1380, 19210, 4380)], "admin", "М" if fl == 1 else "А", "П2" if fl == 1 else "П1")
    room(p + 4, "G", fl, f"Буфетная {g}", [(19330, 1380, 20900, 4380)], "wet", "М", "П2")
    room(p + 5, "G", fl, f"Кладовая кроватей и игрушек {g}", [(21020, 1380, 22730, 4380)], "store", "К", "П3")
    room(p + 6, "G", fl, f"Туалетная-умывальная {g}", [(23110, 1380, 26800, 4380)], "wet", "М", "П2")
    room(p + 7, "G", fl, "Комната персонала (воспитателей)" if fl == 1 else "Комната воспитателей, бельевая",
         [(26920, 1380, 29030, 4380)], "admin", "А", "П1")
room(108, "S", 1, "Тамбур", [(2880, 4380, 4480, 5880)], "hall", "В", "П4")
room(109, "S", 1, "Вестибюль-коридор", [(4600, 4380, 9700, 5880)], "hall", "В", "П4")
room(110, "S", 1, "Лестничная клетка", [(5340, 1380, 9700, 4280)], "stair", "В", "П4")
room(111, "S", 1, "Кладовая под лестницей (инвентарь, щитовая)", [(2880, 1380, 5220, 4280)], "store", "К", "П3")
room(112, "S", 1, "Кухня: горячий цех, заготовочная, раздаточная, мойка кух. посуды",
     [(6420, 6260, 8320, 7380), (2880, 7380, 8320, 8500), (8320, 7500, 9700, 8500), (6600, 8500, 9700, 10860)], "kitchen", "М", "П2")
room(113, "S", 1, "Загрузочная", [(2880, 8600, 4480, 9800)], "kitchen", "М", "П2")
room(114, "S", 1, "Кладовая овощей", [(2880, 9900, 4480, 10860)], "kitchen", "М", "П2")
room(115, "S", 1, "Кладовая продуктов", [(4580, 8600, 6500, 10860)], "kitchen", "М", "П2")
room(116, "S", 1, "Гардероб персонала", [(4500, 6260, 6300, 7260)], "wet", "М", "П2")
room(117, "S", 1, "Санузел персонала", [(2880, 6260, 4380, 7260)], "wet", "М", "П2")
room(118, "S", 1, "Шахта подъёмника", [LIFT["r"]], "shaft", "К", "П3")
room(208, "S", 2, "Коридор-холл", [(2880, 4380, 9700, 5880)], "hall", "В", "П4")
room(209, "S", 2, "Лестничная клетка", [(3800, 1380, 9700, 4280)], "stair", "В", "П4")
room(210, "S", 2, "Кладовая", [(2880, 1380, 3680, 4280)], "store", "К", "П3")
room(211, "S", 2, "Кабинет заведующей", [(2880, 6260, 7000, 8450)], "admin", "А", "П1")
room(212, "S", 2, "Комната персонала", [(2880, 8570, 7000, 10860)], "admin", "А", "П1")
room(213, "S", 2, "Коридор адм. блока", [(7120, 6260, 8320, 10860)], "hall", "В", "П4")
room(214, "S", 2, "Раздаточная 2 этажа (у подъёмника)", [(8440, 7500, 9700, 8900)], "wet", "М", "П2")
room(215, "S", 2, "Санузел персонала", [(8440, 9020, 9700, 10860)], "wet", "М", "П2")
room(216, "S", 2, "Шахта подъёмника", [LIFT["r"]], "shaft", "К", "П3")
HALL = [(3720, 14120, 5600, 15380), (1880, 15380, 5600, 18490)]
room(1, "H", 1, "Прихожая-холл с лестницей", HALL, "h_hall", "Ж1", "П5")
room(2, "H", 1, "Спальня", [(1880, 11670, 5600, 14000)], "h_bed", "Ж1", "П6")
room(3, "H", 1, "Детская", [(7600, 11670, 11120, 14080)], "h_bed", "Ж1", "П6")
room(4, "H", 1, "Санузел с душем", [(1880, 14120, 3600, 15260)], "h_wet", "Ж2", "П7")
room(5, "H", 1, "Кухня-ниша", [(5980, 11670, 7480, 14200)], "h_kitchen", "Ж2", "П7")
room(6, "H", 1, "Мехмонхона (гостиная-столовая)", [(5980, 14200, 11120, 18490)], "h_living", "Ж1", "П6")
room(7, "H", 2, "Холл 2 этажа с лестницей", HALL, "h_hall", "Ж1", "П5")
room(8, "H", 2, "Спальня 2", [(1880, 11670, 5600, 14000)], "h_bed", "Ж1", "П6")
room(9, "H", 2, "Гардеробная", [(1880, 14120, 3600, 15260)], "h_store", "Ж1", "П5")
room(10, "H", 2, "Ванная", [(5980, 11670, 7480, 14200)], "h_wet", "Ж2", "П7")
room(11, "H", 2, "Спальня 3 (кабинет)", [(7600, 11670, 11120, 14080)], "h_bed", "Ж1", "П6")
room(12, "H", 2, "Коридор", [(5980, 14320, 7600, 15380), (7600, 14200, 8700, 15380)], "h_hall", "Ж1", "П5")
room(13, "H", 2, "Спальня 4 (родителей)", [(5980, 15500, 8820, 18490), (8820, 14200, 11120, 18490)], "h_bed", "Ж1", "П6")


def rooms(b=None, fl=None, cat=None):
    return [r for r in R if (b is None or r["b"] in b) and (fl is None or r["fl"] == fl) and (cat is None or r["cat"] == cat)]


# ---- site zones (m) for the final генплан -------------------------------------
# kinds 'play' (игровая площадка, сменная) and 'sport' (физкультурная площадка) are the children's ground
SITE = dict(
    bld=[("S", (2.5, 1.0, 10.13, 11.29)), ("H", (1.5, 11.29, 11.5, 18.87)), ("G", (10.13, 1.0, 29.41, 10.14))],
    zones=[("waste", "МК", (0.15, 10.0, 1.25, 11.2)), ("path", "Вход детей", (0, 0.0, 2.5, 5.6)),
           ("park", "P / загрузка", (0, 5.6, 2.5, 11.29)), ("hyard", "Палисадник", (0, 11.29, 1.5, 20.0)),
           ("hyard", "", (1.5, 18.87, 11.5, 20.0)), ("hyard", "Патио", (11.5, 11.14, 13.0, 20.0)),
           ("path", "Отмостка-дорожка", (10.13, 10.14, 29.41, 11.14)), ("path", "", (10.13, 11.14, 11.5, 11.29)),
           ("path", "", (29.41, 10.14, 30.0, 11.14)),
           ("path", "Нар. лестница", (28.8, 11.14, 30.0, 17.44)),
           ("can1", "Навес 1", (13.1, 16.1, 20.6, 20.0)), ("can2", "Навес 2", (20.8, 16.1, 28.3, 20.0)),
           ("play", "Игровая площадка", (13.0, 16.06, 28.8, 20.0)), ("play", "", (28.8, 17.44, 30.0, 20.0)),
           ("sport", "Физкультурная площадка", (13.0, 11.14, 28.8, 16.06))])
RATE = dict(young=4.5, old=5.5, sport=3.0, room=3.3, canopy=28.0)


def zone_area(kind):
    return round(sum((r[2] - r[0]) * (r[3] - r[1]) for k, n, r in SITE["zones"] if k == kind), 2)


def ground():
    """Children's ground, m2: stage 2 = play + sport; stage 1 = the same plus the strip reserved for the escape stair."""
    play, sport = zone_area("play"), zone_area("sport")
    esc = [(r[2] - r[0]) * (r[3] - r[1]) for k, n, r in SITE["zones"] if n == "Нар. лестница"][0]
    return dict(play=play, sport=sport, esc=round(esc, 2), A2=round(play + sport, 2), A1=round(play + sport + esc, 2))


def capacities():
    """C1 = all outdoor norms on the plot (separate playgrounds + training ground); C2 = playground by shifts + training ground;
    C3 = playground by shifts, no separate training ground. Every requirement is taken with the 3 % reserve."""
    g = ground()
    y, o, sp = RATE["young"], RATE["old"], RATE["sport"]
    room_cap = int(rooms("G", 1, "group")[0]["area"] / RES / RATE["room"])
    N = min(25, room_cap)

    def best(need, A, two):
        top = (0, 0, 0, 0.0)
        for n1 in range(0, N + 1):
            for n2 in (range(1, N + 1) if two else [0]):
                if two and (n1 == 0 or abs(n1 - n2) > 3):
                    continue
                req = need(n1, n2)
                if req * RES <= A + 1e-9 and (n1 + n2, -abs(n1 - n2)) > (top[0], -abs(top[1] - top[2])):
                    top = (n1 + n2, n1, n2, req)
        return dict(places=top[0], g1=top[1], g2=top[2], required=round(top[3], 1), available=A, reserve_pct=round((A / top[3] - 1) * 100, 1))
    c1 = lambda a, b: y * a + o * b + sp * (a + b)
    c2 = lambda a, b: max(y * a, o * b) + sp * (a + b)
    c3 = lambda a, b: max(y * a, o * b)
    return dict(ground=g, room_cap=N,
                stage1=dict(C1=best(c1, g["A1"], False), C2=best(c2, g["A1"], False), C3=best(c3, g["A1"], False)),
                stage2=dict(C1=best(c1, g["A2"], True), C2=best(c2, g["A2"], True), C3=best(c3, g["A2"], True)))


APPROVAL = dict(C1="не требуется (все наружные нормы на участке)",
                C2="СЭС: сменный график прогулок двух групп на одной игровой площадке",
                C3="СЭС: сменный график + отсутствие отдельной физкультурной площадки (занятия на игровой площадке / в групповой)")

# entrance porches / ramps on the ground (mm): (block, rect, label, steps side)
PORCH = [("S", (1000, 4100, 2500, 6150), "крыльцо", "x"), ("S", (1300, 500, 2500, 4100), "пандус 1:12", "ramp"),
         ("S", (900, 8500, 2500, 9900), "крыльцо", "x"), ("H", (300, 15100, 1500, 16700), "крыльцо", "x"),
         ("H", (11500, 15200, 12700, 16500), "крыльцо", "x"), ("G", (26460, 10140, 27800, 11440), "крыльцо", "x")]


# ---- checks ---------------------------------------------------------------------
def pier_report(kinds=("bearing",), blocks=None):
    """Piers between openings and to outer corners along every brick wall line (mm)."""
    rep = []
    lines = {}
    for w in W:
        if w["kind"] not in kinds or (blocks and w["b"] not in blocks):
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
    import math
    C = []

    def add(req, required, drawn, mode="min", unit="", note="", exact=False):
        if mode == "min":
            reserve = (drawn / required - 1) * 100
        else:
            reserve = (required / drawn - 1) * 100
        C.append(dict(requirement=req, required=f"{'=' if exact else '≥' if mode == 'min' else '≤'} {required:g} {unit}".strip(), drawn=f"{drawn:g} {unit}".strip(),
                      reserve_pct=round(0.0 if exact else reserve, 1), ok=bool(exact and abs(drawn - required) < 1e-6 or reserve >= 3.0 - 1e-9), note=note))

    for fl in (1, 2):
        g = rooms("G", fl, "group")[0]
        add(f"Групповая {fl}: площадь на 25 детей (3,3 м²/реб.)", 25 * 3.3, g["area"], unit="м²")
        add(f"Групповая {fl}: глубина при одностороннем освещении", 6.0, 5.0, "max", "м")
        add(f"Групповая {fl}: высота помещения", 3.0, KG_CLEAR, unit="м")
    add("Окна групповых: ориентация (допустимо Ю, ЮВ, В = аз. 90…180°)", 90, 140, unit="° азимут", note="ЮВ; запас до границы сектора 40°/50°")
    for fl in (1, 2):
        for num, nm in ((fl * 100 + 2, "Раздевальная"), (fl * 100 + 6, "Туалетная-умывальная")):
            rm = [r for r in R if r["num"] == num][0]
            q = rm["rects"][0]
            ws = [o for o in O if o["b"] == "G" and fl in o["floors"] and o["typ"] == "window" and o["c0"] == 1000 and q[0] <= o["a0"] and o["a1"] <= q[2]]
            ga = sum(o["w"] * o["h"] for o in ws) / 1e6
            add(f"{nm} {fl}: собственные окна (свет, проветривание), площадь остекления ≥ 1/20 пола", round(rm["area"] / 20, 2), round(ga, 2), unit="м²",
                note=f"{len(ws)} высоких окна, низ 2,1 м от пола (решение ГАП: не менее 1/20 площади пола)")
    add("Лестница ДОУ: ширина марша", 1.35, STAIR["flight_w"] / 1000, unit="м")
    add("Лестница ДОУ: ширина площадок (мин.; не менее 1,35 м)", 1.35, min(STAIR["landing"], STAIR["mid_landing"]) / 1000, unit="м", note="этажные 1,40; промежуточная 1,42")
    for fl in (1, 2):
        n = len([o for o in O if o["b"] == "S" and fl in o["floors"] and o["c0"] == 4280 and o["grp"]]) + \
            len([o for o in O if o["b"] == "G" and fl in o["floors"] and o["c0"] == 10130 and o["typ"] == "door"])
        add(f"Лестничная клетка, {fl} этаж: двери, отделяющие от вестибюля/холла и раздевальной", 2, n, unit="шт.", exact=True)
    slope = math.degrees(math.atan(ESC["riser"] / ESC["tread"]))
    add("Наружная эвакуационная лестница: ширина", 0.8, ESC["width"] / 1000, unit="м")
    add("Наружная эвакуационная лестница: уклон", 45.0, round(slope, 1), "max", "°")
    add("Наружная лестница: марш вне окон 1 этажа и вне отмостки (от ближайшего окна до марша, в плане)", 1.0, round((ESC["x0"] - 26560) / 1000, 2), unit="м",
        note="марш перпендикулярен фасаду, вдоль ЮЗ ограды; над отмосткой только площадка на отм. +3,450")
    wd = lambda o: ((o["door_part"][1] - o["door_part"][0]) if o["door_part"] else o["w"]) - FRAME
    kg = [o for o in O if o["b"] in ("S", "G")]
    add("Двери на пути движения целой группы: ширина в свету (мин.)", 1.0, min(wd(o) for o in kg if o["grp"]) / 1000, unit="м")
    add("Прочие двери эвакуационных выходов ДОУ: ширина в свету (мин.)", 0.9, min(wd(o) for o in kg if o["exit"] and not o["grp"]) / 1000, unit="м")
    add("2-й этаж ДОУ: число эвакуационных выходов (лестничная клетка + наружная лестница)", 2, 2, unit="шт.", exact=True, note="2 рассредоточенных выхода")
    add("Подъёмник кухня – раздаточная 2 этажа: шахта в плане (мин. сторона)", 1.0, min(LIFT["r"][2] - LIFT["r"][0], LIFT["r"][3] - LIFT["r"][1]) / 1000, unit="м",
        note="малый грузовой подъёмник 100 кг, кабина 0,96 × 0,88 м")
    # structure
    for b, sp, what in (("S", 4980, "оси А-Б-В"), ("G", 6300, "оси 3-4-5-6"), ("H", 5520, "оси 1д-2д-3д")):
        add(f"Шаг поперечных несущих стен, блок {b} ({what})", 8.5, sp / 1000, "max", "м")
    add("Пролёт плит ПК блоков S и H (ПК72)", 7.2, 7.2, unit="м", exact=True, note="типовой пролёт")
    add("Проём между зонами групповой (оси 4, 5): простенки до граней продольных стен", 1.5, 1.55, unit="м")
    add("ДОУ: простенки несущих стен и углы (мин. из всех)", 1.5, min(p["pier"] for p in pier_report(blocks=("S", "G"))) / 1000, unit="м")
    hp = pier_report(("bearing", "self"), ("H",))
    add("Дом: простенки и углы всех кирпичных стен, 1 и 2 этажи (мин. из всех)", 1.5, min(p["pier"] for p in hp) / 1000, unit="м",
        note=f"проверено {len(hp)} простенков; решение 0,75 м отменено")
    # house rooms
    add("Дом: мехмонхона (гостиная-столовая)", 16.0, rooms("H", 1, "h_living")[0]["area"], unit="м²")
    for fl in (1, 2):
        for r in rooms("H", fl, "h_bed"):
            add(f"Дом, {fl} этаж: {r['name'].lower()}", 8.0, r["area"], unit="м²")
    add("Дом, этап 2: общая площадь (цель ≥ 75 м²)", 75.0, round(sum(r["area"] for r in rooms("H")), 2), unit="м²", note="этап 1 — 58,9 м² в том же пятне; 2 этаж + внутренняя лестница")
    add("Дом: лестница, ширина марша (решение ГАП ≥ 0,85 м)", 0.85, HSTAIR["flight_w"] / 1000, unit="м")
    # outdoor capacity
    cp = capacities(); g = cp["ground"]
    for st in (1, 2):
        for k in ("C1", "C2", "C3"):
            c = cp[f"stage{st}"][k]
            split = f"{c['g1']}+{c['g2']}" if st == 2 else f"{c['g1']}"
            add(f"Этап {st}, {k} = {c['places']} мест ({split}): требуемая площадь площадок на участке", c["required"], c["available"], "max", "м²")
            C[-1]["required"], C[-1]["drawn"] = f"≥ {c['required']:g} м²", f"{c['available']:g} м²"
            C[-1]["reserve_pct"] = c["reserve_pct"]; C[-1]["ok"] = c["reserve_pct"] >= 3.0 - 1e-9
    c2 = cp["stage2"]["C2"]
    add("Генплан (зонирование по C2): игровая площадка в смену", max(RATE["young"] * c2["g1"], RATE["old"] * c2["g2"]), g["play"], unit="м²")
    add("Генплан (зонирование по C2): физкультурная площадка, 3,0 м² на место", RATE["sport"] * c2["places"], g["sport"], unit="м²")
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
    print(capacities())
    print(sorted(set((p["pier"], p["block"], p["wall"], p["kind"]) for p in pier_report()))[:8])
    print(sorted(set((o["mark"], o["w"], o["h"]) for o in O)))
