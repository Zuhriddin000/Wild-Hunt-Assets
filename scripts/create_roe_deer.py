#!/usr/bin/env python3
"""Stage 3: procedural European roe deer for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,split_hoof,tapered_ear,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-roe-deer.glb"
MANIFEST=BUILD/"wild-hunt-roe-deer-manifest.json"

def leg(prefix,x,y,coat,lower,hoof):
    if x>0:
        path=[(x,y,1.03),(x+0.025,y,0.77),(x+0.015,y,0.47),(x+0.02,y,0.18)]
    else:
        path=[(x,y,1.00),(x-0.10,y,0.74),(x-0.04,y,0.46),(x+0.015,y,0.18)]
    tapered_tube(prefix+"_Upper",path[:3],[0.072,0.055,0.039],coat,sides=12)
    tapered_tube(prefix+"_Cannon",path[2:],[0.040,0.030],lower,sides=10)
    ellipsoid(prefix+"_Knee",path[2],(0.047,0.045,0.065),coat,segments=18,rings=12)
    split_hoof(prefix+"_Hoof",path[-1][0],y,hoof_mat=hoof,width=0.09,depth=0.12)

def antler(side,bone):
    s=float(side)
    base=(0.88,s*0.09,2.05)
    main=[base,(0.91,s*0.13,2.16),(0.94,s*0.18,2.27),(0.90,s*0.23,2.36)]
    tapered_tube(f"Roe_Antler_{side}_Beam",main,[0.025,0.021,0.015,0.006],bone,sides=8)
    tines=[
        ([(0.91,s*0.13,2.16),(1.00,s*0.15,2.22),(1.08,s*0.16,2.28)],[0.016,0.010,0.002]),
        ([(0.94,s*0.18,2.27),(1.02,s*0.20,2.34),(1.09,s*0.22,2.39)],[0.014,0.009,0.002]),
    ]
    for i,(pts,r) in enumerate(tines):
        tapered_tube(f"Roe_Antler_{side}_Tine_{i}",pts,r,bone,sides=7)

def build():
    clear_scene()
    coat=make_material("Roe_Coat_Summer_Russet",(0.42,0.17,0.065),0.92)
    highlight=make_material("Roe_Coat_Golden",(0.56,0.25,0.095),0.92)
    cream=make_material("Roe_Cream_Underside",(0.78,0.65,0.44),0.96)
    rump=make_material("Roe_Rump_Pale_Buff",(0.86,0.76,0.60),0.96)
    dark=make_material("Roe_Hooves_Nose",(0.045,0.025,0.018),0.58)
    bone=make_material("Roe_Antler_Bone",(0.62,0.45,0.25),0.78)
    inner=make_material("Roe_Ear_Inner",(0.30,0.075,0.055),0.9)
    eye=make_material("Roe_Eye_Dark_Brown",(0.055,0.018,0.006),0.22)
    glint=make_material("Roe_Eye_Glint",(0.96,0.83,0.62),0.16)

    parts=[
        ellipsoid("Roe_Torso",(-0.06,0.0,1.13),(0.59,0.275,0.33),coat,segments=36,rings=24),
        ellipsoid("Roe_Chest",(0.35,0.0,1.16),(0.32,0.27,0.34),highlight),
        ellipsoid("Roe_Haunch",(-0.47,0.0,1.12),(0.34,0.29,0.34),coat),
        ellipsoid("Roe_Neck_Base",(0.58,0.0,1.32),(0.24,0.205,0.34),highlight,rotation=(0.0,-0.22,0.0)),
        ellipsoid("Roe_Skull",(0.83,0.0,1.56),(0.205,0.15,0.17),coat),
    ]
    remesh_union("Roe_Continuous_Anatomy",parts,coat,voxel_size=0.020,smooth_iterations=5)

    tapered_tube("Roe_Neck_Front",[(0.50,0.0,1.43),(0.65,0.0,1.58),(0.78,0.0,1.68)],
                 [0.16,0.13,0.095],highlight,sides=16)
    ellipsoid("Roe_Throat",(0.60,0.0,1.38),(0.15,0.16,0.23),cream)
    ellipsoid("Roe_Muzzle_Bridge",(0.98,0.0,1.535),(0.23,0.105,0.09),highlight)
    ellipsoid("Roe_Muzzle_Lower",(1.02,0.0,1.47),(0.17,0.09,0.055),cream)
    ellipsoid("Roe_Nose",(1.19,0.0,1.545),(0.045,0.073,0.046),dark,segments=18,rings=12)
    ellipsoid("Roe_Rump_Patch",(-0.70,0.0,1.17),(0.13,0.225,0.22),rump)
    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Roe_EyeSocket_{side}",(0.92,s*0.137,1.61),(0.065,0.025,0.055),highlight)
        ellipsoid(f"Roe_Eye_{side}",(0.94,s*0.158,1.615),(0.033,0.016,0.035),eye,segments=18,rings=12)
        ellipsoid(f"Roe_Eye_Glint_{side}",(0.949,s*0.172,1.628),(0.008,0.005,0.009),glint,segments=10,rings=8)
        tapered_ear(f"Roe_Ear_{side}",(0.77,s*0.13,1.68),(0.51,s*0.34,1.79),0.19,highlight,inner)
        ellipsoid(f"Roe_Antler_Pedicle_{side}",(0.83,s*0.08,1.70),(0.045,0.04,0.07),bone)
        antler(side,bone)

    # Fine lower-neck and shoulder contour locks, not expensive particle fur.
    for i in range(10):
        x=0.15+i*0.045
        z=1.34+0.035*math.sin(i*0.7)
        tapered_tube(f"Roe_Shoulder_Fur_{i}",[(x,0.0,z),(x+0.015,0.0,z-0.09),(x+0.025,0.0,z-0.13)],
                     [0.025,0.014,0.001],highlight if i%2 else cream,sides=6)

    leg("Roe_Front_Left",0.36,-0.19,highlight,coat,dark)
    leg("Roe_Front_Right",0.36,0.19,highlight,coat,dark)
    leg("Roe_Rear_Left",-0.49,-0.20,coat,dark,dark)
    leg("Roe_Rear_Right",-0.49,0.20,coat,dark,dark)
    tapered_tube("Roe_Short_Tail",[(-0.72,0.0,1.27),(-0.82,0.0,1.18),(-0.86,0.0,1.12)],
                 [0.055,0.042,0.018],coat,sides=9)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    sys.path.insert(0, str(SCRIPT_DIR))
    from quadruped_animation import rig_and_animate_quadruped
    rig_data = rig_and_animate_quadruped("roe_deer")
    finalize_export("wild-hunt-roe-deer","European Roe Deer - Procedural Model",OUTPUT,MANIFEST,[
        "Distinct small cervid proportions with slender legs, narrow chest and compact hindquarters.",
        "Short forked antlers, large ears, pale rump patch and fine coat contour geometry.",
        "Static prototype; rigging, skin weights and locomotion animations are not included."
    ])

if __name__=="__main__":
    main()
