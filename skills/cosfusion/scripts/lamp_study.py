# SPDX-License-Identifier: GPL-3.0-or-later
"""A self-contained Cycles lighting exercise. Runs only in a fresh background process."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector


def build(scene):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.seed = 83
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 640, 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Night')
    scene.world.color = (0.032,0.055,0.098)
    fixture = bpy.data.collections.new('Fixture')
    scene.collection.children.link(fixture)

    def surface(name, color, rough, metal=0.0):
        mat = bpy.data.materials.new(name)
        if bpy.app.version < (5,0,0):
            mat.use_nodes = True
        shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value = (*color, 1)
        shader.inputs['Metallic'].default_value = metal
        shader.inputs['Roughness'].default_value = rough
        return mat, shader

    nickel = surface('Oxide', (.035,.092,.115), .27, .68)[0]
    copper = surface('Bronze', (.56,.26,.093), .28, .80)[0]
    tile = surface('Glazed tile', (.038,.085,.13), .12, .24)[0]
    wall = surface('Wall', (.04,.075,.12), .65)[0]
    chalk = surface('Test ball', (.54,.59,.64), .5)[0]
    shade, bulb = surface('Lamp shade', (.62,.47,.26), .35)
    bulb.inputs['Emission Color'].default_value = (1,.29,.045,1)
    glow = bulb.inputs['Emission Strength']

    def finish(name, mat, in_fixture, bevel=0):
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)
        if in_fixture:
            for folder in list(obj.users_collection):
                folder.objects.unlink(obj)
            fixture.objects.link(obj)
        if bevel:
            mod = obj.modifiers.new('Edge','BEVEL')
            mod.width, mod.segments = bevel, 3
        return obj

    def block(name, xyz, dims, mat, bevel=.018):
        bpy.ops.mesh.primitive_cube_add(location=xyz, size=1)
        bpy.context.object.dimensions = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return finish(name,mat,False,bevel)

    def aim(obj, dest):
        obj.rotation_euler = (Vector(dest)-obj.location).to_track_quat('-Z','Y').to_euler()

    for i in range(-4,5):
        for j in range(-3,3):
            block('Slab', (i*1.55, j*1.55,-.055), (1.544,1.544,.11), tile,.005)
    block('Panel', (0,2.75,2.2), (16,.08,5), wall)
    for i in range(-9,10):
        block('Rib',(i*.61,2.64,2.2),(.047,.16,5),nickel)
    for z in (.38,1.81):
        block('Trim',(0,2.59,z),(16,.12,.038),copper,.004)
    for x,y,r in [(-.85,.04,.53),(-1.52,-.13,.19)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=r,location=(x,y,r))
        finish('Reference',chalk if r>.3 else copper,False)
        bpy.ops.object.shade_smooth()
    cx,cy = .57, .18
    for r,z,h,mat in [(.51,.07,.14,nickel),(.48,.163,.046,copper),(.405,.786,1.2,shade),
                       (.48,1.41,.06,copper),(.505,1.49,.105,nickel),(.29,1.575,.065,copper)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=(cx,cy,z))
        finish('Lantern',mat,True,.012)
    for i in range(8):
        angle = 2*math.pi*i/8
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.023,depth=1.24,
            location=(cx+.435*math.cos(angle),cy+.435*math.sin(angle),.79))
        finish('Rib',nickel,True,.003)
    bpy.ops.mesh.primitive_torus_add(location=(cx,cy,1.68), major_radius=.285,
        minor_radius=.025,major_segments=72,rotation=(math.pi/2,0,-.18))
    finish('Handle',copper,True)
    for power,location,color,size in [(360,(-3.5,.8,4.8),(.27,.56,1.0),3.1),
                                      (125,(2,-3.7,4.3),(.78,.87,1),2.5)]:
        bpy.ops.object.light_add(type='AREA',location=location)
        key=bpy.context.object
        key.data.energy, key.data.size, key.data.color=power,size,color
        aim(key,(0,0,.6))
    bpy.ops.object.camera_add(location=(2.1,-7.1,2.75))
    scene.camera=bpy.context.object
    aim(scene.camera,(0,0,.55))
    scene.camera.data.lens=67
    return fixture,glow


def run():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use only a new background session without an input file.')
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--factory-startup' not in sys.argv or len(args)!=2 or args[0]!='--out':
        raise ValueError('Start with --factory-startup and supply --out NEW_FOLDER after --')
    dest=Path(args[1]).resolve()
    dest.mkdir(exist_ok=False, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    fixture, glow = build(scene)
    for label, emission, hidden in [('lit',6,False),('unlit',0,False),('removed',0,True)]:
        glow.default_value=emission
        fixture.hide_render=hidden
        file = dest / (label+'.png')
        scene.render.filepath = str(file)
        bpy.context.view_layer.update()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not file.is_file():
            raise RuntimeError('No image for '+label)
    print('Three reference views saved.')


if __name__=='__main__':
    run()
