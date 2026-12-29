import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
random.seed(41)
OUT=os.environ.get("OUTPUT_GLB","results/region-01-village-realistic.glb")
# Clear scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,bpy.data.curves,bpy.data.meshes):
    pass

def material(name, color, rough=.8, metallic=0, noise=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    if noise:
        n=m.node_tree.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=5.5; n.inputs["Detail"].default_value=4
        ramp=m.node_tree.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(*(v*.68 for v in color),1); ramp.color_ramp.elements[1].position=.8; ramp.color_ramp.elements[1].color=(*(min(1,v*1.25) for v in color),1)
        bump=m.node_tree.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.22; bump.inputs["Distance"].default_value=.12
        links=m.node_tree.links; links.new(n.outputs["Fac"],ramp.inputs["Fac"]); links.new(ramp.outputs["Color"],p.inputs["Base Color"]); links.new(n.outputs["Fac"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m
sand=material("sun baked ochre sandstone",(.48,.29,.16),.92,.0,.8)
plaster=material("aged warm lime plaster",(.69,.52,.34),.9,0,.55)
plaster2=material("weathered pale adobe",(.57,.40,.25),.95,0,.7)
wood=material("aged cedar wood",(.20,.095,.045),.78,0,.3)
woodlight=material("sun bleached timber",(.39,.23,.12),.8,0,.3)
roof=material("charcoal glazed roof tiles",(.075,.105,.11),.38,0,.25)
terracotta=material("hand fired terracotta",(.40,.17,.095),.65,0,.3)
stone=material("individual paving stones",(.42,.34,.25),.95,0,.35)
stone2=material("pale worn paving",(.55,.45,.33),.9,0,.3)
water=material("deep clear turquoise water",(.018,.19,.20),.2,.18,.1)
rock=material("layered red canyon rock",(.42,.20,.105),.96,0,.9)
rocklight=material("sunlit canyon strata",(.61,.32,.17),.95,0,.8)
foliage=material("olive green foliage",(.10,.19,.075),.95,0,.8)
leaf=material("palm fronds",(.12,.24,.075),.85,0,.5)
cloth=material("sand and olive striped canvas",(.70,.53,.30),.9,0,.2)
dark=material("deep shadow",(.035,.025,.018),.9)
metal=material("aged iron",(.12,.13,.12),.45,.65)

def cube(name,loc,scale,ma,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
    if bevel:
        b=o.modifiers.new("rounded chipped edges","BEVEL"); b.width=bevel; b.segments=2
        o.modifiers.new("weighted normals","WEIGHTED_NORMAL")
    return o
def cyl(name,loc,r,depth,ma,verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(ma); return o
def ico(name,loc,scale,ma,sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(ma)
    for v in o.data.vertices:
        f=random.uniform(.88,1.12); v.co*=f
    return o
def beam(name,a,b,width,depth,ma):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    o=cube(name,mid,(width,depth,vec.length),ma,.025); o.rotation_euler=vec.to_track_quat('Z','Y').to_euler(); return o
def roof_panel(name,center,length,depth,angle,ma):
    o=cube(name,center,(length,depth,.16),ma,.035); o.rotation_euler[1]=angle; return o

# Terrain island with gently varied natural ground
cube("thick irregular sandstone island",(0,0,-.62),(36,30,1.25),sand,.38)
cube("upper village ground",(0,0,.02),(35.2,29.2,.18),plaster2,.15)
# layered canyon perimeter, clustered broken rock masses
for i in range(13):
    x=-16+i*2.65; h=random.uniform(3.0,5.8)
    ico("large eroded canyon cliff",(x,12.0,1.7+h*.30),(random.uniform(1.5,2.5),1.5,h),rock,2)
    for j in range(3):
        xx=x+random.uniform(-1.1,1.1); zz=random.uniform(.8,h+1.5)
        ico("exposed horizontal rock strata",(xx,10.95,zz),(random.uniform(.8,1.8),.55,random.uniform(.25,.55)),rocklight if j==0 else rock,1)
# side outcrops
for side in (-1,1):
    for i in range(5):
        ico("side canyon boulder",(side*16.1, -9+i*4.5,1.1),(1.5,2.2,1.8),rock,2)

# Stream, shallow pools and banks
cube("winding stream north south",(7,-2,.02),(3.0,22,.13),water,.18)
cube("stream curve",(4.5,-12,.02),(8,3,.13),water,.18)
cube("waterfall plunge pool",(7,9,.02),(5,3,.15),water,.18)
for y in range(-12,11,2):
    for x in (5.05,8.95):
        cube("rough stone stream retaining wall",(x,y,.28),(.65,1.9,.55),stone,.12)
        for k in range(3):
            ico("bank stones",(x+random.uniform(-.25,.25),y+random.uniform(-.8,.8),.55),(.24,.2,.18),stone2,1)
cube("waterfall sheet",(7,10.5,1.45),(1.55,.22,2.9),water,.08)
# bridge with arched appearance, plank deck and timber rails
for i in range(13):
    y=-5.4+i*.4; z=.62+.36*(1-((y+3)/2.4)**2)
    cube("individual bridge deck plank",(7,y,z),(4.2,.38,.18),woodlight,.035)
for x in (5.05,8.95):
    beam("bridge curved handrail",(x,-5.5,.9),(x,-.5,.9),.14,.14,wood)
    for i in range(11):
        y=-5.2+i*.45; z=.82+.32*(1-((y+3)/2.4)**2)
        cube("bridge railing baluster",(x,y,z),(.12,.12,.65),wood,.025)

# Central round plaza and individually laid paving blocks
cyl("central plaza foundation",(0,0,.12),7.6,.22,stone,48)
for ring in range(2,8):
    radius=ring*.88
    count=max(12,int(radius*8))
    for i in range(count):
        a=2*pi*i/count
        o=cube("hand laid plaza flagstone",(radius*cos(a),radius*sin(a),.27),(1.0,.78,.09),stone2 if i%4==0 else stone,.035); o.rotation_euler[2]=a+random.uniform(-.12,.12)
# steps and low curbs
for i in range(5):
    cyl("wide worn tower approach step",(0,-2.1-i*.32,.35+i*.12),2.65+i*.34,.22,stone,12)

# Tower with three timber galleries, detailed tiled roofs
cyl("tower sandstone plinth",(0,0,.65),2.2,1.0,sand,12)
for level,(z,r) in enumerate(((1.35,2.0),(3.9,1.65),(6.25,1.3))):
    cyl("tower timber gallery floor",(0,0,z),r,1.15,wood,12)
    cyl("tower plaster core",(0,0,z+.65),r*.78,1.2,plaster,12)
    # windows around tower
    for k in range(8):
        a=2*pi*k/8
        cube("tower dark window",(r*.79*cos(a),r*.79*sin(a),z+.72),(.34,.12,.55),dark,.025)
        # balcony posts and railings
        px=r*1.04*cos(a); py=r*1.04*sin(a)
        cube("gallery balustrade post",(px,py,z+.72),(.12,.12,.72),woodlight,.025)
    for k in range(12):
        a=2*pi*k/12
        cube("gallery railing segment",(r*1.02*cos(a),r*1.02*sin(a),z+.83),(.12,.42,.12),wood,.02).rotation_euler[2]=a
    # broad four-sided eaves with tile rows
    for side in (-1,1):
        panel=roof_panel("tower sloped roof", (0,0,z+1.45),r*2.65,r*1.35,side*.30,roof)
    for row in range(4):
        for col in range(12):
            a=2*pi*col/12; rr=r*(.75+row*.17)
            ico("individual curved roof tile",(rr*cos(a),rr*sin(a),z+1.70-row*.035),(.22,.28,.07),roof,1)
# dome and ribs
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1.0,location=(0,0,8.35)); dome=bpy.context.object; dome.name="rounded terracotta tower dome"; dome.scale=(1.05,1.05,.85); dome.data.materials.append(terracotta)
for k in range(16):
    a=2*pi*k/16
    beam("dome raised ribs",(0,0,8.35),(1.03*cos(a),1.03*sin(a),8.65),.035,.035,woodlight)
cyl("tower finial",(0,0,9.35),.07,1.2,metal,12)

# Buildings: plaster walls, recessed dark windows, timber framing, pitched tiled roofs
def house(x,y,w=4,d=3,h=2.8,japanese=False):
    base=0
    cube("adobe house walls",(x,y,h/2+.18),(w,d,h),plaster if not japanese else woodlight,.10)
    # timber corner supports and floor sill
    for xx in (x-w/2+.12,x+w/2-.12):
        for yy in (y-d/2-.04,y+d/2+.04):
            cube("heavy timber corner post",(xx,yy,h/2+.15),(.16,.16,h+.25),wood,.025)
    cube("timber wall sill",(x,y-d/2-.10,.45),(w+.15,.15,.18),wood)
    # front door recess and frame
    cube("dark recessed doorway",(x,y-d/2-.09,1.05),(.95,.12,2.0),dark,.02)
    cube("thick wooden door",(x,y-d/2-.17,1.02),(.78,.08,1.82),wood,.025)
    for q in range(5):
        cube("door vertical plank",(x-.30+q*.15,y-d/2-.22,1.02),(.025,.025,1.7),woodlight)
    for xx in (x-w*.32,x+w*.32):
        cube("deep window recess",(xx,y-d/2-.095,1.9),(.68,.12,.72),dark,.025)
        cube("wooden window shutter",(xx,y-d/2-.17,1.9),(.52,.06,.58),wood,.02)
        for k in range(4):
            cube("window lattice",(xx-.20+k*.13,y-d/2-.22,1.9),(.035,.035,.58),woodlight)
        cube("window lintel",(xx,y-d/2-.22,2.3),(.85,.18,.12),woodlight)
    if japanese:
        # pitched roof slopes with many tile courses
        for side in (-1,1):
            panel=roof_panel("large pitched tiled roof",(x+side*.95,y,h+.43),w+1.15,d+1.1,.42*side,roof)
        for row in range(5):
            for col in range(9):
                xx=x-w*.55+col*(w*1.1/8); yy=y-d*.55+row*(d*1.1/4)
                ico("small overlapping roof tile",(xx,yy,h+.62+abs(row-2)*.08),(.25,.28,.07),roof,1)
        cube("roof ridge timber",(x,y,h+1.02),(w+1.2,.18,.18),wood,.04)
        # front veranda and railings
        cube("veranda floor",(x,y-d/2-.55,.55),(w+.25,1.0,.18),woodlight,.04)
        for xx in (x-w/2,x+w/2):
            cube("veranda post",(xx,y-d/2-.85,1.35),(.13,.13,1.65),wood)
        cube("veranda handrail",(x,y-d/2-.85,1.0),(w,.10,.12),woodlight)
    else:
        # parapet roof, crenellations and rooftop canopy shade
        cube("flat adobe roof slab",(x,y,h+.30),(w+.22,d+.22,.25),sand,.05)
        for xx in (-w/2,w/2):
            for yy in (-d/2,d/2):
                cube("roof parapet merlon",(x+xx,y+yy,h+.52),(.34,.34,.38),plaster2,.035)
        # roof ladder / external stair
        for k in range(5):
            cube("roof access stair",(x+w/2+.25,y-d/2+k*.32,.35+k*.34),(.65,.5,.13),stone,.025)
    return
# arranged compact village around plaza
for x,y,w,d,j in [(-8,-7,4,3,False),(-8,-2,3.6,3,False),(-8,5,4,3,False),(-3,8,4,3,True),(3,8,4,3,True),(11,5,4,3,True),(11,0,4,3,True),(11,-8,4,3,False),(-2,-9,4,3,True)]:
    house(x,y,w,d,2.8,j)

# fortified sandstone wall and crenellated gate
for y in (-6,-2,2,6):
    cube("thick fortress curtain wall",(-14,y,1.55),(1.0,4.2,3.1),sand,.10)
    for yy in (y-1.6,y+1.6):
        cube("wall merlon",(-14,yy,3.35),(.9,.9,.65),plaster2,.04)
for x in (-14,-10):
    cube("square gatehouse tower",(x,-10,2.2),(2.1,2.3,4.4),plaster2,.10)
    for z in (3.8,):
        for xx in (x-.6,x+.6):
            cube("gatehouse arrow slit",(xx,-11.18,z),(.16,.08,.55),dark)
cube("gate timber lintel",(-12,-10,4.35),(4.4,2.4,.7),sand,.1)
cube("deep gate opening",(-12,-11.25,1.6),(2.0,.12,3.2),dark)
# market stalls with striped awnings, baskets, jars and crates
for x in (-5,-2,1):
    cube("market wooden counter",(x,-6,.72),(2.2,1.0,.9),wood,.05)
    for xx in (x-1,x+1):
        cube("awning support post",(xx,-6,2.0),(.12,.12,2.5),wood)
    for stripe in range(5):
        cube("striped market canvas",(x-1.0+stripe*.5,-6,2.85),(.51,1.85,.12),cloth if stripe%2==0 else plaster,.025)
    for i in range(4):
        cyl("market clay jar",(x-.72+i*.48,-6.72,1.22),.20,.35,terracotta,12)
        cyl("jar narrow neck",(x-.72+i*.48,-6.72,1.43),.10,.12,terracotta,12)
    for i in range(2):
        cube("market storage crate",(x-.6+i*.9,-5.1,.45),(.55,.55,.7),woodlight,.04)

# scattered props: pottery, barrels, carts, lamps, benches
for x,y in [(-10,-4),(-6,-8),(4,-8),(9,3),(2,6),(-11,7),(12,-5)]:
    cyl("large storage amphora",(x,y,.45),.32,.8,terracotta,16)
    cyl("amphora neck",(x,y,.88),.14,.18,terracotta,12)
    cyl("amphora rim",(x,y,.99),.20,.08,woodlight,12)
for x,y in [(-4,-3),(4,5),(10,-7),(-10,3)]:
    cube("wooden bench seat",(x,y,.65),(1.5,.45,.15),woodlight,.04)
    for dx in (-.55,.55):
        cube("bench legs",(x+dx,y,.38),(.12,.4,.55),wood)
# lanterns
for x,y in [(-6,1),(5,-7),(9,7),(-11,-9),(2,3)]:
    cyl("stone lantern base",(x,y,.38),.28,.55,stone,8)
    cube("lantern dark housing",(x,y,1.0),(.42,.42,.55),wood,.04)
    cube("lantern warm glass",(x,y,1.0),(.25,.25,.32),cloth,.02)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.38,radius2=.12,depth=.28,location=(x,y,1.4)); bpy.context.object.data.materials.append(roof)

# palms with curved fronds and varied trees
def palm(x,y,s=1):
    beam("textured palm trunk",(x,y,.2),(x+.12*s,y,3.7*s),.28*s,.28*s,woodlight)
    for i in range(10):
        a=2*pi*i/10
        start=(x+.12*s,y,3.45*s); end=(x+1.35*s*cos(a),y+1.35*s*sin(a),3.15*s+random.uniform(-.25,.25))
        beam("long palm frond stem",start,end,.07*s,.07*s,leaf)
        for k in range(1,7):
            t=k/7; px=x+1.35*s*t*cos(a); py=y+1.35*s*t*sin(a); pz=3.45*s-.28*s*t
            for sign in (-1,1):
                fx=px+sign*.25*s*sin(a); fy=py-sign*.25*s*cos(a)
                o=beam("individual palm leaf", (px,py,pz),(fx,fy,pz-.22*s),.055*s,.045*s,leaf)
for x,y,s in [(-11,9,1),(-11,-7,.9),(4,10,.85),(10,-11,1),(2,-11,.8),(-5,3,.75),(12,8,.8)]:
    palm(x,y,s)
for x,y in [(-11,2),(-9,-10),(3,5),(10,9),(2,-8),(-4,10)]:
    beam("olive tree trunk",(x,y,.2),(x+.1,y,2.3),.22,.22,wood)
    for k in range(7):
        a=2*pi*k/7
        ico("dense olive tree crown",(x+.55*cos(a),y+.45*sin(a),2.35+random.uniform(-.25,.35)),(.72,.62,.75),foliage,2)
    for k in range(12):
        ico("small foliage clusters",(x+random.uniform(-.8,.8),y+random.uniform(-.7,.7),2.3+random.uniform(-.4,.5)),(.25,.22,.28),leaf,1)
# scrub, grasses and rocks across sandy edges
for i in range(170):
    x=random.uniform(-16,16); y=random.uniform(-13,13)
    if abs(x)<7 and abs(y)<6: continue
    ico("small desert scrub",(x,y,.18),(.18,.22,random.uniform(.12,.28)),foliage,1)
for i in range(85):
    x=random.uniform(-16,16); y=random.uniform(-13,13)
    if abs(x)<7 and abs(y)<6: continue
    ico("scattered natural stones",(x,y,.15),(random.uniform(.12,.38),.22,random.uniform(.10,.25)),rocklight,1)

# lighting, camera and render-friendly world
world=bpy.context.scene.world
if world: world.color=(.22,.22,.22)
bpy.ops.object.light_add(type='SUN',location=(-8,-8,20)); sun=bpy.context.object; sun.data.energy=2.0; sun.rotation_euler=(math.radians(28),math.radians(-22),math.radians(-28))
scene=bpy.context.scene; scene.unit_settings.system='METRIC'
# Set export selection to all geometry; preserve source script and generate GLB
os.makedirs(os.path.dirname(OUT) or ".",exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True)
print("EXPORTED",OUT,"objects",len(bpy.context.scene.objects))
