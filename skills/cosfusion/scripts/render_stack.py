# SPDX-License-Identifier: GPL-3.0-or-later
"""Render independent Cycles plates from top-level collections in a background process."""
import argparse
import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector


PLATES = {
    "CF_Back": "back.png",
    "CF_Mid": "mid.png",
    "CF_Subject": "subject.png",
    "CF_Front": "front.png",
}


def demo():
    """Build a tabletop set. A floating crystal stands in for the cutout."""
    if bpy.data.filepath:
        raise ValueError("Use --demo with --factory-startup and no input file.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 960, 640
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.035, 0.05, 0.09)
    groups = {}
    for key in PLATES:
        groups[key] = bpy.data.collections.new(key)
        scene.collection.children.link(groups[key])

    def finish(obj, group, material, bevel=0):
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        groups[group].objects.link(obj)
        obj.data.materials.append(material)
        if bevel:
            edge = obj.modifiers.new("Round edges", "BEVEL")
            edge.width, edge.segments = bevel, 4
        return obj

    def material(name, color, metal=0.0, rough=0.38):
        mat = bpy.data.materials.new(name)
        if bpy.app.version < (5, 0, 0):
            mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        return mat

    def block(group, xyz, size, mat, bevel=0):
        bpy.ops.mesh.primitive_cube_add(location=xyz, size=1)
        obj = bpy.context.object
        obj.dimensions = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return finish(obj, group, mat, bevel)

    def ring(group, xyz, radius, tube, mat, tilt=0):
        bpy.ops.mesh.primitive_torus_add(major_segments=104, minor_segments=16,
            major_radius=radius, minor_radius=tube, location=xyz,
            rotation=(math.pi / 2, 0, tilt))
        return finish(bpy.context.object, group, mat)

    def point_at(obj, target):
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

    blue = material("Ink", (0.012, 0.042, 0.095))
    teal = material("Enamel", (0.021, 0.16, 0.20), 0.3, 0.28)
    brass = material("Brass", (0.85, 0.38, 0.095), 0.76, 0.25)
    gem = material("Jade", (0.035, 0.62, 0.52), 0.47, 0.20)
    ivory = material("Stone", (0.68, 0.61, 0.48), 0.0)
    block("CF_Back", (0, 3, 2), (23, .25, 14), blue)
    block("CF_Back", (0, 0, -.13), (24, 20, .25), blue)
    for i in range(-9, 10):
        if abs(i) > 3:
            block("CF_Back", (i * .59, 2.55, 2.8), (.38, .35, 8), teal, .09)
    for i, rad in enumerate((1.92, 2.08, 2.58)):
        ring("CF_Back", (0, 2.28, 2.0), rad, .038 if i == 0 else .015, brass)
    for i in range(32):
        a = math.tau * i / 32
        scale = .08 if i % 4 == 0 else .032
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=scale,
            location=(2.32 * math.sin(a), 2.25, 2 + 2.32 * math.cos(a)))
        finish(bpy.context.object, "CF_Back", brass)
    for z, rad, height, mat in ((.12, 1.83, .24, teal), (.28, 1.6, .08, brass),
                                (.48, 1.46, .32, ivory), (.69, 1.32, .10, brass),
                                (.83, 1.25, .18, teal)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=rad, depth=height,
                                          location=(0, 0, z))
        finish(bpy.context.object, "CF_Mid", mat, .025)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, 2.05))
    stone = finish(bpy.context.object, "CF_Subject", gem)
    stone.scale = (.78, .72, 1.04)
    stone.rotation_euler.z = .38
    ring("CF_Subject", (0, 0, 2.05), 1.15, .026, brass, .32)
    for sign in (-1, 1):
        ring("CF_Front", (sign * 3.1, -2.0, .30), 1.68, .10, brass, sign * .35)
        ring("CF_Front", (sign * 3.1, -2.0, .30), 1.48, .032, ivory, sign * .35)
    bpy.ops.object.camera_add(location=(0, -11.4, 4.25))
    scene.camera = bpy.context.object
    scene.camera.data.lens = 56
    point_at(scene.camera, (0, 0, 1.9))
    for xyz, power, color, size in [((-4, -4, 6), 780, (1, .78, .54), 4),
                                    ((4, -1, 5), 560, (.43, .73, 1), 3),
                                    ((0, 1.6, 4), 360, (1, .65, .34), 2)]:
        bpy.ops.object.light_add(type="AREA", location=xyz)
        light = bpy.context.object
        light.data.energy, light.data.color, light.data.size = power, color, size
        point_at(light, (0, 0, 1.4))


