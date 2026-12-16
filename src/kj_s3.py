# -*- coding: utf-8 -*-
"""КЖ sheets 10-13: timber roof plan and sections, material specification, check results."""
import json
from kj_common import *

BN = {"G": "ДОУ", "H": "Дом"}
OVH = {"G": (0, 500), "H": (500, 0)}
COS = math.cos(math.radians(M.PITCH))


def roof_plan(msp, b, sc=100):
    r = base_plan(msp, b, sc, ex=900)
    ro = K.roof(b)
    o0, o1 = OVH[b]
    for y in K.rafter_ys(b):
        line(msp, (r[0] - o0, y), (r[2] + o1, y), "KJ_TIMBER", lw=25)
    for kind, x, mk in ro["sup"]:
        xx = x if kind != "mauerlat" else (r[0] + 105 if x < ro["ridge"] else r[2] - 105)
        line(msp, (xx, r[1]), (xx, r[3]), "KJ_TIMBER", lw=60, lt="DASH" if kind == "sill" else None, ltscale=sc / 8)
        text(msp, mk, (xx + 2.2 * sc, r[3] + 3.5 * sc), h=2.2 * sc, layer="KJ_TIMBER")
        if kind in ("purlin", "ridge", "sill"):
            for y in K.post_ys(b):
                rect(msp, xx - 90, y - 90, xx + 90, y + 90, "KJ_CORE", lw=50)
    if b == "H":
        ys = K.post_ys(b)
        for i, y in enumerate(ys):
            for k in ((1,) if i == 0 else (-1,) if i == len(ys) - 1 else (-1, 1)):
                line(msp, (ro["ridge"] + 60, y), (ro["ridge"] + 60, y + k * K.H_STRUT_RUN), "KJ_REBAR", lw=50)
    rect(msp, r[0] - o0, r[1], r[2] + o1, r[3], "AR_ROOF", lt="DASH", ltscale=sc / 8)
    ys = K.rafter_ys(b)
    xd = r[2] + o1 + 6 * sc
    dim(msp, (xd, ys[0]), (xd, ys[1]), xd, sc, False)
    dim(msp, (xd, r[1]), (xd, ys[0]), xd, sc, False)
    text(msp, f"стропила С {K.RAFTER[0]}×{K.RAFTER[1]}, {len(ys)} шт., шаг {ys[1] - ys[0]:.0f}", ((r[0] + r[2]) / 2, r[3] + 9 * sc), h=2.0 * sc)
    return ro


def timber_table(lay, x, y):
    rows = [["Блок", "Элемент", "Сечение", "Длина, м", "Кол.", "Объём, м³"]]
    tot = {"G": 0, "H": 0}
    for t in K.timber_spec():
        rows.append([BN[t["b"]], t["name"], t["sec"], fm(t["ln"]) if t["ln"] else "—", fm(t["n"], 1) if isinstance(t["n"], float) else str(t["n"]), fm(t["vol"]) if t["vol"] else "—"])
        tot[t["b"]] += t["vol"]
    rows.append(["", f"Итого пиломатериал, м³: ДОУ {fm(tot['G'])}; дом {fm(tot['H'])}", "", "", "", fm(tot['G'] + tot['H'])])
    return table(lay, x, y, [12, 86, 20, 16, 12, 18], rows, rowh=4.5, h=1.6, aligns=["C", "L", "C", "C", "C", "C"], title="Спецификация пиломатериалов кровли", hh=6)


