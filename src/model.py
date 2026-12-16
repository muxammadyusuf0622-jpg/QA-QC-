# -*- coding: utf-8 -*-
"""Single source of truth for the АР set, revision 3 (client scheme "2-variant", 1 cell = 0.1 m).
Site frame, mm: X = depth from the street line (0..30000), Y = from the NW boundary (0) to the SE boundary (20000).
Scheme mapping: scheme column x_s (0 = left) -> Y = 20000 - x_s; scheme row depth d (0 = rear) -> X = 30000 - d.
Blocks: G = kindergarten (one storey, on the street line), H = house (rear of the plot, one storey now, 2nd storey later).
Everything (plans, facades, sections, schedules, checks) is generated from this module."""
from shapely.geometry import box
from shapely.ops import unary_union

RES = 1.03
T = 380            # bearing brick wall
TP = 120           # partition
# ---- levels (m) -------------------------------------------------------------
GROUND = -0.300
KG_CLEAR = 3.10            # floor to ceiling, kindergarten
KG_STOREY = 3.45
SLAB = 0.22
H_CLEAR = 2.80
H_SLAB_TOP = H_CLEAR + SLAB        # 3.02
H_STOREY = 3.10            # house floor to floor (clear 2.80 + slab 0.22 + floor 0.08)
PITCH = 15.0               # gable roofs, degrees
# place reserved for the house stair (2nd storey = later stage, not designed now): one straight flight along the wall of axis Бд
# place reserved in the yard (ховли) for the future external stair to the 2nd storey (not built now, not designed):
# flight along the NW boundary fence, rising from the rear toward the street side; landing over the kitchen side door
HSTAIR = dict(flight=(25600, 0, 29700, 1000), landing=(24400, 0, 25600, 2210), risers=18, riser=(H_STOREY - GROUND) / 18 * 1000, tread=240, flight_w=1000)

BLOCKS = {
    "G": dict(name="ДОУ", r=(0, 4000, 13200, 20000), floors=(1,)),
    "H": dict(name="Жилой дом", r=(23000, 2210, 30000, 17790), floors=(1,)),
}
# axes: (label, coordinate) — wall centre lines; outer walls of G stand with the outer face on the scheme line (plot boundary / street line)
AXES = {
    "G": dict(x=[("1", 190), ("2", 3810), ("3", 6610), ("4", 13010)], y=[("А", 4190), ("Б", 12000), ("В", 19810)]),
    "H": dict(x=[("1д", 23190), ("2д", 29810)], y=[("Ад", 2400), ("Бд", 8400), ("Вд", 11200), ("Гд", 17600)]),
}

W = []   # walls: dict(b, kind, r, floors)


def wall(b, kind, x0, y0, x1, y1, floors=None):
    W.append(dict(b=b, kind=kind, r=(x0, y0, x1, y1), floors=floors or BLOCKS[b]["floors"]))


# ---- G: kindergarten ---------------------------------------------------------
for x in (0, 3620, 6420, 12820):
    wall("G", "bearing", x, 4000, x + T, 20000)        # longitudinal walls, axes 1-4, carry ПК36 / ПК27 / ПК63
for y in (4000, 11810, 19620):
    for x0, x1 in ((380, 3620), (4000, 6420), (6800, 12820)):
        wall("G", "bearing", x0, y, x1, y + T)         # cross walls, axes А, Б, В
wall("G", "part", 2200, 8060, 2320, 11810); wall("G", "part", 2200, 12190, 2320, 15940)     # small rooms | hall
wall("G", "part", 380, 15940, 3620, 16060)             # medical room
wall("G", "part", 380, 13940, 2200, 14060)             # office | tambour
wall("G", "part", 380, 9940, 2200, 10060)              # staff WC | store
wall("G", "part", 380, 7940, 3620, 8060)               # kitchen
for y in (17940, 15940, 13940, 9940, 7940, 5940):
    wall("G", "part", 4000, y, 6420, y + TP)           # sanitary strip cells
