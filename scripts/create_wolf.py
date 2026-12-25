#!/usr/bin/env python3
"""Stage 3: procedural grey wolf for WILD HUNT."""
from pathlib import Path
import math, sys, bpy
SCRIPT_DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPT_DIR))
from animal_common import clear_scene,make_material,ellipsoid,tapered_tube,remesh_union,tapered_ear,finalize_export
ROOT=SCRIPT_DIR.parent
BUILD=ROOT/"build"
OUTPUT=BUILD/"wild-hunt-grey-wolf.glb"
MANIFEST=BUILD/"wild-hunt-grey-wolf-manifest.json"

def wolf_leg(prefix,x,y,coat,lower,paw):
    rear=x<0
    if rear:
        path=[(x,y,1.05),(x-0.15,y,0.78),(x-0.05,y,0.48),(x+0.02,y,0.17)]
    else:
        path=[(x,y,1.08),(x+0.025,y,0.78),(x+0.015,y,0.46),(x+0.03,y,0.17)]
    tapered_tube(prefix+"_Upper",path[:3],[0.115,0.085,0.062],coat,sides=13)
    tapered_tube(prefix+"_Lower",path[2:],[0.064,0.046],lower,sides=12)
    ellipsoid(prefix+"_Wrist",path[2],(0.070,0.065,0.075),coat,segments=20,rings=12)
    ellipsoid(prefix+"_Paw",(path[-1][0]+0.045,y,0.13),(0.15,0.092,0.075),paw,segments=22,rings=14)
    for toe in (-1,0,1):
        ellipsoid(f"{prefix}_Toe_{toe}",(path[-1][0]+0.12,y+toe*0.043,0.115),
                  (0.075,0.027,0.043),paw,segments=14,rings=10)

