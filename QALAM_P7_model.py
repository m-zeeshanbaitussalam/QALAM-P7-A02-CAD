"""P7-A02 nominal CAD, mm. Engineering revision; no physical sample exists.
Down-folding legs load fixed heel stops. A captive weighted handle slides in
the hub, then indexes with a positive pin. Six captive pole stages, three
three-stage legs. Installed seal/wave-washer envelopes do not predict drag.
Threads are smooth nominal envelopes. Welds and forming need shop review.
"""
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
import math,json,itertools,hashlib
import cadquery as cq
ROOT=Path(__file__).resolve().parent
REV='P7-A02'; G=9.80665
SS=7.9; PH=7.8; AL=2.70; WHA=17.5; PA=1.02; POM=1.41; EL=1.15; BRASS=8.5
ANGLE=-12.; ROOT_R=12.8
LEG_L=100.; MID_L=96.; TIP_L=90.; LEG_OVERLAP=20.
FULL_LEG=LEG_L-20+MID_L-20+TIP_L
LEG_OD=5.5; LEG_ID=4.3; MID_OD=3.8; MID_ID=3.0; TIP_OD=2.4
MID_STOW=15.; TIP_STOW=21.
FOOT_R=4.0; RELEASE=2.05; HARD_RELEASE=2.15
HINGE_Z=FULL_LEG*math.sin(math.radians(12))+FOOT_R
OPEN_BASE=-25.
OVERLAP=19.9; CAP_H=5.0; TARGET_H=610.; UNLOADED_H=612.
TUBE_L=(UNLOADED_H-HINGE_Z-OPEN_BASE+5*OVERLAP-CAP_H)/6
CLOSED_BASE=6.4-TUBE_L-3.; BASE_STROKE=OPEN_BASE-CLOSED_BASE
CLOSED_PIN_Z=-8.-CLOSED_BASE
STATIONS=(17.,CLOSED_PIN_Z)
ODS=[12.,10.,8.,6.,4.,2.5]; WALL=.50
GRAPHITE=(.27,.29,.31); METAL=(.64,.66,.68); RUBBER=(.13,.14,.15)
AMBER=(.88,.49,.08); POLY=(.36,.38,.40)

def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
def cyl(r,h,o=(0,0,0),axis=(0,0,1)):
    return cq.Workplane().newObject([cq.Solid.makeCylinder(r,h,cq.Vector(*o),cq.Vector(*axis))])
def ring(ro,ri,z0,z1):return cyl(ro,z1-z0,(0,0,z0)).cut(cyl(ri,z1-z0+.2,(0,0,z0-.1)))
def rz(s,phi):return s.rotate((0,0,0),(0,0,1),float(phi))
def world(s):return s.translate((0,0,HINGE_Z))
def leg_pose(s,phi,theta):return world(rz(s.rotate((0,0,0),(0,1,0),-float(theta)).translate((ROOT_R,0,0)),phi))

@dataclass
class Part:
    name:str; shape:cq.Workplane; density:float; role:str; color:tuple

def heel_stop():
    # The backward heel descends when floor force tries to raise the leg.
    a,b=9.80,10.80
    z=lambda x: -math.tan(math.radians(12))*(x-ROOT_R)-1.8/math.cos(math.radians(12))
    return cq.Workplane('XZ').polyline([(a,-4.8),(b,-4.8),(b,z(b)),(a,z(a))]).close().extrude(6.2).translate((0,3.1,0))

