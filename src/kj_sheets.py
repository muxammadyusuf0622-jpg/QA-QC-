# -*- coding: utf-8 -*-
"""Generate the whole КЖ set: 13 sheets (DXF + PDF + PNG), combined PDF, calc.json, checks.json."""
import os
from kj_common import OUT, SHEETS, finish, merge_pdfs
import kj_s1, kj_s2, kj_s3

FN = {1: kj_s1.s01, 2: kj_s1.s02, 3: kj_s1.s03, 4: kj_s1.s04, 5: kj_s1.s05, 6: kj_s2.s06, 7: kj_s2.s07, 8: kj_s2.s08, 9: kj_s2.s09,
      10: kj_s3.s10, 11: kj_s3.s11, 12: kj_s3.s12, 13: kj_s3.s13}

if __name__ == "__main__":
    bases = [finish(FN[n](), n) for n, *_ in SHEETS]
    merge_pdfs([b + ".pdf" for b in bases], os.path.join(OUT, "KJ_combined.pdf"))
    kj_s3.write_json()
    import kj_model as K
    cs = K.checks()
    print("checks:", len(cs), "ok:", sum(c["ok"] and not c.get("dev") for c in cs), "needs calculation:", sum(bool(c.get("dev")) for c in cs), "FAIL:", sum(not c["ok"] for c in cs))
