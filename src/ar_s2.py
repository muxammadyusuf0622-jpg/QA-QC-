# -*- coding: utf-8 -*-
"""Sheets 4-6, 13-15: kindergarten plans (walls+dims, furniture, floors) for both floors."""
from ar_common import *

VP = dict(center=(215, 190), size=(385, 185), mc=(15950, 6100))


def cut_marks(sp, sc, house=False):
    """Section line marks."""
    marks = [("x", 16500, -2100, 13600, "3"), ("y", 4000, 8850, 19400, "4")] if house else \
            [("x", 7260, -2900, 33400, "1"), ("y", 19770, -1700, 14300, "2")]
    for ax, c, lo, hi, n in marks:
        for v, k in ((lo, 1), (hi, -1)):
            if ax == "x":
                line(sp, (v, c), (v + k * 5 * sc, c), "AR_TEXT", lw=70)
                text(sp, n, (v + k * 2.5 * sc, c + 2.2 * sc), h=2.6 * sc)
            else:
                line(sp, (c, v), (c, v + k * 5 * sc), "AR_TEXT", lw=70)
                text(sp, n, (c + 2.2 * sc, v + k * 2.5 * sc), h=2.6 * sc)


def expl(lay, fl, x, y, w=62):
    rows = [["№", "Наименование", "м²"]] + [[str(r["num"]), r["name"][:44], fm(r["area"])] for r in M.rooms(("S", "G"), fl)]
    return table(lay, x, y, [9, w, 13], rows, rowh=3.6, h=1.55, aligns=["C", "L", "C"])


def plan(no, fl, stage, o):
    doc, msp, lay = begin(no)
    D.draw_plan(msp, ("S", "G"), fl, stage=stage, sides=D.KG_SIDES, inner=D.KG_INNER if fl == 1 else D.KG_INNER2,
                label_pos=D.KG_POS1 if fl == 1 else D.KG_POS2)
    cut_marks(msp, 100)
    for (p, v) in (((8500, 5150), 0.0 if fl == 1 else 3.45), ((13400, 5600), 0.0 if fl == 1 else 3.45)):
        level_mark(msp, p, v, s=80, h=2.0)
    north_arrow(msp, (33000, 13800), 900, 180 + 50.0, h=250)
    add_viewport(lay, VP["center"], VP["size"], VP["mc"], 100)
    expl(lay, fl, 24, 93)
    a = sum(r["area"] for r in M.rooms(("S", "G"), fl))
    notes = [f"План на отм. {'0,000' if fl == 1 else '+3,450'}. Площадь помещений этажа {fm(a)} м². Высота помещений 3,10 м.",
             "Несущие стены — кирпич 380 мм (штриховка), ж/б сердечники в пересечениях осей (заливка); перегородки — кирпич 120 мм.",
             "Проёмы осей 4 и 5 (ПР) шириной 1900 — в ж/б рамах; перемычки над проёмами — ж/б (см. КЖ).",
             "Двери на путях эвакуации открываются по направлению выхода; ширина в свету не менее 0,94 м.",
             "Блок S и дом разделены антисейсмическим швом 50 мм; стена по оси В — глухая (брандмауэр).",
             "Марки проёмов — см. лист 20; экспликация и отделка — листы 19, 21."]
    if fl == 2:
        notes.append("Выходы со 2 этажа: лестничная клетка (208) и наружная лестница из групповой 201 (БП) — 2 рассредоточенных выхода.")
    else:
        notes.append("Этап 1: наружная лестница не строится; показана пунктиром на плане этапа 2 (лист 13).")
    ptext(lay, notes, 112, 91, 1.75, lh=2.7, n=98)
    return doc


