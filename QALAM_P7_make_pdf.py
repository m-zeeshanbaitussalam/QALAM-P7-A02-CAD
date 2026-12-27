"""Supplier review brief from the matching P7-A02 CAD and check report."""
from pathlib import Path
import json,math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parent
R=json.loads((ROOT/'QALAM_P7_engineering_checks.json').read_text());P=R['packing'];T=R['stability'];S=R['screens'];K=R['index']
assert R['revision']=='P7-A02'
for name,file in [('DV','DejaVuSans.ttf'),('DVB','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A4;INK=colors.HexColor('#223239');MUTED=colors.HexColor('#52646C');TEAL=colors.HexColor('#277177');GOLD=colors.HexColor('#BE852E');LIGHT=colors.HexColor('#EEF3F4');LINE=colors.HexColor('#D7E0E2')
FILE=ROOT/'QALAM_P7_A02_Prototype_Brief.pdf';C=canvas.Canvas(str(FILE),pagesize=A4)
C.setTitle('QALAM P7-A02 | Sutrah - supplier review and engineering sample');C.setAuthor('QALAM product development')
def text(t,x,y,size=10,color=INK,bold=False):
 C.setFillColor(color);C.setFont('DVB' if bold else 'DV',size);C.drawString(x,y,str(t))
def para(t,y,x=40,w=515,size=10.2,color=INK,gap=10,leading=None):
 p=Paragraph(t,ParagraphStyle('p',fontName='DV',fontSize=size,leading=leading or size*1.43,textColor=color));_,hh=p.wrap(w,700)
 assert y-hh>=53,(t[:85],y,hh);p.drawOn(C,x,y-hh);return y-hh-gap
def page(n,title,sub):
 C.setFillColor(colors.white);C.rect(0,0,W,H,fill=1,stroke=0)
 text('QALAM / SUTRAH / P7-A02',40,H-35,9,TEAL,True);text(title,40,H-77,23,INK,True)
 y=para(sub,H-97,size=10,color=MUTED,gap=0)
 C.setStrokeColor(LINE);C.setLineWidth(.7);C.line(40,48,W-40,48)
 text('SUPPLIER REVIEW + ENGINEERING SAMPLE / NOT PRODUCTION',40,31,7.5,MUTED)
 C.setFont('DV',8);C.drawRightString(W-40,31,f'03 OCT 2026 / {n:02d}');return y-20
def head(t,y):text(t,40,y,12.5,INK,True);return y-19
def image(name,x,y,w,h):C.drawImage(ImageReader(str(ROOT/name)),x,y,width=w,height=h,mask='auto',preserveAspectRatio=True,anchor='c')
def table(rows,y,widths,size=9.3,x=40):
 for ri,row in enumerate(rows):
  cells=[];hh=0
  for t,w in zip(row,widths):
   p=Paragraph(str(t),ParagraphStyle('c',fontName='DVB' if ri==0 else 'DV',fontSize=size,leading=size*1.42,textColor=INK));_,h=p.wrap(w-16,700);cells.append((p,h));hh=max(hh,h)
  hh+=15;assert y-hh>=57,(ri,row,y,hh)
  if ri==0 or ri%2==0:C.setFillColor(LIGHT);C.rect(x,y-hh,sum(widths),hh,fill=1,stroke=0)
  xx=x
  for (p,h),w in zip(cells,widths):p.drawOn(C,xx+8,y-7-h);xx+=w
  C.setStrokeColor(LINE);C.setLineWidth(.35);C.line(x,y-hh,x+sum(widths),y-hh);y-=hh
 return y-14
def arrow(x0,y0,x1,y1,color=TEAL):
 C.setStrokeColor(color);C.setLineWidth(1.6);C.line(x0,y0,x1,y1);a=math.atan2(y1-y0,x1-x0)
 for da in (-.45,.45):C.line(x1,y1,x1-7*math.cos(a+da),y1-7*math.sin(a+da))
def box(x,y,w,h,color=LIGHT):C.setFillColor(color);C.rect(x,y,w,h,fill=1,stroke=0)

# 1: Measured proportions and an honest release decision.
y=page(1,'A revised portable sutrah','Permanent connections, round feet, captive leg clamps and a backed handle lock.')
text('CLOSED / SAME SCALE AS PHONE',40,687,9.3,TEAL,True)
ppm=300/152;C.setFillColor(LIGHT);C.setStrokeColor(LINE);C.roundRect(43,370,72*ppm,147*ppm,9,fill=1,stroke=1)
text('147 x 72 mm',53,522,8.7,MUTED);text('phone outline',53,507,8.7,MUTED)
image('view_closed_front.png',211,361,100,300)
text('OPEN / SMALLER SCALE',338,687,9.3,TEAL,True);image('view_open.png',325,352,235,314)
y=table([['Closed body','In use'],[f'{P["length_mm"]:.1f} mm long<br/>{P["diameter_bound_mm"]:.1f} mm round packing bound<br/>Approx. {R["mass"]["grams"]:.0f} g; case excluded','610 mm standing target<br/>612 mm unloaded CAD height<br/>Reserve a 530 mm floor circle<br/>All pole sections and feet remain attached']],340,[257,258],10)
y=head('What is ready today',y-5)
y=para('Nominal CAD geometry, sampled motions and the stated load screens passed. Use this PDF and the matching CAD archive for supplier review and a prototype quote.',y)
y=head('What is not ready',y-5)
y=para('No physical sample exists. Rug stability, clamp hold, return and endurance are untested. Supplier manufacturing drawings and physical test passes are still required. <b>Not released for production.</b>',y,size=10,color=MUTED)
para(f'Top static tipping estimate: <b>{T["tip_N"]:.2f} N / {T["tip_gf"]:.0f} gram-force</b> on a level rigid floor. A firm knock can still topple it. CAD does not prove impact resistance.',y,size=9.5)
C.showPage()

# 2: Explicit changes since A01, with tradeoffs.
y=page(2,'What changed from A01','The PDF and CAD now describe the same revised geometry. Do not mix the two revisions.')
y=table([['Concern','P7-A02 change'],['Foot keys engaged only 0.10 mm','Delete both stage keys and keyways. Use axisymmetric steel shoes with round amber elastomer boots. Foot function no longer depends on rod clocking.'],['Load entered a 0.40 mm shell','Add full steel annular backing at both handle stations. Radial steel wall at each station: 2.80 mm; band length: 6.00 mm. The thin shell remains between stations.'],['Index engagement was about 0.70 mm','Use a square-ended diameter 2.00 mm pin. Nominal engagement: 1.80 mm; assembled minimum: 1.60 mm. Normal release: 2.05 mm; guarded hard stop: 2.15 mm.'],['Extended legs depended on 3-5 N drag','Add two captive screw clamps per leg. Loosen, extend, then tighten. Remove the six internal leg drag rings. Require a separate 20 N inward axial fixture test.'],['H900 toughness and small hinge pins','Enlarge pivots from 2.50 to 3.00 mm and heel-stop radial width from 0.80 to 1.00 mm. Specify H1025 with certified yield at least 1000 MPa and recheck the stated screens.'],['Thin pole walls and short guide spacing','Increase steel pole wall from 0.35 to 0.50 mm. Move captive collars and lower guides to increase pole and leg guide spacing. Outside pole diameters stay the same.'],['Standing settlement','Use H1025 steel for the outer legs as well. Allow 612 mm unloaded CAD height for a 610 +/-2 mm standing target. The ideal leg-bending estimate must be checked with real boots, joints and rug.'],['Sole bond and foot visibility','Use a round moulded boot with a retaining undercut, 2.0 mm nominal tread at the hard-floor contact point. Make all three boots amber. Prove retention and rug contact.']],y,[171,344],9.2)
y=head('The tradeoff is explicit',y-5)
y=para('Six small nuts must be tightened at setup and loosened at storage. The clamps are friction locks, not positive spring latches. Their holding force is not proved by CAD. If they cannot hold the specified load at the allowed hand torque, revise them before production.',y,size=9.9)
para('Round boots remove clocking sensitivity, but their loaded contact area depends on rubber deformation and the rug. Do not reuse A01\'s flat-pad area or assume better carpet support.',y,size=9.6,color=MUTED)
C.showPage()

# 3: Practical user actions. No hidden automatic deployment.
y=page(3,'How it opens','The device opens by hand. No pole or leg section is detached.')
image('view_base.png',40,530,515,180);y=510
for title,body in [
 ('1. Swing out the legs','Hold the short device. Swing each leg away from the handle until its backward heel meets the fixed stop.'),
 ('2. Lower and lock the leg hub','Hold the weighted handle. Pull the round side knob outward. Keep it pulled while you slide the leg hub down the handle. Release it at the use stop. Check that the pin seats.'),
 ('3. Loosen six leg nuts','Turn both nuts on each leg counterclockwise about 1.2 turns. They remain captive. Do not force them against the capture lip.'),
 ('4. Extend, then clamp the feet','Pull each foot to extend both stages to their captive stops. Hold the parent stage while you tighten each nut clockwise by hand. Check that each stage resists an inward push.'),
 ('5. Set it on the floor','Put all three round boots on the floor. Use the full footprint. Keep the legs out of walking routes where practical.'),
 ('6. Raise the pole','Pull the amber cap upward until all five pole joints reach their captive stops. Check that the pole stands upright.')]:
 y=head(title,y);y=para(body,y,size=9.9,gap=15)
y=head('To close',y)
para('Hold the device and retract the pole. Loosen the six nuts, retract the feet, and lightly snug the nuts for transport. Pull the side knob, slide the leg hub up to its closed station, release and check the pin. Fold the legs downward alongside the handle.',y,size=9.7)
C.showPage()

# 4: The gravity-loaded stop direction, now with larger pivots.
y=page(4,'Why the legs do not fold','The standing load presses each backward heel into a fixed stop. Hinge drag is for handling.')
image('view_heel.png',40,490,515,215)
text('Native CAD: amber root lug, dark fixed hub and heel stop.',40,475,8.5,MUTED)
sc=22.;ox=211.;oy=342.;a=math.radians(12)
def rp(x,z):return ox+(x*math.cos(a)+z*math.sin(a))*sc,oy+(-x*math.sin(a)+z*math.cos(a))*sc
pts=[]
for i in range(33):
 x=-2.6+2.6*i/32;pts.append(rp(x,max(1.4,math.sqrt(max(0,6.25-x*x)))))
pts.extend([rp(0,2.75),rp(5,2.75),rp(5,2.13),rp(10,2.13),rp(10,-2.13),rp(5,-2.13),rp(5,-1.8),rp(-2.6,-1.8)])
C.setFillColor(colors.HexColor('#F4DEBC'));C.setStrokeColor(GOLD);q=C.beginPath();q.moveTo(*pts[0])
for p in pts[1:]:q.lineTo(*p)
q.close();C.drawPath(q,fill=1,stroke=1)
zp=lambda x:-math.tan(a)*x-1.8/math.cos(a)
block=[(ox-3*sc,oy-4.8*sc),(ox-2*sc,oy-4.8*sc),(ox-2*sc,oy+zp(-2)*sc),(ox-3*sc,oy+zp(-3)*sc)]
C.setFillColor(INK);q=C.beginPath();q.moveTo(*block[0])
for p in block[1:]:q.lineTo(*p)
q.close();C.drawPath(q,fill=1,stroke=0)
C.setFillColor(colors.white);C.setStrokeColor(INK);C.circle(ox,oy,1.5*sc,fill=1,stroke=1)
arrow(390,247,390,314);text('Floor pushes up',355,229,9,TEAL)
arrow(ox-2.45*sc,301,ox-2.45*sc,278);text('Heel presses down',51,299,9,TEAL)
text('Fixed stop',83,224,9.5,INK,True);text('3.00 mm pivot',181,427,9,MUTED)
y=214
y=para('Floor force tries to raise the long outer leg. The heel is on the other side of the pivot. It moves down and contacts the fixed steel stop. That is the load path that supports the product.',y)
y=para('<b>Loaded heel angle:</b> 12.00 degrees below horizontal, target +/-0.10 degree after finish. <b>Stop:</b> 1.00 mm radial width, zero nominal loaded gap. <b>Hinge stack:</b> 5.00 mm lug + 2 x (0.20 POM washer + 0.10 installed spring-washer envelope) = 5.60 mm fork gap.',y,size=9.3)
para('The nominal load screens do not validate the complete notched hub, local contact or fatigue. Verify the actual heel faces, retention and transport torque on the sample.',y,size=9.2,color=MUTED)
C.showPage()

# 5: Dimensioned station section, not a cosmetic shell claim.
y=page(5,'A backed handle lock','The pin carries handle weight. The separate heel stops carry the leg folding load.')
image('view_latch.png',40,512,515,192)
text('Native CAD. The side leaf returns the pin; pull the knob to release.',40,509,8.5,MUTED)
# Exact radial section dimensions at either station, enlarged for reading.
origin=78;scale=20;yy=350
C.setFillColor(LIGHT);C.setStrokeColor(INK);C.rect(origin,yy,2.8*scale,6*scale,fill=1,stroke=1)
# The outermost 0.40 mm belongs to the original shell; backing fills the rest.
C.setFillColor(colors.HexColor('#D2E4E5'));C.rect(origin,yy,2.4*scale,6*scale,fill=1,stroke=0)
C.setFillColor(colors.white);C.rect(origin+.8*scale,yy+(3-1.05)*scale,2.0*scale,2.1*scale,fill=1,stroke=0)
C.setFillColor(GOLD);C.rect(origin+1.0*scale,yy+2*scale,8.95*scale,2*scale,fill=1,stroke=0)
text('Inside',52,371,8.5,MUTED);text('Outside',211,371,8.5,MUTED)
arrow(origin,yy-35,origin+2.8*scale,yy-35);text('2.80 mm radial steel',77,329,9,TEAL)
arrow(origin+1*scale,yy+6*scale+9,origin+2.8*scale,yy+6*scale+9);text('1.80 mm pin engagement',84,489,8.8,TEAL)
text('Section at a station / enlarged',296,456,9,INK,True)
text('Shell between stations: 0.40 mm',296,429,8.8,MUTED)
text('Steel band length: 6.00 mm',296,410,8.8,MUTED)
text('Pin: diameter 2.00 mm',296,391,8.8,MUTED)
text('Bore: diameter 2.10 mm',296,372,8.8,MUTED)
y=306
y=table([['Feature','Nominal / assembly requirement'],['Station positions',f'Handle-local z: 17.00 mm use; {K["station_z_local_mm"][1]:.2f} mm closed. Azimuth 60 degrees. Datum: lower main-tube end.'],['Pin end and seat','1.80 mm nominal engagement; 1.60 mm assembled minimum. Square end. Load-edge break: 0.05 mm maximum.'],['Release and return','Pull 2.05 mm; hard stop 2.15 mm. 301 leaf 0.15 x 4.00 mm and captive clip return the pin; free set 0.10 mm inward.'],['Key and capture','The key aligns both bores. A bottom shoulder stops handle pull-out. Retained POM guides must pass the pull test.']],y,[150,365],9.1)
para('The full steel bands, not the tungsten insert, back the bores. The outer handle model represents a factory joined assembly. Weld/braze details and distortion are not released by this nominal model.',y,size=9.1,color=MUTED)
C.showPage()

# 6: Collet function and captive nut capture.
y=page(6,'Leg clamps and round feet','A nut presses a split cone onto the round sliding rod. This adds an inward holding load.')
image('view_clamp.png',40,533,335,177);image('view_foot.png',383,533,172,177)
text('Outer joint / native CAD',40,517,8.5,MUTED);text('Round amber boot',383,517,8.5,MUTED)
# Axial half section of the outer clamp, nominal mm enlarged 19x.
sc=19;xx=170;cy=397
# parent wall and threaded boss - diagram does not depict individual helices.
box(xx-7*sc,cy-2.15*sc,7*sc,.60*sc,colors.HexColor('#CFDDE0'))
box(xx-7*sc,cy+2.15*sc,7*sc,.85*sc,colors.HexColor('#CFDDE0'))
C.setStrokeColor(INK);C.setLineWidth(.8)
# child rod along the joint centreline.
box(xx-1*sc,cy-1.9*sc,15*sc,3.8*sc,colors.HexColor('#E4E8E9'))
# Nut top boundary and POM wedge above rod.
C.setFillColor(colors.HexColor('#F2DEB6'));C.rect(xx-5.8*sc,cy+3.12*sc,9.4*sc,.68*sc,fill=1,stroke=1)
q=C.beginPath();q.moveTo(xx+.4*sc,cy+1.9*sc);q.lineTo(xx+.4*sc,cy+2.9*sc);q.lineTo(xx+3.4*sc,cy+2.6*sc);q.lineTo(xx+3.4*sc,cy+1.9*sc);q.close();C.setFillColor(TEAL);C.drawPath(q,fill=1,stroke=0)
C.setFillColor(INK);C.rect(xx-.15*sc,cy+1.95*sc,.25*sc,1.15*sc,fill=1,stroke=0)
arrow(xx+3.6*sc,cy+83,xx-1*sc,cy+83);text('Tighten: nut advances inward',49,cy+99,8.8,TEAL)
text('Formed capture lip',40,380,8.8,MUTED);arrow(151,386,xx,cy+58,MUTED)
text('Split POM cone',385,479,8.8,TEAL);arrow(380,487,xx+2*sc,cy+2.4*sc,TEAL)
text('Round rod',440,375,8.8,MUTED);arrow(438,384,xx+12*sc,cy,MUTED)
y=340
y=table([['Clamp','Nominal requirement'],['Outer / inner stage threads','M6 x 0.5 and M4 x 0.5, RH, 6g / 6H. Maintain at least 4.0 mm thread engagement at all normal positions.'],['Nuts','Finished OD 7.60 / 6.50 mm; length 9.40 mm. Knurl within the OD. Brass nuts against steel bosses.'],['Open / hold','Open 1.2 turns / 0.60 mm. Hand torque <=0.06 N m. Hold 20 N inward for 10 s; movement <=0.5 mm.'],['Retention','Form the parent lip after installing the nut. The nut traps the cone. Prove 20 N pull retention.'],['Foot','Round 8.00 mm boot, 2.0 mm nominal tread. Undercut retention and qualified bonding. Shoe has two rod-retaining swages.']],y,[143,372],8.9)
para('STEP uses smooth thread envelopes and installed cone contact. Free cone size, squeeze, thread clearance, capture-lip forming and holding friction require coupon tests. If 20 N is not achieved within the torque limit, the clamp must change.',y,size=9.0,color=MUTED)
C.showPage()

# 7: Numerical dimensions, fits and overlaps.
y=page(7,'Critical sizes and fits','Dimensions are in millimetres. Finish-fit dimensions govern after joining and heat treatment.')
y=table([['Feature','Nominal dimension / supplier check'],['Product envelope',f'Closed length {P["length_mm"]:.1f}; round packing bound {P["diameter_bound_mm"]:.1f}. Body gauge: 140 long x 35 inside diameter. Height 610 +/-2 under own weight. Case excluded.'],['Leg geometry','Root offset 12.80; open angle 12.00 degrees below horizontal. Outer / middle / inner lengths 100.00 / 96.00 / 90.00. Full leg centreline reach 246.00.'],['Leg sections','Outer H1025 steel: OD 5.50 / bore 4.30. Middle steel: OD 3.80 / bore 3.00. Inner steel: solid OD 2.40. Preserve the enlarged captive collars.'],['Leg overlap and stroke','20.00 minimum overlap in both joints. Middle stroke 65.00; inner stroke 55.00. Closed starts: middle x=15.00 in outer, inner x=21.00 in middle.'],['Leg guide layout','Captive collars local x=0.50 to 4.50. Lower guides at parent L-15.50 to L-13.00; upper guides at L-4.38 to L-0.60. Guide centre separation 11.76.'],['Pole stages','Steel outside diameters 12, 10, 8, 6 and 4; wall 0.50. Solid PA12 tip OD 2.50. Length 112.73 +/-0.03 per stage; 19.90 overlap; about 92.83 stroke per joint.'],['Pole guide layout','Child collar local z=0.50 to 5.50. Lower guide at parent L-14.40 to L-11.20. Upper guide from the CAD. Centre spacing about 10.85-10.91.'],['Sliding guide fits','Installed guide bores: child OD +0.03 to +0.05; nominal CAD +0.04. Specify retention and verify after fixing. Qualify fits for lint and intended temperature range.'],['Handle','OD 17.60 / shell bore 16.80. Steel station bands OD 17.60 / bore 12.00, 6.00 long. Key slot width 1.12; key OD 1.00. Guide bore nominal 17.66.'],['Pin and hinge fits','Index pin OD 2.00 -0.01; station bore OD 2.10 +0.02. Pivot OD 3.00; lug bore 3.06 and fork bore 3.05 nominal. Shop defines running fits and shims.'],['Folded clamp clearance','Outer nuts leave 0.20 nominal radial clearance to the handle. Require at least 0.10 after assembly. Check the complete folded envelope, including knurl and finish.']],y,[156,359],9.0)
para('CAD values may contain additional decimal places for assembly closure. The printed manufacturing lengths govern. The 112.73 mm rounded pole length changes nominal top height by less than 0.03 mm. Shop drawings must state all remaining tolerances.',y,size=9.0,color=MUTED)
C.showPage()

# 8: Materials and factory joins, no production authorization.
y=page(8,'Materials and joining','Obtain certificates for the actual stock, section sizes and heat-treated condition.')
y=table([['Part group','Specification / requirement'],['Hub, root lugs, all leg stages, pivots, index pin','17-4PH H1025. Procurement minimum yield: 1000 MPa. Machine and heat treat before final fit and bearing-face finish. Verify distortion and local notch condition.'],['Steel outer legs','Use the same H1025 stock/heat-treatment requirement. Finish and inspect long bores, thread roots and cross-pin holes. The stiffer outer stages replace A01 aluminium.'],['Pole and handle','304 stainless; screening modulus 193 GPa, procurement yield at least 170 MPa. Nominal pole wall 0.50 mm. Steel station bands are permanently joined to the shell and main pole.'],['Tungsten insert','W-Ni-Fe heavy alloy, nominal density 17.5 g/cm3. Separate pieces fit between steel station bands and end spacers. They are mechanically enclosed; no tungsten material carries the index pin load.'],['Clamp nuts','C36000 H02 brass; nominal density 8.5 g/cm3, certificate required. Thread and retention proof required. Alternative brass needs revised mass and process review.'],['Guides and split cones','POM. Guide retention must resist section pull-out. Cones are shown in an installed state; supplier develops free geometry and clamp force.'],['Flexible tip and marker','PA12; screening modulus 1.8 GPa, density 1.02 g/cm3. Amber flange OD 22.90 x 2.00; neck OD 11 x 3. Bond stem OD 1.40 x 3.50 into OD 1.45 hole.'],['Feet and internal pole drag rings','Round feet: silicone nominal 50A, amber, qualified adhesion/undercut retention. Pole drag-ring compound and compression need tuning. No internal leg drag rings remain.'],['Leaf / clip / washers','301 spring strip; leaf 0.15 x 4.00, certificate yield at least 1100 MPa. Develop the free set and return force. Wave washers use installed envelopes, not free-part drawings.'],['Factory threaded hardware','Pull head M2 x 0.4 and leaf screw M1.6 x 0.35; engagement at least 2.0. Secure at factory. Do not use threadlocker on user-operated clamp threads.']],y,[177,338],9.0)
y=head('Finish follows mechanical validation',y-5)
para('Quote the first unit without PVD, engraving or decorative coatings. Deburr all exposed edges and thread entries. Later finishes must not reduce running clearance, enlarge the folded nuts or contaminate the clamp contact surfaces.',y,size=9.4,color=MUTED)
C.showPage()

# 9: Load cases, strength and tipping limits.
y=page(9,'What the numbers establish','These are calculation screens, not measured performance or a full structural analysis.')
y=para(f'Weight = {R["mass"]["grams"]/1000:.3f} kg x 9.80665 = {R["mass"]["grams"]/1000*9.80665:.3f} N.<br/>Worst support margin = {T["minimum_margin_mm"]:.1f} mm; height used = 612 mm (unloaded, conservative).<br/><b>Static top tipping force = weight x margin / height = {T["tip_N"]:.3f} N ({T["tip_gf"]:.0f} gf).</b>',y)
y=para('This uses the triangle between the three foot centres on a level rigid floor, full extension and no sliding. It does not count boot width as extra support. Rug settling, tilt, friction and impact are outside this result. The 0.50 N target leaves positive calculated reactions in 24 directions.',y)
y=para(f'Ideal static leg settlement: {S["ideal_static_leg_settlement_mm"]:.2f} mm. Unloaded CAD height 612 mm gives an ideal loaded height of {R["height"]["estimated_ideal_loaded_height_mm"]:.2f} mm before boot compression and guide play. The physical standing target remains 610 +/-2 mm.',y,size=9.5)
y=table([['Load case / screen','Calculated result / requirement'],['Standing proof case','5 N downward hub force plus own weight, shared between three legs; also 3 N vertical at each complete foot in a separate fixture. The larger per-foot case governs.'],['Leg bending at 3 N per foot',f'Outer {S["outer_leg_stress_MPa"]:.1f} MPa; middle {S["middle_leg_stress_MPa"]:.1f} MPa; inner {S["inner_leg_stress_MPa"]:.1f} MPa. No leg keyways remain.'],['Pivot and heel-stop beam',f'3.00 mm pivot: {S["H1025_3_0mm_pivot_centre_load_bending_MPa"]:.1f} MPa. Heel-stop beam: {S["heel_stop_centre_point_load_beam_MPa"]:.1f} MPa. Ideal central-load beam assumptions.'],['Thread-root screen',f'Outer thread bending {S["outer_thread_root_bending_MPa"]:.1f} MPa. Middle thread combined bending and 0.06 N m torque: {S["middle_thread_root_combined_0_06Nm_MPa"]:.1f} MPa. Minimum root diameters 5.38 / 3.38.'],['Handle index at 20 N downward',f'Pin bending {K["pin_bending_screen_MPa"]:.1f} MPa; station average bearing {K["steel_station_average_bearing_MPa"]:.1f} MPa; hub guide-land bearing {K["hub_average_bearing_MPa"]:.1f} MPa.'],['Leaf at full guarded release',f'{S["leaf_release_screen_MPa"]:.1f} MPa including 0.10 mm free set; required strip yield at least 1100 MPa. Actual formed spring and fatigue are unproved.'],['Pole brush screen',f'Ideal force for 20 mm elastic tip deflection: {S["force_for_20mm_tip_bend_N"]:.3f} N. PA12 stress {S["PA12_stress_at_20mm_MPa"]:.1f} MPa. Return time and damping require the physical settled-return test.']],y,[177,338],9.0)
y=para('The listed metal beam/bearing screens use a 3x local-stress allowance, except the separately stated leaf screen. That allowance is not a validated notch factor. It does not replace contact analysis or tests of the complete hub, welds, formed collars, cones and retained guides.',y,size=9.3,color=MUTED)
para('A three-foot base avoids four-point rocking on an ideal floor. A soft rug can still compress unevenly. A flexible tip can yield under a gentle brush; it does not raise the static tipping threshold.',y,size=9.5)
C.showPage()

# 10: Shop actions and process release.
y=page(10,'Supplier review before fabrication','Quote one uncoated functional unit. Return manufacturing drawings before cutting the full sample.')
for title,body in [
 ('1. Check the local structure and tolerance stack','Review the notched hub, approximately 0.60 mm lower web, hinge ears, heel contacts and root joins. Perform a local stress/contact assessment or propose a strengthened detail. Confirm loaded heel angle and folded clearance at tolerance limits.'),
 ('2. Prove the clamp on coupons first','Build both joint sizes with actual threads and free cones. Demonstrate 20 N inward holding at no more than 0.06 N m hand torque. Validate the retaining lip, thread-root dimensions, knurl and wear. A failed coupon requires a change before the full unit.'),
 ('3. Define the handle joining sequence','The STEP handle is a joined assembly, not a part cut from a single billet. Fit the separate tungsten inserts between the steel station bands, main tube and outer shell. Join the steel bands and closures without distorting the two station bores. Prove the key and guides.'),
 ('4. Define all captive connections','Install the nut and cone before forming each parent lip. Assemble each telescoping child before forming its parent mouth. Define guide fixing, shoe swages, boot moulding and cap bonding. Retention must remain valid with all stages at their stops.'),
 ('5. Assemble the release mechanism','Insert the index pin, fit the guard, install its captive return clip, clamp the preformed leaf and fit the secured M2 pull head last. Verify tool access, inward seating at both stations and the 2.15 mm hard stop.'),
 ('6. Keep the carry sleeve separate','Quote an optional lined zip sleeve for the measured completed body. Minimum usable round internal space: 145 x 35 mm. Target external envelope: at most 150 x 40 x 40 mm. Shop develops and trials the sewing pattern; sleeve size and mass are not verified.')]:
 y=head(title,y);y=para(body,y,size=9.5,gap=15)
y=head('Reference basis',y)
y=para('<link href="https://www.carpentertechnology.com/hubfs/7407324/Material%20Saftey%20Data%20Sheets/Custom%20630%20%2817-4%20PH%29.pdf" color="#277177">Carpenter Custom 630 datasheet</link>: H1025 reference strength/toughness; published values are typical, not a certificate.<br/><link href="https://www.tungsten.com/material-info/tungsten-heavy-alloy-w-ni-fe-cu" color="#277177">Midwest Tungsten heavy-alloy table</link>: nominal 17.5 g/cm3.<br/><link href="https://www.ensingerplastics.com/en/shapes/pa12-tecamid-12-natural" color="#277177">Ensinger TECAMID 12</link>: PA12 reference modulus/density.<br/><link href="https://alloys.copper.org/alloy/C36000" color="#277177">Copper Development Association C36000</link>: nominal brass density.',y,size=8.8,color=MUTED)
C.showPage()

# 11: Measured acceptance, no fabricated pass status.
y=page(11,'Physical tests still required','Every result below is NOT RUN. Record measurements and photos. Failure blocks production.')
y=table([['Test','Acceptance / evidence'],['Size and initial standing','Body fits a 140 x 35 mm round gauge; mass within 5% of CAD. On a hard floor: all three boots contact; height 610 +/-2 mm; cap within 5 mm of the vertical hub axis. Verify folded nut clearance >=0.10 mm.'],['Load path and strength','5 N downward hub load for 10 s without leg fold or damage. Each complete leg also takes 3 N vertical foot load on a fixture. Check loaded heel contact and return geometry.'],['Locked leg axial test','At <=0.06 N m tightening torque, each slider withstands 20 N inward axial fixture load for 10 s; movement <=0.5 mm. Test each stage separately. Repeat after endurance and lint exposure. This is not an impact rating.'],['Captive joints and nuts','20 N pull-out at each pole joint, leg stage, handle and captive nut. No release or damage. Verify cones remain captive when loosened and both guide sets remain fixed.'],['Index and attachments','20 N downward handle load at use station; 10 N outward head load against guard. Pin must return by itself at both stations. Shoes and boots withstand 20 N pull-off; cap 30 N.'],['Actual floor stability','0.50 N horizontal cap force for 5 s in 12 directions on hard floor and intended dry rug. No tip, slip or slider retraction. Record pile, uneven settling and initial tilt. Stop the release if the rug fails.'],['Brush and settled return','20 mm cap deflection, four directions, ten repetitions each. By 3 s the cap stays within 5 mm of its starting position for one full second. No permanent lean or joint slip.'],['Operating force / hand setup','After 50 run-in cycles: unlocked leg force <=2 N; steel pole drag 1-2.5 N; PA12 joint 0.15-0.30 N. Hinge transport torque 0.025-0.050 N m; legs stay open when lifted. Confirm six nuts are usable with normal fingers.'],['Endurance','First sample: 200 complete cycles. Before production: three units, 10000 cycles each, with representative rug lint/dust. Repeat the size, clearance, drag, clamp hold, pull, top push and settled-return checks.'],['Carry and visibility','Test actual pocket and sleeve fit at full mass. Check cap and amber feet at 3 m. Inspect scuffing after 200 packing cycles. Closed unit in its trial sleeve: 0.8 m drop on cap, bottom and four sides; no loose/sharp parts and all functions pass.']],y,[154,361],9.0)
para('The religious minimum height is outside this engineering release; confirm 610 mm for the intended use. Production also requires approved manufacturing drawings, material/process records and a passed preproduction trial, not merely one CAD or prototype pass.',y,size=9.1,color=MUTED)
C.showPage()

# 12: True-size evidence and matching handoff.
y=page(12,'Check the carry size on paper','Print at 100%, with fit-to-page off. Check the 50 mm calibration bar before comparing size.')
ptmm=72/25.4;C.setFillColor(LIGHT);C.setStrokeColor(LINE);C.roundRect(42,240,72*ptmm,147*ptmm,10,fill=1,stroke=1)
text('147 x 72 mm phone outline',45,220,9,MUTED)
image('view_closed_front.png',350,232,152*ptmm/3,152*ptmm)
text('CAD front view / 1:1',349,220,9,MUTED)
C.setStrokeColor(INK);C.setLineWidth(1.1);C.line(42,200,42+50*ptmm,200);C.line(42,194,42,206);C.line(42+50*ptmm,194,42+50*ptmm,206);text('50 mm calibration bar',42,181,9)
y=164
y=para(f'Closed body: {P["length_mm"]:.1f} mm long; round packing bound {P["diameter_bound_mm"]:.1f} mm; about {R["mass"]["grams"]:.0f} g. The front view is narrower than the round bound. The archive includes a nonfunctional 139 x 34 mm printed carry-size dummy. Add removable weight to match the CAD body mass; it does not test the mechanism.',y,size=9.1)
para(f'Send this brief with <b>QALAM_P7_A02_Prototype_CAD.zip</b>. It contains {len(R["BOM"])} individual physical parts, two STEP assemblies, BOM, rebuild sources and the check report. {R["sampled_pose_count"]} sampled poses passed nominal checks. These are not continuous-sweep, tolerance, fatigue or physical results. <b>Use for supplier review and an engineering sample. Do not start production.</b>',y,size=9.1,color=MUTED)
C.showPage();C.save();print(FILE,flush=True)
