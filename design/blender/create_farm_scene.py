"""Original Kisan Rahnuma animated 3D farm diorama. Run with Blender 4.3+:
blender -b --python create_farm_scene.py -- /path/to/output
Creates editable .blend and one preview frame. No external assets.
"""
import bpy, math, random, pathlib, sys
from mathutils import Vector
from math import sin, cos, pi
out=pathlib.Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.').resolve()
out.mkdir(parents=True,exist_ok=True)
random.seed(42)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def mat(name, rgb):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); return m
green=mat('Sage green',(.21,.46,.26)); deep=mat('Forest green',(.075,.27,.18)); bright=mat('New growth',(.43,.66,.24))
gold=mat('Wheat gold',(.83,.62,.25)); amber=mat('Wheat ochre',(.65,.42,.14)); soil=mat('Rich soil',(.40,.27,.17)); soil2=mat('Raised beds',(.55,.37,.23))
grass=mat('Grassy island',(.30,.50,.27)); earth=mat('Earth edge',(.36,.30,.22)); water=mat('Irrigation water',(.30,.64,.67)); pale=mat('Natural cotton',(.96,.94,.86))
skin=mat('Farmer skin',(.62,.35,.19)); darkskin=mat('Hands & nose',(.56,.29,.14)); navy=mat('Deep ink',(.075,.16,.14))
shirt=mat('Kurta',(.14,.47,.40)); pants=mat('Natural trousers',(.79,.70,.53)); cream=mat('Turban',(.97,.91,.74))
wood=mat('Wood',(.39,.23,.13)); stone=mat('Clay path',(.81,.70,.49)); copper=mat('Lens rim',(.92,.67,.27))
def finish(o,name,m,parent=None):
    o.name=name
    if m: o.data.materials.append(m)
    if parent:o.parent=parent
    return o
def cube(name,loc,scale,m,b=.08,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b:
        mod=o.modifiers.new('Soft round edges','BEVEL');mod.width=b;mod.segments=3
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return finish(o,name,m,parent)
def ball(name,loc,scale,m,parent=None,seg=16,rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,location=loc)
    o=bpy.context.object;o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    return finish(o,name,m,parent)
def rod(name,a,b,r,m,parent=None,vertices=12):
    a,b=Vector(a),Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=(a+b)/2)
    o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=True
    return finish(o,name,m,parent)
def empty(name,loc,parent=None):
    o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=loc
    if parent:o.parent=parent
    return o
def leaf(name,base,tip,width,m,parent):
    a,b=Vector(base),Vector(tip);d=b-a
    o=ball(name,(a+b)/2,(width,width*.35,d.length*.56),m,parent,12,6)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def sway(obj,amp,phase,axis=1):
    for f in [1,13,25,37,49,61]:
        obj.rotation_euler[axis]=amp*sin((f-1)/60*2*pi+phase)
        obj.keyframe_insert(data_path='rotation_euler',frame=f,index=axis)
# The miniature stage. Soft bevels and three distinct crops.
cube('Island | earth foundation',(0,0,-.28),(12.6,4.25,.52),earth,.19)
cube('Island | grass top',(0,0,-.04),(12.6,4.25,.20),grass,.13)
cube('Field path',(0,-1.51,.085),(12.1,.65,.12),stone,.09)
for x in [-4.0,0,4.0]:
    cube('Raised plot',(x,.25,.14),(3.65,2.6,.25),soil2,.12)
# Wheat: swaying clusters of golden seed heads, paired leaves.
for row in range(3):
    for col in range(7):
        x=-5.42+col*.45; y=-.62+row*.77; z=.29
        root=empty('Wheat wind pivot',(x,y,z))
        h=random.uniform(.49,.76)
        rod('Wheat stem',(0,0,0),(0,0,h),.025,amber,root,8)
        for side in [-1,1]:
            leaf('Blade',(0,0,.17),(side*.17,.03,.39),.045,gold,root)
        for j in range(3):
            for side in [-1,1]:
                o=ball('Wheat kernel',(side*.044,0,h+j*.075),(.053,.044,.092),gold,root,12,6);o.rotation_euler[1]=side*.42
        ball('Wheat crown',(0,0,h+.23),(.034,.035,.068),amber,root,12,6)
        sway(root,.12,col*.35+row*.7)
# Rice: a flooded paddy, clusters of alternating tapered blades.
cube('Paddy water',(0,.25,.29),(3.39,2.32,.095),water,.10)
for row in range(3):
    for col in range(6):
        x=-1.30+col*.52;y=-.51+row*.78
        root=empty('Rice wind pivot',(x,y,.34))
        for j in range(5):
            a=j*2*pi/5
            h=random.uniform(.47,.75)
            leaf('Rice blade',(0,0,0),(.23*cos(a),.23*sin(a),h),.047,bright if j%2==0 else green,root)
        sway(root,.09,row*.6+col*.45)
