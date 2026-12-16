# -*- coding: utf-8 -*-
"""КЖ sheets 6-9: slab layouts, belts / cores / lintels plan, RC details and lintel schedule."""
from kj_common import *

BN = {"G": "ДОУ", "H": "Дом"}


def slab_plan(msp, b, sc=100):
    r = base_plan(msp, b, sc, ex=900)
    sl, mono = K.slabs(b)
    for s in sl:
        q = s["r"]
        rect(msp, q[0] + 5, q[1] + 5, q[2] - 5, q[3] - 5, "KJ_SLABS", lw=35)
        line(msp, (q[0] + 5, q[1] + 5), (q[2] - 5, q[3] - 5), "AR_THIN")
        cx, cy = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2
        if s["ori"] == "x":
            text(msp, s["mark"], (cx, cy + 2.2 * sc), h=2.0 * sc)
        else:
            text(msp, s["mark"], (cx - 2.2 * sc, cy), h=2.0 * sc, rot=90)
    for m in mono:
        hatch_poly(msp, [(m[0], m[1]), (m[2], m[1]), (m[2], m[3]), (m[0], m[3])], pattern="ANSI31", scale=sc * 0.2, layer="AR_HATCH")
        rect(msp, *m, "KJ_BELT")
    if b == "G":
        ys = sorted({v for s in sl for v in (s["r"][1], s["r"][3])} | {11810, 12190})
        chain(msp, ys, r[2], r[2] + 9 * sc, sc, False)
        m = mono[0]
        leader(msp, ((m[0] + m[2]) / 2, (m[1] + m[3]) / 2), (r[2] + 1500, m[3] + 900), "УМ-1", sc)
        for x0, x1 in [(sl[0]["r"][0], sl[0]["r"][2]), (sl[12]["r"][0], sl[12]["r"][2]), (sl[24]["r"][0], sl[24]["r"][2])]:
            dim(msp, (x0, r[3]), (x1, r[3]), r[3] + 7 * sc, sc, True)
    else:
        xs = sorted({v for s in sl for v in (s["r"][0], s["r"][2])} | {r[0], r[2]})
        chain(msp, xs, r[3], r[3] + 9 * sc, sc, True)
        m = mono[-1]
        leader(msp, ((m[0] + m[2]) / 2, m[1] + 4200), (r[2] + 1300, m[1] + 4800), "УМ-2", sc)
        for i in (0, 4, 8):
            dim(msp, (r[2], sl[i]["r"][1]), (r[2], sl[i]["r"][3]), r[2] + 8 * sc, sc, False)
    return sl, mono


def slab_table(lay, b, x, y):
    sp = {k[0]: v for k, v in K.slab_spec().items() if k[1] == b}
    rows = [["Поз.", "Марка", "Размеры, мм", "Кол.", "Масса ед., т", "Всего, т"]]
    tot = 0
    for i, (mk, n) in enumerate(sorted(sp.items())):
        ln, w = int(mk.split()[1].split(".")[0]), int(mk.split(".")[1].split("-")[0])
        ms = K.SLAB_MASS[ln][w]
        rows.append([str(i + 1), mk, f"{K.SLAB_LEN[ln * 100]}×{w * 100 - 10}×220", str(n), fm(ms), fm(ms * n, 1)])
        tot += ms * n
    rows.append(["", "Итого", "", str(sum(sp.values())), "", fm(tot, 1)])
    return table(lay, x, y, [12, 34, 40, 14, 26, 24], rows, rowh=5.6, h=1.9, title=f"Спецификация плит перекрытия ({BN[b]})", hh=7)


SLAB_NOTES = ["Плиты — многопустотные 220 мм с индексом расчётной нагрузки 8 (800 кгс/м² без собственного веса); марки и массы уточнить по каталогу завода-поставщика.",
              "Плиты укладывать на слой раствора по поясу АП-1; опирание не менее 120 мм. Торцы пустот заделать бетоном. Плиты анкеровать между собой и с поясом анкерами Ø10 A500C (через 1 плиту, на каждой опоре), швы между плитами замонолитить.",
              "Монолитные участки УМ — бетон B20, сетка Ø10 A500C шаг 200 в нижней зоне, анкеровка в пояс."]