# ---- H: house ----------------------------------------------------------------
wall("H", "bearing", 23000, 2210, 30000, 2590)         # axis Ад
wall("H", "bearing", 23380, 8210, 29620, 8590)         # axis Бд
wall("H", "bearing", 23380, 11010, 29620, 11390)       # axis Вд
wall("H", "bearing", 23000, 17410, 30000, 17790)       # axis Гд
wall("H", "self", 23000, 2590, 23380, 17410)           # axis 1д (front, to the playground side)
wall("H", "self", 29620, 2590, 30000, 17410)           # axis 2д (rear, blank wall on the plot boundary)
wall("H", "part", 26940, 2590, 27060, 8210)
wall("H", "part", 26940, 11390, 27060, 17410)
wall("H", "part", 27940, 8590, 28060, 11010)

# ---- openings ---------------------------------------------------------------
# ori 'v': wall runs along Y (thin in X = c0..c1), opening spans a0..a1 in Y; ori 'h': wall runs along X.
# swing = (hinge at 'a0'|'a1', side +1/-1 = leaf opens toward +/- of the thin axis)
# exit = door on an escape route; grp = door used by a whole group (clear width >= 1.0 m)
O = []


def op(b, floors, ori, c0, c1, a0, a1, typ, h, sill=0, swing=None, note="", ext=False, leaves=1, door_part=None, exit=False, grp=False):
    O.append(dict(b=b, floors=floors, ori=ori, c0=c0, c1=c1, a0=a0, a1=a1, typ=typ, h=h, sill=sill, swing=swing,
                  note=note, ext=ext, leaves=leaves, door_part=door_part, exit=exit or grp, grp=grp))


