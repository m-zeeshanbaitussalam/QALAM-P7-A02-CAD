"""Nominal geometry, sampled motion and elementary strength/stability screens.
No physical tests. No continuous sweep, contact FEA, tolerance or life proof.
"""
from pathlib import Path
import math,json,csv,hashlib
import numpy as np
import QALAM_P7_model as m
ROOT=Path(__file__).resolve().parent;TOL=1e-5
def cross_check(moving,fixed,boxes=None):
    out=[];boxes=boxes if boxes is not None else [p.shape.val().BoundingBox() for p in fixed]
    for a in moving:
        aa=a.shape.val().BoundingBox()
        for b,bb in zip(fixed,boxes):
            if aa.xmax<=bb.xmin+1e-7 or bb.xmax<=aa.xmin+1e-7 or aa.ymax<=bb.ymin+1e-7 or bb.ymax<=aa.ymin+1e-7 or aa.zmax<=bb.zmin+1e-7 or bb.zmax<=aa.zmin+1e-7:continue
            v=sum(max(0,q.Volume()) for q in a.shape.val().intersect(b.shape.val()).Solids())
            if v>TOL:out.append([a.name,b.name,round(v,6)])
    return out
def shift(p,v):return m.Part(p.name,p.shape.translate(v),p.density,p.role,p.color)
def rotate(p,o,e,a):return m.Part(p.name,p.shape.rotate(o,e,float(a)),p.density,p.role,p.color)
def mass(ps):
    gs=np.array([p.shape.val().Volume()*p.density/1000 for p in ps]);cs=np.array([[p.shape.val().Center().x,p.shape.val().Center().y,p.shape.val().Center().z] for p in ps])
    return float(gs.sum()),((gs[:,None]*cs).sum(axis=0)/gs.sum()).tolist()
def motion(label,ps,moves,transform,samples,results):
    moving=[p for p in ps if moves(p)];fixed=[p for p in ps if not moves(p)];boxes=[p.shape.val().BoundingBox() for p in fixed];hits=[]
    for t in samples:
        h=cross_check([transform(p,float(t)) for p in moving],fixed,boxes)
        if h:hits.append({'position':float(t),'hits':h})
    r={'name':label,'samples':len(samples),'maximum_step':float(max(abs(np.diff(samples)))),'conflicts':hits};results.append(r)
    print(label,len(samples),'samples',len(hits),'conflicts',json.dumps(hits[:2]),flush=True)
    assert not hits,(label,hits[:2])
    return fixed+[transform(p,float(samples[-1])) for p in moving]
def telescope(order,results):
    ps=m.parts('deployed',pole_ext=0.)
    for j in order:
        def moves(p):
            if p.role=='cap':return True
            if p.name.startswith('T') and p.name[1:3].isdigit():return int(p.name[1:3])>j+1
            if p.name.startswith('M'):return int(p.name[1])>j+1
            return False
        ps=motion(f'pole joint {j+1} / '+('inner first' if order[0]==4 else 'outer first'),ps,moves,lambda p,t:shift(p,(0,0,t)),sorted(set(np.linspace(0,m.TUBE_L-m.OVERLAP,20).tolist()+[.05,.2,.5,m.TUBE_L-m.OVERLAP-.05])),results)

