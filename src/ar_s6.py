# -*- coding: utf-8 -*-
"""Sheets 22-23: details (узлы)."""
from ar_common import *


def H(sp, x0, z0, x1, z1, pat=None, sc=20, off=(0, 0), solid=None, lw=35, layer="AR_WALLS_BEARING", ps=None):
    pts = [(x0 + off[0], z0 + off[1]), (x1 + off[0], z0 + off[1]), (x1 + off[0], z1 + off[1]), (x0 + off[0], z1 + off[1])]
    if solid is not None:
        hatch_poly(sp, pts, solid=True, color=solid, layer="AR_HATCH")
    elif pat:
        hatch_poly(sp, pts, pattern=pat, scale=ps or {"ANSI31": sc * 0.28, "AR-CONC": sc * 0.012, "ANSI37": sc * 0.2, "EARTH": sc * 0.25, "AR-SAND": sc * 0.01}.get(pat, sc * 0.2), layer="AR_HATCH")
    pline(sp, pts, layer, close=True, lw=lw)


def lead(sp, p, q, s, sc, off=(0, 0), left=False):
    p = (p[0] + off[0], p[1] + off[1]); q = (q[0] + off[0], q[1] + off[1])
    L = len(s) * 1.75 * sc * 0.6 + 2 * sc
    e = (q[0] - L, q[1]) if left else (q[0] + L, q[1])
    pline(sp, [p, q, e], "AR_TEXT")
    sp.add_circle(p, 0.35 * sc, dxfattribs={"layer": "AR_TEXT"})
    text(sp, s, ((q[0] + e[0]) / 2, q[1] + 1.4 * sc), h=1.75 * sc)


def node1(sp, off, sc=20):
    o = off
    H(sp, -310, -1250, 690, -950, "AR-CONC", sc, o)                         # pad
    H(sp, -110, -950, 490, -350, "AR-CONC", sc, o)                          # strip footing
    H(sp, 0, -350, 380, -50, None, sc, o, solid=252)                        # RC plinth belt
    line(sp, (-30 + o[0], -50 + o[1]), (410 + o[0], -50 + o[1]), "AR_WALLS_BEARING", lw=70)
    H(sp, 0, -50, 380, 950, "ANSI31", sc, o, lw=50)
    H(sp, -25, -300, 0, 0, None, sc, o, solid=253)                          # plinth render
    # floor on grade
    H(sp, 380, -20, 1400, 0, None, sc, o, solid=253)
    H(sp, 380, -75, 1400, -20, "AR-SAND", sc, o)
    H(sp, 380, -125, 1400, -75, "ANSI37", sc, o)
    H(sp, 380, -205, 1400, -125, "AR-CONC", sc, o)
    H(sp, 380, -420, 1400, -205, "EARTH", sc, o, layer="AR_THIN")
    # blind area
    pts = [(-1025, -330), (-25, -300), (-25, -400), (-1025, -430)]
    hatch_poly(sp, [(x + o[0], z + o[1]) for x, z in pts], pattern="AR-CONC", scale=sc * 0.012, layer="AR_HATCH")
    pline(sp, [(x + o[0], z + o[1]) for x, z in pts], "AR_WALLS_BEARING", close=True, lw=35)
    pts = [(-1025, -430), (-25, -400), (-25, -500), (-1025, -530)]
    hatch_poly(sp, [(x + o[0], z + o[1]) for x, z in pts], pattern="AR-SAND", scale=sc * 0.02, layer="AR_HATCH")
    pline(sp, [(x + o[0], z + o[1]) for x, z in pts], "AR_THIN", close=True)
    line(sp, (-1700 + o[0], -335 + o[1]), (-1025 + o[0], -335 + o[1]), "AR_WALLS_BEARING", lw=50)
    level_mark(sp, (900 + o[0], 0 + o[1]), 0.0, s=sc, h=2.0)
    level_mark(sp, (-1500 + o[0], -335 + o[1]), -0.30, s=sc, h=2.0)
    dim(sp, (-1025 + o[0], -530 + o[1]), (-25 + o[0], -530 + o[1]), -700 + o[1], sc)
    dim(sp, (0 + o[0], 950 + o[1]), (380 + o[0], 950 + o[1]), 1100 + o[1], sc)
    dim(sp, (-110 + o[0], -1250 + o[1]), (490 + o[0], -1250 + o[1]), -1420 + o[1], sc)
    for p, q, s in (((190, 500), (700, 700), "кирпичная стена 380, штукатурка"), ((190, -200), (700, 380), "ж/б обвязочный пояс цоколя"),
                    ((200, -50), (700, 200), "горизонтальная гидроизоляция, отм. −0,050"),
                    ((900, -10), (1500, -40), "покрытие пола (см. экспликацию полов)"), ((1000, -50), (1500, -160), "стяжка армированная 55"),
                    ((1100, -100), (1500, -280), "утеплитель ЭППС 50, гидроизоляция"), ((1200, -165), (1500, -400), "бетонная подготовка 80"),
                    ((1300, -320), (1500, -520), "уплотнённый грунт со щебнем"), ((190, -700), (700, -800), "ленточный фундамент (по КЖ)"),
                    ((190, -1100), (700, -1100), "подушка фундамента (по КЖ)")):
        lead(sp, p, q, s, sc, o)
    for p, q, s in (((-500, -360), (-600, 250), "отмостка: бетон 100, уклон 3 %"), ((-600, -480), (-700, 50), "щебень 100 по уплотн. грунту"),
                    ((-12, -150), (-300, 500), "цоколь: штукатурка, окраска"), ((-25, -310), (-500, 720), "деформационный шов 20")):
        lead(sp, p, q, s, sc, o, left=True)