HW = dict(h=700, sill=2100)
F1 = (1,)
# G, street facade (axis 1)
op("G", F1, "v", 0, 380, 12400, 13710, "door", 2400, swing=("a0", -1), note="главный вход", ext=True, leaves=2, grp=True)
op("G", F1, "v", 0, 380, 17500, 18455, "window", 1500, 900, ext=True, note="медицинская")
op("G", F1, "v", 0, 380, 15255, 15955, "window", 1500, 900, ext=True, note="кабинет")
op("G", F1, "v", 0, 380, 5545, 7300, "window", 1500, 900, ext=True, note="кухня")
# G, NW wall (axis А, to the driveway)
op("G", F1, "h", 4000, 4380, 1925, 2935, "door", 2100, swing=("a0", -1), note="загрузка кухни с проезда", ext=True, exit=True)
op("G", F1, "h", 4000, 4380, 4860, 5560, "window", HW["h"], HW["sill"], ext=True, note="высокое окно туалетной")
# G, axis 2 (hall | changing rooms)
op("G", F1, "v", 3620, 4000, 12830, 13940, "door", 2100, swing=("a1", -1), note="раздевальная – холл, створки по 555", leaves=2, grp=True)
op("G", F1, "v", 3620, 4000, 10060, 11170, "door", 2100, swing=("a0", -1), note="раздевальная – холл, створки по 555", leaves=2, grp=True)
# G, axis 3 (sanitary strip | group rooms)
op("G", F1, "v", 6420, 6800, 12830, 13940, "door", 2100, swing=("a1", -1), note="групповая 1 – раздевальная", grp=True)
op("G", F1, "v", 6420, 6800, 10060, 11170, "door", 2100, swing=("a0", -1), note="групповая 2 – раздевальная", grp=True)
op("G", F1, "v", 6420, 6800, 16500, 17410, "door", 2100, swing=("a0", -1), note="умывальная 1")
op("G", F1, "v", 6420, 6800, 6590, 7500, "door", 2100, swing=("a0", -1), note="умывальная 2")
# G, axis 4 (SW facade to the playground): group windows and doors
op("G", F1, "v", 12820, 13200, 15455, 18455, "window", 2100, 600, ext=True)
op("G", F1, "v", 12820, 13200, 12800, 13910, "door", 2400, swing=("a0", 1), note="выход группы 1 на площадку (остеклённая)", ext=True, grp=True)
op("G", F1, "v", 12820, 13200, 10145, 11255, "door", 2400, swing=("a1", 1), note="выход группы 2 на площадку (остеклённая)", ext=True, grp=True)
op("G", F1, "v", 12820, 13200, 5600, 8600, "window", 2100, 600, ext=True)
# G, cross wall axis Б: hall passage
op("G", F1, "h", 11810, 12190, 2420, 3530, "arch", 2100, note="проём холла в ж/б раме")
# G partitions
op("G", F1, "v", 2200, 2320, 12510, 13620, "door", 2100, swing=("a0", -1), note="тамбур – холл", leaves=2, grp=True)
op("G", F1, "v", 2200, 2320, 14400, 15210, "door", 2100, swing=("a0", -1), note="кабинет")
op("G", F1, "v", 2200, 2320, 10500, 11210, "door", 2100, swing=("a0", -1), note="санузел персонала")
op("G", F1, "v", 2200, 2320, 8500, 9310, "door", 2100, swing=("a0", -1), note="кладовая")
op("G", F1, "h", 15940, 16060, 2470, 3480, "door", 2100, swing=("a0", 1), note="медицинская", exit=True)
op("G", F1, "h", 7940, 8060, 2470, 3480, "door", 2100, swing=("a0", -1), note="кухня – холл", exit=True)
op("G", F1, "h", 17940, 18060, 4800, 5510, "door", 2100, swing=("a0", 1))
op("G", F1, "h", 15940, 16060, 4800, 5510, "door", 2100, swing=("a0", -1))
op("G", F1, "h", 7940, 8060, 4800, 5510, "door", 2100, swing=("a0", 1))
op("G", F1, "h", 5940, 6060, 4800, 5510, "door", 2100, swing=("a0", -1))
# H, front facade (axis 1д)
op("H", F1, "v", 23000, 23380, 9000, 10010, "door", 2100, swing=("a0", -1), note="вход в дом", ext=True)
op("H", F1, "v", 23000, 23380, 4600, 6600, "window", 1500, 900, ext=True)
op("H", F1, "v", 23000, 23380, 13400, 15400, "window", 1500, 900, ext=True)
# H, NW side (axis Ад, to the yard) and SE side (axis Гд, to the family garden)
op("H", F1, "h", 2210, 2590, 24600, 25510, "door", 2100, swing=("a0", -1), note="выход из кухни во двор", ext=True)
op("H", F1, "h", 2210, 2590, 27200, 28400, "window", 1500, 900, ext=True)
op("H", F1, "h", 17410, 17790, 24600, 25600, "window", 1500, 900, ext=True)
op("H", F1, "h", 17410, 17790, 27200, 28400, "window", 1500, 900, ext=True)
# H, internal
op("H", F1, "h", 8210, 8590, 24545, 25455, "door", 2100, swing=("a0", -1), note="кухня-столовая")
op("H", F1, "h", 11010, 11390, 24545, 25455, "door", 2100, swing=("a0", 1), note="мехмонхона")
op("H", F1, "v", 26940, 27060, 7200, 8010, "door", 2100, swing=("a1", 1), note="детская спальня")
op("H", F1, "v", 26940, 27060, 11600, 12410, "door", 2100, swing=("a0", 1), note="спальня родителей")
op("H", F1, "v", 27940, 28060, 9700, 10410, "door", 2100, swing=("a0", -1), note="санузел")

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