def hub_shape():
    s=ring(11.3,9.35,-24.98,6.2)
    s=s.union(rz(cyl(2.5,3.65,(9.0,0,-8.),(1,0,0)),60))
    s=s.union(rz(cyl(1.5,.85,(11.,0,4.8),(1,0,0)),60))
    for phi in (0.,120.,240.):
        for y0,y1 in [(-3.55,-2.80),(2.80,3.55)]:
            ear=box(10.,14.5,y0,y1,-3.,1.6).union(cyl(2.5,y1-y0,(ROOT_R,y0,0),(0,1,0)))
            ear=ear.cut(cyl(1.525,y1-y0+.2,(ROOT_R,y0-.1,0),(0,1,0)))
            ear=ear.cut(cyl(1.90,.36,(ROOT_R,y0 if y0<0 else y1-.35,0),(0,1,0)))
            s=s.union(rz(ear,phi))
        s=s.cut(rz(cyl(2.85,40.,(ROOT_R,0,-30)),phi))
        s=s.cut(rz(box(9.2,18.,-2.80,2.80,-8.,6.3),phi))
        s=s.union(rz(heel_stop(),phi))
        s=s.cut(rz(cyl(1.525,8.,(ROOT_R,-4.,0),(0,1,0)),phi))
        for y in (-3.56,3.2):s=s.cut(rz(cyl(1.90,.36,(ROOT_R,y,0),(0,1,0)),phi))
    s=s.cut(rz(cyl(1.05,4.0,(8.9,0,-8.),(1,0,0)),60))
    s=s.cut(rz(cyl(1.60,2.85,(9.9,0,-8.),(1,0,0)),60))
    s=s.cut(rz(cyl(2.1,.32,(12.65,0,-8.),(1,0,0)),60))
    s=s.cut(rz(cyl(.85,2.8,(9.2,0,4.8),(1,0,0)),60))
    s=s.cut(rz(cyl(.52,2.5,(9.1,0,-18.),(1,0,0)),180))
    return s

def base_guide(a,b):
    s=ring(9.34,8.83,a,b)
    for phi in (0.,120.,240.):s=s.cut(rz(cyl(2.82,b-a+.2,(ROOT_R,0,a-.1)),phi))
    s=s.cut(rz(cyl(2.50,3.65,(9.,0,-8.),(1,0,0)),60))
    return s

def root_lug():
    s=box(-2.6,5.,-2.5,2.5,-1.8,1.4)
    s=s.union(cyl(2.5,5.,(0,-2.5,0),(0,1,0)))
    nose=cyl(2.75,5.,(0,0,0),(1,0,0)).intersect(box(-.1,5.1,-2.5,2.5,-3,3))
    s=s.union(nose).union(cyl(2.13,5.,(5.,0,0),(1,0,0)))
    s=s.cut(box(-3.,5.,-2.6,2.6,-3.,-1.8))
    s=s.cut(cyl(1.53,5.2,(0,-2.6,0),(0,1,0)))
    return s.cut(cyl(.425,5.,(7.5,-2.5,0),(0,1,0)))

def parent_leg(length,od,id,child_od,child_id=None):
    start=5. if length==LEG_L else 0.
    s=cyl(od/2,length-start,(start,0,0),(1,0,0)).cut(cyl(id/2,length-start+.2,(start-.1,0,0),(1,0,0)))
    s=s.union(cyl(od/2,.6,(length-.6,0,0),(1,0,0)).cut(cyl((child_od+.10)/2,.8,(length-.7,0,0),(1,0,0))))
    # Integral threaded boss and post-assembly formed capture lip.
    td=6. if length==LEG_L else 4.
    boss=cyl(td/2,6.7,(length-7.,0,0),(1,0,0)).cut(cyl(id/2,6.9,(length-7.1,0,0),(1,0,0)))
    lip=cyl((td+.20)/2,.25,(length-.15,0,0),(1,0,0)).cut(cyl((child_od+.10)/2,.45,(length-.25,0,0),(1,0,0)))
    s=s.union(boss).union(lip)
    if length==LEG_L:return s.cut(cyl(.425,5.6,(7.5,-2.8,0),(0,1,0)))
    collar=LEG_ID-.10
    flare_id=math.sqrt(id**2+collar**2-od**2)
    s=s.union(cyl(collar/2,4.,(.5,0,0),(1,0,0)).cut(cyl(id/2,4.2,(.4,0,0),(1,0,0))))
    s=s.cut(cyl(flare_id/2,3.4,(.8,0,0),(1,0,0)))
    return s

def tip_leg():
    s=cyl(TIP_OD/2,TIP_L,(0,0,0),(1,0,0)).union(cyl((MID_ID-.1)/2,4.,(.5,0,0),(1,0,0)))
    for a,b in [(TIP_L-4.3,TIP_L-3.1),(TIP_L-2.3,TIP_L-1.1)]:
        s=s.cut(cyl(1.3,b-a,(a,0,0),(1,0,0)).cut(cyl(1.03,b-a+.2,(a-.1,0,0),(1,0,0))))
    return s

