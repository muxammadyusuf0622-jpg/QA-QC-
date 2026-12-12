# -*- coding: utf-8 -*-
"""Solar geometry and shadow / sun-hour analysis in site coordinates.
Site frame: X = depth from the street into the plot (azimuth 230 deg), Y = from NW boundary to SE boundary (azimuth 140 deg)."""
import math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

LAT = 39.0 + 4 / 60 + 56.7 / 3600   # 39.0824 N
AZ_X, AZ_Y = 230.0, 140.0           # compass azimuth of +X and +Y
DECL = {"22.03": 0.0, "22.06": 23.44}


def sun_pos(decl_deg, solar_hour):
    """returns (altitude deg, azimuth deg from north clockwise)."""
    la, de = math.radians(LAT), math.radians(decl_deg)
    H = math.radians(15.0 * (solar_hour - 12.0))
    sin_alt = math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(H)
    alt = math.asin(sin_alt)
    az = math.atan2(-math.cos(de) * math.sin(H),
                    math.sin(de) * math.cos(la) - math.cos(de) * math.sin(la) * math.cos(H))
    return math.degrees(alt), (math.degrees(az)) % 360.0


def az_to_xy(az):
    return (math.cos(math.radians(az - AZ_X)), math.cos(math.radians(az - AZ_Y)))


def shadow(rect, h, alt, az):
    """rect=(x0,y0,x1,y1) m, h m -> shadow polygon on ground."""
    x0, y0, x1, y1 = rect
    b = box(x0, y0, x1, y1)
    L = h / math.tan(math.radians(alt))
    sx, sy = az_to_xy(az)
    return b.union(affinity.translate(b, -sx * L, -sy * L)).convex_hull


def sun_hours(target, buildings, date, alt_min=10.0, step=0.25):
    """Area-weighted mean hours of direct sun on polygon `target` (shading by own buildings only).
    buildings: list of (rect, height). Returns (mean_hours, possible_hours)."""
    decl = DECL[date]
    tot = poss = 0.0
    t = 4.0
    A = target.area
    while t <= 20.0:
        alt, az = sun_pos(decl, t)
        if alt >= alt_min:
            sh = unary_union([shadow(r, h, alt, az) for r, h in buildings]) if buildings else Polygon()
            lit = 1.0 - target.intersection(sh).area / A
            tot += lit * step
            poss += step
        t += step
    return tot, poss


if __name__ == "__main__":
    for d in DECL:
        for hr in (6, 9, 12, 15, 18):
            print(d, hr, [round(v, 1) for v in sun_pos(DECL[d], hr)])