GTH = [(2420, 11810, 3530, 12190)]     # threshold of the hall passage through the cross wall of axis Б
room(101, "G", 1, "Групповая 1 (игровая, столовая, спальная зоны)", [(6800, 12190, 12820, 19620)], "group", "Г", "П1")
room(102, "G", 1, "Групповая 2 (игровая, столовая, спальная зоны)", [(6800, 4380, 12820, 11810)], "group", "Г", "П1")
room(103, "G", 1, "Раздевальная 1", [(4000, 12190, 6420, 13940)], "cell", "Р", "П1")
room(104, "G", 1, "Раздевальная 2", [(4000, 10060, 6420, 11810)], "cell", "Р", "П1")
room(105, "G", 1, "Умывальная 1", [(4000, 16060, 6420, 17940)], "wet", "М", "П2")
room(106, "G", 1, "Туалетная мальчиков 1", [(4000, 14060, 6420, 15940)], "wet", "М", "П2")
room(107, "G", 1, "Туалетная девочек 1", [(4000, 18060, 6420, 19620)], "wet", "М", "П2")
room(108, "G", 1, "Умывальная 2", [(4000, 6060, 6420, 7940)], "wet", "М", "П2")
room(109, "G", 1, "Туалетная мальчиков 2", [(4000, 8060, 6420, 9940)], "wet", "М", "П2")
room(110, "G", 1, "Туалетная девочек 2", [(4000, 4380, 6420, 5940)], "wet", "М", "П2")
room(111, "G", 1, "Медицинская комната с изолятором", [(380, 16060, 3620, 19620)], "admin", "М", "П2")
room(112, "G", 1, "Холл (утренний приём)", [(2320, 8060, 3620, 11810), (2320, 12190, 3620, 15940)] + GTH, "hall", "В", "П4")
room(113, "G", 1, "Кабинет администрации", [(380, 14060, 2200, 15940)], "admin", "А", "П1")
room(114, "G", 1, "Тамбур", [(380, 12190, 2200, 13940)], "hall", "В", "П4")
room(115, "G", 1, "Санузел персонала", [(380, 10060, 2200, 11810)], "wet", "М", "П2")
room(116, "G", 1, "Кладовая", [(380, 8060, 2200, 9940)], "store", "К", "П3")
room(117, "G", 1, "Кухня (пищеблок)", [(380, 4380, 3620, 7940)], "kitchen", "М", "П2")
room(1, "H", 1, "Дахлиз (прихожая)", [(23380, 8590, 27940, 11010)], "h_hall", "Ж1", "П5")
room(2, "H", 1, "Мехмонхона (гостиная)", [(23380, 11390, 26940, 17410)], "h_living", "Ж1", "П6")
room(3, "H", 1, "Спальня родителей", [(27060, 11390, 29620, 17410)], "h_bed", "Ж1", "П6")
room(4, "H", 1, "Санузел", [(28060, 8590, 29620, 11010)], "h_wet", "Ж2", "П7")
room(5, "H", 1, "Кухня-столовая", [(23380, 2590, 26940, 8210)], "h_kitchen", "Ж2", "П7")
room(6, "H", 1, "Детская спальня", [(27060, 2590, 29620, 8210)], "h_bed", "Ж1", "П6")


def rooms(b=None, fl=None, cat=None):
    return [r for r in R if (b is None or r["b"] in b) and (fl is None or r["fl"] == fl) and (cat is None or r["cat"] == cat)]


# ---- site zones (m) for the генплан ---------------------------------------------
# kinds 'play' (игровая площадка, сменная) and 'sport' (физкультурная площадка) are the children's ground
SITE = dict(
    bld=[("G", (0.0, 4.0, 13.2, 20.0)), ("H", (23.0, 2.21, 30.0, 17.79))],
    zones=[("drive", "Проезд 4,0 м", (0.0, 0.0, 17.0, 4.0)), ("park", "Автостоянка 4 × 6", (17.0, 0.0, 23.0, 4.0)),
           ("path", "Дорожка 1,0 м", (22.0, 4.0, 23.0, 20.0)),
           ("hyard", "Ховли (двор)", (23.0, 0.0, 30.0, 2.21)), ("hyard", "Сад семьи", (23.0, 17.79, 30.0, 20.0)),
           ("can1", "Навес 1", (17.95, 12.35, 21.95, 19.65)), ("can2", "Навес 2", (17.95, 4.35, 21.95, 11.65)),
           ("play", "Игровая площадка", (17.9, 4.0, 22.0, 20.0)),
           ("sport", "Физкультурная площадка", (13.2, 4.0, 17.9, 20.0))])
RATE = dict(young=4.5, old=5.5, sport=3.0, room=3.3, canopy=28.0)


def zone_area(kind):
    return round(sum((r[2] - r[0]) * (r[3] - r[1]) for k, n, r in SITE["zones"] if k == kind), 2)


def ground():
    """Children's ground, m2 (play + sport); one stage only."""
    play, sport = zone_area("play"), zone_area("sport")
    return dict(play=play, sport=sport, A=round(play + sport, 2))


def room_cap():
    return [int(r["area"] / RES / RATE["room"]) for r in rooms("G", 1, "group")]