def s06():
    doc, msp, lay = begin(6)
    sl, mono = slab_plan(msp, "G")
    add_viewport(lay, (125, 160), (204, 250), (6900, 11500), 100)
    y = slab_table(lay, "G", 232, 276)
    ptext(lay, ["Плиты опираются на продольные стены осей 1–4 (пролёты 3,62 / 2,80 / 6,40 м). На поперечные стены осей А, Б, В плиты не заводятся; у стен осей Б и В (в конце каждой захватки) — монолитные участки УМ-1 шириной 230 мм."] + SLAB_NOTES +
          ["В пролёте 3–4 по плитам ПК 63 проходит лежень стоек кровли (линия X = 9,81 м от оси 1: 9,62 м) — см. листы 10, 11 и проверку на листе 13.", PRE], 232, y - 6, 1.8, lh=2.75, n=92)
    return doc


def s07():
    doc, msp, lay = begin(7)
    sl, mono = slab_plan(msp, "H")
    add_viewport(lay, (112, 160), (180, 250), (25500, 9600), 100)
    y = slab_table(lay, "H", 222, 276)
    ptext(lay, ["Плиты опираются на поперечные стены осей Ад, Бд, Вд, Гд (пролёты 6,00 / 2,80 / 6,40 м). У стены оси 2д — монолитные участки УМ-2 шириной 240 мм. На самонесущие стены осей 1д, 2д плиты не заводятся.",
                "Проёмов в перекрытии нет: лестница на 2 этаж — наружная (следующий этап). Перекрытие рассчитано на нагрузки жилого 2 этажа (пол 1,2 + перегородки 1,0 + полезная 1,5 кПа) — см. лист 13."] + SLAB_NOTES + [PRE],
          222, y - 6, 1.8, lh=2.75, n=100)
    return doc


def belt_plan(msp, b, sc=100):
    r = base_plan(msp, b, sc, openings=True, ex=900)
    for ori, c, a0, a1 in K.wall_lines(b):
        p, q = ((c, a0 + 190), (c, a1 - 190)) if ori == "v" else ((a0 + 190, c), (a1 - 190, c))
        line(msp, p, q, "KJ_BELT", lt="DASH", ltscale=sc / 8, lw=50)
    for x, y in K.cores(b):
        hatch_poly(msp, [(x - 190, y - 190), (x + 190, y - 190), (x + 190, y + 190), (x - 190, y + 190)], solid=True, color=250, layer="KJ_CORE")
        rect(msp, x - 190, y - 190, x + 190, y + 190, "KJ_CORE", lw=50)
    for l in K.lintels():
        if l["b"] != b: continue
        o = l["o"]; mid = (o["a0"] + o["a1"]) / 2; h = l["L"] / 2
        if o["ori"] == "v":
            q = (o["c0"], mid - h, o["c0"] + 380, mid + h)
            inside = o["c0"] + 380 < (r[0] + r[2]) / 2
            text(msp, l["mark"], (o["c0"] + (380 + 2.3 * sc if inside else -2.3 * sc), mid), h=1.9 * sc, rot=90, layer="KJ_LINTEL")
        else:
            q = (mid - h, o["c0"], mid + h, o["c0"] + 380)
            inside = o["c0"] + 380 < (r[1] + r[3]) / 2
            text(msp, l["mark"], (mid, o["c0"] + (380 + 2.3 * sc if inside else -2.3 * sc)), h=1.9 * sc, layer="KJ_LINTEL")
        rect(msp, *q, "KJ_LINTEL", lw=35)
        line(msp, (q[0], q[1]), (q[2], q[3]), "KJ_LINTEL"); line(msp, (q[0], q[3]), (q[2], q[1]), "KJ_LINTEL")
    return r