def node2(sp, off, sc=20):
    o = off
    k = D.SLOPE
    # --- eaves (low side)
    H(sp, 0, -800, 380, 0, "ANSI31", sc, o, lw=50)
    H(sp, 0, 0, 260, 220, None, sc, o, solid=252)
    H(sp, 260, 0, 1500, 220, None, sc, o, solid=254)
    H(sp, 0, 220, 250, 670, "ANSI31", sc, o)
    H(sp, 50, 670, 200, 820, None, sc, o, solid=253, layer="AR_ROOF")
    H(sp, 250, 220, 1500, 420, "ANSI37", sc, o, layer="AR_THIN")
    zr = lambda x: 820 + (x - 125) * k
    raf = [(-350, zr(-350)), (1500, zr(1500)), (1500, zr(1500) + 200), (-350, zr(-350) + 200)]
    pline(sp, [(x + o[0], z + o[1]) for x, z in raf], "AR_ROOF", close=True, lw=35)
    pline(sp, [(-400 + o[0], zr(-400) + 260 + o[1]), (1500 + o[0], zr(1500) + 260 + o[1])], "AR_ROOF", lw=70)
    for x in range(-300, 1500, 350):
        H(sp, x, zr(x) + 200, x + 100, zr(x) + 232, None, sc, o, solid=253, layer="AR_ROOF")
    sp.add_arc((-430 + o[0], zr(-350) + 150 + o[1]), 70, 180, 360, dxfattribs={"layer": "AR_ROOF"})
    for p, q, s in (((1300, zr(1300) + 260), (1700, 1350), "профлист НС35 с полимерным покрытием"), ((1100, zr(1100) + 216), (1700, 1180), "обрешётка 32×100, шаг 350"),
                    ((900, zr(900) + 100), (1700, 1010), "стропило 50×200, шаг 900, огнебиозащита"), ((1000, 320), (1700, 600), "утеплитель минвата 200, пароизоляция"),
                    ((1000, 110), (1700, 300), "плита перекрытия ПК 220"), ((190, -400), (1700, -300), "кирпичная стена 380")):
        lead(sp, p, q, s, sc, o)
    for p, q, s in (((125, 745), (-500, 1250), "мауэрлат 150×150, анкеры"), ((125, 450), (-600, 1080), "кирпичная стенка 250, h ≥ 450"),
                    ((130, 110), (-600, 300), "антисейсмический пояс"), ((-430, zr(-350) + 100), (-600, 700), "желоб 125, свес 300")):
        lead(sp, p, q, s, sc, o, left=True)
    # --- parapet (high side, fire wall)
    o2 = (o[0] + 5200, o[1])
    zt = 1560
    H(sp, 0, -800, 380, 0, "ANSI31", sc, o2, lw=50)
    H(sp, 0, 0, 260, 220, None, sc, o2, solid=252)
    H(sp, 0, 220, 380, zt + 560, "ANSI31", sc, o2, lw=50)
    H(sp, 260, 0, 1500, 220, None, sc, o2, solid=254)
    H(sp, 380, 220, 1500, 420, "ANSI37", sc, o2, layer="AR_THIN")
    zr2 = lambda x: zt - (x - 380) * k
    raf = [(380, zr2(380)), (1500, zr2(1500)), (1500, zr2(1500) + 200), (380, zr2(380) + 200)]
    pline(sp, [(x + o2[0], z + o2[1]) for x, z in raf], "AR_ROOF", close=True, lw=35)
    pline(sp, [(380 + o2[0], zr2(380) + 260 + o2[1]), (1500 + o2[0], zr2(1500) + 260 + o2[1])], "AR_ROOF", lw=70)
    H(sp, 380, zt - 150, 430, zt, None, sc, o2, solid=253, layer="AR_ROOF")
    pline(sp, [(390 + o2[0], zt + 500 + o2[1]), (390 + o2[0], zt + 275 + o2[1]), (560 + o2[0], zt + 250 + o2[1])], "AR_ROOF", lw=50, color=5)
    pline(sp, [(-40 + o2[0], zt + 530 + o2[1]), (-30 + o2[0], zt + 575 + o2[1]), (410 + o2[0], zt + 590 + o2[1]), (420 + o2[0], zt + 540 + o2[1])], "AR_ROOF", lw=50, color=5)
    dim(sp, (380 + o2[0], zt + 260 + o2[1]), (380 + o2[0], zt + 560 + o2[1]), 250 + o2[0], sc, horizontal=False)
    for p, q, s in (((200, zt + 585), (1700, zt + 620), "парапетная крышка, оцинк. сталь"), ((480, zt + 262), (1700, zt + 400), "фартук примыкания h = 250, герметик"),
                    ((1000, zr2(1000) + 100), (1700, 1100), "стропило 50×200 на опорном брусе"), ((405, zt - 80), (1700, 850), "опорный брус 50×150 на анкерах"),
                    ((190, 900), (1700, 600), "кирпичный парапет-брандмауэр 380"), ((130, 110), (1700, -300), "антисейсмический пояс")):
        lead(sp, p, q, s, sc, o2)