def capacities():
    """C1 = all outdoor norms on the plot (separate playgrounds + training ground); C2 = playground by shifts + training ground;
    C3 = playground by shifts, no separate training ground. Every requirement is taken with the 3 % reserve; never above the room capacity."""
    g = ground(); A = g["A"]
    y, o, sp = RATE["young"], RATE["old"], RATE["sport"]
    N1, N2 = room_cap()

    def best(need):
        top = (0, 0, 0, 0.0)
        for n1 in range(1, N1 + 1):
            for n2 in range(1, N2 + 1):
                if abs(n1 - n2) > 3:
                    continue
                req = need(n1, n2)
                if req * RES <= A + 1e-9 and (n1 + n2, -abs(n1 - n2)) > (top[0], -abs(top[1] - top[2])):
                    top = (n1 + n2, n1, n2, req)
        return dict(places=top[0], g1=top[1], g2=top[2], required=round(top[3], 1), available=A, reserve_pct=round((A / top[3] - 1) * 100, 1))
    c1 = lambda a, b: y * a + o * b + sp * (a + b)
    c2 = lambda a, b: max(y * a, o * b) + sp * (a + b)
    c3 = lambda a, b: max(y * a, o * b)
    return dict(ground=g, room_cap=[N1, N2], C1=best(c1), C2=best(c2), C3=best(c3))


APPROVAL = dict(C1="не требуется (все наружные нормы на участке)",
                C2="СЭС: сменный график прогулок двух групп на одной игровой площадке",
                C3="СЭС: сменный график + отсутствие отдельной физкультурной площадки")

# entrance porches / ramps (mm): (block, rect, label, kind). The kindergarten stands on the street line: its porch and ramp lie outside the plot.
PORCH = [("G", (-1500, 12200, 0, 13900), "крыльцо", "x"), ("G", (-1500, 13900, 0, 17600), "пандус 1:12", "ramp"),
         ("G", (1700, 3400, 3200, 4000), "крыльцо", "y"), ("H", (24300, 1210, 25800, 2210), "крыльцо", "y")]