def leg_guide(length,id,child_od,upper):
    c=length-5.;a,b=(length-4.38,length-.6) if upper else (length-15.5,length-13.)
    s=cyl((id-.02)/2,b-a,(a,0,0),(1,0,0)).cut(cyl((child_od+.04)/2,b-a+.2,(a-.1,0,0),(1,0,0)))
    return s
def leg_drag(length,id,child_od):
    r=(id+child_od)/4;rad=(id-child_od)/4;c=length-5.
    s=cq.Workplane('XZ').center(r,c).ellipse(rad,.54).revolve(360,(-r,-c),(-r,1-c))
    return s.rotate((0,0,0),(0,1,0),90.)

def sphere(r,o):
    return cq.Workplane().newObject([cq.Solid.makeSphere(r,cq.Vector(*o),angleDegrees1=-90,angleDegrees2=90)])

def foot_parts(end):
    # Axisymmetric shoe and a 2 mm nominal elastomer tread at the ground point.
    p=sphere(2.,(end,0,0)).union(cyl(1.9,6.,(end-6.,0,0),(1,0,0)))
    p=p.cut(cyl(1.22,6.01,(end-6.01,0,0),(1,0,0)))
    for a,b in [(end-4.2,end-3.2),(end-2.2,end-1.2)]:
        p=p.union(cyl(1.24,b-a,(a,0,0),(1,0,0)).cut(cyl(1.10,b-a+.2,(a-.1,0,0),(1,0,0))))
    # A mechanical undercut in the steel nose captures the moulded boot.
    p=p.cut(cyl(2.1,.5,(end-1.4,0,0),(1,0,0)).cut(cyl(1.7,.7,(end-1.5,0,0),(1,0,0))))
    boot=sphere(FOOT_R,(end,0,0)).cut(p).cut(cyl(1.22,4.1,(end-4.05,0,0),(1,0,0)))
    return p,boot

def leg_clamp(length,child_od,stage,unlock=0.):
    # Threads shown as smooth major-diameter envelopes, not tool-ready helices.
    td,nd=(6.,7.6) if stage==0 else (4.,6.5)
    big,small=(5.8,5.2) if stage==0 else (3.8,3.2)
    a,b=length+.4,length+3.4
    cone=cq.Workplane().newObject([cq.Solid.makeCone(big/2,small/2,b-a,cq.Vector(a,0,0),cq.Vector(1,0,0))])
    collet=cone.union(cyl((td+.20)/2,.30,(length+.10,0,0),(1,0,0)))
    collet=collet.cut(cyl(child_od/2,3.5,(length,0,0),(1,0,0)))
    # One axial slit leaves a single connected C section. Installed ID contacts rod.
    collet=collet.cut(box(length, b+.10,0,td,-.20,.20))
    nut=cyl(nd/2,9.4,(length-5.8,0,0),(1,0,0))
    nut=nut.cut(cyl((td+.04)/2,4.9,(length-5.9,0,0),(1,0,0)))
    nut=nut.cut(cyl((td+.24)/2,1.4,(length-1.,0,0),(1,0,0)))
    nut=nut.cut(cone).cut(cyl(small/2,.30,(b,0,0),(1,0,0)))
    return collet,nut.translate((unlock,0,0))

def mast_stage(i):
    od=ODS[i];c=.5
    if i==5:s=cyl(od/2,TUBE_L).union(cyl((ODS[i-1]-2*WALL-.10)/2,5.,(0,0,c)))
    else:
        s=ring(od/2,(od-2*WALL)/2,0,TUBE_L)
        if i:
            flare=ODS[i-1]-2*WALL-.10;fid=math.sqrt((od-2*WALL)**2+flare**2-od**2)
            s=s.union(ring(flare/2,(od-2*WALL)/2,c,c+5.))
            s=s.cut(cyl(fid/2,4.4,(0,0,c+.30)))
        s=s.union(ring(od/2,(ODS[i+1]+.10)/2,TUBE_L-.6,TUBE_L))
    if i==5:s=s.cut(cyl(.725,3.51,(0,0,TUBE_L-3.5)))
    if i==0:
        # Factory welded steel handle assembly. Ballast is a separate captive part.
        s=s.union(ring(8.8,8.4,0,TUBE_L-.40)).union(cyl(9.25,.6,(0,0,-.6)))
        for a,b in [(.0,.8),(100.8,101.6),(TUBE_L-2.,TUBE_L-1.2)]:s=s.union(ring(8.4,6.,a,b))
        # Full steel annular backing at both stations: radial wall 2.80 mm.
        for z in STATIONS:s=s.union(ring(8.8,6.,z-3.,z+3.))
        for z in STATIONS:s=s.cut(rz(cyl(1.05,2.3,(6.8,0,z),(1,0,0)),60))
        s=s.cut(rz(box(8.38,9.2,-.56,.56,2.,TUBE_L-.39),180))
    return s

