# -*- coding: utf-8 -*-
"""Part A generator: checks + A3 sheet (DXF + PDF) for every site option, summary sheet, combined PDF."""
import json, math, os, sys
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from sheetlib import *
from genplan_data import *
import sun

OUT = os.path.join(os.path.dirname(__file__), "..", "out", "GENPLAN_10")
os.makedirs(OUT, exist_ok=True)
PLOT = box(0, 0, 30, 20)
CAT_RU = [("bkg", "Здания ДОУ (пятно)"), ("bhouse", "Жилой дом (пятно)"), ("pg", "Групповые площадки"),
          ("can", "Теневые навесы"), ("path", "Дорожки, отмостка, парковка"), ("svc", "Хоззона, мусор"),
          ("hyard", "Двор / сад дома"), ("green", "Озеленение, тех. полосы")]
HATCH = {"pg1": ("ANSI37", 220, 3), "pg2": ("ANSI37", 220, 3), "can1": ("ANSI31", 120, 5), "can2": ("ANSI31", 120, 5),
         "path": ("AR-CONC", 12, 8), "park": ("AR-CONC", 12, 8), "svc": ("ANSI32", 150, 8), "waste": ("ANSI31", 60, 1),
         "hyard": ("EARTH", 420, 3), "green": ("GRASS", 60, 3)}


def fmt(v, n=1):
    return (f"{v:.{n}f}").replace(".", ",")


def analyse(o):
    used = []
    polys = {}
    for b in o["bld"]:
        p = box(*b["r"])
        cat = "bhouse" if b["kind"] == "house" else "bkg"
        polys.setdefault(cat, []).append(p)
        b["poly"] = p
        used.append(p)
    U = unary_union(used)
    assert abs(U.area - sum(p.area for p in used)) < 1e-6, f"V{o['id']}: buildings overlap"
    zl = []
    for cat, lab, r in o["zones"]:
        p = box(*r).intersection(PLOT).difference(U)
        if p.area > 1e-9:
            zl.append((cat, lab, p))
            U = U.union(p)
    green = PLOT.difference(U)
    zl.append(("green", "", green))
    o["zl"] = zl
    area = {k: 0.0 for k, _ in CAT_RU}
    raw = {}
    for cat, lab, p in zl:
        raw[cat] = raw.get(cat, 0.0) + p.area
    area["bkg"] = sum(p.area for p in polys.get("bkg", []))
    area["bhouse"] = sum(p.area for p in polys.get("bhouse", []))
    area["pg"] = raw.get("pg1", 0) + raw.get("pg2", 0)
    area["can"] = raw.get("can1", 0) + raw.get("can2", 0)
    area["path"] = raw.get("path", 0) + raw.get("park", 0)
    area["svc"] = raw.get("svc", 0) + raw.get("waste", 0)
    area["hyard"] = raw.get("hyard", 0)
    area["green"] = raw.get("green", 0)
    total = sum(area.values())
    assert abs(total - 600.0) < 1e-6, (o["id"], total)
    # rounded balance summing exactly to 600.0
    rb = {k: round(v, 1) for k, v in area.items()}
    kmax = max(rb, key=rb.get)
    rb[kmax] = round(rb[kmax] + (600.0 - sum(rb.values())), 1)
    pgA = {"1": raw.get("pg1", 0) + raw.get("can1", 0), "2": raw.get("pg2", 0) + raw.get("can2", 0)}
    canA = {"1": raw.get("can1", 0), "2": raw.get("can2", 0)}
    pg_tot = pgA["1"] + pgA["2"]
    G = []
    for g in o["groups"]:
        room_cap = int(g["area"] / (ROOM_M2 * RES) + 1e-9)
        room_cap = min(room_cap, g.get("limit", 25))
        own = pgA[g["pg"]]
        pg_cap = int(own / (g["rate"] * RES) + 1e-9)
        can_ok = canA[g["pg"]] >= CANOPY * RES - 1e-9
        a = min(room_cap, pg_cap) if can_ok else 0
        b = a
        if o.get("measure") == "shift":
            b = min(room_cap, int(pg_tot / (g["rate"] * RES) + 1e-9))
        elif o.get("measure") == "roof" and g["pg"] == "2":
            b = min(room_cap, int((own + o["roof_pg"]) / (g["rate"] * RES) + 1e-9))
        G.append(dict(name=g["n"], stage=g["stage"], room_area=g["area"], room_cap=room_cap, pg_own=round(own, 1),
                      pg_cap=pg_cap, canopy=round(canA[g["pg"]], 2), canopy_ok=can_ok, A=a, B=b,
                      room_per_child_at_25=round(g["area"] / 25.0, 2),
                      room_need_25=round(25 * ROOM_M2 * RES, 2), pg_need_25=round(25 * g["rate"] * RES, 2)))
    A = sum(g["A"] for g in G); B = sum(g["B"] for g in G)
    # sun
    blds2 = [(b["r"], H2 if b["s2"] == 2 else H1) for b in o["bld"]]
    sunres = {}
    for k in ("1", "2"):
        tgt = unary_union([p for c, l, p in zl if c in ("pg" + k, "can" + k)])
        sunres[k] = {d: [round(v, 1) for v in sun.sun_hours(tgt, blds2, d)] for d in sun.DECL}
    # distances
    dist = {}
    for b in o["bld"]:
        x0, y0, x1, y1 = b["r"]
        dist[b["n"]] = dict(street=round(x0, 2), rear=round(30 - x1, 2), NW=round(y0, 2), SE=round(20 - y1, 2))
    gaps = []
    for i, b1 in enumerate(o["bld"]):
        for b2 in o["bld"][i + 1:]:
            gaps.append((b1["n"], b2["n"], round(b1["poly"].distance(b2["poly"]), 2)))
    risk = sum(r for _, r in o["devs"])
    s_cap = 10.0 * B / 50.0
    s_norm = 0.5 * max(0.0, 10 - 1.5 * risk) + 0.5 * 10.0 * (A / B if B else 0)
    sc = dict(cap=round(s_cap, 1), norm=round(s_norm, 1), **o["rate"])
    tot = round(sum(sc[k] * WEIGHTS[k] for k in WEIGHTS), 2)
    cover = (area["bkg"] + area["bhouse"]) / 6.0
    o["res"] = dict(id=o["id"], name=o["name"], balance=rb, balance_sum=round(sum(rb.values()), 1),
                    coverage_pct=round(cover, 1), green_pct=round(area["green"] / 6.0, 1),
                    green_incl_yard_pct=round((area["green"] + area["hyard"]) / 6.0, 1),
                    playground_total=round(pg_tot, 1), groups=G, A=A, B=B,
                    A_stage1=sum(g["A"] for g in G if g["stage"] == 1), B_stage1=sum(g["B"] for g in G if g["stage"] == 1),
                    measure=o.get("measure"), deviations=o["devs"], risk_points=risk, need50=o["need50"],
                    sun_hours=sunres, distances=dist, gaps=gaps, scores=sc, total=tot,
                    pros=o["pros"], cons=o["cons"], risks=o["risks"], cost=o["cost"])
    return o["res"]


