#!/usr/bin/env python3
"""Shared armature and animation generator for WILD HUNT quadrupeds.

Models are authored along +X (forward) with Z up. The glTF exporter converts
these to glTF's Y-up coordinates. Every articulated mesh uses a shared armature
and vertex groups; body-core weights are softly distributed across pelvis,
spine, neck and head.
"""
import math
import bpy
from mathutils import Matrix

CONFIG = {
    "roe_deer": {
        "label": "Roe", "leg_prefix": "Roe", "front_x": 0.36, "rear_x": -0.49, "side_y": 0.195,
        "hip_z": 1.03, "front_knee": (0.375, 0.47), "front_ankle": (0.38, 0.18),
        "rear_knee": (-0.53, 0.46), "rear_ankle": (-0.475, 0.18),
        "pelvis": (-0.47, 0.0, 1.12), "spine": (-0.06, 0.0, 1.14),
        "neck": (0.52, 0.0, 1.43), "head": (0.82, 0.0, 1.58),
        "muzzle": (1.19, 0.0, 1.54), "tail": (-0.72, 0.0, 1.27),
        "tail_tip": (-0.86, 0.0, 1.12), "core_prefix": "Roe_Continuous_Anatomy",
        "pelvis_x": -0.32, "neck_x": 0.48, "head_x": 0.82,
        "stride": 0.46, "knee": 0.56, "run_stride": 0.80, "run_knee": 0.88,
        "head_bob": 0.045, "tail_sway": 0.12, "heavy": False
    },
    "wild_boar": {
        "label": "Boar", "leg_prefix": "", "front_x": 0.40, "rear_x": -0.58, "side_y": 0.255,
        "hip_z": 0.95, "front_knee": (0.455, 0.39), "front_ankle": (0.46, 0.20),
        "rear_knee": (-0.62, 0.42), "rear_ankle": (-0.57, 0.20),
        "pelvis": (-0.62, 0.0, 0.98), "spine": (-0.08, 0.0, 1.00),
        "neck": (0.62, 0.0, 1.08), "head": (1.00, 0.0, 1.12),
        "muzzle": (1.48, 0.0, 1.10), "tail": (-0.92, 0.0, 1.12),
        "tail_tip": (-1.19, 0.0, 0.84), "core_prefix": "Wild_Boar_Continuous_Anatomy",
        "pelvis_x": -0.40, "neck_x": 0.56, "head_x": 0.96,
        "stride": 0.28, "knee": 0.46, "run_stride": 0.57, "run_knee": 0.70,
        "head_bob": 0.025, "tail_sway": 0.08, "heavy": True
    },
    "red_fox": {
        "label": "Fox", "leg_prefix": "Fox", "front_x": 0.38, "rear_x": -0.50, "side_y": 0.21,
        "hip_z": 0.91, "front_knee": (0.435, 0.34), "front_ankle": (0.45, 0.15),
        "rear_knee": (-0.485, 0.34), "rear_ankle": (-0.455, 0.15),
        "pelvis": (-0.48, 0.0, 0.92), "spine": (-0.06, 0.0, 0.93),
        "neck": (0.54, 0.0, 1.08), "head": (0.84, 0.0, 1.18),
        "muzzle": (1.30, 0.0, 1.15), "tail": (-0.58, 0.0, 1.04),
        "tail_tip": (-1.62, 0.0, 0.49), "core_prefix": "Fox_Continuous_Anatomy",
        "pelvis_x": -0.34, "neck_x": 0.48, "head_x": 0.82,
        "stride": 0.50, "knee": 0.62, "run_stride": 0.90, "run_knee": 1.05,
        "head_bob": 0.055, "tail_sway": 0.17, "heavy": False
    },
    "grey_wolf": {
        "label": "Wolf", "leg_prefix": "Wolf", "front_x": 0.43, "rear_x": -0.62, "side_y": 0.24,
        "hip_z": 1.08, "front_knee": (0.445, 0.46), "front_ankle": (0.46, 0.17),
        "rear_knee": (-0.67, 0.48), "rear_ankle": (-0.60, 0.17),
        "pelvis": (-0.65, 0.0, 1.12), "spine": (-0.10, 0.0, 1.13),
        "neck": (0.70, 0.0, 1.34), "head": (1.00, 0.0, 1.48),
        "muzzle": (1.47, 0.0, 1.40), "tail": (-0.79, 0.0, 1.26),
        "tail_tip": (-1.59, 0.0, 0.73), "core_prefix": "Wolf_Continuous_Anatomy",
        "pelvis_x": -0.40, "neck_x": 0.60, "head_x": 0.94,
        "stride": 0.58, "knee": 0.68, "run_stride": 0.98, "run_knee": 1.12,
        "head_bob": 0.05, "tail_sway": 0.15, "heavy": False
    },,
    "brown_bear": {
        "label": "Bear", "leg_prefix": "Bear", "front_x": 0.48, "rear_x": -0.65, "side_y": 0.285,
        "hip_z": 1.06, "front_knee": (0.53, 0.58), "front_ankle": (0.56, 0.20),
        "rear_knee": (-0.73, 0.53), "rear_ankle": (-0.64, 0.20),
        "pelvis": (-0.63, 0.0, 1.15), "spine": (-0.08, 0.0, 1.18),
        "neck": (0.62, 0.0, 1.38), "head": (1.02, 0.0, 1.52),
        "muzzle": (1.53, 0.0, 1.44), "tail": (-0.90, 0.0, 1.23),
        "tail_tip": (-1.06, 0.0, 1.13), "core_prefix": "Bear_Continuous_Anatomy",
        "pelvis_x": -0.42, "neck_x": 0.58, "head_x": 0.98,
        "stride": 0.32, "knee": 0.42, "run_stride": 0.62, "run_knee": 0.74,
        "head_bob": 0.03, "tail_sway": 0.07, "heavy": True
    },
    "hare": {
        "label": "Hare", "leg_prefix": "Hare", "front_x": 0.29, "rear_x": -0.43, "side_y": 0.155,
        "hip_z": 0.77, "front_knee": (0.31, 0.36), "front_ankle": (0.33, 0.15),
        "rear_knee": (-0.56, 0.48), "rear_ankle": (-0.43, 0.15),
        "pelvis": (-0.43, 0.0, 0.76), "spine": (-0.06, 0.0, 0.80),
        "neck": (0.46, 0.0, 0.98), "head": (0.78, 0.0, 1.07),
        "muzzle": (1.06, 0.0, 1.02), "tail": (-0.67, 0.0, 0.79),
        "tail_tip": (-0.77, 0.0, 0.76), "core_prefix": "Hare_Continuous_Anatomy",
        "pelvis_x": -0.32, "neck_x": 0.42, "head_x": 0.76,
        "stride": 0.48, "knee": 0.58, "run_stride": 1.05, "run_knee": 1.18,
        "head_bob": 0.075, "tail_sway": 0.10, "heavy": False, "gait_mode": "bound"
    }
}


