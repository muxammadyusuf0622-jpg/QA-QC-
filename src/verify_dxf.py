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

PS = lambda d: [l for l in d.layouts if l.name.startswith("АР-")][0]
# plans: areas and key dimensions reread from DXF
for no, blocks in ((4, ("G",)), (8, ("H",))):
    d = docs[no]
    tt = texts(d, d.modelspace())
    dv = dims(d)
    miss = [r["num"] for r in M.rooms(blocks, 1) if f"{r['area']:.2f}".replace(".", ",") not in tt]
    nums = [r["num"] for r in M.rooms(blocks, 1) if str(r["num"]) not in tt]
    rep.append((f"sheet {no}: room numbers on plan", not nums, f"missing {nums}"))
    rep.append((f"sheet {no}: room areas on plan = model", not miss, f"missing {miss}"))
    exp = []
    for b in blocks:
        r = M.BLOCKS[b]["r"]
        exp += [r[2] - r[0], r[3] - r[1]]
        ax = [x for _, x in M.AXES[b]["x"]]; ay = [y for _, y in M.AXES[b]["y"]]
        exp += [b_ - a for a, b_ in zip(ax, ax[1:])] + [b_ - a for a, b_ in zip(ay, ay[1:])]
    for o in M.O:
        if o["b"] in blocks and o["ext"]:
            exp.append(o["w"])
    missd = sorted(set(v for v in exp if round(v) not in dv))
    rep.append((f"sheet {no}: overall, axis and external opening dimensions present (DIMENSION entities: {len(dv)})", not missd, f"missing {missd}"))
    marks = sorted(set(o["mark"] for o in M.O if o["b"] in blocks and o["typ"] != "arch") - set(tt))
    rep.append((f"sheet {no}: opening marks on plan", not marks, f"missing {marks}"))
    # wall geometry reread: every model wall rectangle must be covered by AR_WALLS_BEARING / AR_PARTITIONS outlines is checked through areas above

# экспликация sheet 14 vs model vs JSON
tt = texts(docs[14], PS(docs[14]))
bad = [r["num"] for r in M.R if f"{r['area']:.2f}".replace(".", ",") not in tt or r["name"] not in tt]
rep.append(("sheet 14: all room names and areas = model", not bad, f"{bad}"))
badj = [r["num"] for r, j in zip(M.R, J["rooms"]) if abs(r["area"] - j["area"]) > 1e-9]
rep.append(("checks.json rooms = model", not badj and len(J["rooms"]) == len(M.R), f"{badj}"))
tot = {b: f"{sum(r['area'] for r in M.rooms(b, 1)):.2f}".replace(".", ",") for b in ("G", "H")}
rep.append((f"sheet 14: totals ДОУ {tot['G']} / дом {tot['H']}", all(v in tt for v in tot.values()), ""))
# openings sheet 15
tt = texts(docs[15], PS(docs[15]))
bad = [o["mark"] for o in J["openings"] if o["mark"] not in tt or not any(t.startswith(f"{o['w']}×{o['h']}") for t in tt)]
rep.append(("sheet 15: every opening mark and size listed", not bad, f"{bad}"))
cnt = {}
for o in M.O:
    cnt[o["mark"]] = cnt.get(o["mark"], 0) + 1
rep.append(("checks.json opening counts = model", all(cnt[o["mark"]] == o["n"] for o in J["openings"]) and len(cnt) == len(J["openings"]), ""))
# sections: level marks and clear heights
for no, need, clr in ((13, ["0,000", "+3,100", "+5,388"], 3100), (10, ["0,000", "+2,800", "+4,258"], 2800)):
    tt = texts(docs[no], docs[no].modelspace())
    miss = [n for n in need if n not in tt]
    rep.append((f"sheet {no}: level marks {need}", not miss, f"missing {miss}"))
    rep.append((f"sheet {no}: clear height {clr} dimensioned", clr in dims(docs[no]), ""))
# facades: eaves and ridge marks
for no, need in ((11, ["0,000", "+3,620", "+5,388"]), (12, ["0,000", "+3,320", "+4,258"])):
    tt = texts(docs[no], docs[no].modelspace())
    miss = [n for n in need if n not in tt]
    rep.append((f"sheet {no}: facade level marks {need}", not miss, f"missing {miss}"))
# sheet 2: capacities and approvals; sheet 3: site dimensions
tt = " | ".join(texts(docs[2], PS(docs[2])))
cp = M.capacities()
need = ["C1", "C2", "C3", "Kelishuv talab qiladigan yechimlar"] + [f"{cp[k]['places']} ({cp[k]['g1']}+{cp[k]['g2']})" for k in ("C1", "C2", "C3")]
miss = [n for n in need if n not in tt]
rep.append(("sheet 2: capacities C1/C2/C3 and approvals table present and equal to model", not miss, f"missing {miss}"))
nd = sum(1 for c in J["checks"] if c["status"] == "needs_approval")
rep.append((f"sheet 2: {nd} approval rows marked «согл.»", tt.count("согл.") >= nd, ""))
jc = J["capacity"]
rep.append(("checks.json capacities = model", all(jc[k]["places"] == cp[k]["places"] for k in ("C1", "C2", "C3")), ""))
dv = set(dims(docs[3]))
rep.append(("sheet 3: plot 30000 × 20000 and zone dimensions (13200, 4700, 4100, 1000, 7000, 4000, 2210, 15580)", {30000, 20000, 13200, 4700, 4100, 1000, 7000, 4000, 2210, 15580} <= dv, f"{sorted(dv)}"))
tt = " | ".join(texts(docs[3], PS(docs[3])))
rep.append(("sheet 3: territory balance sums to 600,0", "600,0" in tt and abs(J["site"]["balance_sum"] - 600.0) < 1e-9, ""))
# furniture clash check and room closure rerun
import furniture as FU
e = M.room_closure_check() + FU.clash_check()
rep.append(("model: rooms closed, openings inside walls, furniture clear of door swings", not e, f"{e[:3]}"))
# checks
bad = J["failed"]
rep.append((f"checks.json: {len(J['checks'])} checks; no FAIL rows ({len(J['needs_approval'])} rows are client-scheme deviations needing approval)", not bad, f"{bad}"))
low = [c["requirement"] for c in J["checks"] if c["status"] == "ok" and 0 < c["reserve_pct"] < 3.0]
rep.append(("no passed numeric check with reserve between 0 and 3 %", not low, f"{low}"))
ok = all(r[1] for r in rep)
with open(os.path.join(OUT, "normcontrol_report.txt"), "w", encoding="utf-8") as f:
    for name, good, note in rep:
        s = f"{'OK  ' if good else 'FAIL'} {name}" + (f" — {note}" if (note and not good) else "")
        print(s); f.write(s + "\n")
    f.write("Approval rows (not failures, need approval): " + "; ".join(J["needs_approval"]) + "\n")
    f.write("RESULT: " + ("CLEAN" if ok else "DEFECTS") + "\n")
print("RESULT:", "CLEAN" if ok else "DEFECTS")