def node3(sp, off, sc=10):
    o = off
    # --- horizontal section through the jamb (outside at the bottom)
    H(sp, 0, 0, 600, 380, "ANSI31", sc, o, lw=50)
    H(sp, 600, 0, 620, 120, None, sc, o, solid=253, layer="AR_THIN")       # outer reveal render
    H(sp, 600, 190, 615, 380, None, sc, o, solid=253, layer="AR_THIN")     # inner reveal panel
    H(sp, 600, 120, 620, 190, "AR-SAND", sc, o, layer="AR_THIN", ps=sc * 0.02)
    H(sp, 620, 120, 690, 190, None, sc, o, solid=251, layer="AR_OPENINGS")  # frame
    for y in (146, 155, 164):
        line(sp, (690 + o[0], y + o[1]), (1050 + o[0], y + o[1]), "AR_OPENINGS")
    H(sp, 0, 380, 600, 400, None, sc, o, solid=254, layer="AR_THIN")        # inner plaster
    dim(sp, (0 + o[0], 0 + o[1]), (0 + o[0], 380 + o[1]), -150 + o[0], sc, horizontal=False)
    dim(sp, (620 + o[0], 0 + o[1]), (620 + o[0], 120 + o[1]), 1150 + o[0], sc, horizontal=False)
    for p, q, s in (((655, 155), (800, 480), "коробка ПВХ 70 мм, анкер шаг ≤ 600"), ((610, 155), (800, 400), "монтажный шов: пена, ПСУЛ снаружи, паролента изнутри"),
                    ((607, 300), (800, 320), "откос: сэндвич-панель 15 / штукатурка, угол рассвета"), ((860, 155), (1150, 240), "двухкамерный стеклопакет")):
        lead(sp, p, q, s, sc, o)
    lead(sp, (610, 60), (500, -120), "наружный откос: штукатурка 20, окраска", sc, o, left=True)
    text(sp, "снаружи", (300 + o[0], -60 + o[1]), h=1.8 * sc); text(sp, "внутри", (300 + o[0], 450 + o[1]), h=1.8 * sc)
    # --- vertical section through the sill (outside on the left)
    o2 = (o[0] + 300, o[1] - 1500)
    H(sp, 0, -500, 380, 0, "ANSI31", sc, o2, lw=50)
    H(sp, 380, -500, 400, 0, None, sc, o2, solid=254, layer="AR_THIN")
    H(sp, 120, 0, 190, 30, None, sc, o2, solid=253, layer="AR_OPENINGS")
    H(sp, 120, 30, 190, 110, None, sc, o2, solid=251, layer="AR_OPENINGS")
    for x in (146, 155, 164):
        line(sp, (x + o2[0], 110 + o2[1]), (x + o2[0], 480 + o2[1]), "AR_OPENINGS")
    pline(sp, [(125 + o2[0], 28 + o2[1]), (-45 + o2[0], 2 + o2[1]), (-45 + o2[0], -20 + o2[1])], "AR_ROOF", lw=50, color=5)
    H(sp, 185, 30, 450, 50, None, sc, o2, solid=255, layer="AR_OPENINGS")
    H(sp, 190, 0, 380, 30, "AR-SAND", sc, o2, layer="AR_THIN", ps=sc * 0.02)
    dim(sp, (380 + o2[0], 50 + o2[1]), (450 + o2[0], 50 + o2[1]), 130 + o2[1], sc)
    level_mark(sp, (760 + o2[0], 40 + o2[1]), 0.6, s=sc, h=2.0)
    for p, q, s in (((320, 40), (560, 330), "подоконник ПВХ 20, вынос 50–70, уклон 1 %"), ((290, 15), (560, 250), "опорная подушка: раствор / пена"),
                    ((155, 70), (560, 420), "коробка на подставочном профиле 30"), ((390, -250), (560, -250), "штукатурка; под окном — радиатор с экраном")):
        lead(sp, p, q, s, sc, o2)
    lead(sp, (40, 15), (-120, 260), "отлив оцинк. с капельником, уклон ≥ 10 %", sc, o2, left=True)
    lead(sp, (190, -300), (-120, -300), "кирпичная стена 380", sc, o2, left=True)