def furn(no, fl, stage, o):
    doc, msp, lay = begin(no)
    D.draw_plan(msp, ("S", "G"), fl, stage=stage, furniture=True, marks=False, dims=False, sides=D.KG_SIDES, names=False,
                label_pos=D.KG_POS1 if fl == 1 else D.KG_POS2)
    add_viewport(lay, VP["center"], VP["size"], VP["mc"], 100)
    expl(lay, fl, 24, 93)
    cnt = {}
    for f in FU.F:
        if f["b"] in ("S", "G") and f["fl"] == fl:
            cnt[f["kind"]] = cnt.get(f["kind"], 0) + 1
    notes = [f"Групповая {fl}: столы детские 4-местные 1200×600 — 7 шт. (28 мест), стулья — 28; кровати 3-ярусные выкатные 1450×650 (К3) — 9 шт. (27 спальных мест);",
             "зона игр с ковром 3,0×2,2 м, стеллажи игрушек, стол воспитателя. Спальные места раскладываются на время сна в зоне осей 5–6.",
             f"Раздевальная: шкафчики 300×350 — {cnt.get('locker', 0) if fl == 1 else 25} шт. (25 детей), скамьи, сушильный шкаф. Туалетная: 4 детских унитаза в кабинах,",
             "5 умывальников (h = 0,5 м), душевой поддон, полотенечница. Буфетная: мойка 3-секционная, шкаф, стол.",
             "Проходы между оборудованием не менее 0,6 м; зоны открывания дверей свободны (проверено программно — модуль furniture.py)."]
    if fl == 1:
        notes.append("Пищеблок: загрузка с улицы (112) → кладовая продуктов (114) → заготовка, мойка → плита, жарочный шкаф → стол → раздаточное окно РП в групповой блок; мойка кухонной посуды отдельно; чистые и грязные потоки не пересекаются.")
    else:
        notes.append("Блок S, 2 этаж: кабинет заведующей (210), медкабинет с изолятором на 1 койку (211), постирочная (213), санузел и шкафы персонала (214).")
    ptext(lay, notes, 112, 91, 1.75, lh=2.7, n=98)
    return doc


FLOORS = {"П1": "линолеум ПВХ на теплозвукоизоляционной основе", "П2": "керамическая плитка противоскользящая, гидроизоляция", "П3": "бетонный шлифованный с обеспыливанием",
          "П4": "керамогранит противоскользящий", "П5": "керамогранит (дом)", "П6": "ламинат 33 кл. по подложке (дом)", "П7": "керамическая плитка, гидроизоляция (дом)"}


def floors(no, fl, stage, o):
    doc, msp, lay = begin(no)
    D.draw_plan(msp, ("S", "G"), fl, stage=stage, marks=False, dims=False, sides=D.KG_SIDES, floors=True)
    add_viewport(lay, VP["center"], VP["size"], VP["mc"], 100)
    rows = [["Тип", "Покрытие", "Помещения", "м²"]]
    for k in ("П1", "П2", "П3", "П4"):
        rs = [r for r in M.rooms(("S", "G"), fl) if r["flr"] == k]
        rows.append([k, FLOORS[k], ", ".join(str(r["num"]) for r in rs), fm(sum(r["area"] for r in rs))])
    table(lay, 24, 92, [10, 92, 60, 16], rows, rowh=5.0, h=1.9, aligns=["C", "L", "L", "C"], title=None)
    ptext(lay, ["Состав полов по слоям — см. экспликацию полов, лист 21. Отметка чистого пола " + ("0,000" if fl == 1 else "+3,450") + " во всех помещениях этажа, без порогов и перепадов.",
                "В мокрых помещениях (П2) гидроизоляция заводится на стены на 200 мм, уклон 1 % к трапам."], 24, 62, 1.8, n=110)
    return doc


if __name__ == "__main__":
    o = site()
    for no, f, fl, st in ((4, plan, 1, 1), (5, furn, 1, 1), (6, floors, 1, 1), (13, plan, 2, 2), (14, furn, 2, 2), (15, floors, 2, 2)):
        finish(f(no, fl, st, o), no)