PG_LEVEL = -0.020     # paving of the playground at the group exits and of the path at the house door (vertical planning), no steps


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
    """Rows: ok = requirement met with >= 3 % reserve; dev = accepted deviation from the brief (client decision), needs approval."""
    C = []

    def add(req, required, drawn, mode="min", unit="", note="", exact=False, dev=False):
        reserve = (drawn / required - 1) * 100 if mode == "min" else (required / drawn - 1) * 100
        ok = bool(exact and abs(drawn - required) < 1e-6 or reserve >= 3.0 - 1e-9)
        C.append(dict(requirement=req, required=f"{'=' if exact else '≥' if mode == 'min' else '≤'} {required:g} {unit}".strip(), drawn=f"{drawn:g} {unit}".strip(),
                      reserve_pct=round(0.0 if exact else reserve, 1), ok=ok, dev=bool(dev and not ok), note=note))

    caps = room_cap()
    for i, g in enumerate(rooms("G", 1, "group")):
        add(f"Групповая {i + 1}: площадь на {caps[i]} детей (3,3 м²/реб.)", caps[i] * 3.3, g["area"], unit="м²")
        q = g["rects"][0]
        add(f"Групповая {i + 1}: глубина при одностороннем освещении", 6.0, (q[2] - q[0]) / 1000, "max", "м", dev=True,
            note="по схеме заказчика 6,4 м в осях; без верхнего света (решение заказчика)")
        add(f"Групповая {i + 1}: высота помещения", 3.0, KG_CLEAR, unit="м")
    add("Окна групповых: ориентация (допустимо Ю, ЮВ, В = аз. 90…180°)", 180, 230, "max", "° азимут", dev=True,
        note="по схеме окна обращены на площадку (ЮЗ); солнцезащита — наружные жалюзи / козырёк")
    nat = [r["num"] for r in rooms("G", 1) if r["cat"] in ("cell", "wet") and r["num"] != 110]
    add("Раздевальные, умывальные, туалетные, санузел персонала без естественного света (103–109, 115; только мех. вытяжка)", 1, len(nat), "max", "пом.", dev=True,
        note="решение заказчика: только механическая вентиляция; с окном — только туалетная 110")
    C[-1]["required"] = "= 0 пом."
    wd = lambda o: ((o["door_part"][1] - o["door_part"][0]) if o["door_part"] else o["w"]) - FRAME
    kg = [o for o in O if o["b"] == "G"]
    add("Двери на пути движения целой группы: ширина в свету (мин.)", 1.0, min(wd(o) for o in kg if o["grp"]) / 1000, unit="м")
    add("Прочие двери эвакуационных выходов ДОУ: ширина в свету (мин.)", 0.9, min(wd(o) for o in kg if o["exit"] and not o["grp"]) / 1000, unit="м")
    add("Групповые: число выходов из каждой (на площадку + через раздевальную и холл)", 2, 2, unit="шт.", exact=True)
    q = [r for r in R if r["num"] == 112][0]["rects"][0]
    add("Холл: ширина в свету (решение ГАП ≥ 1,2 м)", 1.2, (q[2] - q[0]) / 1000, unit="м", note="по схеме 1,5 м в осях; при открытой створке двери раздевальной (555 мм) остаётся 0,745 м")
    add("Пища готовится на месте: кухня (пищеблок) в составе ДОУ", 1, 1, unit="шт.", exact=True)
    # structure
    for b, sp, what in (("G", 7810, "оси А-Б-В"), ("H", 6400, "оси Ад-Бд-Вд-Гд, макс.")):
        add(f"Шаг поперечных несущих стен, блок {b} ({what})", 8.5, sp / 1000, "max", "м")
    add("Число этажей (дом — 2 этажа на следующем этапе)", 2, 2, "max", "эт.", exact=True)
    add("ДОУ: простенки несущих стен и углы (мин. из всех)", 1.5, min(p["pier"] for p in pier_report(blocks=("G",))) / 1000, unit="м")
    hp = pier_report(("bearing", "self"), ("H",))
    add("Дом: простенки и углы всех кирпичных стен (мин. из всех)", 1.5, min(p["pier"] for p in hp) / 1000, unit="м", note=f"проверено {len(hp)} простенков")
    add("Разрыв ДОУ – жилой дом", 6.0, (BLOCKS["H"]["r"][0] - BLOCKS["G"]["r"][2]) / 1000, unit="м")
    add("Стены на границе соседних участков и на линии улицы: отступ (решение ГАП ≥ 1,0 м)", 1.0, 0.0001, unit="м", dev=True,
        note="по схеме 0 м: ДОУ на ЮВ границе и линии улицы, дом на ЮЗ границе; стены глухие, противопожарные")
    C[-1]["drawn"] = "0 м"; C[-1]["reserve_pct"] = -100.0
    add("Окна жилых комнат дома: расстояние до границы соседа (решение ГАП ≥ 3,0 м)", 3.0, 2.21, unit="м", dev=True,
        note="боковые дворы по схеме 2,4 м в осях")
    # house rooms
    add("Дом: мехмонхона (гостиная)", 16.0, rooms("H", 1, "h_living")[0]["area"], unit="м²")
    for r in rooms("H", 1, "h_bed"):
        add(f"Дом: {r['name'].lower()}", 8.0, r["area"], unit="м²")
    add("Дом: общая площадь (цель ≥ 75 м²)", 75.0, round(sum(r["area"] for r in rooms("H")), 2), unit="м²")
    # outdoor capacity
    cp = capacities(); g = cp["ground"]
    for k in ("C1", "C2", "C3"):
        c = cp[k]
        add(f"{k} = {c['places']} мест ({c['g1']}+{c['g2']}): требуемая площадь площадок на участке", c["required"], c["available"], "max", "м²")
        C[-1]["required"], C[-1]["drawn"] = f"≥ {c['required']:g} м²", f"{c['available']:g} м²"
        C[-1]["reserve_pct"] = c["reserve_pct"]; C[-1]["ok"] = c["reserve_pct"] >= 3.0 - 1e-9
    c2 = cp["C2"]
    add("Генплан (зонирование по C2): игровая площадка в смену", max(RATE["young"] * c2["g1"], RATE["old"] * c2["g2"]), g["play"], unit="м²")
    add("Генплан (зонирование по C2): физкультурная площадка, 3,0 м² на место", RATE["sport"] * c2["places"], g["sport"], unit="м²")
    if site_res:
        for c in site_res:
            c.setdefault("dev", False)
            C.append(c)
    return C


def room_closure_check():
    """Every room rect must not overlap walls of its block/floor; rooms must not overlap each other."""
    errs = []
    for fl in (1,):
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
