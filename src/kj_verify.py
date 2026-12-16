# -*- coding: utf-8 -*-
"""Нормоконтроль КЖ (automatic part): reread generated DXF / PDF / JSON and compare with the model."""
import os, json, glob, re
import ezdxf
from pypdf import PdfReader
import model as M
import kj_model as K
from kj_common import OUT, SHEETS

rep = []
add = lambda name, ok, info="": rep.append((name, bool(ok), info))


def texts(space):
    out = []
    for e in space:
        if e.dxftype() == "TEXT": out.append(e.dxf.text)
        elif e.dxftype() == "MTEXT": out.append(e.plain_text())
    return out


files = sorted(glob.glob(os.path.join(OUT, "KJ-*.dxf")))
add("sheet files", len(files) == len(SHEETS), f"{len(files)} DXF / {len(SHEETS)} sheets")
docs, alltext = {}, {}
DRAW = {3, 4, 5, 6, 7, 8, 9, 10, 11}
for f in files:
    no = int(os.path.basename(f)[3:5])
    d = ezdxf.readfile(f); docs[no] = d
    lays = [l for l in d.layouts if l.name.startswith("КЖ-")]
    ok = d.dxfversion == "AC1032" and len(lays) == 1 and d.header["$INSUNITS"] == 4
    lay = lays[0]
    t = texts(lay) + texts(d.modelspace()); alltext[no] = t
    ok &= any("KDX-2026-КЖ" in s for s in t) and any(s == str(no) for s in t) and any(s == str(len(SHEETS)) for s in t)
    vps = [v for v in lay.query("VIEWPORT") if v.dxf.get("status", 0) > 1 or v.dxf.id > 1]
    nd = len(d.modelspace().query("DIMENSION"))
    if no in DRAW:
        ok &= len(vps) >= 1 and nd >= 3
    pdf = f[:-4] + ".pdf"
    ok &= os.path.exists(pdf) and len(PdfReader(pdf).pages) == 1
    add(f"sheet {no}: R2018, mm, frame, title block, viewports, PDF (DIMENSION: {nd})", ok)
    bad = [s for s in t if re.search(r"(СНиП|КМК|ШНК|ГОСТ|СП)\s*[\d]", s)]
    add(f"sheet {no}: no norm / clause numbers in texts", not bad, "; ".join(bad[:3]))
    lay_ok = all(e.dxf.layer in d.layers for e in d.modelspace())
    add(f"sheet {no}: all entities on declared layers", lay_ok)

comb = os.path.join(OUT, "KJ_combined.pdf")
add("combined PDF has all sheets", os.path.exists(comb) and len(PdfReader(comb).pages) == len(SHEETS))

# every sheet that states results carries the preliminary-estimate mark
for no in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
    add(f"sheet {no}: 'предварительная оценка' mark present", any(k in " ".join(alltext.get(no, [])) for k in ("Предварительная оценка", "ПРЕДВАРИТЕЛЬНАЯ ОЦЕНКА")))
add("sheet 1: geology note present", any("геологи" in s for s in alltext[1]))

# foundation plans: footing width dimensions equal the model
fs = K.footing_table()
for no, b in ((3, "G"), (4, "H")):
    dv = [round(e.get_measurement()) for e in docs[no].modelspace().query("DIMENSION")]
    need = sorted({f["bw"] for f in fs if f["b"] == b})
    add(f"sheet {no}: footing widths {need} dimensioned", all(w in dv for w in need), str(sorted(set(dv))[:12]))
    marks = {f["mark"] for f in fs if f["b"] == b}
    add(f"sheet {no}: footing marks {sorted(marks)} on the plan and in the table", all(sum(m == s for s in alltext[no]) >= 2 for m in marks))
    xs = [c for _, c in M.AXES[b]["x"]]; ys = [c for _, c in M.AXES[b]["y"]]
    spans = [q - p for p, q in zip(xs[:-1], xs[1:])] + [q - p for p, q in zip(ys[:-1], ys[1:])]
    add(f"sheet {no}: axis spans dimensioned", all(round(s) in dv for s in spans))
for f in fs:
    q = K.footing_rect(f)
    add(f"footing {f['b']}-{f['name']} inside the plot 0..30000 x 0..20000", q[0] >= 0 and q[1] >= 0 and q[2] <= 30000 and q[3] <= 20000, str(q))
    s = K.stem_rect(f); w = (f["c"] - 190, f["c"] + 190)
    i = 0 if f["ori"] == "v" else 1
    add(f"footing {f['b']}-{f['name']}: wall 380 sits on the 400 stem, stem on the footing", s[i] <= w[0] + 1e-6 and w[1] <= s[i + 2] + 1e-6 and q[i] <= s[i] and s[i + 2] <= q[i + 2])

