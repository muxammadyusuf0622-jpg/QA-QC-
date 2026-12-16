# -*- coding: utf-8 -*-
"""Common part of the КЖ sheet set: sheet register, layers, save/render, plan base."""
import os
from sheetlib import *
from ar_common import ptext, wtable, fm, GP
import model as M
import ar_draw as D
import kj_model as K

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "KJ")
os.makedirs(OUT, exist_ok=True)

KJ_LAYERS = {"KJ_FOUND": (7, 50), "KJ_FOOTING": (7, 25), "KJ_REBAR": (1, 50), "KJ_SLABS": (7, 35), "KJ_BELT": (5, 35), "KJ_CORE": (7, 50),
             "KJ_LINTEL": (6, 35), "KJ_TIMBER": (30, 35), "KJ_WALLS": (8, 18), "KJ_PREP": (8, 13)}

SHEETS = [
    (1, "obshchie_dannye", ["Общие данные.", "Исходные данные, указания"], "—"),
    (2, "nagruzki_fundamenty", ["Сбор нагрузок.", "Подбор ширины подошвы фундаментов"], "—"),
    (3, "dou_fundamenty", ["ДОУ. План фундаментов"], "1:100"),
    (4, "dom_fundamenty", ["Жилой дом. План фундаментов"], "1:100"),
    (5, "secheniya_fundamentov", ["Сечения фундаментов 1-1, 2-2, 3-3"], "1:25"),
    (6, "dou_plity", ["ДОУ. Схема расположения", "плит перекрытия"], "1:100"),
    (7, "dom_plity", ["Жилой дом. Схема расположения", "плит перекрытия"], "1:100"),
    (8, "poyasa_serdechniki", ["Схема поясов, сердечников", "и перемычек"], "1:100"),
    (9, "uzly_zhb", ["Пояс АП-1, сердечник СМ-1,", "перемычки ПМ, ПП. Ведомость перемычек"], "1:10"),
    (10, "stropila_plan", ["Схема стропильной системы.", "Спецификация пиломатериалов"], "1:100"),
    (11, "stropila_razrezy", ["Стропильная система. Разрезы"], "1:50"),
    (12, "specifikacii", ["Спецификация материалов", "(бетон, арматура, плиты)"], "—"),
    (13, "proverki", ["Результаты предварительных проверок"], "—"),
]
N = len(SHEETS)
PRE = "Предварительная оценка — требует проверки ответственным инженером."


def begin(no):
    _, slug, titles, scale = SHEETS[no - 1]
    doc = new_doc()
    for n, (c, lw) in KJ_LAYERS.items():
        doc.layers.add(n, color=c, lineweight=lw)
    for sc in (10, 20, 25, 50, 100, 150):
        dimstyle(doc, sc)
    lay = make_layout(doc, f"КЖ-{no:02d}", titles, no, N, scale, mark="КЖ")
    return doc, doc.modelspace(), lay


def finish(doc, no):
    _, slug, titles, scale = SHEETS[no - 1]
    base = os.path.join(OUT, f"KJ-{no:02d}_{slug}")
    doc.saveas(base + ".dxf")
    render_pdf(doc, f"КЖ-{no:02d}", base + ".pdf")
    pdf_to_png(base + ".pdf", base + ".png", 120)
    print("sheet", no, slug)
    return base


SIDES = {"G": dict(x="bottom", y="left"), "H": dict(x="bottom", y="left")}


def base_plan(sp, b, sc=100, walls=True, openings=False, ex=0):
    """axes with bubbles + axis dimension chains + thin wall outlines"""
    sides = {b: dict(SIDES[b], ex={"left": ex, "bottom": ex})}
    D.draw_axes(sp, (b,), (0, 0), sc, sides)
    r = M.BLOCKS[b]["r"]
    xs = [x for _, x in M.AXES[b]["x"]]; ys = [y for _, y in M.AXES[b]["y"]]
    yb, xb = r[1] - ex, r[0] - ex
    chain(sp, xs, yb, yb - 8 * sc, sc, True)
    if len(xs) > 2: dim(sp, (xs[0], yb), (xs[-1], yb), yb - 14 * sc, sc, True)
    chain(sp, ys, xb, xb - 8 * sc, sc, False)
    if len(ys) > 2: dim(sp, (xb, ys[0]), (xb, ys[-1]), xb - 14 * sc, sc, False)
    if walls:
        g = D.wall_geom((b,), 1, ("bearing", "self")) if openings else None
        if g is None:
            from shapely.ops import unary_union
            from shapely.geometry import box
            g = unary_union([box(*w["r"]) for w in M.W if w["b"] == b and w["kind"] in ("bearing", "self")])
        D.outline(sp, g, (0, 0), "KJ_WALLS", 18)
    return r


def cut(sp, p1, p2, n, sc=100, side=1):
    """section mark between p1 and p2 (two short thick strokes + number)"""
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    for (x, y), k in ((p1, 1), (p2, -1)):
        line(sp, (x, y), (x + k * ux * 4 * sc, y + k * uy * 4 * sc), "AR_TEXT", lw=70)
        text(sp, n, (x + k * ux * 2 * sc - uy * 2.4 * sc * side, y + k * uy * 2 * sc + ux * 2.4 * sc * side), h=2.6 * sc)


def leader(sp, p, q, s, sc, h=1.8, align="MIDDLE_LEFT"):
    line(sp, p, q, "AR_THIN")
    text(sp, s, (q[0] + (0.6 * sc if align == "MIDDLE_LEFT" else -0.6 * sc), q[1]), h=h * sc, align=align)


def dot(sp, p, r, layer="KJ_REBAR"):
    h = sp.add_hatch(color=1, dxfattribs={"layer": layer})
    h.paths.add_edge_path().add_arc(p, r, 0, 360)
