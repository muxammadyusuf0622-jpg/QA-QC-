# -*- coding: utf-8 -*-
"""Common DXF/PDF sheet helpers (ezdxf, R2018, mm, model 1:1, A3 layouts)."""
import math, os
import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.math import Vec2

A3 = (420.0, 297.0)
LAYERS = {  # name: (aci color, lineweight 1/100mm)
    "AR_AXES": (1, 18), "AR_WALLS_BEARING": (7, 50), "AR_PARTITIONS": (7, 35),
    "AR_COLUMNS": (7, 50), "AR_OPENINGS": (4, 25), "AR_STAIRS": (6, 25),
    "AR_FURNITURE": (8, 18), "AR_SANITARY": (5, 18), "AR_DIMENSIONS": (3, 18),
    "AR_TEXT": (7, 25), "AR_HATCH": (8, 13), "AR_SITE": (3, 25),
    "AR_SITE_BLD": (7, 50), "AR_FRAME": (7, 50), "AR_THIN": (8, 13),
    "AR_SHADOW": (9, 13), "AR_ROOF": (7, 25), "AR_VP": (9, 0),
}
STYLE = "GOST"


def new_doc():
    doc = ezdxf.new("R2018", setup=False)
    doc.units = units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 1.0
    for n, (c, lw) in LAYERS.items():
        doc.layers.add(n, color=c, lineweight=lw)
    doc.layers.get("AR_VP").dxf.plot = 0
    doc.linetypes.add("AXIS", pattern=[12.0, 8.0, -2.0, 0.0, -2.0], description="Axis __ . __")
    doc.linetypes.add("DASH", pattern=[4.0, 2.5, -1.5], description="Dashed __ __")
    doc.styles.add(STYLE, font="arial.ttf")  # Cyrillic-capable TTF
    return doc


def dimstyle(doc, scale):
    name = f"AR{int(scale)}"
    if name not in doc.dimstyles:
        ds = doc.dimstyles.add(name)
        ds.dxf.dimtxsty = STYLE
        ds.dxf.dimscale = scale
        ds.dxf.dimtxt = 1.8
        ds.dxf.dimasz = 1.6
        ds.dxf.dimexe = 1.0
        ds.dxf.dimexo = 1.0
        ds.dxf.dimgap = 0.6
        ds.dxf.dimtad = 1
        ds.dxf.dimdec = 0
        ds.dxf.dimtsz = 1.2   # oblique ticks (architectural)
        ds.dxf.dimzin = 8
        ds.dxf.dimtih = 0
        ds.dxf.dimtoh = 0
        ds.dxf.dimtix = 1
    return name


def dim(sp, p1, p2, off, scale, horizontal=True, text=None, layer="AR_DIMENSIONS"):
    """Real DIMENSION entity. off = position of dim line (y if horizontal else x)."""
    doc = sp.doc
    name = dimstyle(doc, scale)
    if horizontal:
        base = ((p1[0] + p2[0]) / 2, off)
        ang = 0
    else:
        base = (off, (p1[1] + p2[1]) / 2)
        ang = 90
    d = sp.add_linear_dim(base=base, p1=p1, p2=p2, angle=ang, dimstyle=name,
                          text=text or "<>", dxfattribs={"layer": layer})
    d.render()
    return d


def chain(sp, coords, fixed, off, scale, horizontal=True, min_seg=0):
    """Dimension chain through sorted coords; fixed = other coordinate of measured points."""
    cs = sorted(set(round(c, 3) for c in coords))
    for a, b in zip(cs[:-1], cs[1:]):
        if b - a < 1e-6 or b - a < min_seg:
            continue
        if horizontal:
            dim(sp, (a, fixed), (b, fixed), off, scale, True)
        else:
            dim(sp, (fixed, a), (fixed, b), off, scale, False)


def line(sp, p1, p2, layer="AR_THIN", lt=None, lw=None, color=None, ltscale=None):
    a = {"layer": layer}
    if ltscale: a["ltscale"] = ltscale * 6
    if lt: a["linetype"] = lt
    if lw is not None: a["lineweight"] = lw
    if color is not None: a["color"] = color
    return sp.add_line(p1, p2, dxfattribs=a)


