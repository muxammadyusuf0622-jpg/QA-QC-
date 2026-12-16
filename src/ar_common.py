# -*- coding: utf-8 -*-
"""Common part of the АР sheet set: sheet register, save/render, site results, ТЭП, checks."""
import os, json, sys
from sheetlib import *
import model as M
import furniture as FU
import ar_draw as D


class GP:
    @staticmethod
    def wrap(s, n):
        out, cur = [], ""
        for w in s.split():
            if len(cur) + len(w) + 1 > n:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            out.append(cur)
        return out


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "AR")
os.makedirs(OUT, exist_ok=True)

SHEETS = [
    (1, "obshchie_dannye", ["Общие данные.", "Ведомость листов, ТЭП, решения"], "—"),
    (2, "proverki_soglasovaniya", ["Общие данные (окончание).", "Проверки, вместимость, согласования"], "—"),
    (3, "genplan", ["Генплан с благоустройством"], "1:150"),
    (4, "dou_plan", ["ДОУ. План на отм. 0,000"], "1:100"),
    (5, "dou_mebel", ["ДОУ. План расстановки мебели", "и оборудования"], "1:100"),
    (6, "dou_poly", ["ДОУ. План полов"], "1:100"),
    (7, "krovlya", ["План кровли ДОУ и дома"], "1:150"),
    (8, "dom_plan", ["Жилой дом. План на отм. 0,000"], "1:100"),
    (9, "dom_mebel_poly", ["Жилой дом. План расстановки мебели.", "План полов"], "1:100"),
    (10, "dom_razrezy", ["Жилой дом. Разрезы 3-3, 4-4"], "1:100"),
    (11, "fasady_dou", ["ДОУ. Фасады"], "1:150"),
    (12, "fasady_doma", ["Жилой дом. Фасады"], "1:150"),
    (13, "dou_razrezy", ["ДОУ. Разрезы 1-1, 2-2"], "1:100"),
    (14, "eksplikaciya", ["Экспликация помещений"], "—"),
    (15, "proyomy", ["Ведомость проёмов. Спецификация", "элементов заполнения проёмов"], "—"),
    (16, "otdelka_poly", ["Ведомость отделки помещений.", "Экспликация полов"], "—"),
    (17, "uzly_1_2", ["Узлы 1, 2: цоколь и отмостка;", "карниз и парапет"], "1:25; 1:30"),
    (18, "uzel_3", ["Узел 3: оконный проём", "(откос, подоконник, отлив)"], "1:10"),
]
N = len(SHEETS)


def begin(no):
    """-> doc, msp, lay"""
    _, slug, titles, scale = SHEETS[no - 1]
    doc = new_doc()
    for sc in (10, 20, 25, 30, 50, 100, 150, 200):
        dimstyle(doc, sc)
    lay = make_layout(doc, f"АР-{no:02d}", titles, no, N, scale)
    return doc, doc.modelspace(), lay


def finish(doc, no):
    _, slug, titles, scale = SHEETS[no - 1]
    base = os.path.join(OUT, f"AR-{no:02d}_{slug}")
    doc.saveas(base + ".dxf")
    render_pdf(doc, f"АР-{no:02d}", base + ".pdf")
    pdf_to_png(base + ".pdf", base + ".png", 120)
    print("sheet", no, slug)
    return base


def ptext(lay, lines, x, y, h=2.0, lh=None, n=None):
    """Left-aligned paragraph lines on paper; returns y after the last line."""
    lh = lh or h * 1.55
    for s in lines:
        for l in (GP.wrap(s, n) if n else [s]):
            text(lay, l, (x, y), h=h, align="MIDDLE_LEFT")
            y -= lh
    return y


def title(lay, s, x, y, h=3.0):
    text(lay, s, (x, y), h=h)


# ---------------------------------------------------------------- site
BAL = [("bkg", "Здание ДОУ"), ("bhouse", "Жилой дом"), ("pg", "Игровая и физкультурная площадки (откр.)"), ("can", "Теневые навесы (в игровой площадке)"),
       ("drive", "Проезд, автостоянка"), ("path", "Дорожка"), ("hyard", "Двор дома (ховли, сад семьи)"), ("green", "Прочее озеленение")]