def ballast():
    s=ring(8.35,6.03,.8,100.8)
    for z in STATIONS:s=s.cut(rz(cyl(1.05,2.3,(6.8,0,z),(1,0,0)),60))
    for z in STATIONS:s=s.cut(cyl(8.5,6.,(0,0,z-3.)))
    return s

def mast_bearing(i,upper):
    parent,child=ODS[i],ODS[i+1];gap=(parent-2*WALL-child)/2;rad=gap/2;ax=((gap+.08)/2)**2/rad;c=TUBE_L-3.6
    a,b=(c+ax+.08,TUBE_L-.6) if upper else (TUBE_L-OVERLAP+5.5,TUBE_L-OVERLAP+8.7)
    return ring((parent-2*WALL-.02)/2,(child+.04)/2,a,b)
def mast_drag(i):
    parent,child=ODS[i],ODS[i+1];gap=(parent-2*WALL-child)/2;rad=gap/2;ax=((gap+.08)/2)**2/rad;c=TUBE_L-3.6
    r=child/2+rad
    return cq.Workplane('XZ').center(r,c).ellipse(rad,ax).revolve(360,(-r,-c),(-r,1-c))

def index_leaf(release=0.):
    points=[(11.85,6.),(11.85,3.),(13.60+release,-6.),(13.60+release,-10.5),
            (13.75+release,-10.5),(13.75+release,-6.),(12.00,3.),(12.00,6.)]
    s=cq.Workplane('XZ').polyline(points).close().extrude(4.).translate((0,2.,0))
    s=s.cut(cyl(.85,2.,(11.5,0,4.8),(1,0,0)))
    return rz(s.cut(cyl(1.05,2.,(13.1+release,0,-8.),(1,0,0))),60)
def index_pin(release=0.):
    s=cyl(1.,8.95,(7.0+release,0,-8.),(1,0,0)).union(cyl(1.5,.6,(9.9+release,0,-8.),(1,0,0)))
    s=s.cut(cyl(1.05,.24,(13.4+release,0,-8.),(1,0,0)).cut(cyl(.8,.44,(13.3+release,0,-8.),(1,0,0))))
    return rz(s,60)
def return_clip(release=0.):
    s=cyl(1.7,.2,(13.4+release,0,-8.),(1,0,0)).cut(cyl(.81,.4,(13.3+release,0,-8.),(1,0,0)))
    s=s.cut(box(13.3+release,13.7+release,-.70,.70,-10.,-8.))
    return rz(s,60)