def pline(sp, pts, layer="AR_THIN", close=False, lt=None, lw=None, color=None, ltscale=None):
    a = {"layer": layer}
    if lt: a["linetype"] = lt
    if lw is not None: a["lineweight"] = lw
    if color is not None: a["color"] = color
    if ltscale: a["ltscale"] = ltscale * 6
    return sp.add_lwpolyline(pts, close=close, dxfattribs=a)


def rect(sp, x0, y0, x1, y1, layer="AR_THIN", **kw):
    return pline(sp, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, close=True, **kw)


def text(sp, s, p, h=2.5, layer="AR_TEXT", align="MIDDLE_CENTER", rot=0, color=None, wf=0.9):
    a = {"layer": layer, "style": STYLE, "height": h, "rotation": rot, "width": wf}
    if color is not None: a["color"] = color
    t = sp.add_text(str(s), dxfattribs=a)
    t.set_placement(p, align=getattr(TA, align))
    return t


def mtext(sp, s, p, h=2.5, width=100, layer="AR_TEXT", attach=1, color=None):
    a = {"layer": layer, "style": STYLE, "char_height": h, "width": width,
         "attachment_point": attach, "line_spacing_factor": 0.9}
    if color is not None: a["color"] = color
    m = sp.add_mtext(str(s), dxfattribs=a)
    m.set_location(p)
    return m


def hatch_poly(sp, pts, pattern="ANSI31", scale=1.0, layer="AR_HATCH", color=None, holes=(), angle=0, solid=False, rgb=None):
    a = {"layer": layer}
    if color is not None: a["color"] = color
    h = sp.add_hatch(dxfattribs=a)
    if solid:
        h.set_solid_fill(color=color if color is not None else 8)
        if rgb: h.rgb = rgb
    else:
        h.set_pattern_fill(pattern, scale=scale, angle=angle)
    h.paths.add_polyline_path(list(pts), is_closed=True, flags=1)
    for hole in holes:
        h.paths.add_polyline_path(list(hole), is_closed=True, flags=0)
    return h


def hatch_shapely(sp, geom, **kw):
    """Hatch a shapely Polygon/MultiPolygon."""
    if geom.is_empty:
        return
    gs = getattr(geom, "geoms", [geom])
    for g in gs:
        if g.geom_type != "Polygon" or g.area < 1e-6:
            continue
        hatch_poly(sp, list(g.exterior.coords)[:-1], holes=[list(r.coords)[:-1] for r in g.interiors], **kw)


def table(sp, x, y, colw, rows, rowh=6.0, h=2.2, header=True, layer="AR_TEXT", aligns=None, title=None, hh=None):
    """Draw table, top-left at (x,y). rows: list of lists of str. returns bottom y."""
    W = sum(colw)
    if title:
        text(sp, title, (x + W / 2, y + 3.5), h=3.0, layer=layer)
    yy = y
    for ri, r in enumerate(rows):
        rh = (hh or rowh) if (header and ri == 0) else rowh
        xx = x
        for ci, c in enumerate(r):
            al = (aligns[ci] if aligns else "C") if not (header and ri == 0) else "C"
            if al == "L":
                text(sp, c, (xx + 1.2, yy - rh / 2), h=h, layer=layer, align="MIDDLE_LEFT")
            elif al == "R":
                text(sp, c, (xx + colw[ci] - 1.2, yy - rh / 2), h=h, layer=layer, align="MIDDLE_RIGHT")
            else:
                text(sp, c, (xx + colw[ci] / 2, yy - rh / 2), h=h, layer=layer)
            xx += colw[ci]
        yy -= rh
        line(sp, (x, yy), (x + W, yy), "AR_THIN")
    line(sp, (x, y), (x + W, y), "AR_FRAME", lw=35)
    xx = x
    for cw in [0] + list(colw):
        xx += cw
        line(sp, (xx, y), (xx, yy), "AR_THIN")
    rect(sp, x, yy, x + W, y, "AR_FRAME", lw=35)
    return yy