def site():
    """Territory balance straight from model.SITE (m, m2)."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    plot = box(0, 0, 30, 20)
    bl = {b: box(*q) for b, q in M.SITE["bld"]}
    U = unary_union(list(bl.values()))
    assert abs(U.area - sum(p.area for p in bl.values())) < 1e-6
    raw = {}
    for k, n, q in M.SITE["zones"]:
        p = box(*q).intersection(plot).difference(U)
        raw[k] = raw.get(k, 0.0) + p.area
        U = U.union(p)
    area = dict(bkg=bl["G"].area, bhouse=bl["H"].area, pg=raw["play"] + raw["sport"], can=raw["can1"] + raw["can2"], drive=raw["drive"] + raw["park"],
                path=raw["path"], hyard=raw["hyard"], green=plot.difference(U).area)
    tot = sum(area.values())
    assert abs(tot - 600.0) < 1e-6, tot
    rb = {k: round(v, 1) for k, v in area.items()}
    kmax = max(rb, key=rb.get)
    rb[kmax] = round(rb[kmax] + (600.0 - sum(rb.values())), 1)
    res = dict(balance=rb, balance_sum=round(sum(rb.values()), 1), area={k: round(v, 2) for k, v in area.items()},
               canopies=[round(raw["can1"], 2), round(raw["can2"], 2)], coverage_pct=round((area["bkg"] + area["bhouse"]) / 6, 1),
               green_pct=round((area["green"] + 15.47) / 6, 1), playground_total=round(area["pg"] + area["can"], 2))
    return dict(res=res)


def fm(v, n=2):
    return f"{v:.{n}f}".replace(".", ",")


def site_checks(o):
    r = o["res"]
    C = []

    def add(req, required, drawn, unit="", note="", mode="min"):
        res = (drawn / required - 1) * 100 if mode == "min" else (required / drawn - 1) * 100
        C.append(dict(requirement=req, required=f"{'≥' if mode == 'min' else '≤'} {required:g} {unit}".strip(), drawn=f"{drawn:g} {unit}".strip(),
                      reserve_pct=round(res, 1), ok=bool(res >= 3.0 - 1e-9), note=note))
    for i, c in enumerate(r["canopies"]):
        add(f"Теневой навес группы {i + 1}", 28.0, c, "м²")
    add("Сумма площадей зон участка (ровно 600,0 м²)", 600.0, r["balance_sum"], "м²", "баланс, запас не применяется")
    C[-1]["ok"] = abs(r["balance_sum"] - 600.0) < 1e-6; C[-1]["required"] = "= 600 м²"; C[-1]["reserve_pct"] = 0.0
    g = M.ground()
    add("Площадки по генплану = площадки модели", g["A"], r["playground_total"], "м²")
    C[-1]["required"] = f"= {g['A']:g} м²"; C[-1]["reserve_pct"] = 0.0; C[-1]["ok"] = abs(r["playground_total"] - g["A"]) < 0.06
    return C


def all_checks(o):
    return M.checks(site_checks(o))


def status(c):
    return "вып." if c["ok"] else ("согл." if c.get("dev") else "НЕТ")


def tep(o):
    """Technical-economic indicators (one stage: both buildings one-storey)."""
    fp = {b: (d["r"][2] - d["r"][0]) * (d["r"][3] - d["r"][1]) / 1e6 for b, d in M.BLOCKS.items()}
    a = lambda b: round(sum(r["area"] for r in M.rooms(b, 1)), 2)
    vol = lambda b: fp[b] * ((D.slab_top(b) - D.GR) / 1000 + (D.roof_hi(b) - D.slab_top(b)) / 2000)
    g = M.ground(); r = o["res"]
    return dict(fp=fp, kg=a("G"), groups=round(sum(x["area"] for x in M.rooms("G", 1, "group")), 2), house=a("H"),
                living=round(sum(x["area"] for x in M.rooms("H", 1) if x["cat"] in ("h_bed", "h_living")), 2),
                vol_kg=round(vol("G")), vol_h=round(vol("H")), cover=r["coverage_pct"], green=r["green_pct"], pg=g["A"], play=g["play"], sport=g["sport"])


DECISIONS = [
    "1. Основа — схема заказчика «2-variant» (1 клетка = 0,1 м): ДОУ 16,0 × 13,2 м у улицы, площадка 16,0 × 8,8 м в середине, жилой дом 15,58 × 7,0 м в глубине участка, справа от улицы — проезд 4,0 м и автостоянка 4 × 6 м, дорожка 1,0 м между площадкой и домом, боковые дворы дома по 2,21 м.",
    "2. Наружные грани стен ДОУ стоят на линиях схемы (граница участка, линия улицы), поэтому оси сдвинуты внутрь на 190 мм: шаги осей 3620 / 2800 / 6400 (вместо 4000 / 2800 / 6400 по схеме) и 7810 / 7810. Дом: оси 6000 / 2800 / 6400 по схеме, размер между осями 1д–2д 6620.",
    "3. Размеры помещений на схеме даны в осях; на планах и в экспликации — площади в чистоте (по внутренним граням стен 380 мм и перегородок 120 мм). Групповая: 8,0 × 6,4 = 51,2 м² по схеме → 7,43 × 6,02 = 44,73 м² в чистоте.",
    "4. Состав помещений ДОУ — только по схеме: 2 групповые ячейки (групповая, раздевальная, умывальная, туалетные мальчиков и девочек), медицинская с изолятором, холл, кабинет, тамбур, санузел персонала, кладовая, кухня. Комнаты персонала, загрузочной, постирочной и кладовой белья нет — см. перечень «требует проверки» в отчёте.",
    "5. Вместимость: по помещениям 26 мест (13 + 13); по площадкам — три числа C1 / C2 / C3 (лист 2). Площадка 140,8 м² зонирована по C2: физкультурная 75,2 м² у корпуса, игровая с двумя навесами 65,6 м² у дорожки.",
    "6. Отступления от ранее принятых требований оставлены по схеме и вынесены на согласование (лист 2, статус «согл.»): окна групповых на ЮЗ (азимут 230°); глубина групповых 6,02 м без верхнего света; здания на границах участка и на линии улицы (0 м); раздевальные, умывальные, туалетные без окон — только механическая вытяжка.",
    "7. Конструктивная схема: несущие кирпичные стены 380 мм с ж/б сердечниками и антисейсмическими поясами; в ДОУ несущие — продольные стены осей 1–4 (плиты ПК 3,6 / 2,7 / 6,3 м), поперечные стены осей А, Б, В — связевые, шаг 7,81 м; в доме несущие — поперечные стены осей Ад–Гд (плиты ПК 6,0 / 2,7 / 6,3 м). Перегородки 120 мм. Фундаменты ленточные (по КЖ).",
    "8. Простенки и углы всех кирпичных стен — не менее 1,545 м (1,5 м + 3 %). Двери на пути целой группы — 1,04 м в свету, прочие эвакуационные — 0,94 м.",
    "9. Оба здания одноэтажные. Дом рассчитан на надстройку 2 этажа на следующем этапе (фундаменты, стены и сердечники — под 2 этажа, раздел КЖ). Лестница на 2 этаж — наружная, со двора (ховли): сейчас только резервируется место вдоль СЗ ограды с площадкой над дверью кухни; проёмов в перекрытии нет. План, фасады и разрезы 2 этажа в комплект не входят.",
    "10. Кровли двускатные, уклон 15°, конёк вдоль длинной стороны каждого здания; профлист по деревянным стропилам, чердак холодный. Скаты ДОУ — к улице и к площадке, скаты дома — к площадке и к задней границе: желоба и водосточные трубы на своём участке, на границе и на линии улицы свес отсутствует (настенный желоб).",
    "11. Высота помещений ДОУ 3,10 м, дома 2,80 м. Разрыв ДОУ – дом 9,8 м.",
    "12. Вход в ДОУ — с улицы (здание на линии улицы): крыльцо и пандус 1:12 выходят за границу участка на 1,5 м — требуется согласование с органом архитектуры (лист 2).",
    "Оценки пожарной безопасности, эвакуации и сейсмостойкости — предварительные и требуют проверки ответственным инженером. Номера нормативных пунктов не приводятся.",
]


def wtable(lay, x, y, colw, rows, h=1.7, lh=2.5, title=None, aligns=None):
    """Table with wrapped cells; top-left (x,y); returns bottom y."""
    W = sum(colw)
    if title:
        text(lay, title, (x + W / 2, y + 3.5), h=2.8)
    yy = y
    line(lay, (x, y), (x + W, y), "AR_TEXT")
    for ri, r in enumerate(rows):
        cells = [GP.wrap(c, max(4, int((colw[i] - 2.4) / (0.74 * h)))) for i, c in enumerate(r)]
        rh = max(len(c) for c in cells) * lh + 1.6
        xx = x
        for i, c in enumerate(cells):
            y0 = yy - rh / 2 + (len(c) - 1) * lh / 2
            for k, l in enumerate(c):
                if ri == 0 or (aligns and aligns[i] == "C"):
                    text(lay, l, (xx + colw[i] / 2, y0 - k * lh), h=h)
                else:
                    text(lay, l, (xx + 1.2, y0 - k * lh), h=h, align="MIDDLE_LEFT")
            xx += colw[i]
        yy -= rh
        line(lay, (x, yy), (x + W, yy), "AR_TEXT")
    xx = x
    for w in [0] + list(colw):
        xx += w
        line(lay, (xx, y), (xx, yy), "AR_TEXT")
    return yy
