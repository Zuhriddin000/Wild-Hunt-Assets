#!/usr/bin/env python3
"""Procedural mallard duck with a bird-specific wing and leg rig."""
from pathlib import Path
import math,sys,bpy
from mathutils import Matrix
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-mallard-duck.glb"
MANIFEST=BUILD/"wild-hunt-mallard-duck-manifest.json"

def bone(eb,name,head,tail,parent=None,deform=True):
    b=eb.new(name);b.head=head;b.tail=tail;b.use_deform=deform
    if parent:b.parent=eb[parent];b.use_connect=False
    return b

def make_rig():
    data=bpy.data.armatures.new("WH_Duck_Skeleton")
    rig=bpy.data.objects.new("WH_Duck_Rig",data);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode="EDIT")
    eb=data.edit_bones
    bone(eb,"root",(0,0,.04),(0,0,.45),deform=False)
    bone(eb,"body",(-.25,0,.78),(.18,0,.82),"root")
    bone(eb,"neck",(.36,0,.87),(.53,0,1.25),"body")
    bone(eb,"head",(.53,0,1.25),(.80,0,1.27),"neck")
    bone(eb,"tail",(-.50,0,.90),(-.83,0,1.02),"body")
    bone(eb,"wing_L",(-.02,-.20,.92),(-.28,-.47,.85),"body")
    bone(eb,"wing_R",(-.02,.20,.92),(-.28,.47,.85),"body")
    for side,label in [(-1,"L"),(1,"R")]:
        bone(eb,"leg_"+label,(-.12,side*.15,.55),(-.10,side*.15,.22),"body")
        bone(eb,"foot_"+label,(-.10,side*.15,.22),(.03,side*.15,.11),"leg_"+label)
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front=True;rig.display_type="WIRE"
    return rig

def group(obj,rig,name,weight=1.0):
    obj.data.transform(obj.matrix_world.copy())
    obj.matrix_world=Matrix.Identity(4)
    g=obj.vertex_groups.new(name=name)
    if len(obj.data.vertices):g.add(list(range(len(obj.data.vertices))),weight,"REPLACE")
    obj.parent=rig;obj.matrix_parent_inverse=Matrix.Identity(4)
    mod=obj.modifiers.new("WH Duck Skin","ARMATURE");mod.object=rig;mod.use_vertex_groups=True

def build():
    clear_scene()
    body=make_material("Duck_Body_Pearl_Grey",(0.48,.51,.50),.9)
    chest=make_material("Duck_Chest_Chestnut",(.31,.12,.055),.92)
    green=make_material("Duck_Mallard_Emerald_Head",(.025,.19,.115),.72)
    wing=make_material("Duck_Wing_Silver_Grey",(.30,.34,.34),.92)
    spec=make_material("Duck_Speculum_Blue",(.025,.12,.31),.55)
    white=make_material("Duck_Speculum_White",(.86,.85,.75),.86)
    dark=make_material("Duck_Bill_Tip_Eye",(.045,.025,.018),.45)
    bill=make_material("Duck_Bill_Yellow",(.83,.53,.075),.72)
    orange=make_material("Duck_Feet_Orange",(.72,.22,.035),.78)
    eye=make_material("Duck_Eye",(.012,.008,.004),.18)
    # Fused body, shoulder and neck base keeps the bird silhouette continuous.
    parts=[
      ellipsoid("Duck_Body_Core",(-.10,0,.78),(.50,.30,.34),body,segments=36,rings=24),
      ellipsoid("Duck_Chest",(.20,0,.72),(.30,.275,.31),chest),
      ellipsoid("Duck_Rump",(-.43,0,.80),(.30,.275,.29),body),
    ]
    from animal_common import remesh_union
    remesh_union("Duck_Continuous_Anatomy",parts,body,voxel_size=.018,smooth_iterations=4)
    tapered_tube("Duck_Neck",[(.25,0,.91),(.38,0,1.08),(.48,0,1.23)],[.15,.12,.105],green,sides=16)
    ellipsoid("Duck_Head",(.55,0,1.27),(.23,.19,.20),green)
    ellipsoid("Duck_Bill_Base",(.75,0,1.24),(.17,.13,.075),bill)
    ellipsoid("Duck_Bill_Tip",(.88,0,1.22),(.08,.105,.048),bill)
    for side in (-1,1):
      s=float(side)
      ellipsoid(f"Duck_EyeSocket_{side}",(.60,s*.165,1.31),(.065,.025,.067),green)
      ellipsoid(f"Duck_Eye_{side}",(.625,s*.184,1.315),(.031,.016,.033),eye,segments=16,rings=12)
      ellipsoid(f"Duck_Eye_Glint_{side}",(.635,s*.197,1.328),(.008,.005,.008),white,segments=10,rings=8)
      # Separate wing geometry is bound to its own joint for visible flap cycles.
      ellipsoid(f"Duck_Wing_{'L' if side<0 else 'R'}",(-.08,s*.285,.88),(.39,.075,.22),wing,rotation=(s*.10,.06,s*-.18),segments=28,rings=18)
      ellipsoid(f"Duck_Speculum_{'L' if side<0 else 'R'}",(-.14,s*.352,.84),(.22,.018,.095),spec,rotation=(s*.10,.06,s*-.18))
      ellipsoid(f"Duck_Speculum_Border_{'L' if side<0 else 'R'}",(-.08,s*.36,.94),(.19,.014,.035),white,rotation=(s*.10,.06,s*-.18))
      # Thin shanks, webbed feet and three forward toes.
      tapered_tube(f"Duck_Leg_{'L' if side<0 else 'R'}",[
        (-.12,s*.15,.58),(-.10,s*.15,.39),(-.10,s*.15,.20)
      ],[.045,.031,.025],orange,sides=9)
      ellipsoid(f"Duck_WebFoot_{'L' if side<0 else 'R'}",(.01,s*.15,.12),(.18,.105,.035),orange)
      for toe in (-1,0,1):
        tapered_tube(f"Duck_Toe_{'L' if side<0 else 'R'}_{toe}",[
          (.03,s*.15+toe*.035,.12),(.18,s*.15+toe*.045,.105),(.25,s*.15+toe*.05,.095)
        ],[.024,.014,.001],orange,sides=7)
    for i in range(5):
      x=-.50-i*.025
      tapered_tube(f"Duck_Tail_Feather_{i}",[(x,0,.96),(x-.12,0,1.03),(x-.22,0,1.08)],
                   [.055,.035,.002],body,sides=8)

