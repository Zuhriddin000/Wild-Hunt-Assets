#!/usr/bin/env python3
"""Shared procedural mesh helpers for WILD HUNT animal generators."""
import json, math, bpy, bmesh
from mathutils import Vector

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

def make_material(name, color, roughness=0.86, metallic=0.0):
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
    if mat: obj.data.materials.append(mat)
    return obj

def smooth_mesh(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons: poly.use_smooth = True
    return obj

def ellipsoid(name, location, scale, mat, rotation=(0.0,0.0,0.0), segments=28, rings=18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=location)
    obj=bpy.context.object
    obj.name=name; obj.scale=scale; obj.rotation_euler=rotation
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj,mat); smooth_mesh(obj)
    return obj

def tapered_tube(name, points, radii, mat, sides=12):
    pts=[Vector(p) for p in points]
    if len(pts)<2 or len(pts)!=len(radii): raise ValueError(f"{name}: invalid points/radii")
    verts=[]; faces=[]
    for i,c in enumerate(pts):
        if i==0: tangent=(pts[1]-pts[0]).normalized()
        elif i==len(pts)-1: tangent=(pts[-1]-pts[-2]).normalized()
        else: tangent=(pts[i+1]-pts[i-1]).normalized()
        ref=Vector((0.0,1.0,0.0))
        if abs(tangent.dot(ref))>0.92: ref=Vector((1.0,0.0,0.0))
        u=tangent.cross(ref).normalized(); v=tangent.cross(u).normalized()
        for j in range(sides):
            a=2.0*math.pi*j/sides
            verts.append(tuple(c+(u*math.cos(a)+v*math.sin(a))*radii[i]))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    faces.append(tuple(range(sides-1,-1,-1)))
    last=(len(pts)-1)*sides
    faces.append(tuple(last+j for j in range(sides)))
    mesh=bpy.data.meshes.new(name+"_Mesh"); mesh.from_pydata(verts,[],faces); mesh.update()
    bm=bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mesh); bm.free()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    assign(obj,mat); smooth_mesh(obj)
    return obj

def remesh_union(name, parts, mat, voxel_size=0.035, smooth_iterations=4):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts: obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    body=bpy.context.object; body.name=name
    body.data.remesh_voxel_size=voxel_size
    bpy.ops.object.voxel_remesh()
    body.data.materials.clear(); body.data.materials.append(mat)
    for poly in body.data.polygons:
        poly.material_index=0; poly.use_smooth=True
    smooth=body.modifiers.new("Anatomical surface smoothing","SMOOTH")
    smooth.factor=1.15; smooth.iterations=smooth_iterations
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    return body

def split_hoof(name,x,y,z=0.13,hoof_mat=None,width=0.115,depth=0.16):
    for side in (-1,1):
        bpy.ops.mesh.primitive_cube_add(size=1.0,location=(x+0.012,y+side*width*0.24,z))
        obj=bpy.context.object
        obj.name=f"{name}_Toe_{'L' if side<0 else 'R'}"
        obj.dimensions=(depth,width*0.48,z*1.55)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=obj.modifiers.new("Rounded hoof rim","BEVEL"); bevel.width=0.025; bevel.segments=3
        obj.modifiers.new("Hoof normals","WEIGHTED_NORMAL")
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.modifier_apply(modifier=bevel.name)
        assign(obj,hoof_mat); smooth_mesh(obj)

def tapered_ear(name,base,tip,width,mat,inner_mat=None):
    b=Vector(base); t=Vector(tip); axis=(t-b).normalized()
    side=axis.cross(Vector((0.0,1.0,0.0))).normalized()
    if side.length<0.01: side=axis.cross(Vector((0.0,0.0,1.0))).normalized()
    verts=[tuple(b-side*width*0.5),tuple(b+side*width*0.5),tuple(t),
           tuple(b-side*width*0.32+Vector((0.0,-0.035,0.0))),
           tuple(b+side*width*0.32+Vector((0.0,-0.035,0.0)))]
    mesh=bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts,[],[(0,1,2),(3,4,2),(0,3,2),(4,1,2),(0,1,4,3)]); mesh.update()
    obj=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(obj)
    assign(obj,mat)
    bevel=obj.modifiers.new("Soft ear edges","BEVEL"); bevel.width=0.025; bevel.segments=3
    if inner_mat:
        mid=b.lerp(t,0.48)+Vector((0.0,-0.042,0.0))
        ellipsoid(name+"_Inner",mid,(width*0.24,0.018,(t-b).length*0.29),inner_mat,segments=18,rings=12)
    return obj

def finalize_export(asset_id,display_name,output,manifest_path,notes):
    bpy.ops.object.select_all(action="DESELECT")
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    rigs=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
    if not meshes: raise RuntimeError("No meshes available for GLB export")

    # Merge each skinned model into one Blender mesh object before GLB export.
    # Material slots and vertex groups are preserved, but this cuts dozens of
    # individual scene objects/draw submissions per wildlife instance.
    if rigs and len(meshes) > 1:
        for obj in meshes:
            for modifier in list(obj.modifiers):
                if modifier.type == "ARMATURE":
                    continue
                bpy.context.view_layer.objects.active = obj
                obj.select_set(True)
                bpy.ops.object.modifier_apply(modifier=modifier.name)
                obj.select_set(False)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in meshes:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
        meshes = [bpy.context.object]
        meshes[0].name = "WH_Combined_Animated_Mesh"

    export_objects=meshes+rigs
    for obj in export_objects: obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.context.scene.unit_settings.system="METRIC"
    bpy.ops.export_scene.gltf(filepath=str(output),export_format="GLB",use_selection=True,
                               export_apply=True,export_yup=True,export_animations=True,
                               export_nla_strips=True,export_force_sampling=True)
    size=output.stat().st_size
    skeletons=[]
    for rig in rigs:
        tracks=list(rig.animation_data.nla_tracks) if rig.animation_data else []
        skeletons.append({"name":rig.name,"bones":len(rig.data.bones),
                          "animation_clips":[track.name for track in tracks]})
    manifest={"asset":asset_id,"display_name":display_name,"format":"glb","file":output.name,
              "size_bytes":size,"mesh_objects":len(meshes),"rig_objects":len(rigs),
              "skeletons":skeletons,
              "blender_version":bpy.app.version_string,"generator":"WILD HUNT 3D FACTORY",
              "stage":"stage-4-rigged-animation" if rigs else "stage-2-procedural-animal","notes":notes}
    manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(f"WILD HUNT BUILD OK: {output} ({size} bytes; {len(meshes)} mesh objects; {len(rigs)} rigs)")
