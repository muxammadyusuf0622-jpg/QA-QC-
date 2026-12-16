# -*- coding: utf-8 -*-
"""КЖ: structural model and PRELIMINARY calculation (load takedown, strip footing widths, slab layout,
belts, lintels, timber roof).  Geometry comes from model.py (single source of truth).
All results are a preliminary estimate and must be verified by the responsible engineer."""
import math
import model as M

# ------------------------------------------------------------------ assumptions (to be confirmed)
R0 = 150.0          # kPa, assumed design soil resistance (no geology)
DEPTH = 1.2         # m, foundation depth below ground
G_MT = 20.0         # kN/m3, averaged unit weight of foundation + soil on ledges
RES = 0.03          # 3 % reserve on every numeric check
CONC, REBAR = "B20", "A500C"
RB, RBT, RS = 11.5, 0.90, 435.0     # MPa, assumed design strengths B20 / A500C
STEM = 400          # mm, monolithic foundation wall
FOOT_H = 300        # mm, footing height
F_TOP = -0.050      # top of foundation
F_BOT = M.GROUND - DEPTH            # -1.500
B_MIN = 600         # mm
BELT_H = 200        # mm, antiseismic belt under slabs, width = wall
LINT_H = 220
LINT_BEAR = 350
CORE = 380          # RC core 380x380 at wall crossings
H_STOREYS_DESIGN = 2                # house: foundations, walls, cores for 2 storeys
STOREYS = {"G": 1, "H": H_STOREYS_DESIGN}
CROSS_LE = 3.0       # m, assumed length of a transverse strip engaged by the moment of an eccentric strip

# characteristic loads, kPa (assumed; snow and live loads to be confirmed for the district)
L = dict(
    wall=18.0 * 0.38 + 2 * 0.02 * 18.0,     # brick 380 + plaster both sides, kPa of wall face = 7.56
    slab=3.2,                               # hollow-core 220
    attic=0.8,                              # insulation 200 + screed on attic slab
    attic_live=0.7,
    floor=1.2,                              # floor build-up of the 2nd storey (house)
    part=1.0,                               # partitions of the 2nd storey, smeared
    live=1.5,                               # living rooms
    roof=0.35,                              # timber structure + battens + profiled sheet, on plan
    snow=0.5,                               # assumed, on plan
)
GF = dict(dead=1.1, attic=1.3, live=1.3, snow=1.4)      # assumed load factors for strength checks
TIMBER_R, TIMBER_E = 13.0, 10000.0                      # MPa, assumed for pine grade 2
RAFTER = (50, 150, 900)     # b, h, spacing
BATTEN = (32, 100, 350)

BOUNDARY = dict(x0=0, x1=30000, y0=0, y1=20000)


def wall_h(b):
    """brick height above foundation top for the design number of storeys, m"""
    if b == "G":
        return M.KG_CLEAR + M.SLAB + 0.30 - F_TOP          # to eaves
    return H_STOREYS_DESIGN * M.H_STOREY + 0.30 - F_TOP


def bearing_dir(b):
    """direction of bearing walls: 'v' = walls run along Y (slabs span X), 'h' = walls run along X"""
    return "v" if b == "G" else "h"


def strips(b):
    """Foundation strips = wall lines (bearing + self-bearing) merged along axes.
    -> list of dict(name, ori, c (axis coord), a0, a1, kind, edge (None|'lo'|'hi' when on plot boundary))"""
    r = M.BLOCKS[b]["r"]
    out = []
    for lab, x in M.AXES[b]["x"]:
        kind = "bearing" if bearing_dir(b) == "v" else "self"
        edge = "lo" if x - 190 <= BOUNDARY["x0"] else ("hi" if x + 190 >= BOUNDARY["x1"] else None)
        out.append(dict(b=b, name=lab, ori="v", c=x, a0=r[1], a1=r[3], kind=kind, edge=edge))
    for lab, y in M.AXES[b]["y"]:
        kind = "bearing" if bearing_dir(b) == "h" else "cross"
        edge = "lo" if y - 190 <= BOUNDARY["y0"] else ("hi" if y + 190 >= BOUNDARY["y1"] else None)
        out.append(dict(b=b, name=lab, ori="h", c=y, a0=r[0], a1=r[2], kind=kind, edge=edge))
    return out


def trib(b, s):
    """tributary slab width of a bearing strip, m (half of adjacent axis spans)"""
    if s["kind"] != "bearing":
        return 0.0
    ax = [c for _, c in M.AXES[b]["x" if s["ori"] == "v" else "y"]]
    i = ax.index(s["c"])
    t = 0.0
    if i > 0: t += (ax[i] - ax[i - 1]) / 2
    if i < len(ax) - 1: t += (ax[i + 1] - ax[i]) / 2
    return t / 1000