def run():
    r={'revision':m.REV,'status':'UNBUILT ENGINEERING PROTOTYPE. Nominal checks only. Not a production release.'}
    cache=json.loads((ROOT/'_static_checks.json').read_text());assert cache['source_sha256']==hashlib.sha256((ROOT/'QALAM_P7_model.py').read_bytes()).hexdigest()
    r['geometry']={s:cache[s] for s in ('deployed','stowed')}
    for s,g in r['geometry'].items():assert not g['invalid'] and not g['interferences_mm3'],(s,g)
    dm,dc=mass(m.parts());sm,sc=mass(m.parts('stowed'));assert abs(dm-sm)<.001
    r['mass']={'grams':dm,'deployed_cog_mm':dc,'stowed_cog_mm':sc,'basis':'CAD volume x specified density. Finish, adhesive and case excluded.'}
    def material(p):
        if p.role=='spring':return '301 spring stainless; certified strip required'
        return {m.PH:'17-4PH H1025; certified yield >=1000 MPa',m.SS:'304 stainless',m.AL:'6061-T6',m.WHA:'W-Ni-Fe heavy alloy 17.5 g/cm3',m.PA:'PA12',m.POM:'POM',m.EL:'elastomer compound to qualify',m.BRASS:'C36000 H02 brass; certified stock'}[p.density]
    bom=[{'part':p.name,'role':p.role,'material':material(p),'material_density_g_cm3':p.density,'mass_g':round(p.shape.val().Volume()*p.density/1000,4)} for p in m.parts()]
    r['BOM']=bom
    with (ROOT/'QALAM_P7_BOM.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(bom[0]));w.writeheader();w.writerows(bom)
    clearance=[]
    packed=m.parts('stowed');body=next(p for p in packed if p.name=='T01_Weighted_handle')
    for p in packed:
        if 'Q0N_' in p.name:
            d=p.shape.val().distance(body.shape.val());assert d>.19,(p.name,'folded clearance',d)
            clearance.append({'part':p.name,'minimum_to_handle_mm':d})
    r['folded_clamp_clearances']=clearance
    r['leg_fits']={'overlap_mm':20.,'guide_nominal_diametral_clearance_mm':.04,'collar_local_start_end_mm':[.5,4.5],'lower_guide_from_parent_tip_mm':[15.5,13.],'guide_centre_separation_mm':11.76,'body_to_folded_outer_nut_nominal_clearance_mm':.20}
    motions=[];angles=[-90.]*3
    for state in ('stowed','deployed'):
        cps=m.parts(state)
        theta=-90. if state=='stowed' else m.ANGLE
        for i,phi in enumerate((0.,120.,240.)):
            v=(math.cos(math.radians(theta))*math.cos(math.radians(phi)),math.cos(math.radians(theta))*math.sin(math.radians(phi)),math.sin(math.radians(theta)))
            for j in (0,1):
                name=f'L{i+1}Q{j}N_Captive_clamp_nut'
                motion(f'{state}: leg {i+1} clamp {j+1} loosens 1.2 turns',cps,lambda p:p.name==name,lambda p,t:shift(p,tuple(x*t for x in v)),np.linspace(0,.6,13),motions)

    for i,phi in enumerate((0.,120.,240.)):
        ps=m.parts('stowed',angles=tuple(angles));a=math.radians(phi);o=(m.ROOT_R*math.cos(a),m.ROOT_R*math.sin(a),m.HINGE_Z);end=(o[0]-math.sin(a),o[1]+math.cos(a),o[2])
        motion(f'leg {i+1} opens downward',ps,lambda p:p.name.startswith(f'L{i+1}') and 'Permanent_pivot' not in p.name,lambda p,t:rotate(p,o,end,t),np.linspace(0,-78,40),motions);angles[i]=m.ANGLE
    for state in ('stowed','deployed'):
        ps=m.parts(state,release=m.RELEASE);moving=[p for p in ps if p.name in ['K01_Release_leaf','K02_Positive_index_pin','K04_Factory_M2_pull_head','K06_Captive_return_clip']]
        hits=cross_check(moving,[p for p in ps if p not in moving]);assert not hits,(state,'release',hits)
        ps=m.parts(state,release=m.HARD_RELEASE+.10);pin=next(p for p in ps if p.name=='K02_Positive_index_pin');guard=next(p for p in ps if p.name=='K03_Pin_guard');assert m.overlap(pin.shape,guard.shape)>TOL
    ps=m.parts('deployed',base_ext=0.,pole_ext=0.,leg_ext=(0.,0.)*3,release=m.RELEASE)
    motion('weighted handle slides up',ps,lambda p:p.name.startswith(('T','M','C')),lambda p,t:shift(p,(0,0,t)),np.linspace(0,m.BASE_STROKE,48),motions)
    for order in ((0,1),(1,0)):
        ext=[0.,0.]*3
        for i,phi in enumerate((0.,120.,240.)):
            a=math.radians(phi);v=(math.cos(math.radians(12))*math.cos(a),math.cos(math.radians(12))*math.sin(a),-math.sin(math.radians(12)))
            for j in order:
                ps=m.parts('deployed',pole_ext=0.,leg_ext=tuple(ext),clamp_unlock=.6);pfx=f'L{i+1}'
                names=[pfx+'F_Inner_leg',pfx+'G_Swaged_shoe',pfx+'H_Sole_pad']
                if j==0:names+=[pfx+'E_Middle_leg',pfx+'I_Inner_retract_stop',pfx+'J1L_guide',pfx+'J1U_guide',pfx+'Q1C_Split_collet',pfx+'Q1N_Captive_clamp_nut']
                stroke=m.LEG_L-20-m.MID_STOW if j==0 else m.MID_L-20-m.TIP_STOW
                motion(f'leg {i+1} slider {j+1} / order {order}',ps,lambda p:p.name in names,lambda p,t:shift(p,tuple(x*t for x in v)),np.linspace(0,stroke,21),motions);ext[2*i+j]=1.
    telescope((4,3,2,1,0),motions);telescope((0,1,2,3,4),motions)
    r['motion']=motions;r['sampled_pose_count']=sum(q['samples'] for q in motions)
    stops=[]
    coupled=m.parts();pin=next(p for p in coupled if p.name=='K02_Positive_index_pin');leaf=next(p for p in coupled if p.name=='K01_Release_leaf');head=next(p for p in coupled if p.name=='K04_Factory_M2_pull_head');clip=next(p for p in coupled if p.name=='K06_Captive_return_clip');axis=(.5,math.sqrt(3)/2,0)
    for name,a,b,delta in [('leaf inward return coupling',leaf,clip,-.20),('leaf outward release coupling',leaf,head,.20),('return clip captured in pin groove',clip,pin,-.10),('index pin inward hard stop',pin,coupled[0],-.20)]:
        vv=m.overlap(a.shape.translate(tuple(delta*x for x in axis)),b.shape);assert vv>TOL,(name,vv);stops.append({'name':name,'blocking_volume_mm3':vv})
    for i,phi in enumerate((0.,120.,240.)):
        angles=[m.ANGLE]*3;angles[i]=-10.
        ps=m.parts(angles=tuple(angles));lug=next(p for p in ps if p.name==f'L{i+1}A_Root_lug');hub=ps[0];vv=m.overlap(lug.shape,hub.shape);assert vv>TOL
        stops.append({'name':f'leg {i+1} upward floor-load stop','blocking_volume_mm3':vv})
    ps=m.parts();guide=next(p for p in ps if p.name=='B02_Lower_slide_guide');body=next(p for p in ps if p.name=='T01_Weighted_handle');vv=m.overlap(body.shape.translate((0,0,.2)),guide.shape);assert vv>TOL;stops.append({'name':'handle pull-out +0.20','blocking_volume_mm3':vv})
    pin=next(p for p in ps if p.name=='K02_Positive_index_pin');vv=m.overlap(body.shape.translate((0,0,-.20)),pin.shape);assert vv>TOL;stops.append({'name':'handle downward latch -0.20','blocking_volume_mm3':vv})
    for j in range(5):
        child=next(p for p in ps if p.name.startswith(f'T{j+2:02}_'));guide=next(p for p in ps if p.name==f'M{j+1}L_guide');vv=m.overlap(child.shape.translate((0,0,.2)),guide.shape);assert vv>TOL;stops.append({'name':f'pole joint {j+1} captive stop','blocking_volume_mm3':vv})
    for i,phi in enumerate((0.,120.,240.)):
        v=(.2*math.cos(math.radians(12))*math.cos(math.radians(phi)),.2*math.cos(math.radians(12))*math.sin(math.radians(phi)),-.2*math.sin(math.radians(12)))
        for j,n in enumerate(['E_Middle_leg','F_Inner_leg']):
            child=next(p for p in ps if p.name==f'L{i+1}'+n);guide=next(p for p in ps if p.name==f'L{i+1}J{j}L_guide');vv=m.overlap(child.shape.translate(v),guide.shape);assert vv>TOL;stops.append({'name':f'leg {i+1} slider {j+1} captive stop','blocking_volume_mm3':vv})
        shoe=next(p for p in ps if p.name==f'L{i+1}G_Swaged_shoe');child=next(p for p in ps if p.name==f'L{i+1}F_Inner_leg');vv=m.overlap(shoe.shape.translate(tuple(2*x for x in v)),child.shape);assert vv>TOL;stops.append({'name':f'leg {i+1} shoe swage retention','blocking_volume_mm3':vv})
    r['mechanical_stops']=stops
    # Rounded feet make stage roll irrelevant. Check full roll with clamps open.
    rolls=[]
    for state in ('stowed','deployed'):
        free=m.parts(state,clamp_unlock=.6);th=-90. if state=='stowed' else m.ANGLE
        for i,phi in enumerate((0.,120.,240.)):
            a=math.radians(phi);t=math.radians(th)
            o=(m.ROOT_R*math.cos(a),m.ROOT_R*math.sin(a),m.HINGE_Z)
            e=(o[0]+math.cos(t)*math.cos(a),o[1]+math.cos(t)*math.sin(a),o[2]+math.sin(t))
            for j in (0,1):
                pfx=f'L{i+1}'
                names=[pfx+'F_Inner_leg',pfx+'G_Swaged_shoe',pfx+'H_Sole_pad']
                if j==0:names += [pfx+'E_Middle_leg',pfx+'I_Inner_retract_stop',pfx+'J1L_guide',pfx+'J1U_guide',pfx+'Q1C_Split_collet',pfx+'Q1N_Captive_clamp_nut']
                motion(f'{state}: leg {i+1} slider {j+1} free roll',free,lambda p:p.name in names,lambda p,t:rotate(p,o,e,t),np.linspace(0,360,13),rolls)
                if state=='deployed':
                    v=(math.cos(t)*math.cos(a),math.cos(t)*math.sin(a),math.sin(t))
                    nut=next(p for p in free if p.name==pfx+f'Q{j}N_Captive_clamp_nut')
                    parent=next(p for p in free if p.name==pfx+('B_Outer_leg' if j==0 else 'E_Middle_leg'))
                    vv=m.overlap(nut.shape.translate(tuple(.9*x for x in v)),parent.shape)
                    assert vv>TOL,(nut.name,'capture lip does not retain nut',vv)
                    stops.append({'name':nut.name+' capture lip (1.5 mm total opening)', 'blocking_volume_mm3':vv})
    r['free_rotation']=rolls
    r['sampled_pose_count']+=sum(q['samples'] for q in rolls)
    r['leg_clamps']={'type':'Captive threaded nuts with split POM cones; friction clamping, not a positive latch.',
       'threads':['M6 x 0.5 RH, 6g / 6H','M4 x 0.5 RH, 6g / 6H'],
       'nut_OD_mm':[7.6,6.5],'nut_length_mm':9.4,'cone_half_angle_deg':math.degrees(math.atan(.1)),
       'unlock_travel_mm':.6,'unlock_turns':1.2,'thread_engagement_locked_mm':4.8,
       'physical_requirement':'20 N inward axial load per locked slider, 10 s, <=0.5 mm movement. Tighten at <=0.06 Nm; validate usability and repeat after cycle/lint exposure.',
       'not_validated':'Threads use smooth major diameter CAD envelopes. Installed cones show nominal rod contact; actual free dimensions, compression, friction and retention strength require supplier coupon tests.'}
    pads=[]
    for p in ps:
        if p.role=='pad':
            b=p.shape.val().BoundingBox();assert abs(b.zmin)<1e-6
            i=int(p.name[1])-1;phi=math.radians((0.,120.,240.)[i])
            rad=m.ROOT_R+m.FULL_LEG*math.cos(math.radians(12))
            pads.append({'part':p.name,'centre_xy_mm':[rad*math.cos(phi),rad*math.sin(phi)],'bottom_z_mm':b.zmin,'outer_diameter_mm':2*m.FOOT_R,'nominal_tread_at_ground_mm':2.,'contact_area':'Deformed elastomer area is not calculated; measure on intended rug.'})
    xy=np.array([p['centre_xy_mm'] for p in pads]);cg=np.array(dc[:2]);margins=[]
    for j in range(3):
        a,b=xy[j],xy[(j+1)%3];d=b-a;margins.append(abs(d[0]*(cg-a)[1]-d[1]*(cg-a)[0])/np.linalg.norm(d))
    margin=float(min(margins));weight=dm/1000*m.G;tip=weight*margin/m.UNLOADED_H;target=.50;A=np.vstack((xy.T,np.ones(3)));reactions=[]
    for phi in np.linspace(0,360,24,endpoint=False):
        a=math.radians(phi);cop=cg+target*m.UNLOADED_H/weight*np.array([math.cos(a),math.sin(a)]);n=np.linalg.solve(A,np.array([cop[0]*weight,cop[1]*weight,weight]));reactions.append({'azimuth_deg':float(phi),'normal_reactions_N':n.tolist()})
    assert min(min(q['normal_reactions_N']) for q in reactions)>0,'0.50 N exceeds nominal static support.'
    axial=max(max(q['normal_reactions_N']) for q in reactions)*math.sin(math.radians(12))+.50*math.cos(math.radians(12));assert axial<3.
    r['stability']={'pads':pads,'minimum_margin_mm':margin,'foot_centre_radius_mm':float(np.linalg.norm(xy[0])),'tip_N':tip,'tip_gf':tip/m.G*1000,'target_top_push_N':target,'reactions':reactions,'slider_axial_load_bound_N':axial,'height_used_mm':m.UNLOADED_H,'basis':'Conservative unloaded CAD height; level rigid floor, no slip, full extension; foot-centre triangle. Pad footprint excluded. Not a brush, impact, slope or rug rating.'}
    meshes=json.loads((ROOT/'_meshes.json').read_text())['stowed'];rad=max(math.hypot(v[0],v[1]) for q in meshes for v in q['v'])+.16
    r['packing']={'length_mm':r['geometry']['stowed']['bbox_mm'][2],'diameter_bound_mm':2*rad,'basis':'Nominal mesh radial bound plus .16 mm radius allowance. Case and clothing fit untested.'}
    assert r['packing']['length_mm']<145 and 2*rad<35.
    fp=max((5+weight)/3,3.);M=fp*m.FULL_LEG*math.cos(math.radians(12));I=lambda od,id=0:math.pi*(od**4-id**4)/64
    # No leg keyways. Shoe grooves are within the supported socket.
    mid_core=m.MID_OD;tip_core=m.TIP_OD
    outer=M*(m.LEG_OD/2)/I(m.LEG_OD,m.LEG_ID);middle=fp*(m.FULL_LEG-100)*math.cos(math.radians(12))*(mid_core/2)/I(mid_core,m.MID_ID);inner=fp*(m.FULL_LEG-176)*math.cos(math.radians(12))*(tip_core/2)/I(tip_core)
    heel=M/2.0;heelcontact=heel/(.80*4.6);hingepin=32*(heel+fp)*6.4/(4*math.pi*3.0**3)
    stop_height=4.8+(-math.tan(math.radians(12))*(10.80-m.ROOT_R)-1.8/math.cos(math.radians(12)))
    stop_beam=6*heel*6.2/(4*1.00*stop_height**2)
    spring=3*200000*.15*(m.HARD_RELEASE+.10)/(2*11**2);pbase=m.HINGE_Z+m.OPEN_BASE;compliance=0.;H=m.UNLOADED_H
    for i in range(6):
        lo=pbase if i==0 else pbase+m.TUBE_L+(i-1)*(m.TUBE_L-m.OVERLAP);hi=pbase+m.TUBE_L+i*(m.TUBE_L-m.OVERLAP) if i<5 else H-m.CAP_H
        od=m.ODS[i];ei=(193000*I(od,od-2*m.WALL)) if i<5 else 1800*I(od);compliance+=((H-lo)**3-(H-hi)**3)/(3*ei)
    flex=20/compliance;pastress=flex*(m.TUBE_L-m.OVERLAP+3)*1.25/I(2.5);euler=math.pi**2*1800*I(2.5)/(4*(m.TUBE_L-m.OVERLAP)**2)
    guide_span=(-14.-10.25)/2-(-24.98-21.)/2
    index_load=20.;index_lever=1.55
    r['index']={'pin_diameter_mm':2.,'station_bore_mm':2.10,'engagement_nominal_mm':1.8,
      'engagement_minimum_assembly_mm':1.60,'steel_station_radial_wall_mm':2.8,'steel_station_axial_length_mm':6.,
      'station_z_local_mm':list(m.STATIONS),'release_travel_mm':m.RELEASE,'hard_stop_mm':m.HARD_RELEASE,
      'pin_bending_screen_MPa':32*index_load*index_lever/(math.pi*2**3),
      'steel_station_average_bearing_MPa':index_load/(2*1.60),'hub_guide_land_length_mm':.90,
      'hub_average_bearing_MPa':index_load/(2*.90),'basis':'20 N downward handle proof. Average bearing and ideal cantilever pin screens; weld and local notch stresses unproved.'}
    assert 3*r['index']['pin_bending_screen_MPa']<1000
    r['screens']={'hub_downward_proof_N':5,'proof_foot_N':fp,'root_moment_Nmm':M,'outer_leg_stress_MPa':outer,'middle_leg_stress_MPa':middle,'inner_leg_stress_MPa':inner,'local_stress_allowance_factor':3,'outer_leg_yield_required_min_MPa':1000,'H1025_yield_required_min_MPa':1000,'heel_lever_lower_bound_mm':2.,'heel_reaction_N':heel,'heel_average_bearing_MPa':heelcontact,'heel_stop_centre_point_load_beam_MPa':stop_beam,'H1025_3_0mm_pivot_centre_load_bending_MPa':hingepin,'leaf_release_screen_MPa':spring,'301_leaf_yield_required_min_MPa':1100,'pole_compliance_mm_per_N':compliance,'force_for_20mm_tip_bend_N':flex,'PA12_stress_at_20mm_MPa':pastress,'PA12_Euler_reference_N':euler,'base_guide_separation_mm':guide_span,'base_guide_reaction_at_0_50N_N':.50*(H-m.HINGE_Z)/guide_span,'basis':'Idealized linear beam and average bearing screens. Root hub notch/bridge stress, formed collars, welds, swaging, guide fixing, friction, damping and fatigue are NOT validated.'}
    thread_minor=(5.38,3.38)
    tm_outer=fp*(m.FULL_LEG-(m.LEG_L-7))*math.cos(math.radians(12))*thread_minor[0]/2/I(thread_minor[0],m.LEG_ID)
    tm_mid=fp*(m.FULL_LEG-(m.LEG_L-20+m.MID_L-7))*math.cos(math.radians(12))*thread_minor[1]/2/I(thread_minor[1],m.MID_ID)
    thread_tau=.06*1000*(thread_minor[1]/2)/(2*I(thread_minor[1],m.MID_ID))
    r['screens'].update({'outer_thread_root_bending_MPa':tm_outer,'middle_thread_root_bending_MPa':tm_mid,'middle_thread_root_combined_0_06Nm_MPa':math.sqrt(tm_mid**2+3*thread_tau**2),'thread_minimum_root_diameters_mm':list(thread_minor)})
    r['pole_fits']={'overlap_mm':m.OVERLAP,'collar_local_start_mm':.5,'collar_local_end_mm':5.5,'lower_guide_from_parent_tip_mm':[14.4,11.2],'guide_separations_mm':[],'nominal_guide_bore_clearance_mm':.04,'required_shop_fit':'Guide bore after fixing: child OD +0.03 to +0.05 mm, clean dry condition. Develop fit for drag and temperature.'}
    for i in range(5):
        bg=m.mast_bearing(i,False).val().BoundingBox();ug=m.mast_bearing(i,True).val().BoundingBox()
        r['pole_fits']['guide_separations_mm'].append((ug.zmin+ug.zmax-bg.zmin-bg.zmax)/2)
    # Elastic vertical settlement of one idealized leg at uniform static reaction.
    lc=0.
    for lo,hi,od,idd,E in [(0.,100.,m.LEG_OD,m.LEG_ID,197000),(100.,176.,m.MID_OD,m.MID_ID,197000),(176.,246.,m.TIP_OD,0.,197000)]:
        lc+=((m.FULL_LEG-lo)**3-(m.FULL_LEG-hi)**3)/(3*E*I(od,idd))
    r['screens']['ideal_leg_vertical_compliance_mm_per_N']=lc*math.cos(math.radians(12))**2
    r['screens']['ideal_static_leg_settlement_mm']=lc*math.cos(math.radians(12))**2*weight/3
    r['height']={'unloaded_CAD_top_mm':m.UNLOADED_H,'standing_target_mm':m.TARGET_H,'estimated_ideal_loaded_height_mm':m.UNLOADED_H-r['screens']['ideal_static_leg_settlement_mm'],'basis':'Ideal linear leg bending only. Boot compression, contact compliance and guide play require the standing height test.'}
    assert 608<r['height']['estimated_ideal_loaded_height_mm']<612
    assert abs(r['geometry']['deployed']['bounds_mm'][-1]-m.UNLOADED_H)<.01
    assert 3*tm_outer<1000 and 3*math.sqrt(tm_mid**2+3*thread_tau**2)<1000
    assert 3*outer<1000 and 3*max(middle,inner,heelcontact,hingepin,stop_beam)<1000 and spring<1100 and pastress<40 and euler>.30
    r['physical_release_tests']=['0.50 N top push, 12 directions on hard floor and intended rug','5 N downward hub proof; each complete leg 3 N vertical foot fixture proof','20 N captive section and handle pull-out','20 N inward axial load at each clamped slider on a fixture; <=0.5 mm movement in 10 s; repeat after life/lint tests','20 N crimped foot pull-off','30 N amber cap pull-off','20 mm brush return settled within 5 mm by 3 s','200 complete sample cycles; three preproduction units x 10000 cycles','Hinge transport drag .025-.050 Nm; legs remain folded during carry and fully open when lifted','Unlocked leg slider force <=2 N; clamp tightening <=0.06 Nm; steel pole stages 1-2.5 N; PA12 stage .15-.30 N','Manufacturing/tolerance review of thin hub bridges, clamp friction and nut retention, deep-bored middle tubes, welds and swages']
    (ROOT/'QALAM_P7_engineering_checks.json').write_text(json.dumps(r,indent=2))
    print('PASS',r['sampled_pose_count'],'sampled poses; mass',dm,'g; pack',r['packing'],'tip',tip,'N',flush=True)
if __name__=='__main__':run()