# Cotton: green bushes, white cotton bolls.
for row in range(2):
    for col in range(5):
        x=2.71+col*.65; y=-.24+row*1.08
        root=empty('Cotton wind pivot',(x,y,.27))
        rod('Cotton stem',(0,0,0),(0,0,.78),.045,wood,root)
        for j in range(3):
            a=j*2*pi/3+col*.48
            p=(.20*cos(a),.20*sin(a),.36+j*.12)
            tip=(.31*cos(a),.31*sin(a),.56+j*.12)
            rod('Cotton branch',(0,0,.3+j*.13),tip,.022,wood,root)
            leaf('Cotton leaf',p,(p[0]*1.75,p[1]*1.75,p[2]+.1),.14,green,root)
            for k in range(3):
                t=k*2*pi/3; ball('Cotton boll',(tip[0]+.055*cos(t),tip[1]+.055*sin(t),tip[2]),(.09,.095,.10),pale,root,12,6)
        sway(root,.065,row*.7+col*.56)
# Farmer: original rounded stylized character. Pivoted head and right arm.
farmer=empty('Farmer | master rig',(-.61,-1.40,.18))
# Move lower legs slightly apart, profile remains visible.
for side in [-1,1]:
    rod('Trouser leg',(side*.15,0,.16),(side*.13,0,.69),.125,pants,farmer)
    ball('Shoe',(side*.15,-.095,.105),(.17,.235,.10),navy,farmer)
cube('Kurta body',(0,0,.94),(.61,.39,.73),shirt,.17,farmer)
ball('Collar',(0,0,1.28),(.19,.19,.12),cream,farmer)
head=empty('Head nod pivot',(0,0,1.25),farmer)
ball('Neck',(0,0,.09),(.105,.11,.15),skin,head)
ball('Head',(0,-.015,.36),(.252,.22,.29),skin,head,24,12)
ball('Nose',(0,-.219,.35),(.055,.07,.065),darkskin,head)
for side in [-1,1]:
    ball('Ear',(side*.25,-.005,.38),(.054,.06,.082),skin,head)
    ball('Eye',(side*.09,-.214,.411),(.026,.018,.027),navy,head)
    ball('Eye glint',(side*.09-.007,-.23,.419),(.009,.007,.009),pale,head)
ball('Beard',(0,-.085,.225),(.202,.176,.121),navy,head)
# Wrapped head covering with banded rounded layers.
ball('Turban',(0,.013,.60),(.32,.27,.19),cream,head,24,12)
for i in range(3):
    b=ball('Turban folds',(0,-.025,.535+i*.045),(.324-i*.014,.245-i*.008,.065),cream if i%2 else pants,head,24,12)
    b.rotation_euler[1]=-.15
# left arm bent with handheld tablet
rod('Left sleeve',(-.276,0,1.12),(-.40,-.10,.88),.115,shirt,farmer)
rod('Left forearm',(-.40,-.10,.88),(-.20,-.38,.94),.085,skin,farmer)
ball('Hand',(-.20,-.39,.95),(.10,.09,.09),skin,farmer)
tablet=cube('Field notes',(-.15,-.43,.99),(.32,.065,.39),deep,.045,farmer);tablet.rotation_euler[0]=-.23
# right shoulder, forearm, magnifying glass on moving pivot.
arm=empty('Inspection arm pivot',(.28,0,1.14),farmer)
rod('Right sleeve',(0,0,0),(.20,-.09,-.23),.11,shirt,arm)
rod('Right forearm',(.20,-.09,-.23),(.29,-.34,-.04),.078,skin,arm)
ball('Right hand',(.29,-.34,-.04),(.093,.095,.09),skin,arm)
rod('Lens handle',(.29,-.36,-.05),(.47,-.39,.19),.052,deep,arm)
bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=10,location=(.54,-.39,.35),major_radius=.20,minor_radius=.039,rotation=(pi/2,0,0))
finish(bpy.context.object,'Magnifying glass rim',copper,arm)
# Farmer moves magnifier toward the crop, then returns; seamless loop.
for f,angle in [(1,-.20),(16,-.52),(31,-.15),(46,.14),(61,-.20)]:
    arm.rotation_euler[1]=angle;arm.keyframe_insert(data_path='rotation_euler',index=1,frame=f)
    head.rotation_euler[0]=-.10+.12*sin((f-1)/60*2*pi);head.keyframe_insert(data_path='rotation_euler',index=0,frame=f)
# A narrow irrigation pipe and water tank as additional miniature agricultural details.
cube('Irrigation reservoir',(5.57,-1.43,.28),(.70,.56,.32),water,.11)
rod('Water feed',(5.57,-1.43,.44),(5.57,-.58,.44),.048,deep)
# Camera and color-managed workbench lighting. Video is a real Blender render.
bpy.ops.object.camera_add(location=(.25,-14.8,7.8))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.50))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=13.85;s.camera=cam
s.render.engine='BLENDER_WORKBENCH'
d=s.display.shading;d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=1.1;d.curvature_valley_factor=.8;d.show_specular_highlight=False;d.background_type='WORLD'
s.world.color=(.94,.96,.91)
s.view_settings.view_transform='Standard'
s.render.resolution_x=960;s.render.resolution_y=400;s.render.resolution_percentage=100
s.render.fps=15;s.frame_start=1;s.frame_end=60
s.render.image_settings.file_format='PNG';s.render.film_transparent=False;s.render.image_settings.color_mode='RGB'
s.render.filepath=str(out/'frame_');s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Kisan_Rahnuma_Farm.blend'))
# Run only one still first to permit a visual quality check.
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