# slabs: counts on drawings equal the model, slabs do not overlap and stay between the walls
from shapely.geometry import box
for no, b in ((6, "G"), (7, "H")):
    sl, mono = K.slabs(b)
    n_txt = sum(1 for s in docs[no].modelspace().query("TEXT") if s.dxf.text.startswith("ПК "))
    add(f"sheet {no}: {len(sl)} slab marks drawn", n_txt == len(sl), str(n_txt))
    boxes = [box(*s["r"]) for s in sl]
    ov = sum(boxes[i].intersection(boxes[j]).area for i in range(len(boxes)) for j in range(i))
    add(f"{b}: slabs do not overlap", ov < 1)
    r = M.BLOCKS[b]["r"]
    add(f"{b}: slabs inside the building outline", all(s["r"][0] >= r[0] and s["r"][1] >= r[1] and s["r"][2] <= r[2] and s["r"][3] <= r[3] for s in sl))
    inner = box(r[0] + 380, r[1] + 380, r[2] - 380, r[3] - 380)
    walls = [box(*w["r"]) for w in M.W if w["b"] == b and w["kind"] in ("bearing", "self")]
    from shapely.ops import unary_union
    room = inner.difference(unary_union(walls))
    cov = unary_union(boxes + [box(*m) for m in mono])
    add(f"{b}: slabs + monolithic strips cover all rooms", room.difference(cov.buffer(25)).area < 1e4, f"uncovered {room.difference(cov.buffer(25)).area / 1e6:.3f} m2")
    add(f"{b}: slab bearing >= 120 mm", min(s["bear"] for s in sl) >= 120)

# lintels: every opening in a 380 wall has a lintel; marks present on sheet 8 and in the schedule of sheet 9
ls = K.lintels()
n_op = sum(1 for o in M.O if any(w["kind"] in ("bearing", "self") and w["b"] == o["b"] and
           ((o["ori"] == "v" and w["r"][0] == o["c0"]) or (o["ori"] == "h" and w["r"][1] == o["c0"])) for w in M.W))
add("every opening in a 380 wall has a lintel", len(ls) == n_op, f"{len(ls)} / {n_op}")
n8 = sum(1 for s in alltext[8] if re.fullmatch(r"П[МП]-\d+с?", s))
add("sheet 8: lintel marks drawn", n8 == len(ls), f"{n8} / {len(ls)}")
add("sheet 9: all lintel marks in the schedule", all(l["mark"] in alltext[9] for l in ls))
add("sheet 8: cores drawn", len(docs[8].modelspace().query('LWPOLYLINE[layer=="KJ_CORE"]')) == len(K.cores("G")) + len(K.cores("H")))

# JSON
cj = json.load(open(os.path.join(OUT, "checks.json"), encoding="utf-8"))
add("checks.json: no failed checks", cj["failed"] == 0, f"{cj['ok']} / {cj['total']}")
low = [c["name"] for c in cj["checks"] if c["reserve"] is not None and c["reserve"] < 0.03 and not c.get("dev")]
add("checks.json: every numeric check has >= 3 % reserve", not low, "; ".join(low[:3]))
cal = json.load(open(os.path.join(OUT, "calc.json"), encoding="utf-8"))
add("calc.json: footings equal the model", [f["bw"] for f in cal["footings"]] == [f["bw"] for f in fs])
add("sheet 13: all checks listed", sum(1 for s in alltext[13] if s in ("вып.", "НЕТ", "расчёт")) == cj["total"])
add("checks needing calculation are listed", cj["needs_calculation"] == sum(1 for s in alltext[13] if s == "расчёт"), str(cj["needs_calculation"]))
add("sheet 2: all strips listed", all(sum(1 for s in alltext[2] if s == f["mark"]) >= 1 for f in fs))

bad = [r for r in rep if not r[1]]
with open(os.path.join(OUT, "normcontrol_report.txt"), "w", encoding="utf-8") as fh:
    for n, ok, info in rep:
        ln = ("OK   " if ok else "FAIL ") + n + (f" — {info}" if info and not ok else "")
        fh.write(ln + "\n")
        if not ok: print(ln)
    fh.write("RESULT: " + ("CLEAN" if not bad else f"DEFECTS ({len(bad)})") + "\n")
print(len(rep), "checks; RESULT:", "CLEAN" if not bad else f"DEFECTS ({len(bad)})")