def s08():
    doc, msp, lay = begin(8)
    belt_plan(msp, "G"); belt_plan(msp, "H")
    c = K.cores("G")[5]
    leader(msp, (c[0] + 190, c[1] + 190), (c[0] + 1300, c[1] + 1100), "СМ-1", 100, h=2.2)
    c = K.cores("H")[2]
    leader(msp, (c[0] + 190, c[1] + 190), (c[0] + 1300, c[1] + 1100), "СМ-1", 100, h=2.2)
    text(msp, "АП-1", (9800, 12400), h=220, layer="KJ_BELT"); text(msp, "АП-1", (26500, 8800), h=220, layer="KJ_BELT")
    text(msp, "ДОУ", (6600, 21000), h=350); text(msp, "Жилой дом", (26500, 18800), h=350)
    add_viewport(lay, (112, 168), (176, 236), (6000, 11500), 100)
    add_viewport(lay, (270, 172), (130, 224), (25200, 9200), 100)
    nG, nH = len(K.cores("G")), len(K.cores("H"))
    ptext(lay, ["Условные обозначения: штриховая линия по осям стен — антисейсмический пояс АП-1 380×200 (под плитами, непрерывный по всем несущим и самонесущим стенам, включая фронтонные);",
                f"залитый квадрат — ж/б сердечник СМ-1 380×380 в пересечениях стен (ДОУ — {nG} шт., дом — {nH} шт.); прямоугольник с крестом — монолитная перемычка: ПМ — отдельная 380×220, ПП — усиление пояса над проёмом (пояс + перемычка одним сечением).",
                "Перемычки в перегородках 120 мм — 2Ø10 A500C в растворном шве 30 мм с заведением по 250 мм (или брусковые), на схеме не показаны. Проём ПР-1 в стене оси Б ДОУ — в ж/б раме: стойка 380×200 (4Ø12 A500C, хомуты Ø8 шаг 150) от ленты до пояса со стороны оси 1; со стороны оси 2 стойкой служит сердечник СМ-1 (простенок 90 мм — бетон); ригель — ПМ-3с.",
                "Марки с буквой «с» (ПМ-3с над Д-1 и ПР-1): простенок между проёмом и сердечником менее 350 мм — выполняется в бетоне заодно с сердечником, арматура перемычки анкеруется в СМ-1.",
                "Сечения, армирование и ведомость перемычек — лист 9. Дом: показан 1 этаж; на 2 этаже (следующий этап) пояса, сердечники и перемычки повторяются.",
                "Дополнительные сердечники у граней широких проёмов и армирование кладки сетками — по расчёту на сейсмические воздействия (не выполнялся). " + PRE], 24, 44, 1.75, lh=2.6, n=128)
    return doc


def rc_sec(sp, ox, oy, bw, h, bot, top, mid=(), sc=10):
    """section bw x h with lower-left at (ox, oy); bars: (n, dia). returns nothing"""
    outl = [(ox, oy), (ox + bw, oy), (ox + bw, oy + h), (ox, oy + h)]
    pline(sp, outl, "KJ_FOUND", close=True, lw=50)
    hatch_poly(sp, outl, pattern="ANSI31", scale=sc * 0.4, layer="AR_HATCH")
    rect(sp, ox + 25, oy + 25, ox + bw - 25, oy + h - 25, "KJ_REBAR", lw=35)
    for (n, d), z in ((bot, oy + 25 + 8 + d_ / 2) for d_ in [bot[1]]):
        for i in range(n):
            dot(sp, (ox + 40 + i * (bw - 80) / (n - 1), z), d / 2 + 1)
    if top:
        n, d = top
        for i in range(n):
            dot(sp, (ox + 40 + i * (bw - 80) / (n - 1), oy + h - 25 - 8 - d / 2), d / 2 + 1)
    for z in mid:
        for xx in (ox + 40, ox + bw - 40):
            dot(sp, (xx, oy + z), 6)


def brick(sp, x0, y0, x1, y1, sc=10):
    rect(sp, x0, y0, x1, y1, "AR_WALLS_BEARING", lw=35)
    hatch_poly(sp, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], pattern="ANSI32", scale=sc * 0.6, layer="AR_HATCH")