def s10():
    doc, msp, lay = begin(10)
    roof_plan(msp, "G"); roof_plan(msp, "H")
    cut(msp, (-1300, 9000), (14500, 9000), "4"); cut(msp, (21900, 14000), (31000, 14000), "5"); cut(msp, (26900, 1500), (26900, 18500), "6", side=-1)
    text(msp, "ДОУ", (6600, 21700), h=350); text(msp, "Жилой дом", (26500, 19500), h=350)
    add_viewport(lay, (110, 160), (176, 252), (6000, 11300), 100)
    add_viewport(lay, (268, 166), (132, 240), (25400, 9000), 100)
    ptext(lay, ["Тонкие линии — стропила; толстые — мауэрлат М и прогоны П (П1 в пролёте 3–4 — на стойках по лежню поперёк плит ПК 63); квадраты — стойки; короткие толстые линии вдоль П3 — подкосы.",
                "ДОУ: конёк над осью 3; стойки 100×100 с шагом не более 1,8 м: оси 2 и 3 — по лежню на стене, пролёт 3–4 — по лежню поперёк плит.",
                "Дом: прогон П3 150×200 на стойках Ст4 (оси Бд, Вд и у фронтонов, 240 мм от оси) с подкосами (вылет 1,0 м, угол около 36°); концы прогона заведены в гнёзда фронтонов. Распор подкосов (около 1,4 вертикальной нагрузки) у фронтонов передаётся на стену через лежень, у средних стоек — лежень крепить к плите анкерами; проверить.",
                "Стропила ДОУ длиной около 7 м — составные, стык над прогоном П1 внахлёст 1,0 м на болтах. Ряды стоек ДОУ раскрепить вдоль прогонов подкосами или связями через 2 стойки.",
                "У улицы (ось 1 ДОУ) и у задней границы (ось 2д дома) свеса нет — настенный желоб по АР. Ветровая нагрузка и отрыв кровли не проверялись.",
                "Мауэрлат — к поясу анкерами М12 шаг 1,5 м; стропила — уголками и скрутками. Сосна 2 сорта, антисептик и огнезащита.",
                "Спецификация пиломатериалов — лист 12. Снег 0,5 кПа принят условно — уточнить. " + PRE], 340, 280, 1.7, lh=2.6, n=42)
    return doc


def roof_sec(sp, b, ox, oz, sc=50):
    """cross-section of the roof structure: X horizontal, Z vertical (mm), shifted by (ox, oz)"""
    ro = K.roof(b); r = M.BLOCKS[b]["r"]
    st, z = ro["st"], ro["z"]
    o0, o1 = OVH[b]
    P = lambda x, zz: (x + ox, zz + oz)
    sl, _ = K.slabs(b)
    hatch_poly(sp, [P(r[0] + 200, st - 220), P(r[2] - 200, st - 220), P(r[2] - 200, st), P(r[0] + 200, st)], pattern="AR-CONC", scale=sc * 0.02, layer="AR_HATCH")
    rect(sp, r[0] + 200 + ox, st - 220 + oz, r[2] - 200 + ox, st + oz, "KJ_SLABS", lw=35)
    for lab, x in M.AXES[b]["x"]:
        rect(sp, x - 190 + ox, st - 900 + oz, x + 190 + ox, st - 220 + oz, "AR_WALLS_BEARING", lw=35)
        hatch_poly(sp, [P(x - 190, st - 900), P(x + 190, st - 900), P(x + 190, st - 220), P(x - 190, st - 220)], pattern="ANSI32", scale=sc * 0.5, layer="AR_HATCH")
        line(sp, P(x, st - 1500), P(x, st - 150), "AR_AXES", lt="AXIS", ltscale=sc / 8)
        axis_bubble(sp, P(x, st - 1500 - 3.5 * sc), lab, 3.5 * sc, h=2.6 * sc)
    xs = [x for _, x in M.AXES[b]["x"]]
    if b == "H":   # cross walls are parallel to the section: show the wall under the ridge post as a line
        line(sp, P(r[0] + 380, st - 220), P(r[2] - 380, st - 220), "AR_THIN")
    chain(sp, [x + ox for x in xs], st - 900 + oz, st - 1150 + oz, sc, True)
    # rafters: band below the roof line
    d_top, d_bot = 50 / COS, 200 / COS
    for xa, xb in ((r[0] - o0, ro["ridge"]), (ro["ridge"], r[2] + o1)):
        pline(sp, [P(xa, z(xa) - d_top), P(xb, z(xb) - d_top), P(xb, z(xb) - d_bot), P(xa, z(xa) - d_bot)], "KJ_TIMBER", close=True, lw=35)
        line(sp, P(xa, z(xa)), P(xb, z(xb)), "AR_ROOF", lw=50)
    # supports
    for kind, x, mk in ro["sup"]:
        if kind == "mauerlat":
            xx = r[0] + 105 if x < ro["ridge"] else r[2] - 105
            rect(sp, xx - 75 + ox, st + oz, xx + 75 + ox, st + 150 + oz, "KJ_TIMBER", lw=50)
            line(sp, P(xx - 75, st), P(xx + 75, st + 150), "KJ_TIMBER"); line(sp, P(xx - 75, st + 150), P(xx + 75, st), "KJ_TIMBER")
        else:
            bw, h = K.PURLIN[mk]
            zt = z(x) - d_bot
            rect(sp, x - bw / 2 + ox, zt - h + oz, x + bw / 2 + ox, zt + oz, "KJ_TIMBER", lw=50)
            line(sp, P(x - bw / 2, zt - h), P(x + bw / 2, zt), "KJ_TIMBER"); line(sp, P(x - bw / 2, zt), P(x + bw / 2, zt - h), "KJ_TIMBER")
            rect(sp, x - 50 + ox, st + 100 + oz, x + 50 + ox, zt - h + oz, "KJ_TIMBER", lw=35)       # post
            rect(sp, x - 300 + ox, st + oz, x + 300 + ox, st + 100 + oz, "KJ_TIMBER", lw=35)         # sill
    if b == "G":
        zc = ro["zr"] - 650
        xa, xb = ro["ridge"] - (ro["zr"] - zc) / math.tan(math.radians(M.PITCH)) + 300, ro["ridge"] + (ro["zr"] - zc) / math.tan(math.radians(M.PITCH)) - 300
        rect(sp, xa + ox, zc - 150 + oz, xb + ox, zc + oz, "KJ_TIMBER", lw=25)
        leader(sp, P(xb - 200, zc), P(8300, st + 1950), "схватка Сх 40×150 (через пару)", sc)
    # level marks
    xm = r[2] + o1 + 14 * sc
    for zz in (st, ro["eave"], ro["zr"]):
        line(sp, P(r[2] - 100 if zz != ro["zr"] else ro["ridge"], zz), P(xm, zz), "AR_THIN")
        level_mark(sp, P(xm, zz), zz / 1000, s=sc, h=1.8)
    return ro, P


