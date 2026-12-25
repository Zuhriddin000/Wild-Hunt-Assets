#!/usr/bin/env python3
"""Procedural European hare asset for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,tapered_ear,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-european-hare.glb"
MANIFEST=BUILD/"wild-hunt-european-hare-manifest.json"

def build():
    clear_scene()
    coat=make_material("Hare_Coat_Sandy_Brown",(0.43,0.30,0.19),0.96)
    golden=make_material("Hare_Coat_Golden_Highlights",(0.59,0.43,0.27),0.95)
    cream=make_material("Hare_Underside_Cream",(0.77,0.67,0.53),0.96)
    inner=make_material("Hare_Ear_Inner_Rose",(0.53,0.20,0.18),0.92)
    dark=make_material("Hare_Nose_Paw_Tips",(0.075,0.045,0.032),0.65)
    eye=make_material("Hare_Eye_Amber",(0.24,0.11,0.035),0.2)
    glint=make_material("Hare_Eye_Glint",(0.98,0.86,0.68),0.15)
    parts=[
        ellipsoid("Hare_Torso",(-0.12,0,0.78),(0.49,0.235,0.27),coat,segments=34,rings=22),
        ellipsoid("Hare_Chest",(0.20,0,0.83),(0.28,0.22,0.29),golden),
        ellipsoid("Hare_Haunch",(-0.43,0,0.76),(0.32,0.25,0.31),coat),
        ellipsoid("Hare_Neck",(0.47,0,0.98),(0.18,0.16,0.23),golden),
        ellipsoid("Hare_Skull",(0.77,0,1.08),(0.19,0.15,0.17),coat),
    ]
    remesh_union("Hare_Continuous_Anatomy",parts,coat,voxel_size=0.016,smooth_iterations=4)
    ellipsoid("Hare_Muzzle",(0.96,0,1.02),(0.19,0.105,0.09),cream)
    ellipsoid("Hare_Nose",(1.10,0,1.045),(0.035,0.055,0.035),dark,segments=16,rings=10)
    ellipsoid("Hare_Throat",(0.49,0,0.90),(0.15,0.13,0.16),cream)
    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Hare_EyeSocket_{side}",(0.83,s*0.132,1.13),(0.065,0.03,0.07),golden)
        ellipsoid(f"Hare_Eye_{side}",(0.85,s*0.156,1.135),(0.035,0.018,0.041),eye,segments=16,rings=12)
        ellipsoid(f"Hare_Eye_Glint_{side}",(0.86,s*0.17,1.15),(0.009,0.005,0.01),glint,segments=10,rings=8)
        base=(0.70,s*0.105,1.19)
        tip=(0.42,s*0.20,1.93 if side<0 else 1.86)
        tapered_ear(f"Hare_Ear_{side}",base,tip,0.15,golden,inner)
        ellipsoid(f"Hare_WhiskerPad_{side}",(0.99,s*0.07,0.99),(0.09,0.07,0.065),cream)
        for k in range(3):
            tapered_tube(f"Hare_Whisker_{side}_{k}",[
                (1.00,s*0.10,1.00-k*.025),(1.12,s*0.22,1.01-k*.04),(1.24,s*0.34,1.00-k*.05)
            ],[0.008,0.004,0.001],cream,sides=5)
    # Long, powerful hind legs and slim front legs: the gait uses a bounding pair cycle.
    for name,x,y,rear in (
        ("Front_Left",0.29,-0.155,False),("Front_Right",0.29,0.155,False),
        ("Rear_Left",-0.43,-0.155,True),("Rear_Right",-0.43,0.155,True)):
        if rear:
            hip=(x,y,0.82); knee=(-0.56,y,0.48); ankle=(-0.43,y,0.15)
            tapered_tube(f"Hare_{name}_Upper",[hip,(-0.48,y,0.65),knee],[0.14,0.12,0.085],coat,sides=12)
        else:
            hip=(x,y,0.76); knee=(0.31,y,0.36); ankle=(0.33,y,0.15)
            tapered_tube(f"Hare_{name}_Upper",[hip,knee],[0.065,0.045],golden,sides=10)
        tapered_tube(f"Hare_{name}_Lower",[knee,ankle],[0.07,0.04],coat,sides=10)
        ellipsoid(f"Hare_{name}_Paw",(ankle[0]+0.06,y,0.12),(0.14,0.08,0.055),dark,segments=18,rings=12)
        for toe in (-1,0,1):
            ellipsoid(f"Hare_{name}_Toe_{toe}",(ankle[0]+0.16,y+toe*.035,0.105),(0.055,0.023,0.028),dark,segments=12,rings=8)
    ellipsoid("Hare_Fluffy_Tail",(-0.77,0,0.82),(0.14,0.13,0.15),cream)
    for i in range(9):
        a=2*math.pi*i/9
        y=math.cos(a)*.09; z=.82+math.sin(a)*.09
        tapered_tube(f"Hare_Tail_Fur_{i}",[(-.78,y,z),(-.88,y*.8,z+.015)], [.023,.001],cream,sides=5)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    from quadruped_animation import rig_and_animate_quadruped
    rig_and_animate_quadruped("hare")
    finalize_export("wild-hunt-european-hare","European Hare - Rigged Procedural Model",OUTPUT,MANIFEST,[
        "Compact hare anatomy with strong hindquarters, long upright ears and fluffy tail.",
        "Fine eye, muzzle, whisker and toe details.",
        "Twenty-bone quadruped rig with a synchronized bounding gait and Idle, Walk, Run, Feed clips."
    ])

if __name__=="__main__":
    main()