# ----------------------------------------------------------------- drawing
M = 1000.0


def P(x, y, off=(0, 0)):
    return (x * M + off[0], y * M + off[1])


def draw_plan(msp, o, off=(0, 0), mode="full", sc=200):
    """mode: full | stage1 | stage2 | shadow"""
    th = sc * 2.0  # text height in model for 2.0 mm
    rect(msp, *P(0, 0, off), *P(30, 20, off), layer="AR_SITE", lw=50, lt="DASH", ltscale=sc / 4)
    if mode == "full":
        for cat, lab, p in o["zl"]:
            if cat in HATCH and p.area > 0.3:
                pat, hs, col = HATCH[cat]
                for g in getattr(p, "geoms", [p]):
                    if g.geom_type != "Polygon": continue
                    pts = [P(x, y, off) for x, y in list(g.exterior.coords)[:-1]]
                    holes = [[P(x, y, off) for x, y in list(r.coords)[:-1]] for r in g.interiors]
                    hatch_poly(msp, pts, pattern=pat, scale=hs * sc / 200, color=col, holes=holes)
                    if cat != "green":
                        pline(msp, pts, "AR_SITE", close=True)
            if lab and p.area > 0.5:
                c = p.representative_point() if cat != "waste" else p.centroid
                bx = p.bounds
                c = ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)
                rot = 90 if (bx[3] - bx[1]) > 1.6 * (bx[2] - bx[0]) and (bx[2] - bx[0]) < 5 else 0
                small = cat in ("waste", "park") or p.area < 14
                tot = sum(q.area for cc, ll, q in o["zl"] if cc == cat) if cat in ("pg1", "pg2") else p.area
                s = lab if small else lab + " " + fmt(tot) + " м²"
                t = text(msp, s, P(c[0], c[1], off), h=th * (0.8 if small else 1.0), rot=rot)
        # trees in green / yard
        for cat, lab, p in o["zl"]:
            if cat in ("hyard",) and p.area > 12:
                bx = p.bounds
                msp.add_circle(P(bx[2] - 1.2, bx[3] - 1.2, off), 700, dxfattribs={"layer": "AR_SITE"})
                msp.add_circle(P(bx[2] - 1.2, bx[3] - 1.2, off), 120, dxfattribs={"layer": "AR_SITE"})
    for b in o["bld"]:
        x0, y0, x1, y1 = b["r"]
        st = b["s1"] if mode == "stage1" else b["s2"]
        if mode == "stage1" and b["kind"] == "mixed":
            pass
        rect(msp, *P(x0, y0, off), *P(x1, y1, off), layer="AR_SITE_BLD", lw=70)
        hatch_poly(msp, [P(x0, y0, off), P(x1, y0, off), P(x1, y1, off), P(x0, y1, off)], solid=True,
                   color=254 if st == 1 else 253, layer="AR_HATCH")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rot = 0 if (x1 - x0) >= (y1 - y0) else 90
        if mode == "full":
            text(msp, b["n"], P(cx, cy, off) if rot == 0 else P(cx - 0.6, cy, off), h=th * 1.1, rot=rot)
            s = f"{b['s1']}→{b['s2']} эт.; {fmt(b['poly'].area)} м²" if b["s1"] != b["s2"] else f"{b['s2']} эт.; {fmt(b['poly'].area)} м²"
            text(msp, s, P(cx, cy - 1.0, off) if rot == 0 else P(cx + 0.6, cy, off), h=th * 0.9, rot=rot)
            # axes: end axes + bays
            xs = [x0 + 0.19] + [v for v in b.get("bays", [])[1:-1]] + [x1 - 0.19]
            if b.get("bays"): xs = b["bays"]
            ys = [y0 + 0.19, y1 - 0.19]
            for i, xa in enumerate(xs):
                line(msp, P(xa, y0 - 0.5, off), P(xa, y1 + 0.5, off), "AR_AXES", lt="AXIS")
            for ya in ys:
                line(msp, P(x0 - 0.5, ya, off), P(x1 + 0.5, ya, off), "AR_AXES", lt="AXIS")
        elif mode in ("stage1", "stage2"):
            text(msp, f"{st} эт.", P(cx, cy, off), h=sc * 2.2, rot=rot)
    if mode == "thumb":
        for cat, lab, p in o["zl"]:
            if cat in ("pg1", "pg2", "can1", "can2", "hyard"):
                pat, hs, col = HATCH[cat]
                for g_ in getattr(p, "geoms", [p]):
                    if g_.geom_type == "Polygon" and g_.area > 0.3:
                        pts = [P(x, y, off) for x, y in list(g_.exterior.coords)[:-1]]
                        hatch_poly(msp, pts, pattern=pat, scale=hs * sc / 200, color=col)
                        pline(msp, pts, "AR_SITE", close=True)
        for b in o["bld"]:
            x0, y0, x1, y1 = b["r"]
            text(msp, f"{b['s2']}", P((x0 + x1) / 2, (y0 + y1) / 2, off), h=sc * 2.5)
    if mode == "shadow":
        for hr, lt in ((9, None), (12, "DASH"), (15, None)):
            alt, az = sun.sun_pos(0.0, hr)
            sh = unary_union([sun.shadow(b["r"], H2 if b["s2"] == 2 else H1, alt, az) for b in o["bld"]]).intersection(PLOT)
            for g in getattr(sh, "geoms", [sh]):
                if g.geom_type == "Polygon":
                    pline(msp, [P(x, y, off) for x, y in g.exterior.coords], "AR_SHADOW", lt=lt, ltscale=sc / 3, color=1 if hr == 9 else (3 if hr == 12 else 5))
            c = sh.representative_point()
        for cat, lab, p in o["zl"]:
            if cat in ("pg1", "pg2"):
                for g in getattr(p, "geoms", [p]):
                    if g.geom_type == "Polygon":
                        pline(msp, [P(x, y, off) for x, y in g.exterior.coords], "AR_SITE")
    if mode != "full":
        return
    # entries
    names = {"Д": "вход детей", "П": "персонал, продукты", "Ж": "вход в дом", "Э": "эвак. лестница"}
    for typ, x, y, d in o["entries"]:
        if d == "x":
            pts = [P(x - 1.5, y, off), P(x - 0.1, y, off)]
            hd = [P(x - 0.1, y, off), P(x - 0.7, y + 0.3, off), P(x - 0.7, y - 0.3, off)]
            tp = P(x - 1.6, y + 0.75, off); al = "MIDDLE_CENTER"
        else:
            pts = [P(x, y + 1.5, off), P(x, y + 0.1, off)]
            hd = [P(x, y + 0.1, off), P(x - 0.3, y + 0.7, off), P(x + 0.3, y + 0.7, off)]
            tp = P(x + 0.5, y + 1.6, off); al = "MIDDLE_LEFT"
        pline(msp, pts, "AR_TEXT", lw=50)
        hatch_poly(msp, hd, solid=True, color=7, layer="AR_TEXT")
        if not (d == "x" and x < 4):
            cp = P(x - 1.9, y, off) if d == "x" else P(x, y + 2.0, off)
            msp.add_circle(cp, th * 0.9, dxfattribs={"layer": "AR_TEXT"})
            text(msp, typ, cp, h=th)
    # gates on street line
    for typ, x, y, d in o["entries"]:
        if typ in ("Д", "П", "Ж"):
            w = 1.2 if typ != "П" else 3.0
            gy = y if x < 4 else {"Д": 2.0, "П": 4.5, "Ж": 19.2}[typ]
            if typ == "Ж" and x > 4: gy = 19.3; w = 1.0
            rect(msp, *P(-0.15, gy - w / 2, off), *P(0.15, gy + w / 2, off), layer="AR_SITE_BLD", lw=50)
            hatch_poly(msp, [P(-0.15, gy - w / 2, off), P(0.15, gy - w / 2, off), P(0.15, gy + w / 2, off), P(-0.15, gy + w / 2, off)], solid=True, color=255, layer="AR_HATCH")
            text(msp, "В-" + typ, P(-1.0, gy, off), h=th * 0.9)
    # street, utilities, drainage, septic
    text(msp, "УЛИЦА (СВ сторона, аз. 50°) — пожарный подъезд, ввод В1, К1, Э", P(-3.6, 10, off), h=th * 1.1, rot=90)
    line(msp, P(-2.6, -1, off), P(-2.6, 21, off), "AR_SITE")
    yu = 0.5
    pline(msp, [P(-2.6, yu, off), P(1.8, yu, off)], "AR_SITE", lt="DASH", ltscale=sc / 4, color=5)
    text(msp, "В1,К1,Э", P(-1.2, yu - 0.45, off), h=th * 0.75)
    par = [p for c, l, p in o["zl"] if c == "park"]
    if par:
        bx = par[0].bounds
        sx, sy = bx[0] + 0.9, bx[3] - 1.0
        msp.add_circle(P(sx, sy, off), 600, dxfattribs={"layer": "AR_SITE", "color": 5})
        text(msp, "С", P(sx, sy, off), h=th * 0.8, color=5)
    for (x, y) in ((6.0, 20.5), (16.0, 20.5), (24.0, 20.5)):
        pline(msp, [P(x + 1.2, y, off), P(x - 1.2, y, off)], "AR_SITE", color=5)
        pline(msp, [P(x - 0.8, y + 0.2, off), P(x - 1.2, y, off), P(x - 0.8, y - 0.2, off)], "AR_SITE", color=5)
        text(msp, "i=0,01", P(x, y + 0.35, off), h=th * 0.7, color=5)
    # group window orientation marks
    for b in o["bld"]:
        if b["kind"] in ("kg", "mixed") and "руппов" in b["n"] or (b["kind"] in ("kg", "mixed") and len([q for q in o["bld"] if q["kind"] != "house"]) == 1):
            x0, y0, x1, y1 = b["r"]
            xa = x0 + (x1 - x0) * 0.55
            xa = (x0 + x1) / 2
            text(msp, "окна групповых ↑ на ЮВ (аз. 140°)", P(xa, y1 - 0.7, off), h=th * 0.85)
    # dimensions
    dim(msp, P(0, 0, off), P(30, 0, off), off[1] - 3200, sc)
    dim(msp, P(0, 0, off), P(0, 20, off), off[0] + 33200, sc, horizontal=False)
    xs = sorted(set([0, 30] + [v for b in o["bld"] for v in (b["r"][0], b["r"][2])]))
    chain(msp, [x * M + off[0] for x in xs], off[1], off[1] - 1700, sc)
    ys = sorted(set([0, 20] + [v for b in o["bld"] for v in (b["r"][1], b["r"][3])]))
    chain(msp, [y * M + off[1] for y in ys], off[0] + 30 * M, off[0] + 31700, sc, horizontal=False)
    north_arrow(msp, P(32.3, 22.3, off), 1100, 180 + math.degrees(math.atan2(0.766, 0.643)), h=th * 1.2)