def s11():
    doc, msp, lay = begin(11)
    sc = 50
    ro, P = roof_sec(msp, "G", 0, 0)
    st = ro["st"]
    leader(msp, P(1500, ro["z"](1500) - 120), P(900, st + 2300), "стропило С1 50×150 шаг ≤ 900", sc)
    leader(msp, P(11000, ro["z"](11000)), P(10400, st + 2300), "профлист по обрешётке 32×100 шаг 350", sc)
    leader(msp, P(105, st + 75), P(-1900, st + 700), "мауэрлат М 150×150", sc)
    leader(msp, P(3810, ro["z"](3810) - 280), P(2700, st + 650), "П1 100×150", sc)
    leader(msp, P(6610, ro["z"](6610) - 280), P(7000, st + 2700), "коньковый прогон П2 100×150", sc)
    leader(msp, P(9810, ro["z"](9810) - 280), P(10300, st + 650), "П1 100×150, стойка Ст3", sc)
    leader(msp, P(9810 + 300, st + 50), P(10300, st + 350), "лежень 150×100 поперёк плит ПК 63", sc)
    leader(msp, P(6610 + 50, st + 800), P(7100, st + 1000), "стойка Ст2 100×100", sc)
    text(msp, "ДОУ. Разрез 4-4 (поперёк конька)", (3000, st + 3050), h=3.0 * sc)
    add_viewport(lay, (210, 236), (376, 104), (6900, st + 700), sc)
    # house cross-section
    oz = -9000
    ro, P = roof_sec(msp, "H", 0, oz)
    st = ro["st"]
    leader(msp, P(24500, ro["z"](24500) - 120), P(21700, st + 1700), "стропило С 50×150 шаг ≤ 900", sc)
    leader(msp, P(26500, ro["zr"] - 310), P(27300, st + 2000), "коньковый прогон П3 150×200", sc)
    leader(msp, P(26550, st + 500), P(27900, st + 1400), "стойка Ст4 над поперечной стеной", sc)
    leader(msp, P(23105, st + 75), P(21700, st + 650), "мауэрлат М 150×150", sc)
    text(msp, "Дом. Разрез 5-5 (поперёк конька)", (24500, st + 2350 + oz), h=3.0 * sc)
    add_viewport(lay, (125, 62), (206, 96), (26450, st + 350 + oz), sc)
    # house longitudinal fragment along the ridge: horizontal = Y
    oz2 = -18000
    r = M.BLOCKS["H"]["r"]
    Q = lambda y, zz: (y, zz + oz2)
    zr = ro["zr"]; zp = zr - 200 / COS      # top of purlin
    rect(msp, r[1], st - 220 + oz2, r[3], st + oz2, "KJ_SLABS", lw=35)
    hatch_poly(msp, [Q(r[1], st - 220), Q(r[3], st - 220), Q(r[3], st), Q(r[1], st)], pattern="AR-CONC", scale=sc * 0.02, layer="AR_HATCH")
    ys = K.post_ys("H")
    for i, (lab, y) in enumerate(M.AXES["H"]["y"]):
        gable = i in (0, len(ys) - 1)
        zt = zp - 200 if gable else st - 220
        rect(msp, y - 190, st - 900 + oz2, y + 190, zt + oz2, "AR_WALLS_BEARING", lw=35)
        hatch_poly(msp, [Q(y - 190, st - 900), Q(y + 190, st - 900), Q(y + 190, zt), Q(y - 190, zt)], pattern="ANSI32", scale=sc * 0.5, layer="AR_HATCH")
        line(msp, Q(y, st - 1500), Q(y, st - 900), "AR_AXES", lt="AXIS", ltscale=sc / 8)
        axis_bubble(msp, Q(y, st - 1500 - 3.5 * sc), lab, 3.5 * sc, h=2.6 * sc)
        k_in = 1 if i == 0 else -1
        yp = ys[i]
        rect(msp, yp - 50, st + 100 + oz2, yp + 50, zp - 200 + oz2, "KJ_TIMBER", lw=35)
        rect(msp, yp - 400, st + oz2, yp + 400, st + 100 + oz2, "KJ_TIMBER", lw=35)
        for k in ((k_in,) if gable else (-1, 1)):
            pline(msp, [Q(yp + k * 50, st + 150), Q(yp + k * (K.H_STRUT_RUN + (0 if not gable else 0)), zp - 200), Q(yp + k * (K.H_STRUT_RUN - 140), zp - 200), Q(yp + k * 50, st + 300)], "KJ_TIMBER", close=True, lw=35)
    rect(msp, r[1] + 100, zp - 200 + oz2, r[3] - 100, zp + oz2, "KJ_TIMBER", lw=50)
    line(msp, Q(r[1], zr), Q(r[3], zr), "AR_ROOF", lw=50)
    chain(msp, [y for _, y in M.AXES["H"]["y"]], st - 900 + oz2, st - 1150 + oz2, sc, True)
    dim(msp, Q(ys[2] + K.H_STRUT_RUN, zp + 250), Q(ys[3] - K.H_STRUT_RUN, zp + 250), zp + 250 + oz2 + 5 * sc, sc, True)
    dim(msp, Q(ys[2], zp + 250), Q(ys[2] + K.H_STRUT_RUN, zp + 250), zp + 250 + oz2 + 5 * sc, sc, True)
    leader(msp, Q(5000, zp - 100), Q(5600, st + 1750), "коньковый прогон П3 150×200 (стык — над стойкой)", sc)
    leader(msp, Q(ys[1] + 600, st + 650), Q(ys[1] + 1500, st + 380), "подкос Пк 100×100", sc)
    leader(msp, Q(r[3] - 100, st + 600), Q(r[3] + 500, st + 1500), "фронтон", sc)
    text(msp, "Дом. Разрез 6-6 (вдоль конька)", (12900, st + 2250 + oz2), h=3.0 * sc)
    add_viewport(lay, (210, 148), (376, 86), ((r[1] + r[3]) / 2, st + 330 + oz2), sc)
    ptext(lay, ["Узлы опирания, врубки и крепёж — по месту, с проверкой ответственным инженером.",
                "Кровля дома при надстройке 2 этажа демонтируется и собирается над 2 этажом по той же схеме.",
                PRE], 232, 100, 1.8, lh=2.75, n=96)
    return doc


