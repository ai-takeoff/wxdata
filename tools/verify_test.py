"""Check pipeline output (from make_test_data.py input) against the analytic fields."""
import gzip
import json
import sys

import numpy as np

sys.path.insert(0, ".")
from pipeline.process import dequantize, decode_map  # noqa: E402

data = sys.argv[1]
run = sys.argv[2]
KT = 1.943844
STD850 = round(44330.8 * (1 - (850 / 1013.25) ** 0.190263))
ok = True


def _fast_decode(d):
    # vectorised inverse of the gradient predictor: 2-D cumulative sum mod 256
    return (np.cumsum(np.cumsum(d.astype(np.int64), axis=0), axis=1) % 256).astype(np.uint8)


def check(name, got, exp, tol, mask=None):
    global ok
    m = np.isfinite(got) & np.isfinite(exp)
    if mask is not None:
        m &= mask
    if m.sum() == 0:
        print(f"  FAIL {name}: no valid points"); ok = False; return
    err = np.abs(got[m] - exp[m])
    status = "ok  " if np.percentile(err, 99) <= tol else "FAIL"
    if status == "FAIL":
        ok = False
    print(f"  {status} {name}: p99 err {np.percentile(err, 99):.3f} max {err.max():.3f} (tol {tol}) n={m.sum()}")


for model in ("rrfs", "gfs", "rap", "ecmwf"):
    ec_ = model == "ecmwf"
    meta = json.load(open(f"{data}/{model}/{run}/meta.json"))
    g = meta["map_grid"]
    lats = np.arange(g["lat0"], g["lat1"] + 1e-9, g["res"])[::-1]   # PNG row 0 = north
    lons = np.arange(g["lon0"], g["lon1"] + 1e-9, g["res"])
    LON, LAT = np.meshgrid(lons, lats)
    F = meta["fields"]
    need = ("t2m", "td2m", "u10", "mslp", "apcp", "hgt_500", "u_500", "hgtsfc", "cape") + (() if ec_ else ("ceil", "vis", "refc", "frzl"))
    missing = [f for f in need if f not in meta["present"]]
    if missing:
        ok = False
        print(f"  FAIL {model} is missing fields: {missing}")
    print(f"{model}: available {meta['available']} ceil_ref={meta['ceil_ref']} present={len(meta['present'])} fields")

    def load(f, h):
        raw = gzip.open(f"{data}/{model}/{run}/maps/f{h:03d}/{f}.bin.gz").read()
        d = np.frombuffer(raw, np.uint8).reshape(len(lats), len(lons))
        q = decode_map(d) if f == "t2m" else _fast_decode(d)
        return dequantize(q, F[f])

    h = 9
    check("t2m", load("t2m", h), 288 - 0.8 * (LAT - 35) - 273.15, 0.5)
    check("u_500", load("u_500", h), 30 * np.cos(np.radians(3 * (LAT - 40))) * KT, 2.5)
    check("v_500", load("v_500", h), 10 * np.sin(np.radians(2 * (LON + 95))) * KT, 2.5)
    check("u10", load("u10", h), 0.3 * 30 * np.cos(np.radians(3 * (LAT - 40))) * KT, 1.5)
    check("mslp", load("mslp", h), (101325 + 1500 * np.sin(np.radians(LON * 3))) / 100, 1.5)
    if not ec_: check("ceil(lat>41)", load("ceil", h), np.full_like(LAT, 800 * 3.28084), 200, LAT > 41)
    if not ec_: check("ceil none(lat<39)", load("ceil", h), np.full_like(LAT, 20000.0), 1, LAT < 39)
    away = np.abs(LON + 90) > 1
    check("apcp f009", load("apcp", h), np.where(LON > -90, 9.0, 0.0), 0.6, away)
    check("apcp f006", load("apcp", 6), np.where(LON > -90, 6.0, 0.0), 0.6, away)
    if not ec_: check("vis", load("vis", h), np.where(LAT > 45, 3000 / 1609.344, 10.0), 0.3, np.abs(LAT - 45) > 1)

    # point tile: nearest point to Morristown NJ (40.80, -74.42) at f009
    pg = meta["point_grid"]
    iy = round((40.80 - pg["lat0"]) / pg["res"]); ix = round((-74.42 - pg["lon0"]) / pg["res"])
    ty, tx, T = iy // pg["tile"], ix // pg["tile"], pg["tile"]
    hi = meta["hours"].index(9)
    lat_p, lon_p = pg["lat0"] + iy * pg["res"], pg["lon0"] + ix * pg["res"]
    # precise 16-bit point data (see encode16 in pipeline/process.py)
    P = meta["point16"]; nh, n16 = len(meta["hours"]), len(P["fields"])
    b = np.frombuffer(gzip.open(f"{data}/{model}/{run}/points/{ty}_{tx}.p16.gz").read(), np.uint8)
    N = nh * n16 * T * T
    z = (b[:N].astype(np.int64) | (b[N:].astype(np.int64) << 8))
    d = (z >> 1) ^ -(z & 1)
    q = np.cumsum(d.reshape(nh, n16, T, T), axis=0)
    q = ((q + 32768) % 65536) - 32768

    def p16(name):
        v = q[hi, P["fields"].index(name), iy % T, ix % T]
        return np.nan if v == P["missing"] else v / P["scale"][name]
    for name, exp, tol in (("t2m", 288 - 0.8 * (lat_p - 35) - 273.15, 0.06),
                           ("u_500", 30 * np.cos(np.radians(3 * (lat_p - 40))) * KT, 0.12),
                           ("v_500", 10 * np.sin(np.radians(2 * (lon_p + 95))) * KT, 0.12),
                           ("t_850", 288 - 6.5 * STD850 / 1000 - 273.15, 0.06)):
        v = p16(name)
        good = abs(v - exp) <= tol
        ok &= good
        print(f"  {'ok  ' if good else 'FAIL'} precise {name} at {lat_p},{lon_p}: {v:.2f} vs {exp:.2f} (tol {tol})")

# terrain height at a mountain point (40N 110W: 2500 m in the test data); ECMWF derives it from pressure
for model in ("rrfs", "gfs", "rap", "ecmwf"):
    meta = json.load(open(f"{data}/{model}/{run}/meta.json"))
    pg, T = meta["point_grid"], meta["point_grid"]["tile"]
    iy = round((40.0 - pg["lat0"]) / pg["res"]); ix = round((-110.0 - pg["lon0"]) / pg["res"])
    raw = gzip.open(f"{data}/{model}/{run}/points/{iy // T}_{ix // T}.bin.gz").read()
    arr = np.frombuffer(raw, np.uint8).reshape(len(meta["hours"]), len(meta["point_fields"]), T, T)
    arr = (np.cumsum(arr.astype(np.int64), axis=0) % 256).astype(np.uint8)
    fi = meta["point_fields"].index("hgtsfc")
    v = dequantize(arr[0, fi, iy % T, ix % T:ix % T + 1], meta["fields"]["hgtsfc"])[0]
    good = abs(v - 2500 * 3.28084) < 300
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {model} terrain at 40N 110W: {v:.0f} ft vs {2500 * 3.28084:.0f}")

print("ALL OK" if ok else "SOME CHECKS FAILED")