FRAME=hub_shape(); LUG=root_lug()
@lru_cache(None)
def parts(state='deployed',angles=None,leg_ext=None,pole_ext=None,base_ext=None,release=0.,clamp_unlock=0.):
    closed=state=='stowed';angles=angles if angles is not None else ((-90.,)*3 if closed else (ANGLE,)*3)
    le=leg_ext if leg_ext is not None else ((0.,0.)*3 if closed else (1.,1.)*3)
    pe=(0. if closed else 1.) if pole_ext is None else pole_ext
    be=(0. if closed else 1.) if base_ext is None else base_ext
    base=CLOSED_BASE+BASE_STROKE*be
    ps=[Part('B01_Fixed_hub_and_heel_stops',world(FRAME),PH,'frame',GRAPHITE),
        Part('B02_Lower_slide_guide',world(base_guide(-24.98,-21.)),POM,'guide',RUBBER),
        Part('B03_Upper_slide_guide',world(base_guide(-14.,-10.25)),POM,'guide',RUBBER),
        Part('B04_Permanent_slide_key',world(rz(cyl(.5,2.65,(8.5,0,-18.),(1,0,0)),180)),PH,'hardware',METAL),
        Part('K01_Release_leaf',world(index_leaf(release)),7.8,'spring',METAL),
        Part('K06_Captive_return_clip',world(return_clip(release)),7.8,'spring',METAL),
        Part('K02_Positive_index_pin',world(index_pin(release)),PH,'hardware',METAL)]
    guard=cyl(2.09,.55,(12.65,0,-8.),(1,0,0)).cut(cyl(1.05,.75,(12.55,0,-8.),(1,0,0)))
    head=cyl(2.,2.1,(13.87+release,0,-8.),(1,0,0)).cut(cyl(1.,2.3,(13.86+release,0,-8.),(1,0,0)))
    bolt=cyl(.8,2.20,(9.8,0,4.8),(1,0,0)).union(cyl(1.4,.5,(12.0,0,4.8),(1,0,0)))
    ps.extend([Part('K03_Pin_guard',world(rz(guard,60)),SS,'hardware',METAL),
        Part('K04_Factory_M2_pull_head',world(rz(head,60)),SS,'hardware',METAL),
        Part('K05_Factory_M1_6_leaf_screw',world(rz(bolt,60)),SS,'hardware',METAL)])
    for i,phi in enumerate((0.,120.,240.)):
        th=angles[i];a,b=le[2*i:2*i+2]
        mid=MID_STOW+(LEG_L-20-MID_STOW)*a;tip=TIP_STOW+(MID_L-20-TIP_STOW)*b;end=mid+tip+TIP_L
        pfx=f'L{i+1}'
        ps.extend([Part(pfx+'A_Root_lug',leg_pose(LUG,phi,th),PH,'root',GRAPHITE),
            Part(pfx+'B_Outer_leg',leg_pose(parent_leg(LEG_L,LEG_OD,LEG_ID,MID_OD),phi,th),PH,'leg',GRAPHITE),
            Part(pfx+'C_Root_cross_pin',leg_pose(cyl(.4,5.3,(7.5,-2.65,0),(0,1,0)),phi,th),SS,'hardware',METAL)])
        riv=cyl(1.50,6.4,(ROOT_R,-3.2,0),(0,1,0)).union(cyl(1.85,.35,(ROOT_R,-3.55,0),(0,1,0))).union(cyl(1.85,.35,(ROOT_R,3.2,0),(0,1,0)))
        ps.append(Part(pfx+'D_Permanent_pivot',world(rz(riv,phi)),PH,'hardware',METAL))
        for side in (-1,1):
            y=2.5 if side==1 else -2.7
            washer=cyl(2.,.2,(0,y,0),(0,1,0)).cut(cyl(1.53,.4,(0,y-.1,0),(0,1,0)))
            wave=cyl(2.,.1,(0,2.7 if side==1 else -2.8,0),(0,1,0)).cut(cyl(1.53,.3,(0,2.6 if side==1 else -2.9,0),(0,1,0)))
            ps.extend([Part(pfx+('W_plus' if side==1 else 'W_minus'),leg_pose(washer,phi,th),POM,'washer',RUBBER),Part(pfx+('V_plus' if side==1 else 'V_minus'),leg_pose(wave,phi,th),7.8,'spring',METAL)])
        ps.extend([Part(pfx+'E_Middle_leg',leg_pose(parent_leg(MID_L,MID_OD,MID_ID,TIP_OD).translate((mid,0,0)),phi,th),PH,'leg',GRAPHITE),
            Part(pfx+'F_Inner_leg',leg_pose(tip_leg().translate((mid+tip,0,0)),phi,th),PH,'leg',METAL)])
        foot,pad=foot_parts(end)
        ps.extend([Part(pfx+'G_Swaged_shoe',leg_pose(foot,phi,th),SS,'shoe',GRAPHITE),Part(pfx+'H_Sole_pad',leg_pose(pad,phi,th),EL,'pad',AMBER)])
        for j,(ln,id,child,shift) in enumerate([(LEG_L,LEG_ID,MID_OD,0),(MID_L,MID_ID,TIP_OD,mid)]):
            for up in (False,True):ps.append(Part(pfx+f'J{j}'+('U' if up else 'L')+'_guide',leg_pose(leg_guide(ln,id,child,up).translate((shift,0,0)),phi,th),POM,'guide',RUBBER))
            collet,nut=leg_clamp(ln,child,j,clamp_unlock)
            ps.extend([Part(pfx+f'Q{j}C_Split_collet',leg_pose(collet.translate((shift,0,0)),phi,th),POM,'collet',POLY),
                       Part(pfx+f'Q{j}N_Captive_clamp_nut',leg_pose(nut.translate((shift,0,0)),phi,th),BRASS,'clamp',(.65,.51,.26))])
        plug=cyl(1.49,2.,(mid+TIP_STOW-2.02,0,0),(1,0,0))
        ps.append(Part(pfx+'I_Inner_retract_stop',leg_pose(plug,phi,th),POM,'stop',RUBBER))
    for i in range(6):
        z=base+i*(TUBE_L-OVERLAP)*pe
        ps.append(Part(f'T{i+1:02}_'+('Weighted_handle' if i==0 else 'PA12_tip' if i==5 else 'Stainless_stage'),world(mast_stage(i).translate((0,0,z))),PA if i==5 else SS,'pole',POLY if i==5 else GRAPHITE))
        if i<5:
            for up in (False,True):ps.append(Part(f'M{i+1}'+('U' if up else 'L')+'_guide',world(mast_bearing(i,up).translate((0,0,z))),POM,'guide',RUBBER))
            ps.append(Part(f'M{i+1}R_Internal_drag',world(mast_drag(i).translate((0,0,z))),EL,'drag',RUBBER))
    for k,solid in enumerate(sorted(ballast().val().Solids(),key=lambda q:q.Center().z)):
        ps.append(Part(f'T01B{k+1}_Captive_tungsten_ballast',world(cq.Workplane().newObject([solid]).translate((0,0,base))),WHA,'ballast',METAL))
    z=base+5*(TUBE_L-OVERLAP)*pe+TUBE_L
    flange=cyl(11.45,2.,(0,0,z+3.)).edges('%CIRCLE').fillet(.20)
    cap=cyl(5.5,3.,(0,0,z)).union(flange).union(cyl(.70,3.5,(0,0,z-3.5)))
    ps.append(Part('C01_Amber_marker',world(cap),PA,'cap',AMBER))
    return ps

