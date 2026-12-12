# -*- coding: utf-8 -*-
"""Нормоконтроль (automatic part): reread the generated DXF files and compare with the model / checks JSON."""
import os, json, glob, re
import ezdxf
import model as M
from ar_common import OUT, SHEETS

rep = []
J = json.load(open(os.path.join(OUT, "checks.json"), encoding="utf-8"))


def texts(doc, space):
    out = []
    for e in space:
        if e.dxftype() == "TEXT":
            out.append(e.dxf.text)
        elif e.dxftype() == "MTEXT":
            out.append(e.plain_text())
    return out


def dims(doc):
    v = []
    for e in doc.modelspace().query("DIMENSION"):
        try:
            v.append(round(e.get_measurement()))
        except Exception:
            pass
    return v


files = sorted(glob.glob(os.path.join(OUT, "AR-*.dxf")))
rep.append(("sheet files", len(files) == len(SHEETS), f"{len(files)} DXF / {len(SHEETS)} sheets"))
docs = {}
for f in files:
    no = int(os.path.basename(f)[3:5])
    d = ezdxf.readfile(f)
    docs[no] = d
    lay = [l for l in d.layouts if l.name.startswith("АР-")]
    ok = d.dxfversion == "AC1032" and len(lay) == 1
    ok = ok and all(os.path.exists(f.replace(".dxf", ".pdf")) for _ in [0])
    need = {"AR_AXES", "AR_WALLS_BEARING", "AR_PARTITIONS", "AR_COLUMNS", "AR_OPENINGS", "AR_STAIRS", "AR_FURNITURE", "AR_SANITARY", "AR_DIMENSIONS", "AR_TEXT", "AR_HATCH", "AR_SITE"}
    ok = ok and need <= {l.dxf.name for l in d.layers}
    if not ok:
        rep.append((f"sheet {no} structure", False, "version/layout/layers/pdf"))
    tt = texts(d, lay[0])
    if f"{no}" not in tt or str(len(SHEETS)) not in tt:
        rep.append((f"sheet {no} title block numbers", False, ""))
rep.append(("all sheets: R2018, one A3 layout, layers, PDF, sheet numbers", not any(not r[1] for r in rep), ""))

# plans: areas and key dimensions reread from DXF
for no, blocks, fl in ((4, ("S", "G"), 1), (13, ("S", "G"), 2), (8, ("H",), 1), (25, ("H",), 2)):
    d = docs[no]
    tt = texts(d, d.modelspace())
    dv = dims(d)
    miss = [r["num"] for r in M.rooms(blocks, fl) if f"{r['area']:.2f}".replace(".", ",") not in tt and min(r["rects"][0][2] - r["rects"][0][0], r["rects"][0][3] - r["rects"][0][1]) >= 1300]
    nums = [r["num"] for r in M.rooms(blocks, fl) if str(r["num"]) not in tt]
    rep.append((f"sheet {no}: room numbers on plan", not nums, f"missing {nums}"))
    rep.append((f"sheet {no}: room areas on plan = model", not miss, f"missing {miss}"))
    exp = []
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        exp += [r[2] - r[0], r[3] - r[1]]
        ax = [x for _, x in M.AXES[b]["x"]]; ay = [y for _, y in M.AXES[b]["y"]]
        exp += [b_ - a for a, b_ in zip(ax, ax[1:])] + [b_ - a for a, b_ in zip(ay, ay[1:])]
    for o in M.O:
        if o["b"] in blocks and fl in o["floors"] and o["ext"]:
            exp.append(o["w"])
    missd = sorted(set(v for v in exp if round(v) not in dv))
    rep.append((f"sheet {no}: overall, axis and external opening dimensions present (DIMENSION entities: {len(dv)})", not missd, f"missing {missd}"))
    marks = sorted(set(o["mark"] for o in M.O if o["b"] in blocks and fl in o["floors"] and o["typ"] != "arch") - set(tt))
    rep.append((f"sheet {no}: opening marks on plan", not marks, f"missing {marks}"))

# экспликация sheet 19 vs model vs JSON
d = docs[19]; tt = texts(d, [l for l in d.layouts if l.name.startswith("АР-")][0])
bad = [r["num"] for r in M.R if f"{r['area']:.2f}".replace(".", ",") not in tt]
rep.append(("sheet 19: all room areas = model", not bad, f"{bad}"))
badj = [r["num"] for r, j in zip(M.R, J["rooms"]) if abs(r["area"] - j["area"]) > 1e-9]
rep.append(("checks.json rooms = model", not badj, f"{badj}"))
# openings sheet 20
d = docs[20]; tt = texts(d, [l for l in d.layouts if l.name.startswith("АР-")][0])
bad = [o["mark"] for o in J["openings"] if o["mark"] not in tt or not any(t.startswith(f"{o['w']}×") for t in tt)]
rep.append(("sheet 20: every opening mark and size listed", not bad, f"{bad}"))
# sections: level marks
for no, st in ((12, 1), (18, 2)):
    tt = texts(docs[no], docs[no].modelspace())
    need = ["0,000", "+3,100"] if st == 1 else ["0,000", "+3,450", "+6,550"]
    miss = [n for n in need if n not in tt]
    rep.append((f"sheet {no}: level marks {need}", not miss, f"missing {miss}"))
dv = dims(docs[18])
rep.append(("sheet 18: clear height 3100 dimensioned", 3100 in dv, ""))
# revision 2: capacities and approvals on sheet 2, zoning on sheet 3, piers recomputed from the plan DXF data
d = docs[2]; tt = " | ".join(texts(d, [l for l in d.layouts if l.name.startswith("АР-")][0]))
cp = M.capacities()
need = ["C1", "C2", "C3", "Kelishuv talab qiladigan yechimlar"] + [f"{cp['stage2'][k]['places']} ({cp['stage2'][k]['g1']}+{cp['stage2'][k]['g2']})" for k in ("C1", "C2", "C3")]
miss = [n for n in need if n not in tt]
rep.append(("sheet 2: capacities C1/C2/C3 by stage and approvals table present and equal to model", not miss, f"missing {miss}"))
jc = J["capacity"]
rep.append(("checks.json capacities = model", all(jc[s_][k]["places"] == cp[s_][k]["places"] for s_ in ("stage1", "stage2") for k in ("C1", "C2", "C3")), ""))
tt = texts(docs[24], docs[24].modelspace())
rep.append(("sheet 24: escape stair width 1100 (1,0 m clear) and run 6000 dimensioned", {1100, 6000} <= set(dims(docs[24])), ""))
tt = texts(docs[26], docs[26].modelspace())
rep.append(("sheet 26: house stage-2 level marks", all(n in tt for n in ["0,000", "+3,100"]), ""))
# checks
rep.append((f"checks.json: {len(J['checks'])} checks, all pass with >= 3 % reserve (or exact/count type)", J["all_ok"], ""))
low = [c["requirement"] for c in J["checks"] if 0 < c["reserve_pct"] < 3.0]
rep.append(("no numeric check with reserve between 0 and 3 %", not low, f"{low}"))
ok = all(r[1] for r in rep)
with open(os.path.join(OUT, "normcontrol_report.txt"), "w", encoding="utf-8") as f:
    for name, good, note in rep:
        s = f"{'OK  ' if good else 'FAIL'} {name}" + (f" — {note}" if (note and not good) else "")
        print(s); f.write(s + "\n")
    f.write("RESULT: " + ("CLEAN" if ok else "DEFECTS") + "\n")
print("RESULT:", "CLEAN" if ok else "DEFECTS")
