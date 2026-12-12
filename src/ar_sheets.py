# -*- coding: utf-8 -*-
"""Main: generates the complete АР set (DXF + PDF per sheet, combined PDF, checks JSON)."""
import glob
from ar_common import *
import ar_s1, ar_s2, ar_s3, ar_s4, ar_s5, ar_s6


def main():
    for f in glob.glob(os.path.join(OUT, "AR-*")):
        os.remove(f)
    errs = M.room_closure_check() + [str(c) for c in FU.clash_check()]
    assert not errs, errs
    o = site()
    jobs = {1: lambda: ar_s1.s01(o), 2: lambda: ar_s1.s02(o), 3: lambda: ar_s1.s03(o),
            4: lambda: ar_s2.plan(4, 1, 1, o), 5: lambda: ar_s2.furn(5, 1, 1, o), 6: lambda: ar_s2.floors(6, 1, 1, o),
            7: lambda: ar_s4.roof(7, 1, o), 8: lambda: ar_s3.s08(o), 9: lambda: ar_s3.s09(o), 10: lambda: ar_s3.s10(o),
            11: lambda: ar_s4.facades(11, 1, o), 12: lambda: ar_s4.sections(12, 1, o),
            13: lambda: ar_s2.plan(13, 2, 2, o), 14: lambda: ar_s2.furn(14, 2, 2, o), 15: lambda: ar_s2.floors(15, 2, 2, o),
            16: lambda: ar_s4.roof(16, 2, o), 17: lambda: ar_s4.facades(17, 2, o), 18: lambda: ar_s4.sections(18, 2, o),
            19: lambda: ar_s5.s19(o), 20: lambda: ar_s5.s20(o), 21: lambda: ar_s5.s21(o),
            22: lambda: ar_s6.s22(o), 23: lambda: ar_s6.s23(o), 24: lambda: ar_s6.s24(o),
            25: lambda: ar_s3.s25(o), 26: lambda: ar_s3.s26(o)}
    pdfs = []
    for no in range(1, N + 1):
        pdfs.append(finish(jobs[no](), no) + ".pdf")
    merge_pdfs(pdfs, os.path.join(OUT, "AR_combined.pdf"))
    C = all_checks(o)
    data = dict(project="Жилой дом и ДОУ (ДХШ), Китабский р-н; вариант 8", reserve_rule_pct=3.0,
                revision=2,
                capacity=dict(definitions=dict(C1="все наружные нормы на участке (игровые 4,5/5,5 м² на ребёнка каждой группе + физкультурная 3,0 м² на место)",
                                               C2="игровая площадка посменно, физкультурная 3,0 м² на место на участке",
                                               C3="игровая площадка посменно, без отдельной физкультурной площадки"),
                              approvals=M.APPROVAL, places_by_rooms=dict(stage1=25, stage2=50), **M.capacities()),
                tep=tep(o), site=dict(balance=o["res"]["balance"], balance_sum=o["res"]["balance_sum"], sun_hours=o["res"]["sun_hours"],
                                      distances=o["res"]["distances"]),
                rooms=[dict(num=r["num"], block=r["b"], floor=r["fl"], name=r["name"], area=r["area"], h=r["h"]) for r in M.R],
                openings=[dict(mark=k, w=g["o"]["w"], h=g["o"]["h"], sill=g["o"]["sill"], n1=g["n1"], n2=g["n2"]) for k, g in ar_s5.opening_groups()],
                checks=C, all_ok=all(c["ok"] for c in C),
                note="Оценки пожарной безопасности, эвакуации и сейсмостойкости — предварительные, требуют проверки ответственным инженером.")
    json.dump(data, open(os.path.join(OUT, "checks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("checks:", len(C), "all ok:", data["all_ok"])


if __name__ == "__main__":
    main()