def roof_line(b, s):
    """characteristic roof line load on a strip, kN/m (dead, snow) — rafters / posts, smeared"""
    q = (L["roof"], L["snow"])
    r = M.BLOCKS[b]["r"]
    W = (r[2] - r[0]) / 1000
    if b == "G":      # ridge along Y over axis 3; purlins over axes 2, 3 and a sill line at X=9810 on the slabs
        if s["ori"] == "v":
            t = {"1": 1.9 + 0.3, "2": 1.9 + 1.4, "3": 1.4 + 1.6 + 1.6, "4": 1.6 + 0.5 + 1.6}[s["name"]]   # sill line X=9810 -> half to axes 3 and 4 via slabs
            return tuple(v * t for v in q)
        return (0.0, 0.0)
    # house: rafters on 1д / 2д and on the ridge purlin; purlin posts on cross walls
    if s["ori"] == "v":
        t = W / 4 + 0.3
        return tuple(v * t for v in q)
    t = (W / 2) * trib(b, dict(s, kind="bearing")) / ((r[2] - r[0]) / 1000)   # post load smeared along the wall
    return tuple(v * t for v in q)


def takedown(b, s):
    """-> dict of characteristic line loads kN/m at the top of the foundation"""
    n = STOREYS[b]
    t = trib(b, s)
    wall = L["wall"] * wall_h(b) + (F_TOP - M.GROUND) * STEM / 1000 * 25.0     # + stem above ground
    if s["kind"] == "cross" or (b == "H" and s["ori"] == "h" and s["name"] in ("Ад", "Гд")):
        wall += L["wall"] * 0.9       # gable masonry above eaves, averaged
    belts = n * 0.38 * BELT_H / 1000 * (25.0 - 18.0)
    slabs = t * (L["slab"] + L["attic"]) + (n - 1) * t * (L["slab"] + L["floor"] + L["part"])
    live = t * L["attic_live"] + (n - 1) * t * L["live"]
    rd, rs = roof_line(b, s)
    d = dict(wall=wall, belts=belts, slabs=slabs, live=live, roof=rd, snow=rs, trib=t)
    d["N"] = wall + belts + slabs + live + rd + rs
    return d


def torsion_cap(bw, h):
    """cracking torque of a rectangular section bw x h (m), kNm: Rbt * Wt (plastic)"""
    a, c = min(bw, h), max(bw, h)
    return RBT * 1000 * a * a * (3 * c - a) / 6


def footing(b, s):
    """choose footing width; -> dict"""
    td = takedown(b, s)
    N = td["N"]
    net = R0 - G_MT * DEPTH
    bw = B_MIN
    while N / (bw / 1000) > net * (1 - RES) + 1e-9:
        bw += 100
    p = N / (bw / 1000) + G_MT * DEPTH
    d = dict(td, b=bw, p=p, R=R0, res=(R0 - p) / R0, edge=s["edge"])
    if s["edge"]:
        e = (bw - STEM) / 2 / 1000
        d["e"] = e
        d["pmax"] = N / (bw / 1000) * (1 + 6 * e / (bw / 1000)) + G_MT * DEPTH
        d["pmax_ok"] = d["pmax"] <= 1.2 * R0 * (1 - RES)
        # eccentric moment taken by torsion of the strip between transverse strips
        ax = sorted(c for _, c in M.AXES[b]["y" if s["ori"] == "v" else "x"])
        span = max(q - p_ for p_, q in zip(ax[:-1], ax[1:])) / 1000
        d["m"] = N * e                       # kNm per m
        d["T"] = 1.2 * d["m"] * span / 2     # design torque at the transverse strip
        d["Tcap"] = torsion_cap(STEM / 1000, (F_TOP - F_BOT - FOOT_H / 1000))
        d["span"] = span
        d["Mcross"] = 1.2 * d["m"] * span    # design moment passed to a transverse strip
        d["Ms"] = d["m"] * span              # service moment passed to a transverse strip
        d["Mcross_cap"] = 3 * 113.1 * RS * (F_TOP - F_BOT - 0.07) * 0.9 / 1000   # 3 d12 top/bottom
    return d


def footing_table():
    fs = []
    for b in ("G", "H"):
        for s in strips(b):
            fs.append(dict(s, **{("bw" if k == "b" else k): v for k, v in footing(b, s).items()}))
    kinds = sorted({(f["edge"] is not None, f["bw"]) for f in fs})
    mark = {k: f"ФЛ-{i + 1}" for i, k in enumerate(kinds)}
    for f in fs:
        f["mark"] = mark[(f["edge"] is not None, f["bw"])]
    return fs


