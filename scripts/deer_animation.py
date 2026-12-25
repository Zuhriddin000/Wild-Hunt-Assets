#!/usr/bin/env python3
"""Rig and animate the procedural red deer for WILD HUNT."""
import math
import bpy
from mathutils import Matrix


def _make_armature():
    data = bpy.data.armatures.new("WH_RedDeer_Skeleton")
    rig = bpy.data.objects.new("WH_RedDeer_Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = data.edit_bones

    def bone(name, head, tail, parent=None, deform=True):
        item = bones.new(name)
        item.head = head
        item.tail = tail
        item.use_deform = deform
        if parent:
            item.parent = bones[parent]
            item.use_connect = False
        return item

    bone("root", (0.0, 0.0, 0.05), (0.0, 0.0, 0.85), deform=False)
    bone("pelvis", (-0.58, 0.0, 1.43), (-0.08, 0.0, 1.48), "root")
    bone("spine", (-0.08, 0.0, 1.48), (0.42, 0.0, 1.54), "pelvis")
    bone("neck", (0.42, 0.0, 1.54), (0.98, 0.0, 2.30), "spine")
    bone("head", (0.98, 0.0, 2.30), (1.34, 0.0, 2.24), "neck")
    bone("tail", (-0.72, 0.0, 1.64), (-1.10, 0.0, 1.43), "pelvis")

    for prefix, x, side, rear in (
        ("Front_Left", 0.45, -0.235, False),
        ("Front_Right", 0.45, 0.235, False),
        ("Rear_Left", -0.54, -0.245, True),
        ("Rear_Right", -0.54, 0.245, True),
    ):
        if rear:
            knee = (x - 0.20, side, 0.76)
            ankle = (x - 0.10, side, 0.43)
            hoof = (x - 0.12, side, 0.17)
            upper_root = "pelvis"
        else:
            knee = (x + 0.015, side, 0.77)
            ankle = (x + 0.045, side, 0.43)
            hoof = (x + 0.035, side, 0.17)
            upper_root = "spine"
        hip = (x, side, 1.40 if not rear else 1.39)
        bone(prefix + "_upper", hip, knee, upper_root)
        bone(prefix + "_lower", knee, ankle, prefix + "_upper")
        bone(prefix + "_foot", ankle, hoof, prefix + "_lower")

    bone("ear_L", (0.91, -0.18, 2.42), (0.91, -0.31, 2.42), "head")
    bone("ear_R", (0.91, 0.18, 2.42), (0.91, 0.31, 2.42), "head")

    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.display_type = "WIRE"
    return rig


def _add_group(obj, rig, bone_name, indices=None, weight=1.0):
    group = obj.vertex_groups.get(bone_name) or obj.vertex_groups.new(name=bone_name)
    if indices is None:
        indices = list(range(len(obj.data.vertices)))
    if indices:
        group.add(indices, max(0.0, min(1.0, weight)), "REPLACE")


def _weight_leg_mesh(obj, rig, prefix):
    groups = {
        "upper": obj.vertex_groups.new(name=prefix + "_upper"),
        "lower": obj.vertex_groups.new(name=prefix + "_lower"),
        "foot": obj.vertex_groups.new(name=prefix + "_foot"),
    }
    for vertex in obj.data.vertices:
        z = vertex.co.z
        if z >= 0.86:
            upper, lower, foot = 1.0, 0.0, 0.0
        elif z >= 0.68:
            foot = 0.0
            lower = (0.86 - z) / 0.18
            upper = 1.0 - lower
        elif z >= 0.49:
            upper = 0.0
            lower = 1.0
            foot = 0.0
        elif z >= 0.34:
            upper = 0.0
            foot = (0.49 - z) / 0.15
            lower = 1.0 - foot
        else:
            upper, lower, foot = 0.0, 0.0, 1.0
        idx = vertex.index
        if upper > 0.001:
            groups["upper"].add([idx], upper, "REPLACE")
        if lower > 0.001:
            groups["lower"].add([idx], lower, "REPLACE")
        if foot > 0.001:
            groups["foot"].add([idx], foot, "REPLACE")


def _rig_meshes(rig):
    armature_modifiers = 0
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        # Bake all object-space transforms into vertices so mesh and bone rest
        # coordinates share the same world-space origin.
        obj.data.transform(obj.matrix_world.copy())
        obj.matrix_world = Matrix.Identity(4)

        name = obj.name
        leg_prefix = None
        for prefix in ("Front_Left", "Front_Right", "Rear_Left", "Rear_Right"):
            if name.startswith(prefix + "_Leg"):
                leg_prefix = prefix
                break

        if leg_prefix:
            _weight_leg_mesh(obj, rig, leg_prefix)
        elif any(name.startswith(p + "_Knee") for p in ("Front_Left", "Front_Right", "Rear_Left", "Rear_Right")):
            prefix = name.rsplit("_Knee", 1)[0]
            _add_group(obj, rig, prefix + "_upper", weight=0.5)
            _add_group(obj, rig, prefix + "_lower", weight=0.5)
        elif any(name.startswith(p + "_Hoof") for p in ("Front_Left", "Front_Right", "Rear_Left", "Rear_Right")):
            prefix = name.rsplit("_Hoof", 1)[0]
            _add_group(obj, rig, prefix + "_foot")
        elif name.startswith(("Ear_1", "Ear_-1", "Ear_Inner_1", "Ear_Inner_-1")):
            # Side values in source names are -1 and 1.
            bone_name = "ear_L" if name.endswith("_-1") else "ear_R"
            _add_group(obj, rig, bone_name)
        elif name.startswith(("Head_", "Muzzle", "Nose", "Lower_Jaw", "Eye_", "Eye_Highlight_", "Nostril_", "Antler_", "Antler_Pedicle_", "Ear_")):
            _add_group(obj, rig, "head")
        elif name.startswith(("Neck_", "Throat_", "Chest_Fur_Tuft_")):
            _add_group(obj, rig, "neck")
        elif name.startswith(("Tail",)):
            _add_group(obj, rig, "tail")
        elif name.startswith(("Body_Haunch", "Rump_Patch")):
            _add_group(obj, rig, "pelvis")
        else:
            _add_group(obj, rig, "spine")

        obj.parent = rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        modifier = obj.modifiers.new("WILD HUNT Deer Skin", "ARMATURE")
        modifier.object = rig
        modifier.use_vertex_groups = True
        armature_modifiers += 1

    return armature_modifiers


def _key_world_rotation(rig, bone_name, axis, angle, frame):
    pose_bone = rig.pose.bones.get(bone_name)
    if pose_bone is None:
        return
    pose_bone.rotation_mode = "QUATERNION"
    rotation = Matrix.Rotation(angle, 3, axis)
    basis = pose_bone.bone.matrix_local.to_3x3()
    local_rotation = basis.inverted() @ rotation @ basis
    pose_bone.rotation_quaternion = local_rotation.to_quaternion()
    pose_bone.keyframe_insert(
        data_path="rotation_quaternion",
        frame=frame,
        group=bone_name
    )


def _make_action(rig, name, frame_end, pose_callback, frames):
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    for frame in frames:
        pose_callback(frame)
    rig.animation_data.action = None
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.blend_type = "REPLACE"
    strip.extrapolation = "NOTHING"
    strip.action_frame_start = 1
    strip.action_frame_end = frame_end
    strip.frame_end = frame_end
    return action


def _animate(rig):
    rig.animation_data_create()
    frames = [1, 9, 17, 25, 33]

    def idle(frame):
        phase = (frame - 1) / 47.0 * math.tau
        _key_world_rotation(rig, "neck", "Y", 0.025 * math.sin(phase), frame)
        _key_world_rotation(rig, "head", "Y", 0.035 * math.sin(phase + 0.7), frame)
        _key_world_rotation(rig, "tail", "Z", 0.11 * math.sin(phase * 1.4), frame)
        _key_world_rotation(rig, "ear_L", "X", 0.035 * math.sin(phase * 1.8), frame)
        _key_world_rotation(rig, "ear_R", "X", -0.035 * math.sin(phase * 1.8), frame)

    def gait(frame, amplitude, flex):
        phase = (frame - 1) / 32.0 * math.tau
        for prefix, offset in (
            ("Front_Left", 0.0),
            ("Rear_Right", 0.0),
            ("Front_Right", math.pi),
            ("Rear_Left", math.pi),
        ):
            swing = math.sin(phase + offset)
            upper = amplitude * swing
            knee = -flex * max(0.0, -math.sin(phase + offset + 0.45))
            foot = -0.32 * upper - 0.22 * knee
            _key_world_rotation(rig, prefix + "_upper", "Y", upper, frame)
            _key_world_rotation(rig, prefix + "_lower", "Y", knee, frame)
            _key_world_rotation(rig, prefix + "_foot", "Y", foot, frame)
        _key_world_rotation(rig, "neck", "Y", 0.035 * math.sin(phase + 0.2), frame)
        _key_world_rotation(rig, "head", "Y", -0.045 * math.sin(phase + 0.45), frame)
        _key_world_rotation(rig, "tail", "Z", 0.10 * math.sin(phase * 2.0), frame)

    _make_action(rig, "WH_Deer_Idle", 48, idle, [1, 13, 25, 37, 49])

    def walk_pose(frame):
        gait(frame, amplitude=0.34, flex=0.42)
    _make_action(rig, "WH_Deer_Walk", 33, walk_pose, frames)

    def run_pose(frame):
        gait(frame, amplitude=0.62, flex=0.78)
    _make_action(rig, "WH_Deer_Run", 33, run_pose, frames)

    for pose_bone in rig.pose.bones:
        pose_bone.rotation_mode = "QUATERNION"
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 49
    bpy.context.scene.frame_set(1)


def rig_and_animate_deer():
    rig = _make_armature()
    mesh_count = _rig_meshes(rig)
    _animate(rig)
    print(f"WILD HUNT DEER RIG OK: bones={len(rig.data.bones)}, skinned_meshes={mesh_count}, animations=3")
    return rig
