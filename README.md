# QALAM-P7-A02-CAD

<p align="center"><img src="assets/social_preview.png" alt="QALAM-P7-A02-CAD banner" width="100%" /></p>

[![CI](https://github.com/m-zeeshanbaitussalam/QALAM-P7-A02-CAD/actions/workflows/ci.yml/badge.svg)](https://github.com/m-zeeshanbaitussalam/QALAM-P7-A02-CAD/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Parametric CAD-as-Code engineering sample for a compact telescoping tripod/stand (`P7-A02`)**: 138.4 mm stowed length, 33.92 mm conservative round bound, 340.32 g nominal mass — complete with Python CAD builder, automated verification suite, C++ rasterizer, BOM CSV, and deployed/stowed `STEP` assemblies.

> **Prototype Status:** Engineering sample / CAD review package only — no physical sample or physical test result exists yet.

<p align="center">
  <img src="images/view_open.png" alt="Deployed view" width="38%" />
  <img src="images/view_closed.png" alt="Stowed view" width="22%" />
  <img src="images/view_clamp.png" alt="Clamp detail" width="32%" />
</p>

## Highlights
- `QALAM_P7_model.py` / `QALAM_P7_verify.py` / `QALAM_P7_render.py` / `QALAM_P7_make_pdf.py` / `QALAM_P7_package.py`
- `QALAM_P7_raster.cpp` — lightweight C++ rasterization helper
- `QALAM_P7_DEPLOYED.step` & `QALAM_P7_STOWED.step` + `QALAM_P7_Carry_Size_Dummy.stl`
- `QALAM_P7_BOM.csv`, `QALAM_P7_engineering_checks.json`, `_static_checks.json`, `manifest_sha256.txt`

*(The 12 MB `_meshes.json` cache and individual sub-part STEPs are omitted from Git to keep clones fast; regenerate locally from `QALAM_P7_model.py`.)*

---

# QALAM P7-A02 - supplier review and engineering sample

NOT A PRODUCTION RELEASE. No physical sample or physical test result exists.

Use this archive with the enclosed 12-page PDF. It replaces P7-A01 geometry.
The PDF governs the full physical acceptance matrix and supplier process review.
Do not mix earlier rods, keys, feet, hinge pins, spring leaf or station dimensions.

## Measured nominal CAD and calculated estimates

- 138.4 mm closed length; 33.92 mm conservative round bound.
- 340.32 g body, excluding finish, adhesive and case.
- 612 mm unloaded CAD height; 610 +/-2 mm physical standing target.
- Ideal elastic leg settlement 1.93 mm;
  ideal loaded height 610.07 mm before boot compression and guide play.
- Foot-centre radius 253.42 mm; reserve 530 mm floor diameter.
- Worst static tipping estimate 0.691 N (70.4 gf),
  using the conservative 612 mm unloaded height, rigid level floor, full extension,
  no slip and the foot-centre triangle. Not an impact, slope or rug rating.
- 97 valid single-solid physical parts. Open and closed assemblies have
  no unintended nominal positive-volume interference.
- 972 sampled poses: 660 setup poses, 156 clamp travel poses, 156 free-roll poses.
  29 forced-displacement mechanical blocking checks. Minimum folded nut/handle
  clearance 0.20 mm nominal. Continuous sweep and tolerance extremes are unproved.

## Corrected architecture

Three downward-folding legs. Each backward heel loads a fixed hub stop under
floor force; standing support does not depend on hinge friction.
Pivots are 3.00 mm. Heel-stop radial width is 1.00 mm. All three leg stages and
the hub/lugs/pins are 17-4PH H1025, certified yield >=1000 MPa.

All feet are axisymmetric. No leg keyways, guide keys or foot clocking remain.
Round 8 mm amber boots have a nominal 2 mm tread at the contact point.
Actual loaded area and rug settlement have not been calculated.

Two captive clamp nuts per leg replace 3-5 N drag as the retention mechanism.
Threads: M6 x 0.5 and M4 x 0.5, RH, 6g/6H. Finished nut diameters 7.60 / 6.50 mm.
About 1.2 turns / 0.60 mm releases the clamp. Tightening <=0.06 N m must hold
20 N inward on each slider for 10 s, movement <=0.5 mm, including after cycling.
These are friction clamps, not positive latches. Free cone geometry, squeeze,
friction, real threads and formed-lip retention need coupon tests before a full sample.
Remove the six internal leg drag rings. Unlocked stage sliding force target <=2 N.

Handle shell OD 17.60 / ID 16.80: 0.40 mm between stations. Each station has a
full joined steel annular band, 2.80 mm radial wall x 6 mm axial length.
Handle-local station z=17.00 and 101.33, azimuth 60 degrees.
Pin OD 2.00, bore 2.10. Engagement 1.80 nominal, minimum assembled 1.60.
Release 2.05, hard stop 2.15. Square load edges, maximum 0.05 edge break.
301 leaf 0.15 x 4.00; free set 0.10 inward. Tungsten pieces do not carry the pin.

Pole walls are 0.50 mm, OD 12/10/8/6/4, PA12 tip OD 2.50. Stages 112.73 +/-0.03
for manufacturing (CAD 112.72562); overlap 19.90. Guide centre spacing about
10.85-10.91 mm. Legs have 20 mm overlap and 11.76 mm guide centre separation.
Installed bore clearance target: child OD +0.03 to +0.05 (nominal +0.04).

Full-leg worst gravity moment: 0.02049 N m; retracted 0.01266 N m.
Hinge transport target 0.025-0.050 N m must be measured after run-in and endurance.
The nominal washer envelopes do not establish that torque or life.

## How to open

1. Swing all three legs to their heel stops.
2. Pull the side knob, lower the leg hub on the handle, release and check seating.
3. Loosen all six leg nuts about 1.2 turns.
4. Pull each foot to extend both stages fully; hold each parent and tighten its nut.
5. Set all three feet on the floor, clear of walking routes where practical.
6. Pull the amber cap to extend all five captive pole joints.

Close in reverse. Lightly snug retracted leg nuts for transport. Sections remain attached.

## Factory process items that remain open

- Local hub web/ear/heel stress and contact, tolerance extremes and heat-treatment distortion.
- Manufacturing drawings and assembly sequence; this archive is nominal installed CAD.
- POM guide fixing, formed stage mouths/collars and their pull strength.
- M6/M4 cone friction, free-part geometry, knurl, thread clearance and post-install capture lip.
- Joining the steel handle bands/closures after loading the separate tungsten pieces.
- Root joins, shoe swages, boot moulding/bonding and PA12 cap surface preparation/bond.
- Spring free shape, smooth bend radii, clip assembly access and permanent fastener securing.
- Spring washers/shim selection and friction changes after dust and cycling.
- Settled brush return, real rug contact, carry comfort, scuffing and drop test.
- Optional sleeve pattern; body gauge 140 x 35, sleeve usable inside space >=145 x 35.
  External sleeve target <=150 x 40 x 40 is not proven.

Supplier must resolve these before declaring fabrication/production readiness.
The 0.50 N rug push test and 20 N inward clamp test are independent gates.
If the clamp cannot hold at the torque limit, revise it. If the rug test fails,
revise the feet/base. Do not relabel an untested or failed sample as released.
First functional sample: 200 cycles. Before production: 3 units x 10000 cycles,
with lint/dust and repeat acceptance. Material/process records and released shop
and inspection drawings are also required. 610 mm religious suitability is outside this engineering package.

## Archive contents and rebuilding

STEP units are millimetres. Individual parts use deployed assembly coordinates.
Threads are smooth envelopes. Installed cones, drag rings and spring washers
are not validated free-part fabrication drawings. Colours are CAD role/appearance
choices, not a finishing specification. The first sample is uncoated.

Sources require Python, CadQuery 2.7, NumPy, Pillow, ReportLab, pypdf and g++.
From this directory:

    python3 QALAM_P7_model.py
    python3 QALAM_P7_verify.py
    python3 QALAM_P7_render.py
    python3 QALAM_P7_make_pdf.py

For a rebuilt PDF, render all pages with Poppler and inspect before sharing.
Only then run QALAM_P7_package.py. It filters physical part files using the BOM
so that stale working-directory parts do not enter a new archive.

The STL is a NONFUNCTIONAL 139 x 34 mm rounded carry-size dummy. It can be
printed on a small printer; add removable weight to match body mass. It does
not represent functioning joints or prove stability/strength. Native PNG views
come directly from CAD meshes; no photo or image-generation proof is implied.

References: Carpenter Custom 630 datasheet (H1025 typical data); Midwest Tungsten
heavy-alloy table (17.5 g/cm3); Ensinger TECAMID 12 (PA12 reference modulus/density);
Copper Development Association C36000 (brass density 8.5). Actual certificates govern.


---

## Author & License
Authored by **Muhammad Zeeshan** · [MIT License](LICENSE)