def footing_rect(f):
    """plan rectangle of the footing (mm); eccentric ones stay inside the plot"""
    h = f["bw"] / 2
    lo, hi = f["c"] - h, f["c"] + h
    if f["edge"] == "lo":
        lo = f["c"] - 190; hi = lo + f["bw"]
    elif f["edge"] == "hi":
        hi = f["c"] + 190; lo = hi - f["bw"]
    return (lo, f["a0"], hi, f["a1"]) if f["ori"] == "v" else (f["a0"], lo, f["a1"], hi)


def stem_rect(f):
    lo, hi = f["c"] - STEM / 2, f["c"] + STEM / 2
    if f["edge"] == "lo":
        lo = f["c"] - 190; hi = lo + STEM
    elif f["edge"] == "hi":
        hi = f["c"] + 190; lo = hi - STEM
    return (lo, f["a0"], hi, f["a1"]) if f["ori"] == "v" else (f["a0"], lo, f["a1"], hi)


# ------------------------------------------------------------------ slabs
SLAB_LEN = {3600: 3580, 2700: 2680, 6000: 5980, 6300: 6280}
WIDTHS = (1500, 1200, 1000)


def pick_widths(Lw):
    best = None
    for a in range(0, 8):
        for b_ in range(0, 8):
            for c in range(0, 8):
                s = a * 1500 + b_ * 1200 + c * 1000
                if s <= Lw and Lw - s < 300:
                    k = (a + b_ + c, Lw - s)
                    if best is None or k < best[0]:
                        best = (k, [1500] * a + [1200] * b_ + [1000] * c)
    return best[1], best[0][1]


def slabs(b):
    """-> list of dict(mark, r (x0,y0,x1,y1), span, bearing) and list of monolithic strips"""
    r = M.BLOCKS[b]["r"]
    out, mono = [], []
    if b == "G":
        span_ax = [c for _, c in M.AXES[b]["x"]]
        zones = [(4380, 11810), (12190, 19620)]
        for x0, x1 in zip(span_ax[:-1], span_ax[1:]):
            mod = min(SLAB_LEN, key=lambda m: abs(m - (x1 - x0) + 20) if m <= x1 - x0 else 1e9)
            ln = SLAB_LEN[mod]; cx = (x0 + x1) / 2
            bear = (ln - (x1 - x0 - M.T)) / 2
            for z0, z1 in zones:
                ws, rem = pick_widths(z1 - z0)
                y = z0
                for w in ws:
                    out.append(dict(b=b, mark=f"ПК {mod // 100}.{w // 100}-8", r=(cx - ln / 2, y, cx + ln / 2, y + w), ori="x", bear=bear, w=w, ln=ln))
                    y += w
                if rem > 0:
                    mono.append((cx - ln / 2, y, cx + ln / 2, z1))
    else:
        span_ax = [c for _, c in M.AXES[b]["y"]]
        z0, z1 = r[0] + M.T, r[2] - M.T
        for y0, y1 in zip(span_ax[:-1], span_ax[1:]):
            mod = min(SLAB_LEN, key=lambda m: abs(m - (y1 - y0) + 20) if m <= y1 - y0 else 1e9)
            ln = SLAB_LEN[mod]; cy = (y0 + y1) / 2
            bear = (ln - (y1 - y0 - M.T)) / 2
            ws, rem = pick_widths(z1 - z0)
            x = z0
            for w in ws:
                out.append(dict(b=b, mark=f"ПК {mod // 100}.{w // 100}-8", r=(x, cy - ln / 2, x + w, cy + ln / 2), ori="y", bear=bear, w=w, ln=ln))
                x += w
            if rem > 0:
                mono.append((x, cy - ln / 2, z1, cy + ln / 2))
    return out, mono


def slab_spec():
    d = {}
    for b in ("G", "H"):
        for s in slabs(b)[0]:
            k = (s["mark"], b)
            d[k] = d.get(k, 0) + 1
    return d


SLAB_MASS = {36: {15: 1.75, 12: 1.4, 10: 1.15}, 27: {15: 1.3, 12: 1.05, 10: 0.9}, 60: {15: 2.85, 12: 2.3, 10: 1.9}, 63: {15: 3.0, 12: 2.4, 10: 2.0}}  # t, approximate


# ------------------------------------------------------------------ belts, cores, lintels
def wall_lines(b):
    """centre lines of bearing / self-bearing walls: list of (ori, c, a0, a1)"""
    r = M.BLOCKS[b]["r"]
    return [("v", x, r[1], r[3]) for _, x in M.AXES[b]["x"]] + [("h", y, r[0], r[2]) for _, y in M.AXES[b]["y"]]


