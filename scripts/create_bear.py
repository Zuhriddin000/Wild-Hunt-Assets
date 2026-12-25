#!/usr/bin/env python3
"""Procedural brown bear asset for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-brown-bear.glb"
MANIFEST=BUILD/"wild-hunt-brown-bear-manifest.json"

def build():
    clear_scene()
    fur=make_material("Bear_Coat_Deep_Cocoa",(0.115,0.055,0.027),0.96)
    warm=make_material("Bear_Coat_Warm_Brown",(0.22,0.105,0.052),0.95)
    dark=make_material("Bear_Paws_Nose_Claws",(0.025,0.018,0.014),0.62)
    muzzle=make_material("Bear_Muzzle_Tan",(0.28,0.16,0.095),0.91)
    inner=make_material("Bear_Ear_Inner",(0.18,0.055,0.045),0.9)
    eye=make_material("Bear_Eye_Deep_Brown",(0.035,0.012,0.006),0.22)
    glint=make_material("Bear_Eye_Glint",(0.95,0.78,0.58),0.16)
    parts=[
        ellipsoid("Bear_Torso",(-0.10,0,1.18),(0.82,0.42,0.48),fur,segments=36,rings=24),
        ellipsoid("Bear_Chest",(0.42,0,1.25),(0.50,0.44,0.54),warm),
        ellipsoid("Bear_Haunch",(-0.64,0,1.14),(0.44,0.41,0.48),fur),
        ellipsoid("Bear_Neck",(0.73,0,1.43),(0.38,0.34,0.43),warm),
        ellipsoid("Bear_Skull",(1.02,0,1.55),(0.30,0.25,0.27),fur),
        ellipsoid("Bear_Brow",(1.12,0,1.67),(0.22,0.22,0.13),warm),
    ]
    remesh_union("Bear_Continuous_Anatomy",parts,fur,voxel_size=0.028,smooth_iterations=5)
    ellipsoid("Bear_Muzzle",(1.31,0,1.47),(0.30,0.20,0.16),muzzle)
    ellipsoid("Bear_Nose",(1.57,0,1.49),(0.09,0.15,0.105),dark,segments=20,rings=14)
    ellipsoid("Bear_Lower_Jaw",(1.35,0,1.37),(0.22,0.17,0.07),muzzle)
    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Bear_Ear_{side}",(0.86,s*0.22,1.78),(0.13,0.10,0.16),fur,segments=20,rings=14)
        ellipsoid(f"Bear_Ear_Inner_{side}",(0.875,s*0.292,1.79),(0.065,0.025,0.085),inner,segments=16,rings=12)
        ellipsoid(f"Bear_EyeSocket_{side}",(1.13,s*0.214,1.61),(0.072,0.045,0.065),warm)
        ellipsoid(f"Bear_Eye_{side}",(1.155,s*0.245,1.62),(0.034,0.018,0.033),eye,segments=16,rings=12)
        ellipsoid(f"Bear_Eye_Glint_{side}",(1.164,s*0.26,1.633),(0.009,0.006,0.009),glint,segments=10,rings=8)
    # Four heavy legs have separate upper, lower and paw parts for articulation.
    for name,x,y,rear in (
        ("Front_Left",0.48,-0.285,False),("Front_Right",0.48,0.285,False),
        ("Rear_Left",-0.65,-0.285,True),("Rear_Right",-0.65,0.285,True)):
        if rear:
            knee=(-0.73,y,0.53); ankle=(-0.64,y,0.20); hip=(x,y,1.03)
        else:
            knee=(0.53,y,0.58); ankle=(0.56,y,0.20); hip=(x,y,1.06)
        tapered_tube(f"Bear_{name}_Upper",[hip,knee],[0.19,0.145],warm,sides=14)
        tapered_tube(f"Bear_{name}_Lower",[knee,ankle],[0.135,0.095],fur,sides=12)
        ellipsoid(f"Bear_{name}_Paw",(ankle[0]+0.08,y,0.13),(0.22,0.15,0.105),dark)
        for toe in (-2,-1,0,1,2):
            ty=y+toe*0.048
            ellipsoid(f"Bear_{name}_Toe_{toe}",(ankle[0]+0.225,ty,0.12),(0.08,0.035,0.045),dark,segments=14,rings=10)
            tapered_tube(f"Bear_{name}_Claw_{toe}",[
                (ankle[0]+0.28,ty,0.12),(ankle[0]+0.37,ty,0.105),(ankle[0]+0.405,ty,0.075)
            ],[0.035,0.018,0.001],dark,sides=7)
    ellipsoid("Bear_Tail_Stub",(-0.98,0,1.30),(0.13,0.14,0.13),fur)
    # A low-volume coat ridge gives the back a less toy-like silhouette.
    for i in range(12):
        x=-0.62+i*0.11
        z=1.53+0.025*math.sin(i*.7)
        tapered_tube(f"Bear_Dorsal_Fur_{i:02d}",[(x,0,z),(x-.035,0,z+.07),(x-.08,0,z+.10)],
                     [.035,.021,.001],warm if i%3==0 else fur,sides=6)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    from quadruped_animation import rig_and_animate_quadruped
    rig_and_animate_quadruped("brown_bear")
    finalize_export("wild-hunt-brown-bear","Brown Bear - Rigged Procedural Model",OUTPUT,MANIFEST,[
        "Heavy bear proportions with fused torso, shoulders, haunches and skull.",
        "Rounded ears, short muzzle, detailed paws and curved claws.",
        "Twenty-bone quadruped rig with Idle, Walk, Run and Feed animation clips."
    ])

if __name__=="__main__":
    main()
