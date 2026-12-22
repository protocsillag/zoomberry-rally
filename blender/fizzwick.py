"""Fizzwick: an original storm-cloud critter. Builds into its own new scene and faces -Y.
The rig's "charge" property (0 to 1) drives the glow, the spark arcs and the studio lights."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler
pi=math.pi; sin=math.sin; cos=math.cos
scene=bpy.data.scenes.new("Fizzwick")
if bpy.context.window: bpy.context.window.scene=scene
def coll(n):
    c=bpy.data.collections.new(n); scene.collection.children.link(c); return c
CHAR=coll("Fizzwick character"); STUDIO=coll("Fizzwick studio")
lerp=lambda a,b,t:a+(b-a)*t
mix=lambda a,b,t:tuple(lerp(x,y,t) for x,y in zip(a,b))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
# ---- palette (linear)
MINT=(.17,.66,.60); TEAL=(.018,.34,.37); STORM=(.010,.11,.20); BELLY=(.42,.80,.72)
CREAM=(.93,.86,.72); INK=(.012,.010,.035); IRIS=(.30,.07,.62); PLUM=(.10,.012,.07); TONGUE=(.72,.16,.30); WHITE=(1,1,1)
SKIN,GLOSS,COPPER,GLOW=range(4)
# ---- mesh buffer: everything lands in one skinned mesh
V=[];F=[];FM=[];FC=[];W=[]
def put(vs,fs,m,col,w):
    """col: colour, or function(face index, corner point). w: bone name, or function(vertex index)."""
    b=len(V); V.extend(Vector(p) for p in vs)
    W.extend((w(i) if callable(w) else {w:1}) for i in range(len(vs)))
    for k,f in enumerate(fs):
        F.append([b+i for i in f]); FM.append(m)
        FC.append([col(k,Vector(vs[i])) if callable(col) else col for i in f])
def cube_sphere(n):
    idx={};vs=[];fs=[]
    def vid(p):
        k=tuple(p)
        if k not in idx: idx[k]=len(vs); vs.append(Vector([math.tan(c/n*pi/4) for c in p]).normalized())
        return idx[k]
    for ax in range(3):
        for s in(-1,1):
            for i in range(n):
                for j in range(n):
                    q=[]
                    for a,b in((0,0),(1,0),(1,1),(0,1)):
                        p=[0,0,0]; p[ax]=s*n; p[(ax+1)%3]=2*(i+a)-n; p[(ax+2)%3]=2*(j+b)-n; q.append(vid(p))
                    fs.append(q if s>0 else q[::-1])
    return vs,fs
def blob(lobes,d,k):
    """Distance along d to a soft union of spheres, which gives the cloud its puffs."""
    t=[]
    for c,r in lobes:
        c=Vector(c); b=d.dot(c); q=b*b-c.length_squared+r*r
        if q>0: t.append(b+math.sqrt(q))
    m=max(t); return m+k*math.log(sum(math.exp((x-m)/k) for x in t))
def ellipsoid(c,r,m,col,w,rot=None,n=4):
    vs,fs=cube_sphere(n); M=rot or Matrix.Identity(3)
    put([Vector(c)+M@Vector((p.x*r[0],p.y*r[1],p.z*r[2])) for p in vs],fs,m,col,w)
def spline(P,t):
    P=[Vector(p) for p in P]; n=len(P)-1; x=min(t*n,n-1e-6); i=int(x); u=x-i
    a,b=P[i],P[i+1]; p=P[i-1] if i else a*2-b; q=P[i+2] if i+2<=n else b*2-a
    return .5*((2*a)+(b-p)*u+(2*p-5*a+4*b-q)*u*u+(3*a-p-3*b+q)*u**3)
def tube(pts,rad,sides,m,col,w,flat=1,flatdir=None):
    vs=[];fs=[];n=len(pts); up=None
    for i,p in enumerate(pts):
        T=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized()
        if flatdir: A=Vector(flatdir)
        elif up is None: A=Vector((0,1,0)) if abs(T.y)<.9 else Vector((1,0,0))
        else: A=up
        A=(A-T*A.dot(T)).normalized(); up=A; B=T.cross(A)
        for s in range(sides):
            g=2*pi*s/sides; vs.append(p+A*cos(g)*rad[i]*flat+B*sin(g)*rad[i])
    for i in range(n-1):
        for s in range(sides):
            a=i*sides+s; b=i*sides+(s+1)%sides; fs.append((a,b,b+sides,a+sides))
    fs.append(tuple(range(sides))[::-1]); fs.append(tuple((n-1)*sides+s for s in range(sides)))
    put(vs,fs,m,col,(lambda i:w(i//sides)) if callable(w) else w)
# ---- cloud body
C=Vector((0,0,.50))
LOBES=[((0,0,0),.375),((0,-.10,-.03),.375)]
for s in(-1,1): LOBES+=[((s*.29,-.02,-.15),.225),((s*.33,.07,.08),.205),((s*.20,-.01,.27),.185),((s*.17,.29,.12),.20),((s*.18,.26,-.15),.20)]
LOBES+=[((0,-.05,.35),.185),((0,.20,.29),.19),((0,.35,-.03),.18)]
surf=lambda d,lift=0:(lambda e:C+e*(blob(LOBES,e,.010)+lift))(Vector(d).normalized())
def body_col(k,p):
    q=p-C; c=mix(STORM,TEAL,sm(-.42,-.10,q.z)); c=mix(c,MINT,sm(.05,.46,q.z))
    b=sm(.33,.12,math.hypot(q.x/1.05,(q.z+.20)/.95))*sm(-.12,-.30,q.y); return (*mix(c,BELLY,b*.85),)
vs,fs=cube_sphere(24); put([surf(d) for d in vs],fs,SKIN,body_col,"body")
# ---- face
for s,n in((-1,"L"),(1,"R")):
    e=Vector((s*.40,-1,.13)); ax=Vector((s*.20,-1,.05)).normalized(); p=surf(e)-ax*.022; X=Vector((0,0,1)).cross(-ax).normalized()*-1; Z=X.cross(-ax)*-1
    if Z.z<0: Z=-Z
    N=20; rings=[0,14,27,38,48,64,80,100]; ev=[];ef=[];ring_of=[]
    def ep(a,g,k=1): return p+k*(ax*.062*cos(a)+X*.108*sin(a)*cos(g)+Z*.138*sin(a)*sin(g))
    ev=[ep(0,0)]+[ep(math.radians(a),2*pi*j/N) for a in rings[1:] for j in range(N)]
    for j in range(N): ef.append((0,1+j,1+(j+1)%N)); ring_of.append(0)
    for r in range(len(rings)-2):
        for j in range(N): a=1+r*N+j; b=1+r*N+(j+1)%N; ef.append((a,a+N,b+N,b)); ring_of.append(r+1)
    put(ev,ef,GLOSS,lambda k,_,R=ring_of:INK if R[k]<3 else IRIS if R[k]<4 else CREAM,"eyes")
    ellipsoid(ep(.46,2.2,1.0),(.026,.012,.032),GLOSS,WHITE,"eyes",n=3)
    ellipsoid(ep(.42,5.2,1.0),(.013,.008,.015),GLOSS,WHITE,"eyes",n=2)
    bp=surf((s*.40,-1,.56),.004); ellipsoid(bp,(.075,.028,.026),SKIN,STORM,"brows",Euler((0,s*.30,s*-.30)).to_matrix(),3)
    for dx,dz,r in((0,0,.024),(.17,.05,.019),(.13,-.12,.015)): ellipsoid(surf((s*(.70+dx),-1,-.20+dz)),(r,r*.7,r),GLOW,WHITE,"body",n=2)
def patch(half,top,bot,lift,col,z0=-.20,x0=0,nx=14,nz=5):
    vs=[];fs=[]
    for i in range(nx+1):
        u=2*i/nx-1; x=x0+half*u
        for j in range(nz+1): vs.append(surf((x,-1,z0+lerp(top(u),bot(u),j/nz)),lift))
    for i in range(nx):
        for j in range(nz): a=i*(nz+1)+j; fs.append((a,a+1,a+nz+2,a+nz+1))
    put(vs,fs,GLOSS,col,"body")
arc=lambda u:math.sqrt(max(0,1-u*u))
patch(.19,lambda u:.055*u*u,lambda u:.055*u*u-.155*arc(u),.005,PLUM)
patch(.10,lambda u:-.105+.035*arc(u),lambda u:-.105-.030*arc(u)+.012*u*u,.009,TONGUE,nx=8,nz=3)
patch(.030,lambda u:.012,lambda u:.012-.062*(1-abs(u)**1.6),.016,CREAM,x0=.085,nx=6,nz=3)
# ---- four stubby legs
LEGS={"leg_FL":(-.20,-.17),"leg_FR":(.20,-.17),"leg_BL":(-.21,.20),"leg_BR":(.21,.20)}
for n,(x,y) in LEGS.items():
    prof=[(0,0),(.09,0),(.122,.022),(.132,.065),(.120,.115),(.114,.170),(.050,.265)]; S=16; vs=[(x,y,0)]
    for r,z in prof[1:]:
        for j in range(S): g=2*pi*j/S; vs.append((x+r*cos(g),y+r*sin(g)-.02*(1-min(1,z/.16)),z))
    fs=[(0,1+(j+1)%S,1+j) for j in range(S)]
    for i in range(len(prof)-2):
        for j in range(S): a=1+i*S+j; b=1+i*S+(j+1)%S; fs.append((a,b,b+S,a+S))
    put(vs,fs,SKIN,lambda k,p:mix(STORM,TEAL,.55*sm(.02,.20,p.z)),n)
    for a in(-.62,0,.62): ellipsoid((x+.122*sin(a),y-.02-.122*cos(a),.036),(.034,.036,.032),SKIN,CREAM,n,n=2)
# ---- moth antennae: a curved stem with a feathered comb on both sides
def chain(names,t):
    x=t*(len(names)-1)+0.0; i=min(int(x),len(names)-2); f=x-i; return {names[i]:1-f,names[i+1]:f}
ANT={}
for s,n in((-1,"L"),(1,"R")):
    b=surf((s*.36,-.06,1),-.03); P=[b+Vector((s*x,y,z)) for x,y,z in((0,0,0),(.045,-.015,.15),(.15,-.04,.31),(.31,-.06,.41),(.48,-.06,.40),(.58,-.05,.31))]
    bones=[f"antenna_{n}{i}" for i in(1,2,3)]; ANT[n]=[spline(P,t) for t in(0,.36,.68,1)]
    ts=[i/18 for i in range(19)]
    tube([spline(P,t) for t in ts],[lerp(.026,.012,t) for t in ts],7,SKIN,lambda k,p:STORM,lambda i:chain(bones,ts[i]))
    R=15
    for i in range(R):
        t=lerp(.24,.985,i/(R-1)); q=spline(P,t); T=(spline(P,min(1,t+.01))-spline(P,t-.01)).normalized(); O=Vector((0,-1,0)).cross(T).normalized()
        L=.185*(sin(pi*lerp(.13,.90,i/(R-1))))**.75
        for k in(-1,1):
            pts=[q+(O*k*sin(1.05*u+.02)+T*(.42*u+.22*u*u)+Vector((0,-.22*u*u,0)))*L*(1 if u else 0) for u in(0,.35,.7,1)]
            tube(pts,[.0135,.0155,.0135,.006],5,GLOW,WHITE,lambda _,t=t:chain(bones,t),flat=.7,flatdir=(0,1,0))
# ---- coiled spring tail with a cloud puff
TP=[(.02,.42,.40),(.12,.60,.42),(.27,.71,.55),(.38,.74,.76),(.44,.72,1.00)]; TB=[f"tail_{i}" for i in(1,2,3,4)]
turns=5; M=turns*13; pts=[];rad=[];tt=[]
for i in range(M+1):
    t=i/M; q=spline(TP,t); T=(spline(TP,min(1,t+.01))-spline(TP,max(0,t-.01))).normalized()
    A=(Vector((1,0,0))-T*T.x).normalized(); B=T.cross(A); r=lerp(.112,.062,t)*sm(-.02,.06,t)*(1-.9*sm(.95,1,t)); g=2*pi*turns*t
    pts.append(q+A*r*cos(g)+B*r*sin(g)); rad.append(lerp(.026,.018,t)); tt.append(t)
tube(pts,rad,7,COPPER,WHITE,lambda i:chain(TB,tt[i]))
tip=Vector(TP[-1])+Vector((.01,-.01,.07)); PUFF=[((0,0,0),.075),((.06,0,-.01),.06),((-.06,.01,-.01),.06),((.02,0,.06),.058),((0,-.05,-.01),.055),((0,.05,0),.055)]
vs,fs=cube_sphere(8); put([tip+d*blob(PUFF,d,.006) for d in vs],fs,SKIN,lambda k,p:mix(TEAL,MINT,sm(-.06,.08,p.z-tip.z)),TB[-1])
# ---- rig
arm=bpy.data.armatures.new("Fizzwick rig"); rig=bpy.data.objects.new("Fizzwick rig",arm); CHAR.objects.link(rig); arm.display_type='STICK'; rig.show_in_front=True
vl=scene.view_layers[0]; vl.objects.active=rig; rig.select_set(True,view_layer=vl); bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,par=None):
    b=arm.edit_bones.new(n); b.head=h; b.tail=t; b.parent=arm.edit_bones[par] if par else None
bone("root",(0,0,0),(0,0,.12)); bone("body",(0,0,.14),(0,0,.65),"root")
ez=surf((.4,-1,.13)).z; bone("eyes",(0,-.35,ez),(0,-.35,ez+.12),"body"); bone("brows",(0,-.33,ez+.15),(0,-.33,ez+.25),"body")
for n,(x,y) in LEGS.items(): bone(n,(x,y,.22),(x,y,.02),"root")
for n,q in ANT.items():
    for i in range(3): bone(f"antenna_{n}{i+1}",q[i],q[i+1],f"antenna_{n}{i}" if i else "body")
for i in range(4): bone(TB[i],spline(TP,i/4),spline(TP,(i+1)/4),TB[i-1] if i else "body"); arm.edit_bones[TB[i]].inherit_scale='NONE'
bpy.ops.object.mode_set(mode='OBJECT')
rig["charge"]=0.0; rig.id_properties_ui("charge").update(min=0,max=1,soft_min=0,soft_max=1,description="0 is calm, 1 is fully charged")
def drive(owner,path,expr,idx=-1):
    d=owner.driver_add(path,idx).driver if idx>=0 else owner.driver_add(path).driver
    v=d.variables.new(); v.name="c"; v.targets[0].id=rig; v.targets[0].data_path='["charge"]'; d.expression=expr
# ---- materials
def mat(n,rough,metal=0,coat=0,base=None,vcol=False):
    m=bpy.data.materials.new("Fizzwick "+n); m.use_nodes=True; m.roughness=rough; m.metallic=metal; m.diffuse_color=(*(base or TEAL),1); nt=m.node_tree
    b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); i=b.inputs; i["Roughness"].default_value=rough; i["Metallic"].default_value=metal; i["Coat Weight"].default_value=coat
    if base: i["Base Color"].default_value=(*base,1)
    if vcol: a=nt.nodes.new("ShaderNodeVertexColor"); a.layer_name="Color"; a.location=(-300,200); nt.links.new(a.outputs["Color"],i["Base Color"])
    return m,i
skin,i=mat("skin",.62,vcol=True); i["Sheen Weight"].default_value=.25
gloss,i=mat("eyes and mouth",.18,coat=.6,vcol=True)
copper,i=mat("copper spring",.24,1,base=(.93,.42,.22))
glow,i=mat("glow",.45,base=(.60,.36,.95)); i["Emission Color"].default_value=(.42,.09,1,1); i["Emission Strength"].default_value=.12
drive(i["Emission Strength"],"default_value","0.12+1.9*c")
# ---- mesh object
me=bpy.data.meshes.new("Fizzwick"); me.from_pydata(V,[],F); me.update()
for m in(skin,gloss,copper,glow): me.materials.append(m)
me.polygons.foreach_set("material_index",FM); me.polygons.foreach_set("use_smooth",[True]*len(F))
ca=me.color_attributes.new("Color",'FLOAT_COLOR','CORNER'); ca.data.foreach_set("color",[x for f in FC for c in f for x in(*c,1)]); me.color_attributes.active_color=ca
import bmesh
bm=bmesh.new(); bm.from_mesh(me); 
bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if f.material_index!=GLOSS]); bm.to_mesh(me); bm.free()
fiz=bpy.data.objects.new("Fizzwick",me); CHAR.objects.link(fiz); fiz.parent=rig
for n in[b.name for b in arm.bones]: fiz.vertex_groups.new(name=n)
for i,w in enumerate(W):
    for n,x in w.items():
        if x>1e-4: fiz.vertex_groups[n].add([i],x,'REPLACE')
a=fiz.modifiers.new("Rig",'ARMATURE'); a.object=rig
sub=fiz.modifiers.new("Smooth for renders",'SUBSURF'); sub.levels=0; sub.render_levels=1
# ---- spark arcs, which grow in with the charge
random.seed(5); keep=(V,F,FM,FC,W); V,F,FM,FC,W=[],[],[],[],[]
def zap(a,b,amp,r,n=11):
    a=Vector(a); b=Vector(b); pts=[]
    for i in range(n+1):
        t=i/n; q=a.lerp(b,t); q.z+=.10*sin(pi*t); j=amp*(1 if 0<i<n else 0)*(1 if i%2 else -1)*random.uniform(.5,1); pts.append(q+Vector((random.uniform(-.8,.8)*j,random.uniform(-.4,.4)*j,j)))
    tube(pts,[r*(.45+.55*sin(pi*i/n)) for i in range(n+1)],4,0,WHITE,"root")
zap(ANT["L"][2]+Vector((.10,0,.06)),ANT["R"][2]+Vector((-.10,0,.06)),.060,.013)
zap(ANT["L"][1]+Vector((.05,-.02,.05)),ANT["R"][1]+Vector((-.05,-.02,.05)),.040,.009,8)
sme=bpy.data.meshes.new("Fizzwick sparks"); sme.from_pydata(V,[],F); sme.update()
spark,i=mat("spark",.5,base=(.9,.8,1)); i["Emission Color"].default_value=(.62,.50,1,1); i["Emission Strength"].default_value=5
sme.materials.append(spark); sp=bpy.data.objects.new("Fizzwick sparks",sme); CHAR.objects.link(sp); sp.parent=rig
o0=Vector((0,-.05,1.05)); sme.transform(Matrix.Translation(-o0)); sp.location=o0
for k in range(3): drive(sp,"scale","max(0.0001, c*2-1)",k)
V,F,FM,FC,W=keep
# ---- animation: a calm idle loop, then a charge-up
PB=rig.pose.bones
for b in PB: b.rotation_mode='XYZ'
def key(f,n,rot=None,scale=None,loc=None):
    b=PB[n]
    if rot is not None: b.rotation_euler=rot; b.keyframe_insert("rotation_euler",frame=f)
    if scale is not None: b.scale=scale; b.keyframe_insert("scale",frame=f)
    if loc is not None: b.location=loc; b.keyframe_insert("location",frame=f)
def charge(f,v): rig["charge"]=v; rig.keyframe_insert('["charge"]',frame=f)
def new_action(n): 
    rig.animation_data_create(); a=bpy.data.actions.new(n); rig.animation_data.action=a; return a
def pose(f,g,c,shake=0):
    """g is the loop phase and c the charge, which perks the antennae up and crouches the body."""
    s=sin(g); q=.022*s-.07*sm(0,.45,c)*(1-sm(.45,.8,c))+.05*sm(.5,1,c)
    key(f,"body",(0,0,.025*sin(g+1)*(1-c)),(1-q*.6,1+q,1-q*.6),(0,0,0))
    for sd,n in((-1,"L"),(1,"R")):
        for i in(1,2,3): key(f,f"antenna_{n}{i}",(.05*sin(g-.5*i)+shake*.05*sin(f*2.3+i+sd),0,sd*(.06*sin(g-.6*i)-.16*c)+shake*.05*sin(f*2.9+i)))
    for i in range(4): key(f,TB[i],(.07*sin(g-.7*i)+.05*c+shake*.03*sin(f*2.1+i),0,.05*sin(g-.7*i+1)),(1,1+.05*sin(g-.6*i)+.10*c,1))
    key(f,"brows",(0,0,0),None,(0,.012*s-.022*c,0))
idle=new_action("Fizzwick Idle")
for f in range(1,62,5): pose(f,2*pi*(f-1)/60,0)
for f,z in((1,1),(38,1),(41,.08),(44,1),(61,1)): key(f,"eyes",None,(1,z,1))
charge(1,0.); charge(61,0.)
chg=new_action("Fizzwick Charge")
for f in range(1,74,3):
    c=sm(6,36,f)*(1-sm(56,72,f)); pose(f,2*pi*(f-1)/72,c,sm(30,38,f)*(1-sm(52,60,f))); charge(f,c)
for f,z in((1,1),(20,.82),(36,1.10),(56,1.10),(73,1)): key(f,"eyes",None,(1,z,1))
ad=rig.animation_data; slots=[a.slots[0] for a in(idle,chg)]; ad.action=None
for a,s0,st in((idle,slots[0],1),(chg,slots[1],62)):
    t=ad.nla_tracks.new(); t.name=a.name; s=t.strips.new(a.name,st,a); s.action_slot=s0; s.extrapolation='NOTHING'
scene.frame_start=1; scene.frame_end=134; scene.render.fps=30
for n,f in(("Idle",1),("Charge",62),("Full charge",104)): scene.timeline_markers.new(n,frame=f)
# ---- studio
bd,i=mat("backdrop",.9,base=(.95,.52,.36)); nt=bd.node_tree; mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.location=(-300,200)
mx.inputs[6].default_value=(.95,.52,.36,1); mx.inputs[7].default_value=(.07,.06,.30,1); nt.links.new(mx.outputs[2],i["Base Color"]); drive(mx.inputs[0],"default_value","c")
R=[(0,0),(3,0),(6,0)]+[(6+2*sin(pi/2*k/12),2*(1-cos(pi/2*k/12))) for k in range(1,13)]+[(8,9)]; S=64
bv=[(r*cos(2*pi*j/S),r*sin(2*pi*j/S),z) for r,z in R[1:] for j in range(S)]+[(0,0,0)]
bf=[(a*S+j,(a+1)*S+j,(a+1)*S+(j+1)%S,a*S+(j+1)%S) for a in range(len(R)-2) for j in range(S)]+[(len(bv)-1,j,(j+1)%S) for j in range(S)]
bme=bpy.data.meshes.new("Fizzwick backdrop"); bme.from_pydata(bv,[],bf); bme.polygons.foreach_set("use_smooth",[True]*len(bf)); bme.materials.append(bd); STUDIO.objects.link(bpy.data.objects.new("Fizzwick backdrop",bme))
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,size,e,col,dim):
    l=bpy.data.lights.new("Fizzwick "+n,'AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new("Fizzwick "+n,l); STUDIO.objects.link(o); o.location=loc; aim(o,(0,0,.6)); drive(l,"energy",f"{e}*(1-{dim}*c)")
area("key",(-2.6,-3.6,3.8),1.8,210,(1,.95,.88),.72); area("fill",(3.8,-2.6,2.2),3,60,(.86,.92,1),.6); area("rim",(2.2,3.6,3.4),1.8,190,(.95,.97,1),.3); area("top",(0,0,5.5),4,50,(1,1,1),.8)
for s,n in((-1,"L"),(1,"R")):
    l=bpy.data.lights.new("Fizzwick glow "+n,'POINT'); l.color=(.50,.18,1); l.shadow_soft_size=.15; o=bpy.data.objects.new("Fizzwick glow "+n,l); STUDIO.objects.link(o); o.location=(s*.42,-.35,1.22); drive(l,"energy","16*c")
w=bpy.data.worlds.new("Fizzwick world"); scene.world=w; w.use_nodes=True
bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.86,.78,1); bg.inputs[1].default_value=.35; drive(bg.inputs[1],"default_value","0.35*(1-0.9*c)")
def cam(n,loc,t,lens):
    c=bpy.data.cameras.new("Fizzwick "+n); c.lens=lens; o=bpy.data.objects.new("Fizzwick "+n,c); STUDIO.objects.link(o); o.location=loc; aim(o,t); return o
CAMS={"hero":cam("camera hero",(-1.9,-4.2,1.45),(.06,0,.63),70),"front":cam("camera front",(0,-4.8,1.0),(.03,0,.63),75),"side":cam("camera side",(-4.7,-.2,1.0),(0,.18,.61),70),"back":cam("camera back",(2.9,3.6,1.7),(.04,.12,.61),68)}
scene.camera=CAMS["hero"]
r=scene.render; r.engine='CYCLES'; r.resolution_x=1400; r.resolution_y=1200; scene.cycles.samples=64; scene.cycles.use_denoising=True
try: scene.view_settings.view_transform='Khronos PBR Neutral'
except TypeError: pass
# a soft bloom around anything brighter than white
ng=bpy.data.node_groups.new("Fizzwick bloom",'CompositorNodeTree'); ng.interface.new_socket("Image",in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ng.nodes.new("CompositorNodeRLayers"); rl.scene=scene; gl=ng.nodes.new("CompositorNodeGlare"); go=ng.nodes.new("NodeGroupOutput"); gl.location=(300,0); go.location=(600,0)
gl.inputs["Type"].default_value='Bloom'; gl.inputs["Threshold"].default_value=1.2; gl.inputs["Strength"].default_value=.7; gl.inputs["Size"].default_value=.55
ng.links.new(rl.outputs["Image"],gl.inputs["Image"]); ng.links.new(gl.outputs["Image"],go.inputs[0]); scene.compositing_node_group=ng
scene.frame_set(1)
result={"triangles":sum(len(p.vertices)-2 for p in me.polygons),"bones":len(arm.bones),"objects":len(scene.objects)}