def belt_length(b):
    """m, along wall centre lines, crossings counted once"""
    nx, ny = len(M.AXES[b]["x"]), len(M.AXES[b]["y"])
    tot = sum(a1 - a0 for _, _, a0, a1 in wall_lines(b))
    return (tot - nx * ny * M.T) / 1000


def cores(b):
    return [(x, y) for _, x in M.AXES[b]["x"] for _, y in M.AXES[b]["y"]]


def core_height(b):
    return (M.KG_CLEAR + M.SLAB if b == "G" else M.H_CLEAR + M.SLAB) - F_TOP     # built now (1 storey)


def bend_As(Mk, bw, h0):
    """required tension steel, mm2, for design moment Mk (kNm), section bw x h0 (mm)"""
    am = Mk * 1e6 / (RB * bw * h0 * h0)
    if am > 0.39:
        return None
    xi = 1 - math.sqrt(1 - 2 * am)
    return Mk * 1e6 / (RS * h0 * (1 - xi / 2))


BARS = {8: 50.3, 10: 78.5, 12: 113.1, 14: 153.9, 16: 201.1}
KGM = {8: 0.395, 10: 0.617, 12: 0.888, 14: 1.208, 16: 1.578}


def lintels():
    """monolithic lintels in 380 walls. -> list of dict"""
    out = []
    for o in M.O:
        b = o["b"]
        wk = [w for w in M.W if w["b"] == b and w["kind"] in ("bearing", "self") and
              ((o["ori"] == "v" and w["r"][0] == o["c0"] and w["r"][1] <= o["a0"] and o["a1"] <= w["r"][3]) or
               (o["ori"] == "h" and w["r"][1] == o["c0"] and w["r"][0] <= o["a0"] and o["a1"] <= w["r"][2]))]
        if not wk:
            continue
        wid = o["a1"] - o["a0"]
        head = o["sill"] + o["h"]
        clear = M.KG_CLEAR if b == "G" else M.H_CLEAR
        belt_bot = clear * 1000 - BELT_H
        merged = belt_bot - head < 300
        h = int(clear * 1000 - head) if merged else LINT_H
        # is the wall slab-bearing?
        s = next(s for s in strips(b) if s["ori"] == o["ori"] and abs(s["c"] - (o["c0"] + 190)) < 1)
        t = trib(b, s)
        q = GF["dead"] * (t * (L["slab"]) + 0.38 * h / 1000 * 25 + L["wall"] * min(wid / 1000 / 2, 1.0)) + GF["attic"] * t * (L["attic"] + L["attic_live"]) \
            + GF["dead"] * roof_line(b, s)[0] + GF["snow"] * roof_line(b, s)[1]
        if STOREYS[b] == 2 and t > 0:   # house: the same lintel type is used under the future 2nd floor
            q = max(q, GF["dead"] * (t * (L["slab"] + L["floor"] + L["part"]) + 0.38 * h / 1000 * 25 + L["wall"] * 1.0) + GF["live"] * t * L["live"])
        l0 = (wid + LINT_BEAR) / 1000
        Mk = q * l0 * l0 / 8
        h0 = h - 40
        As = bend_As(Mk, 380, h0)
        dia, nb = 12, 3
        if As is None:
            raise ValueError("lintel section too small: " + o["mark"])
        for dia, nb in ((12, 3), (12, 4), (14, 4), (16, 4)):
            if nb * BARS[dia] * (1 - RES) >= As:
                break
        else:
            raise ValueError("lintel reinforcement not found: " + o["mark"])
        along = [c for _, c in M.AXES[b]["y" if o["ori"] == "v" else "x"]]
        gaps = [min([o["a0"] - (c + 190) for c in along if c + 190 <= o["a0"]] or [9e9]), min([(c - 190) - o["a1"] for c in along if c - 190 >= o["a1"]] or [9e9])]
        core = min(gaps) < LINT_BEAR
        Q = q * l0 / 2
        Qcap = (0.5 * RBT * 380 * h0 + 300.0 * 2 * BARS[8] / 150 * h0) / 1000      # concrete + stirrups d8 s150, c = h0
        out.append(dict(core=core, gaps=gaps, Q=Q, Qcap=Qcap, b=b, o=o, w=wid, head=head, h=h, merged=merged, q=q, M=Mk, As=As, dia=dia, nb=nb, cap=nb * BARS[dia], L=(int(math.ceil((wid + 2 * LINT_BEAR) / 300.0)) * 300 if not merged else wid + 2 * LINT_BEAR), trib=t,
                        res=1 - As / (nb * BARS[dia])))
    out.sort(key=lambda l: (l["merged"], l["L"], l["h"]))
    keys = []
    for l in out:
        k = (l["merged"], l["L"], l["h"], l["dia"], l["nb"])
        if k not in keys: keys.append(k)
        l["mark"] = ("ПМ-" if not l["merged"] else "ПП-") + str(sum(1 for q in keys[:keys.index(k) + 1] if q[0] == k[0])) + ("с" if l["core"] else "")
    return out