def build():
    clear_scene()
    grey=make_material("Wolf_Coat_Slate_Grey",(0.25,0.27,0.27),0.95)
    saddle=make_material("Wolf_Dorsal_Saddle_Charcoal",(0.105,0.115,0.115),0.96)
    silver=make_material("Wolf_Coat_Silver_Grey",(0.48,0.49,0.46),0.96)
    cream=make_material("Wolf_Underside_Ivory_Grey",(0.68,0.65,0.57),0.96)
    dark=make_material("Wolf_Muzzle_Nose_Paws",(0.045,0.048,0.045),0.75)
    ear_inner=make_material("Wolf_Ear_Inner",(0.19,0.105,0.09),0.91)
    eye=make_material("Wolf_Eye_Amber",(0.36,0.20,0.055),0.28)
    glint=make_material("Wolf_Eye_Glint",(0.98,0.85,0.62),0.15)

    parts=[
        ellipsoid("Wolf_Torso",(-0.10,0.0,1.13),(0.79,0.33,0.39),grey,segments=40,rings=28),
        ellipsoid("Wolf_Chest",(0.43,0.0,1.18),(0.42,0.35,0.43),silver),
        ellipsoid("Wolf_Haunch",(-0.65,0.0,1.12),(0.39,0.34,0.39),grey),
        ellipsoid("Wolf_Neck",(0.72,0.0,1.34),(0.38,0.29,0.39),grey,rotation=(0.0,-0.28,0.0)),
        ellipsoid("Wolf_Skull",(1.00,0.0,1.48),(0.25,0.205,0.22),grey),
        ellipsoid("Wolf_Jaw",(1.10,0.0,1.345),(0.22,0.17,0.12),silver),
    ]
    remesh_union("Wolf_Continuous_Anatomy",parts,grey,voxel_size=0.024,smooth_iterations=5)

    # Dark saddle and silvery cheek/muzzle markings are separate material regions.
    ellipsoid("Wolf_Dorsal_Saddle",(-0.20,0.0,1.43),(0.62,0.28,0.15),saddle)
    ellipsoid("Wolf_Chest_Ruff",(0.65,0.0,1.12),(0.26,0.305,0.34),silver)
    ellipsoid("Wolf_Belly_Light",(-0.12,0.0,0.88),(0.54,0.245,0.14),cream)
    tapered_tube("Wolf_Muzzle_Bridge",[(1.05,0.0,1.48),(1.22,0.0,1.43),(1.42,0.0,1.39)],
                 [0.15,0.105,0.065],silver,sides=16)
    ellipsoid("Wolf_Nose",(1.47,0.0,1.405),(0.055,0.105,0.075),dark,segments=20,rings=14)
    ellipsoid("Wolf_Lower_Jaw",(1.27,0.0,1.315),(0.20,0.115,0.055),dark)

    for side in (-1,1):
        s=float(side)
        ellipsoid(f"Wolf_Eye_Ridge_{side}",(1.07,s*0.183,1.565),(0.105,0.045,0.075),saddle)
        ellipsoid(f"Wolf_Eye_{side}",(1.09,s*0.218,1.57),(0.045,0.020,0.046),eye,segments=18,rings=12)
        ellipsoid(f"Wolf_Eye_Glint_{side}",(1.103,s*0.235,1.585),(0.010,0.006,0.011),glint,segments=10,rings=8)
        tapered_ear(f"Wolf_Ear_{side}",(0.91,s*0.15,1.64),(0.83,s*0.21,2.02),0.20,saddle,ear_inner)
        ellipsoid(f"Wolf_Cheek_{side}",(0.99,s*0.17,1.39),(0.19,0.09,0.13),silver)

    # Thick neck guard hairs and ridge locks create a wolf-like ruff silhouette.
    for i in range(18):
        x=0.25+i*0.035
        z=1.48+0.05*math.sin(i*0.52)
        y=0.0 if i%2 else 0.035
        length=0.13+0.04*math.sin(i*1.7)
        tapered_tube(f"Wolf_Ruff_Lock_{i:02d}",[
            (x,y,z),(x+0.025,y,z-0.08),(x+0.055,y,z-length)
        ],[0.035,0.021,0.0015],silver if i%3 else cream,sides=6)
    for i in range(17):
        x=-0.68+i*0.073
        z=1.48+0.025*math.sin(i*0.6)
        tapered_tube(f"Wolf_Back_Fur_{i:02d}",[
            (x,0.0,z),(x-0.015,0.0,z+0.08),(x-0.04,0.0,z+0.12)
        ],[0.026,0.014,0.001],saddle if i%3 else grey,sides=6)

    wolf_leg("Wolf_Front_Left",0.43,-0.235,silver,grey,dark)
    wolf_leg("Wolf_Front_Right",0.43,0.235,silver,grey,dark)
    wolf_leg("Wolf_Rear_Left",-0.62,-0.245,grey,dark,dark)
    wolf_leg("Wolf_Rear_Right",-0.62,0.245,grey,dark,dark)

    # Full tail carried low, with a darker dorsal side and light terminal tuft.
    tapered_tube("Wolf_Tail_Core",[
        (-0.79,0.0,1.26),(-1.00,0.0,1.13),(-1.20,0.0,0.96),
        (-1.37,0.0,0.80),(-1.52,0.0,0.75)
    ],[0.16,0.17,0.145,0.105,0.035],grey,sides=16)
    tapered_tube("Wolf_Tail_Dark_Top",[
        (-0.94,0.0,1.27),(-1.15,0.0,1.10),(-1.36,0.0,0.91),(-1.50,0.0,0.80)
    ],[0.10,0.105,0.07,0.006],saddle,sides=12)
    tapered_tube("Wolf_Tail_Light_Tip",[
        (-1.40,0.0,0.79),(-1.51,0.0,0.75),(-1.59,0.0,0.73)
    ],[0.07,0.045,0.002],silver,sides=10)

def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    build()
    sys.path.insert(0, str(SCRIPT_DIR))
    from quadruped_animation import rig_and_animate_quadruped
    rig_data = rig_and_animate_quadruped("grey_wolf")
    finalize_export("wild-hunt-grey-wolf","Grey Wolf - Procedural Model",OUTPUT,MANIFEST,[
        "Lean predator anatomy with fused torso, chest, haunch, neck, skull and jaw.",
        "Long muzzle, upright ears, amber eye details, dark dorsal saddle, cheek and belly markings.",
        "Layered neck ruff and low bushy tail created with lightweight geometry.",
        "Static prototype; skeletal rigging and locomotion animations are not included."
    ])

if __name__=="__main__":
    main()