def s12():
    doc, msp, lay = begin(12)
    q = K.quantities()
    names = [("foot", "Подушка ленты h = 300"), ("stem", "Стенка ленты 400×1150"), ("core", "Сердечники СМ-1 380×380"), ("belt", "Пояс АП-1 380×200"),
             ("lint", "Перемычки ПМ, усиление пояса ПП"), ("mono", "Монолитные участки перекрытия УМ"), ("conc", "ИТОГО бетон B20"), ("prep", "Подготовка B7,5 — 100 мм")]
    rows = [["Конструкция", "ДОУ, м³", "Дом, м³", "Всего, м³"]] + [[n, fm(q["G"][k]), fm(q["H"][k]), fm(q["G"][k] + q["H"][k])] for k, n in names]
    y = table(lay, 24, 276, [84, 26, 26, 26], rows, rowh=5.8, h=1.9, aligns=["L", "C", "C", "C"], title="Бетон", hh=7)
    rn = [("r8", "Ø8 A500C (хомуты лент, пояса, сердечников)"), ("r10", "Ø10 A500C (сетка подушки, грани стенки)"), ("r12", "Ø12 A500C (стенка ленты, пояс)"),
          ("r14", "Ø14 A500C (сердечники с выпусками)"), ("rl", "Арматура перемычек (Ø8, Ø10, Ø12)")]
    rows = [["Арматура", "ДОУ, кг", "Дом, кг", "Всего, кг"]] + [[n, fm(q["G"][k], 0), fm(q["H"][k], 0), fm(q["G"][k] + q["H"][k], 0)] for k, n in rn]
    tg, th = sum(q["G"][k] for k, _ in rn), sum(q["H"][k] for k, _ in rn)
    rows.append(["ИТОГО A500C", fm(tg, 0), fm(th, 0), fm(tg + th, 0)])
    rows.append(["Расход на 1 м³ бетона, кг/м³", fm(tg / q["G"]["conc"], 0), fm(th / q["H"]["conc"], 0), fm((tg + th) / (q["G"]["conc"] + q["H"]["conc"]), 0)])
    y = table(lay, 24, y - 14, [84, 26, 26, 26], rows, rowh=5.8, h=1.9, aligns=["L", "C", "C", "C"], title="Арматура (с 8 % на нахлёсты и отходы)", hh=7)
    timber_table(lay, 24, y - 12)
    sp = K.slab_spec()
    marks = sorted({k[0] for k in sp})
    rows = [["Плиты перекрытия", "ДОУ, шт.", "Дом, шт.", "Всего, шт."]] + [[m, str(sp.get((m, "G"), 0)), str(sp.get((m, "H"), 0)), str(sp.get((m, "G"), 0) + sp.get((m, "H"), 0))] for m in marks]
    rows.append(["ИТОГО", str(sum(v for k, v in sp.items() if k[1] == "G")), str(sum(v for k, v in sp.items() if k[1] == "H")), str(sum(sp.values()))])
    table(lay, 222, 276, [70, 24, 24, 26], rows, rowh=5.8, h=1.9, aligns=["L", "C", "C", "C"], title="Сборные плиты ПК 220 мм", hh=7)
    ts = K.timber_spec()
    vg, vh = sum(t["vol"] for t in ts if t["b"] == "G"), sum(t["vol"] for t in ts if t["b"] == "H")
    rows = [["Прочее", "ДОУ", "Дом", "Всего"],
            ["Пиломатериал кровли, м³", fm(vg), fm(vh), fm(vg + vh)],
            ["Длина лент фундамента, м", fm(q["G"]["stem_len"], 1), fm(q["H"]["stem_len"], 1), fm(q["G"]["stem_len"] + q["H"]["stem_len"], 1)],
            ["Длина пояса АП-1, м", fm(q["G"]["belt_len"], 1), fm(q["H"]["belt_len"], 1), fm(q["G"]["belt_len"] + q["H"]["belt_len"], 1)],
            ["Сердечники СМ-1, шт.", str(len(K.cores("G"))), str(len(K.cores("H"))), str(len(K.cores("G")) + len(K.cores("H")))]]
    y2 = table(lay, 222, 196, [70, 24, 24, 26], rows, rowh=5.8, h=1.9, aligns=["L", "C", "C", "C"], title="Прочее", hh=7)
    ptext(lay, ["Объёмы — на строящийся сейчас 1 этаж обоих зданий; фундаменты дома — под 2 этажа. Конструкции 2 этажа дома, фундаменты крылец, пандуса, навесов и наружной лестницы не включены.",
                "Расход арматуры подсчитан по принятому конструктивному армированию (листы 5, 9) укрупнённо; уточняется при разработке арматурных чертежей и спецификаций стержней.",
                "Кирпичная кладка стен и перегородок — по разделу АР. " + PRE], 222, y2 - 8, 1.8, lh=2.75, n=98)
    return doc