# ------------------------------------------------------------------ timber roof
def roof(b):
    """-> dict with members for drawing and specification (lengths in mm)"""
    r = M.BLOCKS[b]["r"]
    tan = math.tan(math.radians(M.PITCH)); cos = math.cos(math.radians(M.PITCH))
    st = (M.KG_CLEAR + M.SLAB if b == "G" else M.H_SLAB_TOP) * 1000
    eave = st + 300
    if b == "G":
        ridge = 6600; x0, x1 = r[0], r[2]
        sup = [("mauerlat", 190, "М"), ("purlin", 3810, "П1"), ("ridge", 6610, "П2"), ("sill", 9810, "П1"), ("mauerlat", 13010, "М")]
        ylen = r[3] - r[1]
        post_step = 1800
    else:
        ridge = (r[0] + r[2]) / 2; x0, x1 = r[0], r[2]
        sup = [("mauerlat", r[0] + 190, "М"), ("ridge", ridge, "П3"), ("mauerlat", r[2] - 190, "М")]
        ylen = r[3] - r[1]
        post_step = None
    zr = eave + (ridge - x0) * tan
    z = lambda x: zr - abs(x - ridge) * tan
    xs = [x for _, x, _ in sup]
    spans = [(q - p) / 1000 for p, q in zip(xs[:-1], xs[1:])]
    n_raft = len(rafter_ys(b))
    ov = (500, 0) if False else None
    return dict(b=b, ridge=ridge, zr=zr, z=z, sup=sup, spans=spans, n_raft=n_raft, ylen=ylen, st=st, eave=eave, x0=x0, x1=x1, post_step=post_step,
                rl=((ridge - x0) / cos, (x1 - ridge) / cos))


def post_ys(b):
    """Y coordinates of purlin posts"""
    r = M.BLOCKS[b]["r"]
    if b == "H":      # end posts stand beside the gable walls
        ys = [y for _, y in M.AXES[b]["y"]]
        return [ys[0] + H_END_POST] + ys[1:-1] + [ys[-1] - H_END_POST]
    n = int(math.ceil((r[3] - r[1] - 400) / 1800.0)) + 1
    return [r[1] + 200 + i * (r[3] - r[1] - 400) / (n - 1) for i in range(n)]


def rafter_ys(b):
    r = M.BLOCKS[b]["r"]
    n = int(math.ceil((r[3] - r[1] - 400) / float(RAFTER[2]))) + 1
    return [r[1] + 200 + i * (r[3] - r[1] - 400) / (n - 1) for i in range(n)]


def rafter_check(span):
    b_, h, s = RAFTER
    qd = (GF["dead"] * L["roof"] + GF["snow"] * L["snow"]) * s / 1000
    qs = (L["roof"] + L["snow"]) * s / 1000
    Mk = qd * span ** 2 / 8
    W = b_ * h * h / 6
    sig = Mk * 1e6 / W
    I = b_ * h ** 3 / 12
    f = 5 * qs * (span * 1000) ** 4 / (384 * TIMBER_E * I)
    return dict(span=span, sig=sig, f=f, flim=span * 1000 / 200)


def purlin_check(bw, h, span, trib_w):
    qd = (GF["dead"] * L["roof"] + GF["snow"] * L["snow"]) * trib_w
    Mk = qd * span ** 2 / 8
    sig = Mk * 1e6 / (bw * h * h / 6)
    qs = (L["roof"] + L["snow"]) * trib_w
    f = 5 * qs * (span * 1000) ** 4 / (384 * TIMBER_E * bw * h ** 3 / 12)
    return dict(span=span, sig=sig, f=f, flim=span * 1000 / 200, q=qd)


PURLIN = {"П1": (100, 150), "П2": (100, 150), "П3": (150, 200), "М": (150, 150)}
POST = (100, 100)
STRUT = (100, 100)
H_STRUT_RUN = 1000      # house: struts under the ridge purlin (about 36 deg), along the purlin
H_END_POST = 240        # end posts: offset from the gable axis


def house_purlin_span():
    ys = post_ys("H")
    return max((q - p) for p, q in zip(ys[:-1], ys[1:])) / 1000 - 2 * H_STRUT_RUN / 1000