def compound(ps):return cq.Compound.makeCompound([p.shape.val() for p in ps])
@lru_cache(None)
def bounds(s):return s.val().BoundingBox()
def overlap(a,b):
    aa,bb=bounds(a),bounds(b)
    if aa.xmax<=bb.xmin+1e-7 or bb.xmax<=aa.xmin+1e-7 or aa.ymax<=bb.ymin+1e-7 or bb.ymax<=aa.ymin+1e-7 or aa.zmax<=bb.zmin+1e-7 or bb.zmax<=aa.zmin+1e-7:return 0.
    return sum(max(0,s.Volume()) for s in a.val().intersect(b.val()).Solids())
def geometry(state):
    ps=parts(state);bb=compound(ps).BoundingBox();invalid=[];hits=[]
    for p in ps:
        if not p.shape.val().isValid() or len(p.shape.val().Solids())!=1:invalid.append([p.name,len(p.shape.val().Solids())])
    for a,b in itertools.combinations(ps,2):
        v=overlap(a.shape,b.shape)
        if v>1e-5:hits.append([a.name,b.name,round(v,6)])
    return dict(bbox_mm=[bb.xlen,bb.ylen,bb.zlen],bounds_mm=[bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax],invalid=invalid,interferences_mm3=hits)

def export_all():
    checks={'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    for state in ('deployed','stowed'):
        g=geometry(state);print(state,json.dumps(g),flush=True)
        assert not g['invalid'] and not g['interferences_mm3'],g
        checks[state]=g
        asm=cq.Assembly(name='QALAM_'+REV+'_'+state)
        for p in parts(state):asm.add(p.shape,name=p.name,color=cq.Color(*p.color))
        asm.save(str(ROOT/f'QALAM_P7_{state.upper()}.step'))
    (ROOT/'_static_checks.json').write_text(json.dumps(checks,indent=2))
    pd=ROOT/'parts';pd.mkdir(exist_ok=True)
    for p in parts():cq.exporters.export(p.shape,str(pd/(p.name+'.step')))
    meshes={}
    for state in ('deployed','stowed'):
        meshes[state]=[]
        for p in parts(state):
            v,f=p.shape.val().tessellate(.16,.28)
            meshes[state].append(dict(n=p.name,role=p.role,color=p.color,v=[[q.x,q.y,q.z] for q in v],f=f))
    (ROOT/'_meshes.json').write_text(json.dumps(meshes,separators=(',',':')))
if __name__=='__main__':export_all()