def north_arrow(sp, c, r, north_angle_deg, h=3.0):
    """north_angle_deg: direction of north in drawing (deg CCW from +X)."""
    a = math.radians(north_angle_deg)
    d = Vec2(math.cos(a), math.sin(a)); n = Vec2(-d.y, d.x)
    c = Vec2(c)
    sp.add_circle(c, r, dxfattribs={"layer": "AR_TEXT"})
    tip = c + d * r; tail = c - d * r
    pline(sp, [tail + n * r * 0.35, tip, tail - n * r * 0.35, c - d * r * 0.5], "AR_TEXT", close=True)
    hatch_poly(sp, [tip, tail - n * r * 0.35, c - d * r * 0.5], solid=True, color=7, layer="AR_TEXT")
    text(sp, "С", c + d * (r + h), h=h)


def level_mark(sp, p, value, s=1.0, left=False, h=2.5):
    """Elevation mark: p = tip point; s = model units per mm paper."""
    x, y = p
    k = -1 if left else 1
    pline(sp, [(x - 1.5 * s, y + 1.5 * s), (x, y), (x + 1.5 * s, y + 1.5 * s)], "AR_DIMENSIONS")
    pline(sp, [(x, y + 1.5 * s) if False else (x + k * 1.5 * s, y + 1.5 * s), (x + k * 1.5 * s, y + 4.5 * s), (x + k * 14 * s, y + 4.5 * s)], "AR_DIMENSIONS")
    line(sp, (x - k * 3 * s, y), (x + k * 3 * s, y), "AR_DIMENSIONS")
    txt = ("%+.3f" % value).replace(".", ",") if abs(value) > 1e-9 else "0,000"
    text(sp, txt, (x + k * 8 * s, y + 5.0 * s), h=h * s, align="BOTTOM_CENTER", layer="AR_DIMENSIONS")


def axis_bubble(sp, p, label, r, h=None):
    sp.add_circle(p, r, dxfattribs={"layer": "AR_AXES", "linetype": "CONTINUOUS"})
    text(sp, label, p, h=h or r * 1.0, layer="AR_AXES")