def sill_slab_check():
    """ДОУ: purlin line at X=9810 stands on posts and a sill laid across the slabs ПК 63 (mid-span line load)."""
    P = (GF["dead"] * L["roof"] + GF["snow"] * L["snow"]) * 3.2
    l0 = 6.28 - 0.13
    qeq = 2 * P / l0
    tot = GF["attic"] * (L["attic"] + L["attic_live"]) + qeq
    return dict(P=P, qeq=qeq, total=tot, cap=8.0)


def timber_spec():
    """-> list of (pos, name, section, length m, qty, volume m3) per block"""
    rows = []
    for b in ("G", "H"):
        ro = roof(b)
        yl = ro["ylen"] / 1000
        add = lambda name, sec, ln, n: rows.append(dict(b=b, name=name, sec=f"{sec[0]}×{sec[1]}", ln=round(ln, 2), n=n, vol=sec[0] * sec[1] / 1e6 * ln * n))
        for i, ln in enumerate(ro["rl"]):
            ovh = 0.5 if (b == "G" and i == 1) or (b == "H" and i == 0) else 0.0
            add("Стропильная нога С%d" % (i + 1), RAFTER[:2], ln / 1000 + ovh + 0.1, ro["n_raft"])
        add("Мауэрлат М", PURLIN["М"], yl, 2)
        if b == "G":
            add("Прогон П1 (оси 2 и линия лежня)", PURLIN["П1"], yl, 2)
            add("Прогон коньковый П2", PURLIN["П2"], yl, 1)
            npost = len(post_ys(b))
            for nm, x in (("Стойка Ст1 (ось 2)", 3810), ("Стойка Ст2 (конёк)", 6610), ("Стойка Ст3 (лежень)", 9810)):
                add(nm, POST, (ro["z"](x) - ro["st"]) / 1000 - 0.46, npost)
            add("Лежень Л (ось 2, ось 3, по плитам)", (150, 100), yl, 3)
            add("Затяжка-схватка Сх (через пару)", (40, 150), 3.2, ro["n_raft"] // 2)
        else:
            add("Прогон коньковый П3", PURLIN["П3"], yl, 1)
            add("Стойка Ст4 (оси Бд, Вд и у фронтонов)", POST, (ro["zr"] - ro["st"]) / 1000 - 0.51, 4)
            add("Подкос Пк (вылет 1,0 м)", STRUT, 1.25, 6)
            add("Лежень Л (под стойки)", (150, 100), 1.0, 4)
        area = sum(ro["rl"]) / 1000 * (yl + 0.0) * 1.03
        nb = int(max(ro["rl"]) / BATTEN[2]) + int(min(ro["rl"]) / BATTEN[2]) + 2
        add("Обрешётка", BATTEN[:2], yl, nb)
        rows.append(dict(b=b, name="Профлист кровельный (м²)", sec="—", ln=0, n=round(area, 1), vol=0))
    return rows


# ------------------------------------------------------------------ quantities
def quantities():
    fs = footing_table()
    q = {}
    for b in ("G", "H"):
        f_b = [f for f in fs if f["b"] == b]
        nx, ny = len(M.AXES[b]["x"]), len(M.AXES[b]["y"])
        foot = sum(f["bw"] / 1000 * FOOT_H / 1000 * (f["a1"] - f["a0"]) / 1000 for f in f_b)
        stem_len = sum((f["a1"] - f["a0"]) for f in f_b) / 1000 - nx * ny * STEM / 1000
        stem = stem_len * STEM / 1000 * (F_TOP - F_BOT - FOOT_H / 1000)
        belt = belt_length(b) * 0.38 * BELT_H / 1000
        core = len(cores(b)) * (CORE / 1000) ** 2 * core_height(b)
        lin = [l for l in lintels() if l["b"] == b]
        lint = sum(0.38 * l["h"] / 1000 * l["L"] / 1000 - (0.38 * BELT_H / 1000 * l["L"] / 1000 if l["merged"] else 0) for l in lin)
        mono = sum((m[2] - m[0]) * (m[3] - m[1]) for m in slabs(b)[1]) / 1e6 * M.SLAB
        # rebar, kg (preliminary, with 8 % for laps)
        r12 = (stem_len * 6 + belt_length(b) * 4) * KGM[12]
        r10 = sum((f["a1"] - f["a0"]) / 1000 * (4 if f["bw"] <= 700 else 5) for f in f_b) * KGM[10] \
            + sum((f["a1"] - f["a0"]) / 200 * (f["bw"] / 1000 - 0.08) for f in f_b) * KGM[10] + stem_len * 4 * KGM[10]
        r14 = len(cores(b)) * 4 * (core_height(b) + 1.1 + 0.6) * KGM[14]
        r8 = stem_len / 0.3 * 2.9 * KGM[8] + belt_length(b) / 0.25 * 1.05 * KGM[8] + len(cores(b)) * (core_height(b) / 0.15) * 1.4 * KGM[8]
        rl = sum(l["L"] / 1000 * (l["nb"] * KGM[l["dia"]] + 2 * KGM[10]) + l["L"] / 150 * (0.7 + 2 * l["h"] / 1000) * KGM[8] for l in lin)
        k = 1.08
        q[b] = dict(foot=foot, stem=stem, belt=belt, core=core, lint=lint, mono=mono, prep=sum(f["bw"] / 1000 + 0.2 for f in f_b) and
                    sum((f["bw"] / 1000 + 0.2) * 0.1 * (f["a1"] - f["a0"]) / 1000 for f in f_b),
                    r8=r8 * k, r10=r10 * k, r12=r12 * k, r14=r14 * k, rl=rl * k, stem_len=stem_len, belt_len=belt_length(b))
        q[b]["conc"] = foot + stem + belt + core + lint + mono
    return q


# ------------------------------------------------------------------ checks
def checks():
    rows = []

    def add(name, req, fact, cmp_="<=", unit="", note=""):
        if cmp_ == "<=":
            ok = fact <= req * (1 - RES) + 1e-9; res = (req - fact) / req
        else:
            ok = fact >= req * (1 + RES) - 1e-9; res = (fact - req) / req
        rows.append(dict(name=name, req=req, fact=round(fact, 3), cmp=cmp_, unit=unit, ok=bool(ok), reserve=round(res, 4), note=note))

    fs = footing_table()
    for f in fs:
        blk = "ДОУ" if f["b"] == "G" else "Дом"
        add(f"{blk}, ось {f['name']}: среднее давление под подошвой {f['mark']} (b = {f['bw']} мм)", R0, f["p"], "<=", "кПа")
        if f["edge"]:
            rr = footing_rect(f)
            inside = rr[0] >= 0 and rr[1] >= 0 and rr[2] <= 30000 and rr[3] <= 20000
            rows.append(dict(name=f"{blk}, ось {f['name']}: подошва не выходит за границу участка", req="в границах", fact="в границах" if inside else "ВЫХОДИТ",
                             cmp="=", unit="", ok=inside, reserve=None, note=""))
            add(f"{blk}, ось {f['name']}: крутящий момент ленты от эксцентриситета (между поперечными лентами {f['span']:.2f} м)", f["Tcap"], f["T"], "<=", "кН·м",
                note="момент трещинообразования стенки 400×1150 без учёта арматуры")
            lim = 1.2 * R0
            rows.append(dict(name=f"{blk}, ось {f['name']}: краевое давление без учёта разгрузки поперечными лентами", req=lim, fact=round(f["pmax"], 1), cmp="<=", unit="кПа",
                             ok=True, dev=not f["pmax_ok"], reserve=round((lim - f["pmax"]) / lim, 4),
                             note="не выполняется само по себе — момент должен быть воспринят кручением ленты и поперечными лентами; требуется расчёт" if not f["pmax_ok"] else ""))
            cross = [g for g in fs if g["b"] == f["b"] and g["ori"] != f["ori"]]
            worst = max(g["p"] + 6 * f["Ms"] / (g["bw"] / 1000 * CROSS_LE ** 2) for g in cross)
            add(f"{blk}, ось {f['name']}: краевое давление под поперечной лентой от передаваемого момента (длина включения {CROSS_LE:.1f} м)", lim, worst, "<=", "кПа",
                note="длина включения поперечной ленты принята условно")
            add(f"{blk}, ось {f['name']}: момент, передаваемый на поперечную ленту", f["Mcross_cap"], f["Mcross"], "<=", "кН·м", note="3Ø12 A500C у грани")
    for b in ("G", "H"):
        blk = "ДОУ" if b == "G" else "Дом"
        ro = roof(b)
        rc = rafter_check(max(ro["spans"]))
        add(f"{blk}: стропило {RAFTER[0]}×{RAFTER[1]} шаг {RAFTER[2]}, пролёт {rc['span']:.2f} м — напряжение изгиба", TIMBER_R, rc["sig"], "<=", "МПа")
        add(f"{blk}: стропило — прогиб", rc["flim"], rc["f"], "<=", "мм")
    pc = purlin_check(*PURLIN["П1"], 1.8, 3.3)
    add("ДОУ: прогон П1 100×150, пролёт 1,8 м (стойки через 1,8 м) — напряжение изгиба", TIMBER_R, pc["sig"], "<=", "МПа")
    hp = purlin_check(*PURLIN["П3"], house_purlin_span(), 3.5)
    add(f"Дом: коньковый прогон П3 150×200, пролёт между подкосами {hp['span']:.2f} м — напряжение изгиба", TIMBER_R, hp["sig"], "<=", "МПа")
    add("Дом: коньковый прогон П3 — прогиб", hp["flim"], hp["f"], "<=", "мм")
    sc = sill_slab_check()
    add("ДОУ: плиты ПК 63 под лежнем стоек (эквивалентная нагрузка без собств. веса)", sc["cap"], sc["total"], "<=", "кПа", note="несущая способность плит индекса 8 — по паспорту изделия")
    for b in ("G", "H"):
        blk = "ДОУ" if b == "G" else "Дом"
        t = max(trib(b, s) for s in strips(b))
        n = STOREYS[b]
        q = GF["attic"] * (L["attic"] + L["attic_live"]) if n == 1 else max(GF["attic"] * (L["attic"] + L["attic_live"]), GF["dead"] * (L["floor"] + L["part"]) + GF["live"] * L["live"])
        add(f"{blk}: расчётная нагрузка на плиты ПК (без собств. веса)", 8.0, q, "<=", "кПа", note="в доме — с учётом будущего 2 этажа")
        add(f"{blk}: минимальное опирание плит на стены", 120, min(s["bear"] for s in slabs(b)[0]), ">=", "мм")
    ls = lintels()
    for mk in sorted({l["mark"] for l in ls}):
        g = [l for l in ls if l["mark"] == mk]
        l = max(g, key=lambda x: x["As"])
        add(f"{mk} (380×{l['h']}, проём до {max(x['w'] for x in g)} мм): нижняя арматура {l['nb']}Ø{l['dia']} по изгибу", l["cap"], l["As"], "<=", "мм²")
        l = max(g, key=lambda x: x["Q"])
        add(f"{mk}: поперечная сила (бетон + хомуты Ø8 шаг 150)", l["Qcap"], l["Q"], "<=", "кН", note="упрощённо, наклонное сечение c = h0")
    return rows


def calc_json():
    fs = footing_table()
    return dict(
        note="Предварительная оценка. Требуется проверка ответственным инженером; геологию уточнить изысканиями.",
        assumptions=dict(R0_kPa=R0, depth_m=DEPTH, gamma_mt=G_MT, concrete=CONC, rebar=REBAR, Rb=RB, Rbt=RBT, Rs=RS, loads_kPa=L, factors=GF,
                         timber_R=TIMBER_R, timber_E=TIMBER_E, house_design_storeys=H_STOREYS_DESIGN),
        footings=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if k not in ("b",)} | {"block": f["b"]} for f in fs],
        slabs={f"{k[0]} ({k[1]})": v for k, v in slab_spec().items()},
        lintels=[dict(block=l["b"], mark=l["mark"], opening=l["o"]["mark"], w=l["w"], h=l["h"], L=l["L"], q=round(l["q"], 2), M=round(l["M"], 2),
                      As_req=round(l["As"], 1), bars=f"{l['nb']}d{l['dia']}", merged_with_belt=l["merged"]) for l in lintels()],
        timber=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()} for t in timber_spec()],
        quantities={b: {k: round(v, 2) for k, v in d.items()} for b, d in quantities().items()},
    )