def s13():
    doc, msp, lay = begin(13)
    cs = K.checks()
    hdr = ["№", "Проверка", "Допуск.", "Факт", "Ед.", "Запас, %", "Итог"]

    def row(i, c):
        f = lambda v: v if isinstance(v, str) else fm(v, 1 if abs(v) >= 10 else 2)
        return [str(i + 1), c["name"], ("≤ " if c["cmp"] == "<=" else "≥ " if c["cmp"] == ">=" else "") + f(c["req"]), f(c["fact"]), c["unit"],
                fm(c["reserve"] * 100, 1) if c["reserve"] is not None else "—", "расчёт" if c.get("dev") else "вып." if c["ok"] else "НЕТ"]
    half = (len(cs) + 1) // 2
    cw = [7, 108, 22, 16, 11, 15, 11]
    for k, part in enumerate((cs[:half], cs[half:])):
        rows = [hdr] + [row(i + k * half, c) for i, c in enumerate(part)]
        table(lay, 23 + k * 196, 282, cw, rows, rowh=4.4 if k == 0 else 4.4, h=1.45, aligns=["C", "L", "C", "C", "C", "C", "C"], hh=5.5)
    n_dev = sum(bool(c.get("dev")) for c in cs); n_ok = sum(c["ok"] for c in cs) - n_dev
    ptext(lay, [f"Всего проверок: {len(cs)}; выполнено с запасом не менее 3 %: {n_ok}; «расчёт» (само по себе не выполняется, требуется расчёт ответственного инженера): {n_dev}; не выполнено: {len(cs) - n_ok - n_dev}.",
                "«Расчёт» — краевое давление внецентренной ленты оси 2д дома без учёта разгрузки: момент от эксцентриситета должен быть воспринят кручением ленты и поперечными лентами (строки проверок кручения, момента и краевого давления под поперечной лентой); длина включения поперечной ленты 3,0 м принята условно.",
                "Проверки — по принятым условным данным (лист 1): R грунта, нагрузки, прочности материалов. Сейсмический расчёт, осадки, ветер не проверялись; поперечная сила — только упрощённо для перемычек. " + PRE], 219, 112, 1.7, lh=2.6, n=112)
    return doc


def write_json():
    cs = K.checks()
    d = K.calc_json()
    json.dump(d, open(os.path.join(OUT, "calc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(note=d["note"], total=len(cs), ok=sum(c["ok"] and not c.get("dev") for c in cs), needs_calculation=sum(bool(c.get("dev")) for c in cs), failed=sum(not c["ok"] for c in cs), reserve_min=K.RES, checks=cs),
              open(os.path.join(OUT, "checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import sys
    fns = {10: s10, 11: s11, 12: s12, 13: s13}
    for i in ([int(a) for a in sys.argv[1:]] or fns):
        finish(fns[i](), i)
    write_json()