def s22(o):
    doc, msp, lay = begin(22)
    node1(msp, (0, 0), 25)
    node2(msp, (0, -20000), 30)
    add_viewport(lay, (115, 232), (186, 104), (400, -150), 25)
    text(lay, "Узел 1. Цоколь и отмостка, М 1:25", (115, 288), h=3.2)
    add_viewport(lay, (305, 228), (186, 112), (850, -20000 + 600), 30)
    text(lay, "Узел 2а. Карниз (низкая сторона ската), М 1:30", (305, 288), h=3.2)
    add_viewport(lay, (115, 118), (186, 112), (5200 + 900, -20000 + 800), 30)
    text(lay, "Узел 2б. Парапет-брандмауэр (высокая сторона ската), М 1:30", (115, 177), h=3.2)
    ptext(lay, ["Примечания.", "1. Узлы — архитектурные; армирование поясов, фундаменты и крепления — по КЖ.",
                "2. Горизонтальная гидроизоляция — 2 слоя рулонной по всем стенам на отм. −0,050.",
                "3. Отмостка шириной 1,0 м по периметру; со стороны двора ДОУ служит дорожкой.",
                "4. Деревянные элементы кровли — с огнебиозащитой; кровля разборная (этап 2: демонтаж и монтаж над 2 этажом).",
                "5. Парапет-брандмауэр выступает над кровлей на 300 мм; вдоль границы с соседом и вдоль шва дом – ДОУ.",
                "6. Оценки пожарной безопасности и сейсмостойкости — предварительные, требуют проверки ответственным инженером."], 216, 165, 1.9, lh=3.0, n=100)
    return doc


def s23(o):
    doc, msp, lay = begin(23)
    node3(msp, (0, 0), 10)
    add_viewport(lay, (150, 232), (250, 96), (700, 100), 10)
    text(lay, "Узел 3а. Оконный откос (горизонтальный разрез), М 1:10", (150, 286), h=3.2)
    add_viewport(lay, (126, 118), (206, 116), (300 + 400, -1500 - 100), 10)
    text(lay, "Узел 3б. Подоконник и отлив (вертикальный разрез), М 1:10", (126, 180), h=3.2)
    ptext(lay, ["Примечания.", "1. Окна — ПВХ-профиль 70 мм, двухкамерный стеклопакет; монтаж по трёхслойной схеме шва.",
                "2. Низ окон групповых +0,600 (подоконник 0,6 м), остальных +0,900.",
                "3. Радиаторы под окнами групповых — с защитными экранами.",
                "4. На 2 этаже — ограждение окон до 1,2 м и детские замки."], 240, 150, 1.9, lh=3.0, n=90)
    return doc