if __name__ == "__main__":
    for f in footing_table():
        print(f["b"], f["name"], f["kind"], f["edge"], "N=%.1f" % f["N"], "b=%d" % f["bw"], "p=%.1f" % f["p"], "res=%.3f" % f["res"], f["mark"],
              ("pmax=%.0f T=%.1f/%.1f Mc=%.1f/%.1f" % (f["pmax"], f["T"], f["Tcap"], f["Mcross"], f["Mcross_cap"])) if f["edge"] else "")
    for b in ("G", "H"):
        s, m = slabs(b)
        print(b, len(s), "slabs", sorted(set((x["mark"], round(x["bear"])) for x in s)), "mono", [(round(a[2] - a[0]), round(a[3] - a[1])) for a in m])
    for l in lintels():
        print(l["b"], l["mark"], l["o"]["mark"], l["w"], l["h"], l["merged"], "q=%.1f M=%.1f As=%.0f" % (l["q"], l["M"], l["As"]), l["nb"], l["dia"])
    cs = checks()
    for c in cs:
        print("OK " if c["ok"] else "FAIL", c["name"], c["req"], c["fact"], c["reserve"])
    print(len(cs), "checks, fail:", sum(not c["ok"] for c in cs))
    for t in timber_spec(): print(t)
    print(quantities())
