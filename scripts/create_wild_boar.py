#!/usr/bin/env python3
"""Stage 2: detailed procedural Eurasian wild boar for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,split_hoof,tapered_ear,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-wild-boar.glb"
MANIFEST=BUILD/"wild-hunt-wild-boar-manifest.json"

def create_leg(prefix,x,y,coat,dark,front=True):
    if front:
        path=[(x,y,0.95),(x+0.015,y,0.68),(x+0.055,y,0.39),(x+0.06,y,0.20)]
        radii=[0.145,0.105,0.075,0.058]
    else:
        path=[(x,y,0.94),(x-0.12,y,0.69),(x-0.04,y,0.42),(x+0.01,y,0.20)]
        radii=[0.155,0.105,0.073,0.056]
    tapered_tube(prefix+"_Limb",path,radii,coat,sides=14)
    ellipsoid(prefix+"_Joint",path[2],(0.085,0.078,0.095),coat)
    split_hoof(prefix+"_Hoof",path[-1][0],y,hoof_mat=dark,width=0.14,depth=0.18)

def build():
    clear_scene()
    coat=make_material("Boar_Coat_Deep_Chestnut",(0.16,0.055,0.025),0.92)
    mid=make_material("Boar_Coat_Russet",(0.26,0.095,0.038),0.91)
    bristle=make_material("Bristles_Dark_Brown",(0.055,0.022,0.012),0.96)
    bristle_tip=make_material("Bristles_Warm_Tips",(0.34,0.16,0.075),0.94)
    snout=make_material("Snout_Slate_Brown",(0.12,0.075,0.052),0.78)
    dark=make_material("Hooves_Charcoal",(0.035,0.028,0.022),0.62)
    tusk=make_material("Tusks_Worn_Ivory",(0.78,0.66,0.43),0.42)
    ear_inner=make_material("Ear_Interior_Dusky_Rose",(0.24,0.065,0.052),0.88)
    eye=make_material("Eyes_Glossy_Amber_Brown",(0.055,0.018,0.006),0.22)
    glint=make_material("Eye_Catchlight",(0.95,0.82,0.58),0.18)

    # Voxel-remeshed masses create a unified silhouette instead of intersecting spheres.
    parts=[
        ellipsoid("Body_Core",(-0.08,0.0,1.00),(0.80,0.37,0.45),coat,segments=40,rings=28),
        ellipsoid("Shoulder_Mass",(0.43,0.0,1.02),(0.48,0.405,0.48),mid),
        ellipsoid("Hindquarter_Mass",(-0.62,0.0,0.97),(0.43,0.38,0.40),coat),
        ellipsoid("Neck_Mass",(0.72,0.0,1.08),(0.37,0.31,0.39),mid,rotation=(0.0,-0.20,0.0)),
        ellipsoid("Skull_Mass",(0.99,0.0,1.12),(0.32,0.265,0.275),coat),
        ellipsoid("Jaw_Mass",(1.05,0.0,0.955),(0.255,0.225,0.15),mid),
    ]
    remesh_union("Wild_Boar_Continuous_Anatomy",parts,coat,voxel_size=0.026,smooth_iterations=5)

    # Broad rooting snout, nasal disc and visible nostrils.
    ellipsoid("Snout_Bridge",(1.20,0.0,1.105),(0.30,0.205,0.16),mid)
    ellipsoid("Nasal_Disc",(1.445,0.0,1.105),(0.075,0.215,0.155),snout,segments=28,rings=18)
    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Nostril_{side}",(1.486,s*0.105,1.14),(0.018,0.035,0.042),dark,segments=16,rings=10)
        ellipsoid(f"EyeSocket_{side}",(1.06,s*0.241,1.245),(0.095,0.035,0.085),mid)
        ellipsoid(f"Eye_{side}",(1.085,s*0.269,1.248),(0.046,0.022,0.045),eye,segments=20,rings=14)
        ellipsoid(f"Eye_Glint_{side}",(1.10,s*0.288,1.265),(0.012,0.008,0.012),glint,segments=12,rings=8)
        tapered_ear(f"Ear_{side}",(0.83,s*0.20,1.31),(0.72,s*0.30,1.70),0.235,mid,ear_inner)
        # Curved ivory tusks grow upward from the jaw.
        tapered_tube(f"Tusk_{side}",[
            (1.055,s*0.205,0.985),(1.12,s*0.235,1.055),
            (1.19,s*0.245,1.16),(1.205,s*0.24,1.275)
        ],[0.055,0.046,0.027,0.004],tusk,sides=14)
        tapered_tube(f"Mouth_Corner_{side}",[
            (1.04,s*0.205,0.94),(1.19,s*0.19,0.93),(1.34,s*0.13,0.965)
        ],[0.018,0.013,0.006],dark,sides=8)

    # Short, stiff dorsal mane with alternating dark and warm-tipped bristles.
    for i in range(39):
        x=-0.78+i*0.039
        z=1.385+0.065*math.sin((x+0.35)*2.0)
        length=0.10+0.045*(0.5+0.5*math.sin(i*1.73))
        mat=bristle if i%4 else bristle_tip
        tapered_tube(f"Dorsal_Bristle_{i:02d}",[
            (x,0.0,z-0.035),(x-0.018,0.0,z+length*0.55),(x-0.045,0.0,z+length)
        ],[0.018,0.010,0.0015],mat,sides=6)

    create_leg("Front_Left",0.40,-0.255,mid,dark,True)
    create_leg("Front_Right",0.40,0.255,mid,dark,True)
    create_leg("Rear_Left",-0.58,-0.255,coat,dark,False)
    create_leg("Rear_Right",-0.58,0.255,coat,dark,False)
    tapered_tube("Tail",[(-0.92,0.0,1.12),(-1.05,0.0,0.99),(-1.12,0.0,0.88)],
                 [0.045,0.030,0.018],coat,sides=9)
    for i in range(7):
        a=2.0*math.pi*i/7
        y=math.cos(a)*0.026
        z=0.86+math.sin(a)*0.026
        tapered_tube(f"Tail_Tuft_{i}",[(-1.10,y,z),(-1.19,y*0.7,z-0.035)],
                     [0.018,0.001],bristle,sides=6)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    sys.path.insert(0, str(SCRIPT_DIR))
    from quadruped_animation import rig_and_animate_quadruped
    rig_data = rig_and_animate_quadruped("wild_boar")
    finalize_export("wild-hunt-wild-boar","Eurasian Wild Boar - Detailed Procedural Model",
        OUTPUT,MANIFEST,[
        "Continuous voxel-remeshed torso, shoulder, hindquarter, neck and skull.",
        "Separate rooting snout, nostrils, eyes, inset ears, curved ivory tusks and cloven hooves.",
        "Individual dorsal bristle geometry; no heavy particle fur system.",
        "Static prototype: skeletal rig and locomotion animations are not yet included."
    ])

if __name__=="__main__":
    main()
