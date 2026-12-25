#!/usr/bin/env python3
"""
WILD HUNT 3D FACTORY
Procedural red deer stag prototype generator for Blender.

Builds a low/medium-poly, anatomically proportioned deer blockout with:
- overlapping organic body masses and tapered limbs
- separate hooves, ears, eyes and muzzle details
- branched antlers
- named materials and mesh objects
- GLB export for Three.js / GLTFLoader

This is a first pipeline-validation model, not a production AAA animal.
Run with:
  blender --background --factory-startup --python scripts/create_deer.py
"""
from pathlib import Path
import json
import math
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
OUTPUT = BUILD / "wild-hunt-red-deer.glb"
MANIFEST = BUILD / "manifest.json"


def material(name, color, roughness=0.82, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def assign(obj, mat):
    if mat:
        obj.data.materials.append(mat)
    return obj


def smooth_mesh(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def ellipsoid(name, location, scale, mat, rotation=(0.0, 0.0, 0.0), segments=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rotation
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, mat)
    smooth_mesh(obj)
    return obj


def tapered_tube(name, points, radii, mat, sides=10):
    """Create a smooth tapered tube through 3D points; all coordinates in metres."""
    pts = [Vector(p) for p in points]
    if len(pts) != len(radii) or len(pts) < 2:
        raise ValueError(f"{name}: points and radii must have matching length >= 2")

    verts = []
    faces = []
    for i, center in enumerate(pts):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()

        reference = Vector((0.0, 1.0, 0.0))
        if abs(tangent.dot(reference)) > 0.92:
            reference = Vector((1.0, 0.0, 0.0))
        axis_u = tangent.cross(reference).normalized()
        axis_v = tangent.cross(axis_u).normalized()

        for j in range(sides):
            angle = (2.0 * math.pi * j) / sides
            offset = (
                axis_u * math.cos(angle) + axis_v * math.sin(angle)
            ) * radii[i]
            verts.append(tuple(center + offset))

    for i in range(len(pts) - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))

    faces.append(tuple(range(sides - 1, -1, -1)))
    last = (len(pts) - 1) * sides
    faces.append(tuple(last + j for j in range(sides)))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    assign(obj, mat)
    smooth_mesh(obj)
    return obj


def hoof(name, x, y, mat):
    # Two small toes make the split hoof readable at normal gameplay distance.
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(
            size=1.0, location=(x + 0.015, y + side * 0.026, 0.105)
        )
        obj = bpy.context.object
        obj.name = f"{name}_Toe_{'L' if side < 0 else 'R'}"
        obj.dimensions = (0.145, 0.064, 0.19)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new("Soft hoof edges", "BEVEL")
        bevel.width = 0.018
        bevel.segments = 2
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
        assign(obj, mat)


def create_leg(prefix, x, y, rear, coat, dark):
    # Red deer legs are long and lean; the hind legs have a stronger hock angle.
    if rear:
        path = [
            (x, y, 1.39),
            (x - 0.12, y, 1.08),
            (x - 0.20, y, 0.76),
            (x - 0.10, y, 0.43),
            (x - 0.12, y, 0.18),
        ]
        radii = [0.105, 0.085, 0.071, 0.052, 0.038]
    else:
        path = [
            (x, y, 1.40),
            (x + 0.035, y, 1.08),
            (x + 0.015, y, 0.77),
            (x + 0.045, y, 0.43),
            (x + 0.035, y, 0.18),
        ]
        radii = [0.088, 0.073, 0.060, 0.047, 0.034]

    tapered_tube(prefix + "_Leg", path, radii, coat, sides=12)
    ellipsoid(prefix + "_Knee", path[2], (0.066, 0.064, 0.085), coat)
    hoof(prefix + "_Hoof", path[-1][0], y, dark)


def create_antler(side, bone):
    s = float(side)
    base = (0.985, s * 0.095, 2.455)
    beam = [
        base,
        (1.015, s * 0.155, 2.63),
        (0.965, s * 0.245, 2.80),
        (0.835, s * 0.345, 2.91),
        (0.655, s * 0.445, 2.96),
        (0.475, s * 0.515, 2.94),
    ]
    tapered_tube(f"Antler_{side}_MainBeam", beam,
                 [0.044, 0.039, 0.033, 0.027, 0.021, 0.014], bone, sides=9)

    branches = [
        ([(1.015, s * 0.155, 2.63), (1.095, s * 0.17, 2.79),
          (1.12, s * 0.18, 2.98)], [0.025, 0.018, 0.008]),
        ([(0.965, s * 0.245, 2.80), (0.985, s * 0.27, 2.96),
          (0.975, s * 0.285, 3.12)], [0.024, 0.016, 0.007]),
        ([(0.835, s * 0.345, 2.91), (0.82, s * 0.375, 3.07),
          (0.79, s * 0.39, 3.20)], [0.021, 0.014, 0.006]),
        ([(0.655, s * 0.445, 2.96), (0.62, s * 0.475, 3.10),
          (0.57, s * 0.49, 3.20)], [0.018, 0.012, 0.005]),
        ([(0.475, s * 0.515, 2.94), (0.40, s * 0.55, 3.06),
          (0.34, s * 0.57, 3.14)], [0.015, 0.010, 0.0045]),
    ]
    for index, (points, radii) in enumerate(branches, start=1):
        tapered_tube(f"Antler_{side}_Tine_{index}", points, radii, bone, sides=8)


def build_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    # Palette: warm russet coat, lighter underside, dark hooves and ivory antlers.
    coat = material("Coat_Russet", (0.22, 0.075, 0.032))
    coat_light = material("Coat_Warm_Highlights", (0.34, 0.14, 0.065))
    underside = material("Belly_Cream", (0.58, 0.42, 0.25))
    dark = material("Hooves_Dark", (0.055, 0.035, 0.025), roughness=0.58)
    horn = material("Antler_Bone", (0.68, 0.52, 0.30), roughness=0.67)
    horn_base = material("Antler_Base", (0.34, 0.22, 0.11))
    black = material("Eyes_Nose", (0.012, 0.008, 0.006), roughness=0.25)
    inner_ear = material("Ear_Inner", (0.19, 0.055, 0.045))
    eye_glint = material("Eye_Glint", (0.9, 0.82, 0.66), roughness=0.18)

    # Main torso, shoulder and haunch masses overlap to create a continuous silhouette.
    ellipsoid("Body_Torso", (-0.08, 0.0, 1.48), (0.78, 0.335, 0.415), coat,
              segments=32, rings=20)
    ellipsoid("Body_Chest", (0.42, 0.0, 1.52), (0.43, 0.325, 0.415), coat_light)
    ellipsoid("Body_Haunch", (-0.55, 0.0, 1.50), (0.43, 0.35, 0.455), coat)
    ellipsoid("Belly_Underside", (-0.02, 0.0, 1.205), (0.59, 0.245, 0.19), underside)
    ellipsoid("Rump_Patch", (-0.77, 0.0, 1.58), (0.19, 0.285, 0.26), underside)

    # Neck rises forward from the shoulder into the head.
    tapered_tube(
        "Neck_Main",
        [(0.34, 0.0, 1.68), (0.48, 0.0, 1.86),
         (0.63, 0.0, 2.04), (0.82, 0.0, 2.22),
         (0.98, 0.0, 2.30)],
        [0.245, 0.215, 0.175, 0.14, 0.115],
        coat_light, sides=18
    )
    ellipsoid("Throat_Lighter_Fur", (0.73, 0.0, 1.98), (0.20, 0.155, 0.23), underside)

    # Head and muzzle, facing the positive X direction.
    ellipsoid("Head_Skull", (1.02, 0.0, 2.31), (0.255, 0.155, 0.185), coat_light)
    ellipsoid("Head_Cheek", (1.105, 0.0, 2.235), (0.19, 0.14, 0.12), coat)
    ellipsoid("Muzzle", (1.245, 0.0, 2.235), (0.185, 0.105, 0.092), coat_light)
    ellipsoid("Nose", (1.397, 0.0, 2.245), (0.055, 0.095, 0.058), black, segments=20)
    ellipsoid("Lower_Jaw", (1.20, 0.0, 2.16), (0.16, 0.09, 0.052), underside)

    for side in (-1, 1):
        s = float(side)
        ellipsoid(f"Eye_{side}", (1.105, s * 0.143, 2.345),
                  (0.043, 0.022, 0.045), black, segments=20, rings=12)
        ellipsoid(f"Eye_Highlight_{side}", (1.118, s * 0.162, 2.36),
                  (0.012, 0.007, 0.012), eye_glint, segments=12, rings=8)
        ellipsoid(f"Nostril_{side}", (1.418, s * 0.070, 2.258),
                  (0.012, 0.008, 0.009), dark, segments=12, rings=8)

        # Long mobile ears set behind the antler pedicles.
        ear = ellipsoid(f"Ear_{side}", (0.91, s * 0.205, 2.415),
                        (0.205, 0.058, 0.052), coat_light,
                        rotation=(0.0, -0.20, s * 0.12))
        ellipsoid(f"Ear_Inner_{side}", (0.925, s * 0.249, 2.42),
                  (0.145, 0.018, 0.029), inner_ear,
                  rotation=(0.0, -0.20, s * 0.12), segments=20, rings=12)

        ellipsoid(f"Antler_Pedicle_{side}", (0.985, s * 0.09, 2.455),
                  (0.07, 0.055, 0.065), horn_base)
        create_antler(side, horn)

    # Four independent articulated-looking leg silhouettes.
    create_leg("Front_Left", 0.45, -0.235, False, coat_light, dark)
    create_leg("Front_Right", 0.45, 0.235, False, coat_light, dark)
    create_leg("Rear_Left", -0.54, -0.245, True, coat, dark)
    create_leg("Rear_Right", -0.54, 0.245, True, coat, dark)

    # Short tail with a pale underside.
    tapered_tube(
        "Tail",
        [(-0.78, 0.0, 1.67), (-0.91, 0.0, 1.56),
         (-1.04, 0.0, 1.48), (-1.10, 0.0, 1.43)],
        [0.075, 0.060, 0.042, 0.018], coat, sides=10
    )
    ellipsoid("Tail_Tip", (-1.075, 0.0, 1.455), (0.07, 0.065, 0.075), underside)

    # Small neck/chest fur tufts break up the otherwise smooth silhouette.
    for i in range(5):
        z = 1.82 + i * 0.075
        x = 0.40 + i * 0.035
        ellipsoid(f"Chest_Fur_Tuft_{i+1}", (x, 0.0, z),
                  (0.11, 0.12, 0.12), coat_light, segments=16, rings=10)

    # Apply modifiers and make sure the exported scene contains meshes only.
    for obj in list(bpy.context.scene.objects):
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        for other in bpy.context.selected_objects:
            if other != obj:
                other.select_set(False)
        for modifier in list(obj.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=modifier.name)
            except Exception:
                pass
        obj.select_set(False)

    bpy.ops.object.select_all(action="SELECT")
    non_mesh = [obj for obj in bpy.context.selected_objects if obj.type != "MESH"]
    for obj in non_mesh:
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")

    # Keep a consistent origin at ground level and face +X.
    bpy.context.scene.unit_settings.system = "METRIC"


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    build_scene()
    sys.path.insert(0, str(ROOT / "scripts"))
    from deer_animation import rig_and_animate_deer
    rig = rig_and_animate_deer()

    # Merge the many weighted deer parts while retaining vertex groups,
    # material slots and the single armature modifier for mobile draw efficiency.
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    merged = bpy.context.object
    merged.name = "WH_Combined_Deer_Mesh"
    bpy.ops.object.select_all(action="DESELECT")
    merged.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = merged

    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
        export_force_sampling=True,
    )

    size_bytes = OUTPUT.stat().st_size
    manifest = {
        "asset": "wild-hunt-red-deer",
        "display_name": "Red Deer Stag - Procedural Prototype",
        "format": "glb",
        "file": OUTPUT.name,
        "size_bytes": size_bytes,
        "blender_version": bpy.app.version_string,
        "generator": "WILD HUNT 3D FACTORY",
        "stage": "rigged-animation-prototype",
        "rig_bones": len(rig.data.bones),
        "animation_clips": ["WH_Deer_Idle", "WH_Deer_Walk", "WH_Deer_Run"],
        "skinned_meshes": sum(1 for obj in bpy.context.scene.objects if obj.type == "MESH" and any(mod.type == "ARMATURE" for mod in obj.modifiers)),
        "notes": [
            "Procedural deer mesh with an armature and weighted mesh parts.",
            "Includes idle, walk and run NLA animation clips.",
            "First animation prototype; final in-game gait and foot contact still require visual QA."
        ],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"WILD HUNT BUILD OK: {OUTPUT} ({size_bytes} bytes)")


if __name__ == "__main__":
    main()