def stair_section(sp, off, sc=50):
    o = off
    st = M.STAIR; r = st["riser"]; t = st["tread"]
    H(sp, 9700, -300, 10080, 3900, "ANSI31", sc, o, lw=50)
    H(sp, 2500, -300, 2880, 3900, "ANSI31", sc, o, lw=50)
    H(sp, 5220, 0, 5340, 1545, None, sc, o, solid=253, layer="AR_PARTITIONS")
    H(sp, 2880, -150, 9700, 0, "AR-CONC", sc, o, layer="AR_THIN")
    H(sp, 3800, 1545, 5220, 1725, None, sc, o, solid=252)                    # mid landing
    H(sp, 8300, 3230, 9700, 3450, None, sc, o, solid=252)                    # floor landing
    H(sp, 2880, 3230, 3800, 3450, None, sc, o, solid=252)                    # 2F slab over the store
    H(sp, 3680, 3450, 3800, 3900, None, sc, o, solid=253, layer="AR_PARTITIONS")
    # lower flight (cut)
    pts = [(8300, 0)]
    for i in range(12):
        x = 8300 - i * t
        pts += [(x, (i + 1) * r)]
        if i < 11:
            pts += [(x - t, (i + 1) * r)]
    und = [(5220, 1545), (8300 + 250, -0)]
    poly = pts + [(5220, 1725), (5220, 1545), (8100, -150 + 150), ]
    hatch_poly(sp, [(x + o[0], z + o[1]) for x, z in poly], solid=True, color=252, layer="AR_HATCH")
    pline(sp, [(x + o[0], z + o[1]) for x, z in poly], "AR_STAIRS", close=True, lw=50)
    # upper flight (beyond)
    pts2 = [(5220, 1725)]
    for i in range(12):
        x = 5220 + i * t
        pts2 += [(x, 1725 + (i + 1) * r)]
        if i < 11:
            pts2 += [(x + t, 1725 + (i + 1) * r)]
    pline(sp, [(x + o[0], z + o[1]) for x, z in pts2 + [(8300, 3450)]], "AR_STAIRS", lw=35)
    pline(sp, [(5220 + o[0], 1545 + o[1]), (8300 + o[0], 3230 + o[1])], "AR_STAIRS")
    # railings 1200 + child handrail 500
    for h_, lw in ((1200, 50), (500, 25)):
        pline(sp, [(8300 + o[0], h_ + r + o[1]), (5220 + t + o[0], 1725 + h_ + o[1]), (5220 + o[0], 1725 + h_ + o[1])], "AR_STAIRS", lw=lw)
        pline(sp, [(5220 + o[0], 1725 + h_ + r + o[1]), (8300 - t + o[0], 3450 + h_ + o[1]), (8300 + o[0], 3450 + h_ + o[1])], "AR_STAIRS", lw=lw, lt="DASH", ltscale=sc / 8)
    for v, x in ((0.0, 9100), (1.725, 4300), (3.45, 9100)):
        level_mark(sp, (x + o[0], v * 1000 + o[1]), v, s=sc * 0.8, h=2.0)
    chain(sp, [x + o[0] for x in (2880, 3800, 5220, 8300, 9700)], -300 + o[1], -900 + o[1], sc, True)
    chain(sp, [z + o[1] for z in (0, 1725, 3450)], 2500 + o[0], 1900 + o[0], sc, False)
    lead(sp, (7400, 1500), (7700, 2000), "ограждение 1200, поручень 500", sc, o)
    text(sp, "кладовая 111", (4050 + o[0], 700 + o[1]), h=1.8 * sc)
    text(sp, "кладовая 210", (3280 + o[0], 3700 + o[1]), h=1.6 * sc)


