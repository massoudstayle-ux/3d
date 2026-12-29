import bpy, math, random, os
from mathutils import Vector
random.seed(17)
OUT = os.environ.get("OUTPUT_GLB", "results/region-01-village.glb")
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
def mat(name, color, rough=0.85, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.roughness=rough; m.metallic=metallic; return m
sand=mat("warm sandstone",(0.55,.34,.19)); light=mat("sunlit plaster",(.72,.55,.34)); dark=mat("aged timber",(.16,.085,.045)); wood=mat("wood",(.34,.19,.09)); roof=mat("dark glazed roof",(.12,.16,.17)); tile=mat("terracotta roof",(.42,.19,.11)); stone=mat("paving",(.48,.39,.28)); water=mat("stream water",(.035,.24,.27),.22,.15); green=mat("foliage",(.12,.22,.09)); leaf=mat("palm leaves",(.18,.29,.09)); rock=mat("red cliff",(.42,.20,.10)); cloth=mat("market awning",(.72,.55,.32))
def cube(n,loc,scale,ma,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
    if bev: mod=o.modifiers.new("soft worn edges","BEVEL"); mod.width=bev; mod.segments=2; o.modifiers.new("weighted corner normals","WEIGHTED_NORMAL")
    return o
def cyl(n,loc,r,depth,ma,verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc); o=bpy.context.object; o.name=n; o.data.materials.append(ma); return o
def roofbox(n,x,y,z,w,d,ma,angle=0):
    o=cube(n,(x,y,z),(w,d,.22),ma,.04); o.rotation_euler[1]=angle; return o
def house(x,y,w=4,d=3,h=2.8, japanese=False):
    cube("plaster house",(x,y,h/2),(w,d,h),light,.08)
    for xx in (x-w*.25,x+w*.25):
        cube("timber post",(xx,y-d/2-.03,h/2),( .13,.12,h),dark)
    cube("wooden door",(x,y-d/2-.075,.95),(.85,.10,1.9),dark,.03)
    for xx in (x-w*.33,x+w*.33):
        cube("window",(xx,y-d/2-.08,1.8),(.55,.09,.65),dark)
    if japanese:
        # two pitched roof slabs
        a=roofbox("curved tiled roof",x,y,z=h+.25,w=w+1,d=d+1,ma=roof,angle=-.28)
        b=roofbox("curved tiled roof",x,y,z=h+.25,w=w+1,d=d+1,ma=roof,angle=.28)
    else:
        cube("flat parapet roof",(x,y,h+.13),(w+.25,d+.25,.28),sand,.04)
        for xx in (-w/2,w/2):
            cube("roof crenellation",(x+xx,y,h+.32),(.3,d+.3,.25),sand)
def palm(x,y,scale=1):
    cyl("palm trunk",(x,y,1.8*scale),.20*scale,3.6*scale,wood,10)
    for i in range(8):
        a=i*math.tau/8; o=cube("palm frond",(x+math.cos(a)*.85*scale,y+math.sin(a)*.85*scale,3.5*scale),(.22*scale,1.8*scale,.09*scale),leaf)
        o.rotation_euler[2]=a; o.rotation_euler[1]=-.22
def rockform(x,y,z,sx,sy,sz):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x,y,z)); o=bpy.context.object; o.name="weathered red rock"; o.scale=(sx,sy,sz); o.data.materials.append(rock)
# base island / terrain
cube("terrain foundation",(0,0,-.55),(34,28,1),sand,.35)
cube("central paved square",(0,0,.04),(15,12,.12),stone,.08)
# winding stream on right and front
cube("blue-green stream",(7,-3,-.02),(3.3,22,.16),water,.2)
cube("stream bend",(4,-12,-.02),(8,3,.16),water,.2)
# stone banks
for y in range(-12,11,2):
    cube("stream bank",(5.1,y,.15),(.65,1.8,.45),stone,.1)
    cube("stream bank",(8.9,y,.15),(.65,1.8,.45),stone,.1)
# bridge deck and railings
cube("arched bridge deck",(7,-3,.65),(4.4,5,.35),wood,.15)
for xx in (5.2,8.8):
    cube("bridge handrail",(xx,-3,1.35),(.16,5,.16),dark)
    for yy in (-5,-4,-3,-2,-1):
        cube("bridge baluster",(xx,yy,1.0),(.12,.12,.8),wood)
