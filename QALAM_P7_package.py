"""Create the matching review archive after CAD, checks, render and PDF QA."""
from pathlib import Path
import json,hashlib,zipfile,math
from pypdf import PdfReader
import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
import QALAM_P7_model as m
ROOT=Path(__file__).resolve().parent
r=json.loads((ROOT/'QALAM_P7_engineering_checks.json').read_text());static=json.loads((ROOT/'_static_checks.json').read_text())
assert r['revision']==m.REV=='P7-A02'
assert static['source_sha256']==hashlib.sha256((ROOT/'QALAM_P7_model.py').read_bytes()).hexdigest()
assert len(r['BOM'])==len(m.parts())==97
assert not any(static[s]['invalid'] or static[s]['interferences_mm3'] for s in ('deployed','stowed'))
assert r['sampled_pose_count']==972
assert 608<r['height']['estimated_ideal_loaded_height_mm']<612
pdf=ROOT/'QALAM_P7_A02_Prototype_Brief.pdf';reader=PdfReader(pdf);assert len(reader.pages)==12
text='\n'.join(pg.extract_text() or '' for pg in reader.pages)
for need in ('P7-A02','1.80 mm','2.15 mm','112.73','612 mm','NOT RUN','972','340','0.691'):
 assert need in text,need
# Rounded cylinder: nonfunctional, strictly for physical carry-size assessment.
dummy=cq.Workplane('XY').circle(17.).extrude(139.).edges('%CIRCLE').fillet(1.5)
cq.exporters.export(dummy,str(ROOT/'QALAM_P7_Carry_Size_Dummy.stl'),tolerance=.15,angularTolerance=.25)
# A triangulation-based bounding box adds mesh deflection after STL export.
# Validate the exact B-rep envelope instead.
box=Bnd_Box();BRepBndLib.AddOptimal_s(dummy.val().wrapped,box,False,False)
x0,y0,z0,x1,y1,z1=box.Get()
assert dummy.val().isValid()
assert abs(x1-x0-34)<1e-5 and abs(y1-y0-34)<1e-5 and abs(z1-z0-139)<1e-5
# Supplemental gravity screen: no physical hinge-friction claim.
gs=[]
for state in ('deployed','stowed'):
 ps=[p for p in m.parts(state) if p.name.startswith('L1') and 'Permanent_pivot' not in p.name]
 vals=[p.shape.val().Volume()*p.density/1000 for p in ps]
 mx=sum(g*(p.shape.val().Center().x-m.ROOT_R) for p,g in zip(ps,vals))*m.G/1e6
 mz=sum(g*(p.shape.val().Center().z-m.HINGE_Z) for p,g in zip(ps,vals))*m.G/1e6
 gs.append((state,sum(vals),math.hypot(mx,mz)))
assert max(q[2] for q in gs)<.025
README=f'''# QALAM P7-A02 - supplier review and engineering sample

NOT A PRODUCTION RELEASE. No physical sample or physical test result exists.

Use this archive with the enclosed 12-page PDF. It replaces P7-A01 geometry.
The PDF governs the full physical acceptance matrix and supplier process review.
Do not mix earlier rods, keys, feet, hinge pins, spring leaf or station dimensions.

## Measured nominal CAD and calculated estimates

- {r['packing']['length_mm']:.1f} mm closed length; {r['packing']['diameter_bound_mm']:.2f} mm conservative round bound.
- {r['mass']['grams']:.2f} g body, excluding finish, adhesive and case.
- 612 mm unloaded CAD height; 610 +/-2 mm physical standing target.
- Ideal elastic leg settlement {r['screens']['ideal_static_leg_settlement_mm']:.2f} mm;
  ideal loaded height {r['height']['estimated_ideal_loaded_height_mm']:.2f} mm before boot compression and guide play.
- Foot-centre radius {r['stability']['foot_centre_radius_mm']:.2f} mm; reserve 530 mm floor diameter.
- Worst static tipping estimate {r['stability']['tip_N']:.3f} N ({r['stability']['tip_gf']:.1f} gf),
  using the conservative 612 mm unloaded height, rigid level floor, full extension,
  no slip and the foot-centre triangle. Not an impact, slope or rug rating.
- {len(r['BOM'])} valid single-solid physical parts. Open and closed assemblies have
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
Handle-local station z=17.00 and {m.CLOSED_PIN_Z:.2f}, azimuth 60 degrees.
Pin OD 2.00, bore 2.10. Engagement 1.80 nominal, minimum assembled 1.60.
Release 2.05, hard stop 2.15. Square load edges, maximum 0.05 edge break.
301 leaf 0.15 x 4.00; free set 0.10 inward. Tungsten pieces do not carry the pin.

Pole walls are 0.50 mm, OD 12/10/8/6/4, PA12 tip OD 2.50. Stages 112.73 +/-0.03
for manufacturing (CAD 112.72562); overlap 19.90. Guide centre spacing about
10.85-10.91 mm. Legs have 20 mm overlap and 11.76 mm guide centre separation.
Installed bore clearance target: child OD +0.03 to +0.05 (nominal +0.04).

Full-leg worst gravity moment: {gs[0][2]:.5f} N m; retracted {gs[1][2]:.5f} N m.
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
'''
(ROOT/'README.md').write_text(README)
files=[pdf,ROOT/'QALAM_P7_DEPLOYED.step',ROOT/'QALAM_P7_STOWED.step']
files += [ROOT/'parts'/(q['part']+'.step') for q in r['BOM']]
files += [ROOT/n for n in ['QALAM_P7_model.py','QALAM_P7_verify.py','QALAM_P7_render.py','QALAM_P7_make_pdf.py','QALAM_P7_raster.cpp','QALAM_P7_package.py','QALAM_P7_BOM.csv','QALAM_P7_engineering_checks.json','_static_checks.json','_meshes.json','README.md','QALAM_P7_Carry_Size_Dummy.stl']]
files += [ROOT/n for n in ['view_open.png','view_closed.png','view_closed_front.png','view_base.png','view_heel.png','view_latch.png','view_clamp.png','view_foot.png']]
for p in files:assert p.is_file(),p
assert len({str(p.relative_to(ROOT)) for p in files})==len(files)
for p in files:
 if p.suffix=='.step':assert b'SI_UNIT(.MILLI.,.METRE.)' in p.read_bytes(),p.name
manifest='\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(ROOT)) for p in files)+'\n'
(ROOT/'manifest_sha256.txt').write_text(manifest);files.append(ROOT/'manifest_sha256.txt')
zpath=ROOT/'QALAM_P7_A02_Prototype_CAD.zip'
with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in files:z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(zpath) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)
 assert sum(n.startswith('parts/') for n in z.namelist())==97
 for line in z.read('manifest_sha256.txt').decode().splitlines():
  sha,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==sha,name
 assert z.read(pdf.name)==pdf.read_bytes()
print(json.dumps({'archive':str(zpath),'members':len(files),'bytes':zpath.stat().st_size,'PDF_pages':len(reader.pages),'CAD_parts':len(r['BOM']),'sampled_poses':r['sampled_pose_count'],'mass_g':r['mass']['grams'],'height':r['height']}))