def esc_stair(sp, off, sc=50):
    """Elevation (looking from NE, horizontal = site Y) and plan of the external escape stair at the SW fence."""
    o = off
    e = M.ESC; r = e["riser"]; t = e["tread"]; n = e["risers"]
    y0 = e["y_top"]; ye = y0 + (n - 1) * t; L = e["landing"]; zt = 3450
    P = lambda u, z: (u + o[0], z + o[1])
    line(sp, P(8800, -300), P(ye + 1500, -300), "AR_WALLS_BEARING", lw=70)
    # SE wall of block G in section, floor slabs, door of group 2
    H(sp, 9760, -300, 10140, 6900, "ANSI31", sc, o)
    for z in (3230, 6680):
        H(sp, 8800, z, 9760, z + 220, None, sc, o, solid=251, layer="AR_SLABS")
    rect(sp, *P(9760, zt), *P(10140, zt + 2400), "AR_OPENINGS")
    text(sp, "БП-2 (дверь 1,04 м в свету)", P(8600, zt + 1300), h=1.5 * sc, color=5, align="MIDDLE_RIGHT")
    H(sp, 10140, -300, 11140, -200, "AR-CONC", sc, o, layer="AR_THIN")
    text(sp, "отмостка-дорожка 1,0 м (проход под площадкой)", P(10640, -700), h=1.4 * sc)
    # landing and stringer
    pts = [(10140, zt), (y0, zt)]
    for i in range(n):
        y = y0 + i * t
        pts.append((y, zt - (i + 1) * r))
        if i < n - 1:
            pts.append((y + t, zt - (i + 1) * r))
    poly = pts + [(ye - 250, -300), (y0 - 150, zt - 250), (10140, zt - 250)]
    hatch_poly(sp, [P(*p) for p in poly], solid=True, color=253, layer="AR_HATCH")
    pline(sp, [P(*p) for p in poly], "AR_STAIRS", close=True, lw=50)
    for y, z in ((11300, zt - 250), (y0 + 12 * t, zt - 13 * r - 250)):
        H(sp, y - 50, -300, y + 50, z, None, sc, o, solid=252, layer="AR_STAIRS")
    for h_, lw in ((1200, 50), (500, 25)):
        pline(sp, [P(10140, zt + h_), P(y0, zt + h_), P(ye, -300 + r + h_), P(ye, -300)], "AR_STAIRS", lw=lw)
    pline(sp, [P(10140, zt + 2600), P(y0 + 300, zt + 2600), P(ye + 300, -300 + 2700)], "AR_ROOF", lw=70)
    for v, y in ((-0.3, ye + 900), (3.45, ye + 900), (0.0, 8900)):
        line(sp, P(y - 600, v * 1000), P(y + 300, v * 1000), "AR_THIN")
        level_mark(sp, P(y, v * 1000), v, s=sc * 0.8, h=2.0)
    chain(sp, [y + o[0] for y in (10140, y0, ye)], -300 + o[1], -1500 + o[1], sc, True)
    chain(sp, [z + o[1] for z in (-300, zt)], ye + o[0], ye + 500 + o[0], sc, False)
    lead(sp, (y0 + 10 * t, zt - 10 * r), (14600, 5600), f"{n} подступенков × 150 = 3750; проступь 250; уклон 31°; ширина 1,0 м", sc, o)
    lead(sp, (y0 + 8 * t, zt + 2600 - 8 * r), (14600, 6200), "навес: профлист по стальной раме", sc, o)
    lead(sp, (y0 + 14 * t, zt + 1200 - 14 * r), (14600, 5000), "ограждение 1200, просвет стоек ≤ 100; детский поручень 500", sc, o)
    text(sp, "корпус G", P(9200, 1500), h=1.6 * sc, rot=90)
    # plan (real site coordinates; X to the right, Y up)
    q = (o[0] - 15500, o[1] - 24000)
    Q = lambda x, y: (x + q[0], y + q[1])
    hatch_poly(sp, [Q(24500, 9760), Q(29410, 9760), Q(29410, 10140), Q(24500, 10140)], pattern="ANSI31", scale=sc * 0.28, layer="AR_HATCH")
    pline(sp, [Q(24500, 10140), Q(29410, 10140), Q(29410, 9000)], "AR_WALLS_BEARING", lw=70)
    line(sp, Q(30000, 9000), Q(30000, 18400), "AR_WALLS_BEARING", lw=50)
    text(sp, "ЮЗ ограда участка, h = 2,0 м", Q(30350, 14400), h=1.5 * sc, rot=90)
    rect(sp, *Q(26560, 9760), *Q(27670, 10140), "AR_OPENINGS")
    rect(sp, *Q(24500, 10140), *Q(L[0], 11140), "AR_THIN", lt="DASH", ltscale=sc / 6)
    text(sp, "отмостка-дорожка", Q(25450, 10640), h=1.3 * sc)
    rect(sp, *Q(L[0], L[1]), *Q(L[2], L[3]), "AR_STAIRS", lw=35)
    text(sp, "площадка +3,450", Q(27250, 10790), h=1.2 * sc)
    rect(sp, *Q(e["x0"], y0), *Q(e["x1"], ye), "AR_STAIRS", lw=35)
    for i in range(1, n - 1):
        line(sp, Q(e["x0"], y0 + i * t), Q(e["x1"], y0 + i * t), "AR_STAIRS")
    xm = (e["x0"] + e["x1"]) / 2
    pline(sp, [Q(xm, y0 + 200), Q(xm, ye - 300)], "AR_STAIRS")
    pline(sp, [Q(xm - 100, ye - 600), Q(xm, ye - 300), Q(xm + 100, ye - 600)], "AR_STAIRS")
    dim(sp, Q(e["x0"], ye), Q(e["x1"], ye), ye + 600 + q[1], sc)
    chain(sp, [y + q[1] for y in (10140, y0, ye)], e["x0"] + q[0], e["x0"] - 700 + q[0], sc, False)
    chain(sp, [x + q[0] for x in (L[0], 26560, 27670, e["x0"], L[2])], 10140 + q[1], 9300 + q[1], sc, True)
    text(sp, "ЮВ стена корпуса G (ось Д), дверь группы 2", Q(26500, 8700), h=1.5 * sc)
    text(sp, "игровая площадка", Q(26800, 18000), h=1.5 * sc); text(sp, "физкультурная площадка", Q(26300, 13800), h=1.5 * sc)