def _make_bone(edit_bones, name, head, tail, parent=None, deform=True):
    b = edit_bones.new(name)
    b.head = head
    b.tail = tail
    b.use_deform = deform
    if parent:
        b.parent = edit_bones[parent]
        b.use_connect = False
    return b


def _make_rig(species, cfg):
    data = bpy.data.armatures.new(f"WH_{cfg['label']}_Skeleton")
    rig = bpy.data.objects.new(f"WH_{cfg['label']}_Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = data.edit_bones

    _make_bone(eb, "root", (0.0, 0.0, 0.04), (0.0, 0.0, 0.55), deform=False)
    _make_bone(eb, "pelvis", cfg["pelvis"], (cfg["pelvis"][0] + 0.35, 0.0, cfg["pelvis"][2]), "root")
    _make_bone(eb, "spine", cfg["spine"], (cfg["neck"][0] - 0.12, 0.0, cfg["neck"][2] - 0.06), "pelvis")
    _make_bone(eb, "neck", cfg["neck"], cfg["head"], "spine")
    _make_bone(eb, "head", cfg["head"], cfg["muzzle"], "neck")
    _make_bone(eb, "tail", cfg["tail"], cfg["tail_tip"], "pelvis")

    for leg_name, x, y, rear in (
        ("Front_Left", cfg["front_x"], -cfg["side_y"], False),
        ("Front_Right", cfg["front_x"], cfg["side_y"], False),
        ("Rear_Left", cfg["rear_x"], -cfg["side_y"], True),
        ("Rear_Right", cfg["rear_x"], cfg["side_y"], True),
    ):
        if rear:
            knee_x, knee_z = cfg["rear_knee"]
            ankle_x, ankle_z = cfg["rear_ankle"]
            parent = "pelvis"
        else:
            knee_x, knee_z = cfg["front_knee"]
            ankle_x, ankle_z = cfg["front_ankle"]
            parent = "spine"
        hip = (x, y, cfg["hip_z"] if not rear else cfg["hip_z"] - 0.03)
        knee = (knee_x, y, knee_z)
        ankle = (ankle_x, y, ankle_z)
        foot = (ankle_x + 0.025, y, max(0.08, ankle_z - 0.07))
        _make_bone(eb, leg_name + "_upper", hip, knee, parent)
        _make_bone(eb, leg_name + "_lower", knee, ankle, leg_name + "_upper")
        _make_bone(eb, leg_name + "_foot", ankle, foot, leg_name + "_lower")

    _make_bone(eb, "ear_L", (cfg["head"][0] - 0.08, -cfg["side_y"] * 0.8, cfg["head"][2] + 0.08),
               (cfg["head"][0] - 0.12, -cfg["side_y"] * 1.5, cfg["head"][2] + 0.18), "head")
    _make_bone(eb, "ear_R", (cfg["head"][0] - 0.08, cfg["side_y"] * 0.8, cfg["head"][2] + 0.08),
               (cfg["head"][0] - 0.12, cfg["side_y"] * 1.5, cfg["head"][2] + 0.18), "head")

    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.display_type = "WIRE"
    return rig


def _new_groups(obj, names):
    return {name: obj.vertex_groups.new(name=name) for name in names}


def _set_all(group, obj, weight=1.0):
    if len(obj.data.vertices):
        group.add(list(range(len(obj.data.vertices))), max(0.0, min(1.0, weight)), "REPLACE")


def _blend_groups(groups, obj, weights):
    idx = obj_vertex_index = None
    for group_name, value in weights.items():
        if value > 0.001:
            groups[group_name].add([obj_vertex_index], value, "REPLACE")


def _body_weights(obj, cfg):
    names = ("pelvis", "spine", "neck", "head")
    groups = _new_groups(obj, names)
    px, nx, hx = cfg["pelvis_x"], cfg["neck_x"], cfg["head_x"]
    for v in obj.data.vertices:
        x = v.co.x
        weights = {n: 0.0 for n in names}
        if x < px - 0.16:
            weights["pelvis"] = 1.0
        elif x < px + 0.16:
            t = (x - (px - 0.16)) / 0.32
            weights["pelvis"], weights["spine"] = 1.0 - t, t
        elif x < nx - 0.18:
            weights["spine"] = 1.0
        elif x < nx + 0.18:
            t = (x - (nx - 0.18)) / 0.36
            weights["spine"], weights["neck"] = 1.0 - t, t
        elif x < hx - 0.12:
            weights["neck"] = 1.0
        elif x < hx + 0.12:
            t = (x - (hx - 0.12)) / 0.24
            weights["neck"], weights["head"] = 1.0 - t, t
        else:
            weights["head"] = 1.0
        for group_name, value in weights.items():
            if value > 0.001:
                groups[group_name].add([v.index], value, "REPLACE")


def _leg_weights(obj, leg_name, cfg):
    groups = _new_groups(obj, (leg_name + "_upper", leg_name + "_lower", leg_name + "_foot"))
    if leg_name.startswith("Front"):
        knee_z, ankle_z = cfg["front_knee"][1], cfg["front_ankle"][1]
    else:
        knee_z, ankle_z = cfg["rear_knee"][1], cfg["rear_ankle"][1]
    upper_edge = knee_z + 0.14
    lower_edge = ankle_z + 0.12
    for v in obj.data.vertices:
        z = v.co.z
        if z >= upper_edge:
            u, l, f = 1.0, 0.0, 0.0
        elif z >= knee_z - 0.08:
            t = (upper_edge - z) / (upper_edge - (knee_z - 0.08))
            u, l, f = 1.0 - t, t, 0.0
        elif z >= lower_edge + 0.08:
            u, l, f = 0.0, 1.0, 0.0
        elif z >= ankle_z - 0.06:
            t = (lower_edge + 0.08 - z) / (lower_edge + 0.14)
            u, l, f = 0.0, 1.0 - t, t
        else:
            u, l, f = 0.0, 0.0, 1.0
        for key, value in (("upper", u), ("lower", l), ("foot", f)):
            if value > 0.001:
                groups[leg_name + "_" + key].add([v.index], value, "REPLACE")


def _leg_match(name, species, label):
    prefix = CONFIG[species].get("leg_prefix", label)
    tag = f"{prefix}_" if prefix else ""
    for leg in ("Front_Left", "Front_Right", "Rear_Left", "Rear_Right"):
        if name.startswith(tag + leg + "_"):
            return leg, name[len(tag + leg) + 1:]
    return None, None


def _classify(name, species, label):
    leg, suffix = _leg_match(name, species, label)
    if leg:
        low = suffix.lower()
        if low.startswith(("upperleg", "upper")):
            return "leg_upper", leg
        if low.startswith(("darksock", "cannon", "lower")):
            return "leg_lower", leg
        if low.startswith(("paw", "toe", "hoof", "claw")):
            return "leg_foot", leg
        if low.startswith(("joint", "knee", "wrist")):
            return "leg_lower", leg
        if low.startswith("limb"):
            return "leg_blend", leg

    if name == CONFIG[species]["core_prefix"]:
        return "body", None
    if "Tail" in name or name.startswith("Tail_"):
        return "tail", None
    if "Ear" in name:
        return ("ear_L" if "_-1" in name else "ear_R"), None
    if any(token in name for token in ("Antler", "Tusk", "Snout", "Nasal", "Nostril", "Muzzle", "Nose", "Eye", "Jaw", "Skull", "Cheek", "Brow", "Whisker")):
        return "head", None
    if any(token in name for token in ("Neck", "Throat", "Ruff")):
        return "neck", None
    if any(token in name for token in ("Rump", "Haunch", "Hindquarter")):
        return "pelvis", None
    return "spine", None


def _rig_meshes(rig, species, cfg):
    label = cfg["label"]
    count = 0
    for obj in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        obj.data.transform(obj.matrix_world.copy())
        obj.matrix_world = Matrix.Identity(4)

        kind, leg = _classify(obj.name, species, label)
        if kind == "body":
            _body_weights(obj, cfg)
        elif kind in ("leg_upper", "leg_lower", "leg_foot"):
            group = obj.vertex_groups.new(name=leg + {"leg_upper": "_upper", "leg_lower": "_lower", "leg_foot": "_foot"}[kind])
            _set_all(group, obj)
        elif kind == "leg_blend":
            _leg_weights(obj, leg, cfg)
        else:
            group = obj.vertex_groups.new(name=kind)
            _set_all(group, obj)

        modifier = obj.modifiers.new(f"WH {label} Armature", "ARMATURE")
        modifier.object = rig
        modifier.use_vertex_groups = True
        obj.parent = rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        count += 1
    return count


def _key_rotation(rig, bone_name, axis, angle, frame):
    pb = rig.pose.bones.get(bone_name)
    if pb is None:
        return
    pb.rotation_mode = "QUATERNION"
    rot = Matrix.Rotation(angle, 3, axis)
    basis = pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion = (basis.inverted() @ rot @ basis).to_quaternion()
    pb.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone_name)