def keyrot(rig,name,axis,angle,frame):
    pb=rig.pose.bones.get(name)
    if not pb:return
    pb.rotation_mode="QUATERNION"
    basis=pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion=(basis.inverted()@Matrix.Rotation(angle,3,axis)@basis).to_quaternion()
    pb.keyframe_insert(data_path="rotation_quaternion",frame=frame,group=name)

def make_clip(rig,name,end,frames,pose):
    action=bpy.data.actions.new(name);rig.animation_data.action=action
    for f in frames:pose(f)
    rig.animation_data.action=None
    track=rig.animation_data.nla_tracks.new();track.name=name
    strip=track.strips.new(name,1,action);strip.blend_type="REPLACE";strip.extrapolation="NOTHING"
    strip.action_frame_start=1;strip.action_frame_end=end;strip.frame_end=end

def animate(rig):
    rig.animation_data_create()
    idle=[1,13,25,37,49]; gait=[1,9,17,25,33]
    def breathe(f):
      p=(f-1)/48*math.tau
      keyrot(rig,"body","Y",.012*math.sin(p),f)
      keyrot(rig,"neck","Y",.025*math.sin(p+.3),f)
      keyrot(rig,"head","Y",.035*math.sin(p+.5),f)
      keyrot(rig,"tail","Z",.07*math.sin(p*1.5),f)
      keyrot(rig,"wing_L","X",.025*math.sin(p),f);keyrot(rig,"wing_R","X",-.025*math.sin(p),f)
    def waddle(f,amp):
      p=(f-1)/32*math.tau
      keyrot(rig,"body","Y",.045*math.sin(p*2),f)
      keyrot(rig,"body","Z",.025*math.sin(p),f)
      keyrot(rig,"leg_L","Y",amp*math.sin(p),f);keyrot(rig,"leg_R","Y",amp*math.sin(p+math.pi),f)
      keyrot(rig,"foot_L","Y",-.25*amp*math.sin(p),f);keyrot(rig,"foot_R","Y",-.25*amp*math.sin(p+math.pi),f)
      flap=0.12 if amp<.4 else .22
      keyrot(rig,"wing_L","X",flap*math.sin(p*2),f);keyrot(rig,"wing_R","X",-flap*math.sin(p*2),f)
      keyrot(rig,"neck","Y",.035*math.sin(p+.2),f)
      keyrot(rig,"head","Y",-.035*math.sin(p+.3),f)
    def feed(f):
      p=(f-1)/24*math.tau
      keyrot(rig,"neck","Y",.12+.055*math.sin(p),f)
      keyrot(rig,"head","Y",.18+.07*math.sin(p+.4),f)
      keyrot(rig,"body","Y",.02*math.sin(p),f)
    make_clip(rig,"WH_Duck_Idle",49,idle,breathe)
    make_clip(rig,"WH_Duck_Walk",33,gait,lambda f:waddle(f,.30))
    make_clip(rig,"WH_Duck_Run",33,gait,lambda f:waddle(f,.58))
    make_clip(rig,"WH_Duck_Feed",25,[1,7,13,19,25],feed)
    for pb in rig.pose.bones:pb.rotation_mode="QUATERNION"
    bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=49;bpy.context.scene.frame_set(1)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    rig=make_rig()
    for obj in [o for o in bpy.context.scene.objects if o.type=="MESH"]:
      name=obj.name
      if name=="Duck_Continuous_Anatomy": group(obj,rig,"body")
      elif "Wing_" in name or "Speculum" in name:
        group(obj,rig,"wing_L" if name.endswith("_L") else "wing_R")
      elif "Tail" in name: group(obj,rig,"tail")
      elif "Neck" in name: group(obj,rig,"neck")
      elif "Head" in name or any(t in name for t in ("Bill","Eye")): group(obj,rig,"head")
      elif "Leg_L" in name or "WebFoot_L" in name or "Toe_L" in name: group(obj,rig,"leg_L" if "Leg_L" in name else "foot_L")
      elif "Leg_R" in name or "WebFoot_R" in name or "Toe_R" in name: group(obj,rig,"leg_R" if "Leg_R" in name else "foot_R")
      else: group(obj,rig,"body")
    animate(rig)
    finalize_export("wild-hunt-mallard-duck","Mallard Duck - Bird-Specific Rigged Model",OUTPUT,MANIFEST,[
      "Mallard body with emerald drake head, chestnut chest, speculum and webbed feet.",
      "Bird-specific skeleton with independently articulated wings, neck, head, tail and legs.",
      "Idle, waddle Walk, quick Run and Feed clips; Run includes subtle wing motion."
    ])

if __name__=="__main__":
    main()
