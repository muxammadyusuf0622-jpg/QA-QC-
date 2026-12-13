# -*- coding: utf-8 -*-
"""Main: generates the complete АР set, revision 3 (DXF + PDF per sheet, combined PDF, checks JSON)."""
import glob
from ar_common import *
import ar_s1, ar_s2, ar_s3, ar_s4, ar_s5, ar_s6


def main():
    for f in glob.glob(os.path.join(OUT, "AR-*")) + glob.glob(os.path.join(OUT, "AR_combined.pdf")):
        os.remove(f)
    errs = M.room_closure_check() + [str(c) for c in FU.clash_check()]
    assert not errs, errs
    o = site()
    jobs = {1: lambda: ar_s1.s01(o), 2: lambda: ar_s1.s02(o), 3: lambda: ar_s1.s03(o),
            4: lambda: ar_s2.plan(4, o), 5: lambda: ar_s2.furn(5, o), 6: lambda: ar_s2.floors(6, o),
            7: lambda: ar_s4.roof(7, o), 8: lambda: ar_s3.s08(o), 9: lambda: ar_s3.s09(o), 10: lambda: ar_s3.s10(o),
            11: lambda: ar_s4.facades(11, "G", o), 12: lambda: ar_s4.facades(12, "H", o), 13: lambda: ar_s4.sections(13, o),
            14: lambda: ar_s5.s14(o), 15: lambda: ar_s5.s15(o), 16: lambda: ar_s5.s16(o),
            17: lambda: ar_s6.s17(o), 18: lambda: ar_s6.s18(o)}
    pdfs = []
    for no in range(1, N + 1):
        pdfs.append(finish(jobs[no](), no) + ".pdf")
    merge_pdfs(pdfs, os.path.join(OUT, "AR_combined.pdf"))
    C = all_checks(o)
    for c in C:
        c["status"] = "ok" if c["ok"] else ("needs_approval" if c.get("dev") else "FAIL")
    cp = M.capacities()
    data = dict(project="Жилой дом и ДОУ (ДХШ), Китабский р-н; по схеме заказчика «2-variant (0,1 m)»", revision=3, reserve_rule_pct=3.0,
                capacity=dict(definitions=dict(C1="все наружные нормы на участке (игровые 4,5/5,5 м² на ребёнка каждой группе + физкультурная 3,0 м² на место)",
                                               C2="игровая площадка посменно, физкультурная 3,0 м² на место на участке",
                                               C3="игровая площадка посменно, без отдельной физкультурной площадки"),
                              approvals=M.APPROVAL, places_by_rooms=sum(cp["room_cap"]), **cp),
                tep=tep(o), site=o["res"],
                rooms=[dict(num=r["num"], block=r["b"], name=r["name"], area=r["area"], h=r["h"]) for r in M.R],
                openings=[dict(mark=k, w=g["o"]["w"], h=g["o"]["h"], sill=g["o"]["sill"], n=g["n1"]) for k, g in ar_s5.opening_groups()],
                checks=C, all_ok=all(c["ok"] for c in C), failed=[c["requirement"] for c in C if c["status"] == "FAIL"],
                needs_approval=[c["requirement"] for c in C if c["status"] == "needs_approval"],
                note="Оценки пожарной безопасности, эвакуации и сейсмостойкости — предварительные, требуют проверки ответственным инженером.")
    json.dump(data, open(os.path.join(OUT, "checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("checks:", len(C), "ok:", sum(c["ok"] for c in C), "needs approval:", len(data["needs_approval"]), "FAIL:", len(data["failed"]))


if __name__ == "__main__":
    main()