def make_layout(doc, name, title_lines, sheet_no, n_sheets, scale_txt, project="Жилой дом и ДОУ (ДХШ) на 2 группы, Китабский р-н. Ревизия 3", stage="РП", mark="АР", code="KDX-2026"):
    """A3 landscape paperspace layout with GOST-like frame and title block (форма 1, 185x55)."""
    if name in doc.layouts:
        lay = doc.layouts.get(name)
    else:
        if "Layout1" in doc.layouts and len(doc.layouts) == 2 and not len(doc.layouts.get("Layout1")):
            doc.layouts.rename("Layout1", name)
            lay = doc.layouts.get(name)
        else:
            lay = doc.layouts.new(name)
    lay.page_setup(size=A3, margins=(0, 0, 0, 0), units="mm", scale=(1, 1))
    W, H = A3
    rect(lay, 0, 0, W, H, "AR_THIN")
    rect(lay, 20, 5, W - 5, H - 5, "AR_FRAME", lw=70)
    # title block 185 x 55 bottom-right
    x0, y0 = W - 5 - 185, 5
    rect(lay, x0, y0, x0 + 185, y0 + 55, "AR_FRAME", lw=70)
    for xx in (7, 17, 27, 42, 57, 65):
        line(lay, (x0 + xx, y0), (x0 + xx, y0 + 55 if xx != 7 and xx != 27 else y0 + 55), "AR_FRAME", lw=35)
    for i in range(1, 11):
        yy = y0 + 5 * i
        line(lay, (x0, yy), (x0 + 65, yy), "AR_THIN")
    line(lay, (x0 + 65, y0 + 45), (x0 + 185, y0 + 45), "AR_FRAME", lw=35)
    line(lay, (x0 + 65, y0 + 30), (x0 + 185, y0 + 30), "AR_FRAME", lw=35)
    line(lay, (x0 + 65, y0 + 15), (x0 + 185, y0 + 15), "AR_FRAME", lw=35)
    line(lay, (x0 + 135, y0), (x0 + 135, y0 + 30), "AR_FRAME", lw=35)
    line(lay, (x0 + 150, y0 + 15), (x0 + 150, y0 + 30), "AR_FRAME", lw=35)
    line(lay, (x0 + 165, y0 + 15), (x0 + 165, y0 + 30), "AR_FRAME", lw=35)
    line(lay, (x0 + 135, y0 + 25), (x0 + 185, y0 + 25), "AR_THIN")
    text(lay, f"{code}-{mark}", (x0 + 125, y0 + 50), h=4.0)
    text(lay, project, (x0 + 125, y0 + 37.5), h=2.6)
    tl = title_lines if isinstance(title_lines, (list, tuple)) else [title_lines]
    tl = [t for t in tl if t]
    hh = (3.2 if len(tl[0]) <= 27 else 2.6) if len(tl) == 1 else (2.6 if len(tl) == 2 else 2.1)
    for i, t in enumerate(tl[:4]):
        text(lay, t, (x0 + 100, y0 + 22.5 + (len(tl) - 1) * hh * 0.75 - hh * 1.5 * i), h=hh)
    text(lay, "Китабский р-н, Кашкадарьинская обл.", (x0 + 100, y0 + 7.5), h=2.2)
    text(lay, "Стадия", (x0 + 142.5, y0 + 27.5), h=2.0)
    text(lay, "Лист", (x0 + 157.5, y0 + 27.5), h=2.0)
    text(lay, "Листов", (x0 + 175, y0 + 27.5), h=2.0)
    text(lay, stage, (x0 + 142.5, y0 + 20), h=3.0)
    text(lay, str(sheet_no), (x0 + 157.5, y0 + 20), h=3.0)
    text(lay, str(n_sheets), (x0 + 175, y0 + 20), h=3.0)
    text(lay, scale_txt, (x0 + 160, y0 + 7.5), h=2.6)
    for i, lab in enumerate(["Изм.", "Кол.уч", "Лист", "№док", "Подп.", "Дата"]):
        xs = [0, 7, 17, 27, 42, 57, 65]
        text(lay, lab, (x0 + (xs[i] + xs[i + 1]) / 2, y0 + 27.5), h=1.6)
    for i, lab in enumerate(["ГАП", "Разраб.", "Проверил", "Н.контр.", ""]):
        text(lay, lab, (x0 + 1, y0 + 22.5 - 5 * i), h=1.8, align="MIDDLE_LEFT")
    return lay


def add_viewport(lay, paper_center, paper_size, model_center, scale):
    """scale: 100 for 1:100. Model mm."""
    vp = lay.add_viewport(center=paper_center, size=paper_size, view_center_point=model_center,
                          view_height=paper_size[1] * scale, dxfattribs={"layer": "AR_VP"})
    vp.dxf.status = 2
    return vp


def render_pdf(doc, layout_name, pdf_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, LineweightPolicy
    lay = doc.layouts.get(layout_name)
    fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ctx = RenderContext(doc)
    def ov(layers):
        for lp in layers:
            lp.color = "#000000"
            if lp.layer == "AR_VP":
                lp.is_visible = False
    ctx.set_layer_properties_override(ov)
    cfg = Configuration(color_policy=ColorPolicy.COLOR, background_policy=BackgroundPolicy.WHITE,
                        lineweight_scaling=0.55, min_lineweight=0.05)
    fe = Frontend(ctx, MatplotlibBackend(ax), config=cfg)
    fe.draw_layout(lay, finalize=False)
    ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1]); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(pdf_path, format="pdf")
    plt.close(fig)


def pdf_to_png(pdf_path, png_path, dpi=110):
    os.system(f'pdftoppm -r {dpi} -png -singlefile "{pdf_path}" "{png_path[:-4]}"')


def merge_pdfs(paths, out):
    from pypdf import PdfWriter
    w = PdfWriter()
    for p in paths:
        w.append(p)
    with open(out, "wb") as f:
        w.write(f)