def _make_clip(rig, name, end_frame, frames, pose):
    action = bpy.data.actions.new(name)
    rig.animation_data.action = action
    for frame in frames:
        pose(frame)
    rig.animation_data.action = None
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.blend_type = "REPLACE"
    strip.extrapolation = "NOTHING"
    strip.action_frame_start = 1
    strip.action_frame_end = end_frame
    strip.frame_end = end_frame
    return action


def _animate(rig, cfg, species):
    rig.animation_data_create()
    label = cfg["label"]
    walk_frames = [1, 9, 17, 25, 33]
    idle_frames = [1, 13, 25, 37, 49]
    leg_offsets = (
        (("Front_Left", 0.0), ("Front_Right", 0.0), ("Rear_Left", math.pi), ("Rear_Right", math.pi))
        if cfg.get("gait_mode") == "bound" else
        (("Front_Left", 0.0), ("Rear_Right", 0.0), ("Front_Right", math.pi), ("Rear_Left", math.pi))
    )

    def idle(frame):
        phase = (frame - 1) / 48.0 * math.tau
        _key_rotation(rig, "spine", "Y", 0.012 * math.sin(phase), frame)
        _key_rotation(rig, "neck", "Y", 0.018 * math.sin(phase + 0.35), frame)
        _key_rotation(rig, "head", "Y", cfg["head_bob"] * math.sin(phase + 0.7), frame)
        _key_rotation(rig, "tail", "Z", cfg["tail_sway"] * math.sin(phase * 1.3), frame)
        _key_rotation(rig, "ear_L", "X", 0.05 * math.sin(phase * 1.8), frame)
        _key_rotation(rig, "ear_R", "X", -0.05 * math.sin(phase * 1.8), frame)

    def feed(frame):
        phase = (frame - 1) / 24.0 * math.tau
        _key_rotation(rig, "neck", "Y", 0.10 + 0.035 * math.sin(phase), frame)
        _key_rotation(rig, "head", "Y", 0.12 + 0.025 * math.sin(phase + 0.4), frame)
        _key_rotation(rig, "tail", "Z", 0.05 * math.sin(phase), frame)

    def gait(frame, amplitude, flex, bob):
        phase = (frame - 1) / 32.0 * math.tau
        for prefix, offset in leg_offsets:
            wave = math.sin(phase + offset)
            upper = amplitude * wave
            knee = -flex * max(0.0, -math.sin(phase + offset + 0.5))
            foot = -0.30 * upper - 0.20 * knee
            _key_rotation(rig, prefix + "_upper", "Y", upper, frame)
            _key_rotation(rig, prefix + "_lower", "Y", knee, frame)
            _key_rotation(rig, prefix + "_foot", "Y", foot, frame)
        _key_rotation(rig, "spine", "Y", bob * abs(math.sin(phase * 2.0)), frame)
        _key_rotation(rig, "neck", "Y", 0.025 * math.sin(phase + 0.2), frame)
        _key_rotation(rig, "head", "Y", -0.04 * math.sin(phase + 0.45), frame)
        _key_rotation(rig, "tail", "Z", cfg["tail_sway"] * math.sin(phase * 2.0), frame)

    _make_clip(rig, f"WH_{label}_Idle", 49, idle_frames, idle)
    _make_clip(rig, f"WH_{label}_Walk", 33, walk_frames,
               lambda f: gait(f, cfg["stride"], cfg["knee"], 0.025))
    _make_clip(rig, f"WH_{label}_Run", 33, walk_frames,
               lambda f: gait(f, cfg["run_stride"], cfg["run_knee"], 0.06))
    _make_clip(rig, f"WH_{label}_Feed", 25, [1, 7, 13, 19, 25], feed)

    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 49
    bpy.context.scene.frame_set(1)


def rig_and_animate_quadruped(species):
    if species not in CONFIG:
        raise ValueError(f"Unsupported quadruped species: {species}")
    cfg = CONFIG[species]
    rig = _make_rig(species, cfg)
    skinned = _rig_meshes(rig, species, cfg)
    _animate(rig, cfg, species)
    print(f"WILD HUNT {cfg['label']} RIG OK: bones={len(rig.data.bones)}, skinned_meshes={skinned}, animations=4")
    return {"rig": rig, "skinned_meshes": skinned, "animations": [
        f"WH_{cfg['label']}_Idle", f"WH_{cfg['label']}_Walk",
        f"WH_{cfg['label']}_Run", f"WH_{cfg['label']}_Feed"
    ]}