# central multi-tier watch pagoda
cyl("tower stone base",(0,0,.8),2.15,1.5,sand,12)
for z,r in ((1.8,2.25),(4.0,1.75),(6.1,1.35)):
    cyl("tower timber floor",(0,0,z),r,1.5,dark,8)
    cyl("tower plaster wall",(0,0,z+.68),r*.82,1.25,light,8)
    # broad eaves
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=r*1.35,radius2=r*.65,depth=.55,location=(0,0,z+1.55)); bpy.context.object.name="pagoda tiled eaves"; bpy.context.object.data.materials.append(roof)
cyl("tower dome",(0,0,8.35),1.0,1.3,tile,16)
cyl("spire",(0,0,9.25),.07,1.0,dark,8)
# surrounding homes in planned ring
for x,y,w,d,j in [(-8,-7,4,3,False),(-8,-2,3.6,3,False),(-8,5,4,3,False),(-3,8,4,3,True),(3,8,4,3,True),(11,5,4,3,True),(11,0,4,3,True),(11,-8,4,3,False),(-2,-9,4,3,True)]:
    house(x,y,w,d,2.8,j)
# fortified entrance wall and gate to west
for y in (-5,0,5):
    cube("fortress wall",(-13,y,1.5),(1,5,3),sand,.08)
for x in (-13,-10):
    cube("gate tower",(x,-10,2),(2,2,4),light,.1)
cube("gate lintel",(-11.5,-10,4),(4,2,1),sand,.1)
cube("gate dark opening",(-11.5,-10.95,1.6),(2.2,.1,3.2),dark)
# market stalls in south-west plaza
for x in (-5,-2,1):
    cube("market stall counter",(x,-6,.75),(2.2,1,.9),wood,.05)
    for xx in (x-1,x+1):
        cube("awning post",(xx,-6,2),(.10,.10,2.5),dark)
    aw=cube("striped fabric awning",(x,-6,2.9),(2.5,1.8,.12),cloth); aw.rotation_euler[1]=-.12
    for i in range(3):
        cyl("market basket",(x-.65+i*.65,-6.7,1.25),.22,.35,sand,10)
# trees and shrubs
for x,y,s in [(-11,9,1),(-11,-7,.9),(4,10,.8),(10,-11,1),(2,-11,.8),(-5,3,.7)]:
    cyl("tree trunk",(x,y,1),.18,2,wood)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,2.3)); bpy.context.object.name="tree canopy"; bpy.context.object.scale=(1.1,1,1.25); bpy.context.object.data.materials.append(green)
for x,y,s in [(-10,2,1),(-9,-10,1),(3,5,1),(10,9,1),(2,-8,1)]:
    palm(x,y,s)
# canyon walls around rear edge and waterfall feature
for i in range(9):
    x=-14+i*3.3; rockform(x,12.3,2.0,2.0,1.4,2.8+random.random()*1.2)
# waterfall stream drop near rear-right
cube("waterfall",(7,10,1.5),(1.4,.25,3),water,.12)
cube("upper pool",(7,9.2,.15),(4,2,.2),water,.2)
# scatter boulders
for i in range(24):
    x=random.uniform(-15,15); y=random.choice([random.uniform(-13,-10),random.uniform(10,13)])
    rockform(x,y,.1,random.uniform(.3,.8),.5,random.uniform(.3,.9))
# ground path connectors
for x,y in [(-5,0),(4,0),(0,-5),(0,5)]:
    cube("stone walkway",(x,y,.14),(3,2,.12),stone,.04)
# lighting and camera for preview render (GLB still exports all geometry)
world=bpy.context.scene.world
if world: world.color=(.18,.18,.18)
bpy.ops.object.light_add(type='SUN', location=(0,-5,18)); bpy.context.object.data.energy=2.2; bpy.context.object.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-25))
# organize scene units
scene=bpy.context.scene; scene.unit_settings.system='METRIC'
os.makedirs(os.path.dirname(OUT) or ".",exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True)
print("EXPORTED",OUT)