def s24(o):
    doc, msp, lay = begin(24)
    stair_section(msp, (0, 0), 50)
    D.draw_plan(msp, ("S",), 2, off=(0, -20000), sc=50, stage=2, marks=False, dims=False, labels=False, sides=None, others=False)
    chain(msp, [2880, 3680, 3800, 5220, 8300, 9700], -20000 + 1380, -20000 + 700, 50, True)
    chain(msp, [-20000 + v for v in (1380, 2780, 2880, 4280)], 9700, 10500, 50, False)
    esc_stair(msp, (0, -50000), 100)
    add_viewport(lay, (112, 232), (180, 104), (6050, 1600), 50)
    text(lay, "Узел 4. Внутренняя лестница ДОУ. Разрез, М 1:50", (112, 288), h=3.0)
    add_viewport(lay, (112, 132), (180, 84), (6300, -20000 + 2700), 50)
    text(lay, "План на отм. +3,450, М 1:50", (112, 177), h=3.0)
    add_viewport(lay, (306, 238), (212, 92), (13600, -50000 + 2650), 100)
    text(lay, "Узел 5. Наружная эвакуационная лестница (этап 2). Вид с СВ, М 1:100", (306, 288), h=3.0)
    add_viewport(lay, (318, 122), (150, 114), (27300 - 15500, 13500 - 74000), 100)
    text(lay, "План лестницы, М 1:100", (318, 184), h=3.0)
    ptext(lay, ["Узел 4: лестница двухмаршевая, ж/б марши и площадки (по КЖ), 24 подступенка 143,75 мм, проступь 280 мм, ширина маршей 1,40 м,",
                "площадки: этажные 1,40 м, промежуточная 1,42 м; зазор между маршами 100 мм; ограждение 1,2 м с вертикальными стойками (просвет ≤ 100 мм),",
                "детский поручень на высоте 0,5 м с обеих сторон. Строится на этапе 1.",
                "Узел 5: стальные косоуры, ступени из рифлёного листа с противоскользящим покрытием, ширина 1,0 м, уклон 31°, навес. Марш — вдоль ЮЗ ограды,",
                "перпендикулярно фасаду; площадка +3,450 на стойках над отмосткой (проход под ней ≥ 2,2 м); перед окнами 1 этажа марш не проходит. Опоры — на своих фундаментах.",
                "Оценки эвакуации — предварительные, требуют проверки ответственным инженером."], 24, 84, 1.75, lh=2.7, n=130)
    return doc


if __name__ == "__main__":
    o = site()
    for i, f in ((22, s22), (23, s23), (24, s24)):
        finish(f(o), i)
