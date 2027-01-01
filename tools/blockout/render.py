"""Blender Cycles 渲染白模机位（CPU 或云端 GPU）。
  python render.py --blend garden.blend --out renders [--cams Cam01,Top,Site05] [--res 1920x1080] [--samples 128] [--gpu OPTIX|CUDA|HIP] [--denoise]"""
import sys, os, argparse, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import land
def setup(a):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = a.samples; c.use_denoising = a.denoise; c.max_bounces = 6; c.use_adaptive_sampling = True
    if a.gpu:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = a.gpu; p.refresh_devices(); on = [d for d in p.devices if d.type == a.gpu]
        if not on: sys.exit(f'没有找到 {a.gpu} 设备；检查驱动与 --gpus all')
        for d in p.devices: d.use = d.type == a.gpu
        c.device = 'GPU'; print('GPU:', [d.name for d in on])
    s.render.resolution_x, s.render.resolution_y = map(int, a.res.split('x')); s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = a.exposure; s.render.image_settings.file_format = 'PNG'
    w = s.world or bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.60,.72,.90,1); bg.inputs[1].default_value = .55
    if 'Sun' not in bpy.data.objects:                    # 脚本 A 春昼：东南偏南，高度角 38°
        l = bpy.data.lights.new('Sun','SUN'); l.energy = 2.6; l.angle = .012; l.color = (1,.94,.86); o = bpy.data.objects.new('Sun', l); s.collection.objects.link(o); e, z = math.radians(38), math.radians(28); o.rotation_euler = Vector((-math.sin(z)*math.cos(e), math.cos(z)*math.cos(e), -math.sin(e))).to_track_quat('-Z','Y').to_euler()
def cams():
    C = {}
    for n, p, t, f in land.CFG['cameras']: C[n] = ((p[0],-p[1],p[2]),(t[0],-t[1],t[2]),f,0)
    C['Top_总平面'] = ((0,0,600),(0,.001,0),0,600)
    for q in land.CFG['sites']:
        x, n, z, a = land.site_frame(q); w, d = q['size']; r = math.radians(a+14); D = max(w,d); c = (x-math.sin(math.radians(a))*d*(.0 if q['wet'] else .45), n+math.cos(math.radians(a))*d*(.0 if q['wet'] else .45), z+2)
        C[f"Site{q['id']}_{q['key']}"] = ((c[0]+math.sin(r)*D*1.25+8, c[1]-math.cos(r)*D*1.25, c[2]+D*.72), c, 34, 0)
    for i, b in enumerate(land.CFG['bridges']):            # 桥：Bridge1…9，沿河道斜看
        (x, y), a = b[1], math.radians(b[2]+62); C[f'Bridge{i+1}'] = ((x+math.sin(a)*19, -y-math.cos(a)*19, 6.5), (x,-y,.3), 30, 0)
    return C
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--blend', required=True); p.add_argument('--out', default='renders'); p.add_argument('--cams', default='Cam'); p.add_argument('--res', default='1920x1080'); p.add_argument('--samples', type=int, default=128); p.add_argument('--gpu', default=''); p.add_argument('--denoise', action='store_true'); p.add_argument('--exposure', type=float, default=0.); a = p.parse_args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend)); setup(a); s = bpy.context.scene; os.makedirs(a.out, exist_ok=True); cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_end = 9000; cd.clip_start = .05
    for n, (pos, tgt, f, orth) in cams().items():
        if not any(n.startswith(k) for k in a.cams.split(',')): continue
        cam.location = pos; cam.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        s.render.resolution_y = int(s.render.resolution_x*.82) if orth else int(a.res.split('x')[1])
        if orth: cd.type = 'ORTHO'; cd.ortho_scale = orth; cam.rotation_euler = (0,0,0)
        else: cd.type = 'PERSP'; cd.sensor_width = 36; cd.lens = f
        s.view_settings.exposure = a.exposure + {'Cam05':4., 'Cam07':4., 'Cam10':2.5, 'Cam02':.3}.get(n[:5], 0)   # 室内机位提亮
        s.render.filepath = os.path.abspath(os.path.join(a.out, n+'.png')); t = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', n, f'{time.time()-t:.1f}s', flush=True)
