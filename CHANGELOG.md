# Changelog

What changed, and why, in plain terms. Every change is also in the
[commit log](https://github.com/ai-takeoff/wxdata/commits/main), each with a
detailed message.

## 2026-12-19
- **Text sounding tab**, TwisterData style, one tap from any point:
  - HGHT (ft MSL), TEMP and DWPT to 0.1 °C, DRCT and SKNT, surface to 500 mb.
  - **Precise storage:** temperature and dewpoint are now stored to 0.1 °C and
    winds to within 0.25 kt (previously about 0.4 °C and 1 kt), from the surface
    to 500 mb, so the decimals are real model values. The Skew-T, level table
    and winds aloft use the same precise data. Dewpoint comes from the model's
    own field where it publishes one (RRFS, RAP).
  - Packed with neighbor-based prediction, so the extra precision costs little
    space (the first version added ~150 MB).
  - GFS beyond 5 days and ECMWF beyond 6 days are rounded to 0.5 °C and 1 kt
    (noted in the Text tab); tenths aren't meaningful that far out.
  - Size cap raised to 880 MB, still well under GitHub's 1 GB limit while a
    new RRFS run arrives.
- ECMWF downloads wait out "slow down" replies and fall back to ECMWF's own
  server instead of failing.
- **ECMWF added** (IFS, 0.25°, free open data under CC BY 4.0):
  - 00Z and 12Z runs, every 3 h to day 6, then every 6 h to day 15.
  - Maps, surface table, winds aloft and Skew-T.
  - Limits of the free data: only 4 levels below 500 mb (1000/925/850/700),
    and no ceiling, visibility or reflectivity. Those columns are hidden for
    ECMWF, and its freezing level is taken from the sounding.
  - Terrain height, which ECMWF doesn't publish, is derived from surface and
    sea-level pressure.
- **Installable app (PWA)** on Android, iPhone/iPad and desktop: app icon,
  full-screen window, opens offline to the last page shell.
- **Favorite locations**: ☆ in a location's panel saves it; ★ next to the
  search box lists them.
- **Phone layout**: the open panel takes most of the screen and the Skew-T is
  shorter, so the whole sounding from the surface to 18,000 ft fits.
- README: QR code and install steps for every device; this changelog.
- README and app description now list ECMWF alongside the NOAA models.
- **About screen**: tap the status line at the top or the ⓘ under the zoom
  buttons. It shows the version, the latest run of each model, the install QR
  code, links to the README and changelog, and data credits.

## 2026-12-18
- **Detailed Skew-T** (now the default view):
  - 27 levels (every 25 mb to 500 mb, then every 50 mb to 200 mb; was 14).
  - Low-level (to 500 mb) and full views.
  - Surface parcel with LCL and CAPE.
  - Cloud and icing-risk bands, and the model ceiling.
  - Altitude scale in ft MSL, a level table (MSL/AGL) and a hover readout.
  - Every 0 °C crossing listed, so warm layers aloft stand out.
- **Full RRFS range kept**: the previous complete run stays available while a
  new run arrives. The size cleanup had been deleting it, leaving only a
  partial run. A note by the time slider now says when a run is still arriving.
- **Updates every ~15 minutes**: GitHub's scheduler was starting the job only
  every 3–7 hours, so each run now starts the next one.
- An open page moves to the newest run by itself, unless you picked a run.

## 2026-12-17
- **RRFS surface fields fixed**: NOAA publishes RRFS in two files, upper-air
  levels and surface fields, and only the first was being read. RRFS had
  shown no surface temperature, wind, pressure, ceiling, visibility or
  precipitation since launch.
- **Background map key**: CARTO began requiring a (free) API key. Added, with an
  automatic fallback to OpenStreetMap tiles.
- Missing data for one hour now shows a short note instead of error text.

## 2026-11-06
- **First version**:
  - RRFS (NAM replacement), GFS and RAP for CONUS and southern Canada.
  - Maps, point forecasts, winds aloft and a Skew-T.
  - Airport search.
  - Automatic updates via GitHub Actions; hosting on GitHub Pages.
- Reduced the published size after the first deploy failed near GitHub's 1 GB
  site limit, and added a deploy retry and a `status` branch with run logs.
