#!/usr/bin/env python3
"""Stage 2: detailed procedural red fox for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,tapered_ear,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-red-fox.glb"
MANIFEST=BUILD/"wild-hunt-red-fox-manifest.json"

def fox_leg(prefix,x,y,coat,sock):
    path=[(x,y,0.91),(x+(0.035 if x>0 else -0.07),y,0.63),
          (x+(0.055 if x>0 else 0.015),y,0.34),(x+(0.07 if x>0 else 0.045),y,0.15)]
    tapered_tube(prefix+"_UpperLeg",path[:3],[0.092,0.068,0.046],coat,sides=12)
    tapered_tube(prefix+"_DarkSock",[path[2],path[3]],[0.047,0.044],sock,sides=12)
    ellipsoid(prefix+"_Paw",(path[3][0]+0.035,y,0.115),(0.105,0.075,0.055),sock,segments=20,rings=12)

def build():
    clear_scene()
    rust=make_material("Fox_Coat_Burnt_Orange",(0.46,0.135,0.035),0.91)
    golden=make_material("Fox_Coat_Golden_Russet",(0.62,0.235,0.055),0.91)
    cream=make_material("Fox_Cream_Throat_Belly",(0.78,0.66,0.47),0.94)
    white=make_material("Fox_Tail_Tip_Ivory",(0.88,0.82,0.69),0.95)
    black=make_material("Fox_Legs_Ears_Nose",(0.035,0.022,0.018),0.76)
    ear_inner=make_material("Fox_Ear_Inner",(0.30,0.065,0.045),0.9)
    eye=make_material("Fox_Eye_Deep_Amber",(0.10,0.028,0.006),0.22)
    glint=make_material("Fox_Eye_Glint",(0.98,0.84,0.61),0.16)

    # Slender torso, deeper chest and compact haunch are fused into one smooth body.
    parts=[
        ellipsoid("Fox_Torso",(-0.06,0.0,0.93),(0.66,0.285,0.32),rust,segments=40,rings=28),
        ellipsoid("Fox_Chest",(0.40,0.0,0.98),(0.34,0.285,0.36),golden),
        ellipsoid("Fox_Haunch",(-0.48,0.0,0.91),(0.37,0.30,0.34),rust),
        ellipsoid("Fox_Neck",(0.59,0.0,1.10),(0.30,0.235,0.32),golden,rotation=(0.0,-0.24,0.0)),
        ellipsoid("Fox_Skull",(0.83,0.0,1.19),(0.235,0.19,0.20),rust),
        ellipsoid("Fox_Cheeks",(0.91,0.0,1.095),(0.20,0.18,0.14),cream),
    ]
    remesh_union("Fox_Continuous_Anatomy",parts,rust,voxel_size=0.022,smooth_iterations=5)

    # Narrow muzzle with a cream lower jaw and small black nose.
    ellipsoid("Fox_Muzzle_Bridge",(1.035,0.0,1.145),(0.285,0.125,0.105),golden)
    ellipsoid("Fox_Lower_Jaw",(1.015,0.0,1.065),(0.225,0.115,0.055),cream)
    ellipsoid("Fox_Nose",(1.292,0.0,1.155),(0.047,0.085,0.055),black,segments=20,rings=14)
    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Fox_EyePatch_{side}",(0.905,s*0.166,1.235),(0.095,0.035,0.083),golden)
        ellipsoid(f"Fox_Eye_{side}",(0.925,s*0.194,1.238),(0.039,0.018,0.043),eye,segments=20,rings=14)
        ellipsoid(f"Fox_Eye_Glint_{side}",(0.937,s*0.210,1.253),(0.010,0.006,0.011),glint,segments=12,rings=8)
        tapered_ear(f"Fox_Ear_{side}",(0.75,s*0.14,1.31),(0.69,s*0.205,1.72),0.205,rust,ear_inner)

    ellipsoid("Fox_Throat_Bib",(0.49,0.0,0.83),(0.23,0.225,0.22),cream)
    ellipsoid("Fox_Belly_Patch",(-0.06,0.0,0.70),(0.49,0.205,0.105),cream)

    # Dark lower legs and small paws.
    fox_leg("Fox_Front_Left",0.38,-0.205,golden,black)
    fox_leg("Fox_Front_Right",0.38,0.205,golden,black)
    fox_leg("Fox_Rear_Left",-0.50,-0.215,rust,black)
    fox_leg("Fox_Rear_Right",-0.50,0.215,rust,black)

    # Large fox brush with an ivory terminal tip.
    tail_points=[(-0.58,0.0,1.04),(-0.82,0.0,0.98),(-1.05,0.0,0.84),
                 (-1.24,0.0,0.66),(-1.40,0.0,0.52),(-1.52,0.0,0.49)]
    tapered_tube("Fox_Bushy_Tail_Core",tail_points,[0.16,0.235,0.265,0.235,0.17,0.055],rust,sides=18)
    tapered_tube("Fox_Tail_White_Tip",[
        (-1.34,0.0,0.55),(-1.45,0.0,0.50),(-1.56,0.0,0.48),(-1.62,0.0,0.49)
    ],[0.16,0.135,0.095,0.012],white,sides=16)

    # Fine directional locks add a layered silhouette without expensive fur particles.
    for i in range(22):
        t=i/21.0
        x=-0.72-0.78*t
        z=0.99-0.43*t
        side=-1.0 if i%2 else 1.0
        y=side*(0.08+0.11*math.sin(t*math.pi))
        length=0.10+0.045*math.sin(i*1.6)
        tapered_tube(f"Tail_Fur_Lock_{i:02d}",[
            (x,y,z+0.06),(x-0.08,y*1.08,z+0.02),(x-0.14,y*1.04,z-length)
        ],[0.032,0.019,0.0015],golden if i%3 else cream,sides=6)

    # Soft pale cheek ruffs frame the pointed muzzle.
    for side in (-1,1):
        s=float(side)
        for i in range(5):
            z=1.04+i*0.045
            tapered_tube(f"Fox_Cheek_Ruff_{side}_{i}",[
                (0.80,s*0.17,z+0.04),(0.73,s*0.205,z),(0.68,s*0.21,z-0.035)
            ],[0.035,0.022,0.001],cream if i%2==0 else golden,sides=6)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    sys.path.insert(0, str(SCRIPT_DIR))
    from quadruped_animation import rig_and_animate_quadruped
    rig_data = rig_and_animate_quadruped("red_fox")
    finalize_export("wild-hunt-red-fox","Red Fox - Detailed Procedural Model",
        OUTPUT,MANIFEST,[
        "Continuous remesh-fused torso, chest, haunches, neck and skull.",
        "Pointed ears, tapered muzzle, eye details, pale bib and dark lower legs.",
        "Large curved brush tail with contrasting ivory tip and layered fur-lock geometry.",
        "Static prototype: skeletal rig and locomotion animations are not yet included."
    ])

if __name__=="__main__":
    main()