def slab_end(sp, x0, x1, z, sc=10):
    rect(sp, x0, z, x1, z + 220, "KJ_SLABS", lw=35)
    hatch_poly(sp, [(x0, z), (x1, z), (x1, z + 220), (x0, z + 220)], pattern="AR-CONC", scale=sc * 0.03, layer="AR_HATCH")


def s09():
    doc, msp, lay = begin(9)
    sc = 15
    # (a) belt under slabs at an inner bearing wall
    ox = 0
    brick(msp, ox, -350, ox + 380, 0, sc)
    rc_sec(msp, ox, 0, 380, 200, (2, 12), (2, 12), sc=sc)
    slab_end(msp, ox - 280, ox + 170, 200, sc); slab_end(msp, ox + 210, ox + 640, 200, sc)
    dim(msp, (ox, -350), (ox + 380, -350), -350 - 6 * sc, sc, True); dim(msp, (ox, 0), (ox, 200), ox - 8 * sc, sc, False)
    dim(msp, (ox, 420), (ox + 170, 420), 420 + 5 * sc, sc, True, text="≥120")
    leader(msp, (ox + 345, 160), (ox + 480, 620), "4Ø12 A500C (по углам)", sc)
    leader(msp, (ox + 355, 100), (ox + 480, -120), "хомут Ø8 A500C шаг 250", sc)
    leader(msp, (ox + 190, 310), (ox + 480, 540), "шов — раствор, анкеры Ø10", sc)
    text(msp, "АП-1 (пояс под плитами)", (ox + 400, 960), h=2.8 * sc)
    # (b) core, plan section
    ox = 1700
    brick(msp, ox - 250, 0, ox, 380, sc); brick(msp, ox + 380, 0, ox + 630, 380, sc); brick(msp, ox, 380, ox + 380, 630, sc)
    rc_sec(msp, ox, 0, 380, 380, (2, 14), (2, 14), sc=sc)
    dim(msp, (ox, 0), (ox + 380, 0), -6 * sc, sc, True); dim(msp, (ox - 250, 0), (ox - 250, 380), ox - 250 - 6 * sc, sc, False)
    leader(msp, (ox + 340, 340), (ox + 520, 760), "4Ø14 A500C", sc)
    leader(msp, (ox + 355, 190), (ox + 660, 560), "хомут Ø8 шаг 150", sc)
    leader(msp, (ox + 355, 150), (ox + 660, 470), "(100 — у узлов)", sc)
    text(msp, "СМ-1 (сердечник, план)", (ox + 400, 960), h=2.8 * sc)
    text(msp, "кладка со штрабой; бетонировать", (ox + 400, -200), h=1.7 * sc)
    text(msp, "после кладки этажа", (ox + 400, -250), h=1.7 * sc)
    # (c) separate lintel
    ox = 3350
    brick(msp, ox, 220, ox + 380, 520, sc)
    rc_sec(msp, ox, 0, 380, 220, (3, 12), (2, 10), sc=sc)
    dim(msp, (ox, 0), (ox + 380, 0), -6 * sc, sc, True); dim(msp, (ox, 0), (ox, 220), ox - 6 * sc, sc, False)
    leader(msp, (ox + 340, 40), (ox + 500, -90), "3Ø12 A500C (низ)", sc)
    leader(msp, (ox + 340, 180), (ox + 500, 330), "2Ø10 A500C (верх)", sc)
    leader(msp, (ox + 355, 110), (ox + 500, 120), "хомут Ø8 шаг 150", sc)
    text(msp, "ПМ-1…ПМ-4, ПМ-3с (380×220)", (ox + 430, 960), h=2.8 * sc)
    text(msp, "опирание 350 мм, проём — ниже", (ox + 400, -200), h=1.7 * sc)
    # (d) deepened belt over an opening
    ox = 5050
    rc_sec(msp, ox, 0, 380, 400, (3, 12), (2, 12), mid=(200,), sc=sc)
    slab_end(msp, ox - 260, ox + 170, 400, sc)
    dim(msp, (ox, 0), (ox + 380, 0), -6 * sc, sc, True); dim(msp, (ox, 0), (ox, 400), ox - 14 * sc, sc, False, text="h (300; 400)")
    dim(msp, (ox, 200), (ox, 400), ox - 7 * sc, sc, False)
    leader(msp, (ox + 340, 40), (ox + 500, -90), "3Ø12 A500C (низ)", sc)
    leader(msp, (ox + 340, 200), (ox + 500, 130), "2Ø12 — низ пояса (сквозные)", sc)
    leader(msp, (ox + 340, 360), (ox + 500, 330), "2Ø12 — верх пояса", sc)
    leader(msp, (ox + 355, 280), (ox + 500, 540), "хомут Ø8 шаг 150", sc)
    text(msp, "ПП-1…ПП-5 (усиление пояса)", (ox + 400, 960), h=2.8 * sc)
    text(msp, "проём — ниже; длина усиления L", (ox + 400, -200), h=1.7 * sc)
    for i, cx in enumerate((400, 2100, 3800, 5450)):
        add_viewport(lay, (72 + i * 96, 228), (94, 118), (cx, 330), sc)
    ls = K.lintels()
    marks = sorted({l["mark"] for l in ls}, key=lambda m: (m[:2], int(m[3:].rstrip("с")), m))
    rows = [["Марка", "Сечение, мм", "L, мм", "Проёмы", "Низ", "Верх", "Хомуты", "ДОУ, шт.", "Дом, шт.", "Бетон, м³"]]
    for mk in marks:
        g = [l for l in ls if l["mark"] == mk]
        l = g[0]
        ops = ", ".join(sorted({x["o"]["mark"] for x in g}))
        v = sum(0.38 * (x["h"] - (K.BELT_H if x["merged"] else 0)) / 1000 * x["L"] / 1000 for x in g)
        rows.append([mk, f"380×{l['h']}", str(l["L"]), ops, f"{l['nb']}Ø{l['dia']}", "2Ø10" if not l["merged"] else "пояс 4Ø12", "Ø8 шаг 150",
                     str(sum(x["b"] == "G" for x in g)), str(sum(x["b"] == "H" for x in g)), fm(v)])
    y = table(lay, 24, 158, [16, 22, 16, 44, 18, 22, 22, 18, 18, 20], rows, rowh=5.6, h=1.85, title="Ведомость монолитных перемычек (бетон B20, арматура A500C)", hh=7)
    ptext(lay, ["ПМ — отдельная перемычка над проёмом (верх проёма ниже пояса более чем на 300 мм). ПП — пояс АП-1, увеличенный вниз до верха проёма: объём бетона в ведомости — только добавка к поясу.",
                "Нижняя арматура перемычек заводится за грань проёма на 350 мм; при примыкании к сердечнику — анкеруется в нём. Армирование подобрано по изгибу от нагрузки перекрытия, кладки и кровли (лист 13); упрощённая проверка по поперечной силе — там же; сейсмика — ответственным инженером. ПМ-3с — как ПМ-3, но конец у сердечника бетонируется заодно с СМ-1 (арматура анкеруется в сердечнике).",
                "Защитный слой 25 мм. Распалубка перемычек пролётом более 2 м — после набора 70 % прочности.", PRE], 24, y - 6, 1.8, lh=2.75, n=118)
    ptext(lay, ["Пояс АП-1: 380×200, 4Ø12 A500C, хомуты Ø8 шаг 250; стыки внахлёст 40 диаметров вразбежку; в углах и примыканиях — Г-образные стержни. Пояс бетонируется вместе с верхом сердечников.",
                "Сердечник СМ-1: 380×380, 4Ø14 A500C, хомуты Ø8 шаг 150 (100 мм — на 600 мм у низа и у пояса). Выпуски из ленты — на 40 диаметров; в доме — выпуски над плитой 600 мм под 2 этаж."], 248, 160, 1.8, lh=2.75, n=84)
    return doc


if __name__ == "__main__":
    import sys
    fns = {6: s06, 7: s07, 8: s08, 9: s09}
    for i in ([int(a) for a in sys.argv[1:]] or fns):
        finish(fns[i](), i)