def inspect(scene):
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError("Assign a scene camera first.")
    if scene.render.engine != "CYCLES" or len(scene.view_layers) != 1:
        raise ValueError("Prepare a Cycles copy with exactly one view layer.")
    if scene.render.use_border or scene.render.use_multiview:
        raise ValueError("Turn off border rendering and multi-view.")
    if any(obj.type not in {"CAMERA", "LIGHT"} for obj in scene.collection.objects):
        raise ValueError("Keep only cameras and lights at scene root.")
    if scene.camera.name not in scene.collection.objects:
        raise ValueError("The active camera must be at scene root.")
    groups = {g.name: g for g in scene.collection.children}
    unknown = set(groups) - set(PLATES) - {"CF_Guide"}
    if unknown or "CF_Back" not in groups:
        raise ValueError("Expected CF_Back plus optional CF_Mid, CF_Front, CF_Subject, CF_Guide. Check " + str(sorted(unknown)))
    seen = set()
    for name, group in groups.items():
        members = {obj.name for obj in group.all_objects}
        if seen & members:
            raise ValueError("Objects cannot be shared across plates: " + str(sorted(seen & members)))
        seen.update(members)
        if name == "CF_Guide":
            continue
        layer = scene.view_layers[0].layer_collection.children[name]
        if not members or group.hide_render or layer.exclude or layer.holdout or layer.indirect_only:
            raise ValueError("Empty, hidden or masked plate: " + name)
        if any(obj.type in {"CAMERA", "LIGHT"} for obj in group.all_objects):
            raise ValueError("Move lights and cameras out of " + name)
    return groups


def main():
    if not bpy.app.background:
        raise RuntimeError("Background mode only. Use blender -b.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--long-edge", type=int)
    parser.add_argument("--samples", type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.demo:
        demo()
    scene = bpy.context.scene
    groups = inspect(scene)
    r = scene.render
    if args.long_edge is not None:
        if not 128 <= args.long_edge <= 16384:
            parser.error("--long-edge must be 128..16384")
        f = args.long_edge / max(r.resolution_x, r.resolution_y)
        r.resolution_x, r.resolution_y = round(r.resolution_x*f), round(r.resolution_y*f)
        r.resolution_percentage = 100
    if args.samples is not None:
        if not 1 <= args.samples <= 4096:
            parser.error("--samples must be 1..4096")
        scene.cycles.samples = args.samples
    if r.pixel_aspect_x != r.pixel_aspect_y:
        raise ValueError("Use square pixels.")
    out = args.out.resolve()
    if "#" in str(out):
        raise ValueError("Choose a path without frame-number placeholders (#).")
    if scene.display_settings.display_device != "sRGB":
        raise ValueError("Use an sRGB display transform for this PNG workflow.")
    out.mkdir(parents=True, exist_ok=False)
    if args.demo:
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "demo.blend"), copy=True)
    r.use_compositing = False
    r.use_sequencer = False
    r.film_transparent = True
    r.use_file_extension = True
    r.use_stamp = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "16"
    r.image_settings.color_management = "FOLLOW_SCENE"
    report = {"frame": scene.frame_current, "view": scene.view_settings.view_transform,
              "display": scene.display_settings.display_device, "plates": []}
    for name, filename in PLATES.items():
        if name not in groups:
            continue
        for key, coll in groups.items():
            coll.hide_render = (key != name)
        path = out / filename
        r.filepath = str(path)
        if "FINISHED" not in bpy.ops.render.render(write_still=True, scene=scene.name):
            raise RuntimeError("Render failed for " + name)
        with path.open("rb") as f:
            header = f.read(26)
        if header[:8] != b"\x89PNG\r\n\x1a\n" or header[24:26] != bytes((16, 6)):
            raise ValueError("Expected RGBA16 PNG for " + name)
        size = list(struct.unpack(">II", header[16:24]))
        if report.setdefault("size", size) != size:
            raise ValueError("Inconsistent frame size.")
        report["plates"].append(filename)
    (out / "stack.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("CosFusion OK", report)


if __name__ == "__main__":
    main()
