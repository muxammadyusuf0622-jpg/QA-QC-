# -*- coding: utf-8 -*-
"""Pack deliverables (revision 3): AR + KJ, sources, checks JSON -> out/KDX-2026_AR_KJ_package.zip"""
import os, zipfile, glob
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
dst = os.path.join(ROOT, "out", "KDX-2026_AR_KJ_package.zip")
n = 0
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in ("AR", "KJ"):
        for f in sorted(glob.glob(os.path.join(ROOT, "out", folder, "*"))):
            if f.endswith((".dxf", ".pdf", ".json", ".txt")):
                z.write(f, f"{folder}/{os.path.basename(f)}"); n += 1
    for f in sorted(glob.glob(os.path.join(ROOT, "src", "*.py"))):
        z.write(f, f"src/{os.path.basename(f)}"); n += 1
    z.write(os.path.join(ROOT, "out", "AR", "checks.json"), "checks/AR_checks.json")
    z.write(os.path.join(ROOT, "out", "KJ", "checks.json"), "checks/KJ_checks.json"); z.write(os.path.join(ROOT, "out", "KJ", "calc.json"), "checks/KJ_calc.json")
print(n + 3, "files ->", dst, round(os.path.getsize(dst) / 1e6, 2), "MB")