def sun_diagram(lay, c, R):
    """Sun-path diagram in plan orientation (same rotation as the генплан)."""
    cx, cy = c
    for r in (R, R * 2 / 3, R / 3):
        lay.add_circle(c, r, dxfattribs={"layer": "AR_THIN"})
    for az, lab in ((0, "С"), (90, "В"), (180, "Ю"), (270, "З")):
        dx, dy = sun.az_to_xy(az)
        line(lay, c, (cx + dx * R, cy + dy * R), "AR_THIN")
        text(lay, lab, (cx + dx * (R + 3), cy + dy * (R + 3)), h=2.5)
    for d, lt in (("22.03", "DASH"), ("22.06", None)):
        pts = []
        t = 4.0
        while t <= 20.0:
            alt, az = sun.sun_pos(sun.DECL[d], t)
            if alt >= 0:
                r = R * (90 - alt) / 90.0
                dx, dy = sun.az_to_xy(az)
                pts.append((cx + dx * r, cy + dy * r))
                if abs(t - round(t)) < 1e-6 and int(round(t)) % 3 == 0:
                    lay.add_circle(pts[-1], 0.5, dxfattribs={"layer": "AR_TEXT"})
                    text(lay, str(int(round(t))), (pts[-1][0] + 1.6, pts[-1][1] + 1.6), h=1.7)
            t += 0.25
        pline(lay, pts, "AR_TEXT", lt=lt, ltscale=0.5, lw=35)
    # plot orientation rectangle
    rect(lay, cx - 3, cy - 2, cx + 3, cy + 2, "AR_FRAME", lw=35)
    text(lay, "Солнечная диаграмма, 39°05' с.ш.", (cx, cy + R + 8), h=2.0)
    text(lay, "— 22.06;  - - 22.03; кольца 30°/60°;", (cx, cy - R - 6.5), h=1.8)
    text(lay, "цифры — часы солнечного времени", (cx, cy - R - 9.5), h=1.8)


def wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    return out


def para(lay, x, y, title, s, n=78, h=2.0, lh=3.0):
    text(lay, title, (x, y), h=h * 1.1, align="MIDDLE_LEFT")
    line(lay, (x, y - 1.6), (x + len(title) * h * 0.75, y - 1.6), "AR_THIN")
    y -= lh * 1.1
    for l in wrap(s, n):
        text(lay, l, (x, y), h=h, align="MIDDLE_LEFT"); y -= lh
    return y - 1.0


def make_sheet(o, n_sheets=11):
    r = o["res"]
    doc = new_doc(); msp = doc.modelspace()
    draw_plan(msp, o, (0, 0), "full", 200)
    offs = {"stage1": (60000, 0), "stage2": (120000, 0), "shadow": (180000, 0)}
    for m, of in offs.items():
        draw_plan(msp, o, of, m, 500)
    name = f"ГП-{o['id']:02d}"
    lay = make_layout(doc, name, [f"Генплан. Вариант {o['id']}"] + wrap(o["name"], 46)[:3], o["id"], n_sheets, "1:200; 1:500", mark="ГП")
    # main viewport 1:200 : model window x -5..35.5 m, y -4.5..25 m -> 202 x 147 mm
    add_viewport(lay, (22 + 101, 290 - 76), (202, 148), (15250, 10200), 200)
    text(lay, f"ВАРИАНТ {o['id']}. {o['name']}", (24, 288.5), h=3.2, align="MIDDLE_LEFT")
    # mini viewports 1:500 (66 x 46 mm)
    for i, (m, of) in enumerate(offs.items()):
        cx = 24 + 33 + i * 68
        add_viewport(lay, (cx, 112), (66, 46), (of[0] + 15000, of[1] + 10000), 500)
        text(lay, {"stage1": "Этап 1 (1 этаж), М 1:500", "stage2": "Этап 2 (надстройка), М 1:500",
                   "shadow": "Тени 22.03: 9 ч, 12 ч (штрих), 15 ч"}[m], (cx, 137.5), h=2.2)
    # notes under minis
    y = 84
    y = para(lay, 24, y, "Стратегия", o["strategy"], n=150, h=1.9, lh=2.8)
    y = para(lay, 24, y, "Сети, водоотвод, пожарный доступ, шум",
             "Ввод В1/К1/Э с улицы вдоль СЗ торца; канализация — в уличную сеть, при её отсутствии герметичный септик (С) под парковкой с подъездом ассенизатора с улицы. "
             "Уклон двора i=0,01 к улице, лоток вдоль ЮВ границы. Пожарный подъезд — с улицы (глубина участка 30 м, рукавная линия ≤ 40 м). "
             "Глухие стены к соседям (СЗ, ЮЗ); ограждение площадок 1,6 м, участка 2,0 м; живая изгородь между площадкой и двором дома.", n=150, h=1.9, lh=2.8)
    sh = r["sun_hours"]
    s = "; ".join(f"площадка гр.{k}: 22.03 — {fmt(sh[k]['22.03'][0])} ч из {fmt(sh[k]['22.03'][1])}; 22.06 — {fmt(sh[k]['22.06'][0])} ч из {fmt(sh[k]['22.06'][1])}" for k in ("1", "2"))
    y = para(lay, 24, y, "Инсоляция площадок (средняя по площади, высота солнца ≥ 10°, тени только от своих зданий, этап 2)", s + ". Навесы у ЮВ ограды дают тень в полдень летом.", n=150, h=1.9, lh=2.8)
    dd = "; ".join(f"{k}: улица {fmt(v['street'], 2)}, зад {fmt(v['rear'], 2)}, СЗ {fmt(v['NW'], 2)}, ЮВ {fmt(v['SE'], 2)}" for k, v in r["distances"].items())
    gg = "; ".join(f"{a} – {b}: {fmt(g, 2)} м" + (" (блокировка: шов + брандмауэр)" if g < 0.01 else "") for a, b, g in r["gaps"]) or "один корпус"
    y = para(lay, 24, y, "Расстояния, м", dd + ". Между зданиями: " + gg + ".", n=150, h=1.9, lh=2.8)
    # right column
    X = 232
    rows = [["Баланс территории", "м²", "%"]] + [[n, fmt(r["balance"][k]), fmt(r["balance"][k] / 6.0)] for k, n in CAT_RU] + [["ИТОГО", fmt(r["balance_sum"]), "100,0"]]
    yb = table(lay, X, 287, [52, 16, 14], rows, rowh=4.6, h=2.0, aligns=["L", "R", "R"])
    text(lay, f"Застройка {fmt(r['coverage_pct'])} %; озеленение {fmt(r['green_pct'])} % (с двором дома {fmt(r['green_incl_yard_pct'])} %)", (X, yb - 3), h=1.9, align="MIDDLE_LEFT")
    sun_diagram(lay, (X + 82 + 45, 288 - 33), 20)
    rows = [["Группа", "Груп., м²", "мест", "Площ., м²", "мест", "A", "B"]]
    for g in r["groups"]:
        rows.append([g["name"], fmt(g["room_area"]), str(g["room_cap"]), fmt(g["pg_own"]), str(g["pg_cap"]), str(g["A"]), str(g["B"])])
    rows.append(["ИТОГО (этап 1 / этап 2)", "", "", fmt(r["playground_total"]), "", f"{r['A_stage1']}/{r['A']}", f"{r['B_stage1']}/{r['B']}"])
    yc = table(lay, X, yb - 20, [50, 18, 12, 20, 12, 15, 15], rows, rowh=4.8, h=2.0, aligns=["L", "R", "R", "R", "R", "C", "C"])
    yy = yc - 3
    for l in ["A — вместимость по нормам (3,3 м²/реб.; 4,5/5,5 м²/реб. своей площадки; навес ≥ 28 м²), всё с запасом 3 %.",
              "B — с компенсирующей мерой: " + {"shift": "сменный график одной площадки", "roof": "площадка на кровле", None: "нет (B = A)"}[r["measure"]] +
              f". Групповая на 1 реб. при 25+25: " + " / ".join(fmt(g["room_per_child_at_25"], 2) for g in r["groups"]) + " м² (норма 3,3)."]:
        text(lay, l, (X, yy), h=1.9, align="MIDDLE_LEFT"); yy -= 3.0
    yy -= 1.5
    yy = para(lay, X, yy, "Что нужно для 50 мест", r["need50"], n=96, h=1.9, lh=2.9)
    yy = para(lay, X, yy, "Отступления / условия", "; ".join(f"{t} [риск {k}]" for t, k in r["deviations"]), n=96, h=1.9, lh=2.9)
    yy = para(lay, X, yy, "Плюсы", r["pros"], n=96, h=1.9, lh=2.9)
    yy = para(lay, X, yy, "Минусы", r["cons"], n=96, h=1.9, lh=2.9)
    yy = para(lay, X, yy, "Риски. Относительная стоимость: " + r["cost"], r["risks"], n=96, h=1.9, lh=2.9)
    # legend (bottom-left of right column, above the stamp)
    lx, ly = 24, 27
    text(lay, "Условные обозначения:", (lx, ly + 4), h=2.0, align="MIDDLE_LEFT")
    items = [("pg1", "площадка"), ("can1", "навес"), ("path", "мощение"), ("svc", "хоззона"), ("hyard", "двор дома"), ("green", "озеленение")]
    for i, (c, n) in enumerate(items):
        xx = lx + (i % 3) * 62; yy2 = ly - 2 - (i // 3) * 6
        pat, hs, col = HATCH[c]
        hatch_poly(lay, [(xx, yy2 - 2), (xx + 8, yy2 - 2), (xx + 8, yy2 + 2), (xx, yy2 + 2)], pattern=pat, scale=hs / 200, color=col)
        rect(lay, xx, yy2 - 2, xx + 8, yy2 + 2, "AR_THIN")
        text(lay, n, (xx + 10, yy2), h=1.9, align="MIDDLE_LEFT")
    text(lay, "Д — вход детей; П — персонал/продукты; Ж — дом; Э — эвак. лестница; В-… — калитки; МК — мусор; "
              "С — септик (резерв); P — парковка/высадка", (lx, ly - 14), h=1.8, align="MIDDLE_LEFT")
    text(lay, "Оценки пожарной безопасности, эвакуации и сейсмики — предварительные, требуют проверки ответственным инженером.", (lx, ly - 18), h=1.8, align="MIDDLE_LEFT")
    dxf = os.path.join(OUT, f"GP-{o['id']:02d}.dxf"); pdf = os.path.join(OUT, f"GP-{o['id']:02d}.pdf")
    doc.saveas(dxf)
    render_pdf(doc, name, pdf)
    return pdf


def pick_winner(res):
    """Rule: no high-risk (3) deviation; then max B; then min risk points; then max weighted score."""
    el = [r for r in res if all(k < 3 for _, k in r["deviations"])]
    el.sort(key=lambda r: (-r["B"], r["risk_points"], -r["total"]))
    win = el[0]
    rest = sorted([r for r in res if r["id"] != win["id"]], key=lambda r: -r["total"])
    return win, rest[0]


def summary(res):
    win, run = pick_winner(res)
    doc = new_doc(); msp = doc.modelspace()
    lay = make_layout(doc, "ГП-00", ["Сводный лист: 10 вариантов генплана", "матрица оценки и выбор варианта"], 11, 11, "1:500", mark="ГП")
    text(lay, "СВОДНЫЙ ЛИСТ. 10 вариантов генплана: миниатюры (этап 2, М 1:500, цифра — этажность) и матрица оценки", (24, 288.5), h=3.2, align="MIDDLE_LEFT")
    for i, o in enumerate(OPTIONS):
        off = (i * 60000, 100000)
        draw_plan(msp, o, off, "thumb", 500)
        cx = 24 + 36 + (i % 5) * 78; cy = 255 - (i // 5) * 56
        add_viewport(lay, (cx, cy), (68, 46), (off[0] + 15000, off[1] + 10000), 500)
        r = o["res"]
        text(lay, f"В{o['id']}: A={r['A']}, B={r['B']}, балл {fmt(r['total'], 2)}" + ("  ◄ ВЫБРАН" if o["id"] == win["id"] else ""), (cx, cy + 26), h=2.3)
    wn = dict(cap="Вместимость", norm="Нормы", pg="Площадки", routes="Маршруты", house="Дом", stage2="Этап 2", cost="Стоимость")
    rows = [["№", "Вариант", "A", "B", "Риск"] + [f"{wn[k]} ×{WEIGHTS[k]:.2f}".replace(".", ",") for k in WEIGHTS] + ["ИТОГО"]]
    for r in res:
        rows.append([str(r["id"]), r["name"][:62], str(r["A"]), str(r["B"]), str(r["risk_points"])] + [fmt(r["scores"][k]) for k in WEIGHTS] + [fmt(r["total"], 2)])
    yb = table(lay, 24, 168, [7, 92, 9, 9, 10, 29, 22, 25, 24, 20, 22, 26, 18], rows, rowh=5.0, h=2.0, aligns=["C", "L"] + ["C"] * 11, hh=6)
    notes = [
        "A — вместимость строго по заданным нормам с запасом 3 %; B — с компенсирующей мерой варианта (сменный график площадки / кровля), без нарушения норм безопасности. Риск — сумма баллов отступлений (1 низкий, 2 средний, 3 высокий).",
        "Баллы 0–10: «Вместимость» = 10·B/50; «Нормы» = 0,5·(10 − 1,5·риск) + 0,5·10·A/B; остальные — экспертная оценка ГАП. Веса указаны в шапке (сумма 1,00).",
        f"ВЫБОР: вариант {win['id']} — «{win['name']}». Правило: исключаются варианты с отступлением высокого риска (В5 — дети на кровле, В10 — стена на меже и жильё над пищеблоком); из оставшихся — наибольшая B, затем наименьший риск, затем балл.",
        f"Обоснование: (1) единственный вариант без рискованных отступлений, где помещения рассчитаны на 50 мест (групповые 90,9 м² ≥ 85,0); (2) единственное отступление — организационное: сменный график одной площадки 146 м² (каждой группе ≥ 5,8 м²/реб.), нормы безопасности не затронуты; "
        f"(3) при отказе СЭС вместимость по раздельным площадкам A = {win['A']} без перестройки; (4) дом на земле с палисадником и патио уже на этапе 1; (5) три раздельных входа с улицы, двор закрыт от улицы; (6) этап 2 — надстройка только ДОУ, лестница строится на этапе 1; (7) высший балл матрицы {fmt(win['total'], 2)}.",
        f"Второе место по матрице: вариант {run['id']} — «{run['name']}» (балл {fmt(run['total'], 2)}, A={run['A']}, B={run['B']}). Резерв на случай отказа в сменном графике и готовности семьи жить на 2-м этаже: вариант 6 (42 места по нормам).",
        "50 мест с раздельными площадками по нормам на участке 600 м² достижимы только в В10 ценой отступлений высокого риска — не рекомендуется. Оценки пожарной безопасности, эвакуации и сейсмики — предварительные, требуют проверки ответственным инженером."]
    y = yb - 5
    for s in notes:
        for l in wrap(s, 215):
            text(lay, l, (24, y), h=2.0, align="MIDDLE_LEFT"); y -= 3.1
        y -= 1.2
    dxf = os.path.join(OUT, "GP-00_summary.dxf"); pdf = os.path.join(OUT, "GP-00_summary.pdf")
    doc.saveas(dxf); render_pdf(doc, "ГП-00", pdf); pdf_to_png(pdf, pdf[:-4] + ".png", 80)
    return win, run


if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or [o["id"] for o in OPTIONS]
    res = []
    for o in OPTIONS:
        r = analyse(o)
        res.append(r)
        print(f"V{o['id']:>2} A={r['A']:>2} B={r['B']:>2} cover={r['coverage_pct']} green={r['green_pct']} pg={r['playground_total']} "
              f"rooms={[g['room_cap'] for g in r['groups']]} pgcap={[g['pg_cap'] for g in r['groups']]} score={r['total']} {r['scores']}")
    json.dump(res, open(os.path.join(OUT, "genplan_checks.json"), "w"), ensure_ascii=False, indent=1)
    for o in OPTIONS:
        if o["id"] in ids:
            pdf = make_sheet(o)
            pdf_to_png(pdf, pdf[:-4] + ".png", 80)
    win, run = summary(res)
    json.dump(dict(winner=win["id"], runner_up=run["id"], weights=WEIGHTS, options=res),
              open(os.path.join(OUT, "genplan_checks.json"), "w"), ensure_ascii=False, indent=1)
    merge_pdfs([os.path.join(OUT, f"GP-{i:02d}.pdf") for i in range(1, 11)] + [os.path.join(OUT, "GP-00_summary.pdf")],
               os.path.join(OUT, "GENPLAN_10_combined.pdf"))
    print("winner", win["id"], "runner-up", run["id"])
