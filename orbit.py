# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: GPL-3.0-only
import bpy as b, sys, time, json, re, os
from math import *
from mathutils import Vector
from pathlib import Path
root,mode,prompt=sys.argv[sys.argv.index('--')+1:]
out=Path(root)
out.mkdir(exist_ok=True,parents=True)
frames=out/'frames'
frames.mkdir(exist_ok=True)
start=time.perf_counter()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps=1080,1920,100,30
s.frame_end=300
s.view_settings.look='AgX - Medium High Contrast'
r.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples={'smoke':1,'preview':3,'full':16,'build':16}[mode]
s.cycles.max_bounces=3
s.cycles.use_denoising=mode!='smoke'
if s.cycles.use_denoising:
    try:
        s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu=False
    except TypeError as error:
        if mode != 'preview' or os.environ.get('MOTIONLAB_PREVIEW_ALLOW_NO_OIDN') != '1':
            raise RuntimeError('OpenImageDenoise is unavailable in this Blender build; use the supported Blender release.') from error
        print('WARNING: Preview only: OpenImageDenoise unavailable; rendering without denoising.')
        s.cycles.use_denoising=False
r.use_persistent_data=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.compression=12
s.world=b.data.worlds.new('Midnight')
s.world.color=(.045,.065,.09)
def mat(name,col,metal=0,rough=.31,glow=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*col,1)),('Metallic',metal),('Roughness',rough),('Emission Color',(*col,1)),('Emission Strength',glow)]:node.inputs[k].default_value=v
    m.diffuse_color=(*col,1)
    return m
ice=(.53,.83,.86) if '蓝' in prompt else (.94,.84,.65)
if '粉' in prompt:ice=(.9,.44,.52)
shell=mat('Glaze',ice,.86 if '金属' in prompt else .16,.24)
gold=mat('Brass',(1,.46,.11),.86,.2)
sun=mat('Ember',(1,.22,.028),.29,.23,.44)
bg=mat('Velvet',(.008,.021,.035) if '白背景' not in prompt else (.68,.7,.72))
def obj():return b.context.object
def aim(o):o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-12,3.8))
cam=s.camera=obj()
cam.data.type='ORTHO'
cam.data.ortho_scale=8.1
aim(cam)
b.ops.mesh.primitive_plane_add(size=60,location=(0,6,-1.8),rotation=cam.rotation_euler)
obj().data.materials.append(bg)
def light(name,pos,power,color,size):
    b.ops.object.light_add(type='AREA',location=pos)
    o=obj()
    o.name=name
    o.data.energy=power*(.55 if '暗光' in prompt else 1)
    o.data.color=color
    o.data.shape='DISK'
    o.data.size=size
    aim(o)
light('Key',(-4,-4,6),740,(1,.89,.76),4)
light('Edge',(3,2,3),980,(.36,.76,1),3)
light('Amber',(2,-2,-4),370,(1,.39,.14),2)
def smooth(o,m):
    o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
b.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.62)
core=obj()
smooth(core,sun)
b.ops.object.light_add(type='POINT')
obj().data.energy=42
obj().data.color=(1,.23,.05)
count=re.search(r'(\d+)层',prompt)
n=max(7,min(61,int(count[1]))) if count else 35
rings=[]
for i in range(n):
    t=2*i/(n-1)-1
    if '方块' in prompt:
        b.ops.mesh.primitive_cube_add(size=2)
        o=obj()
        o.scale=(1.42,.27,.043)
        b.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=o.modifiers.new('Soft edge','BEVEL')
        bevel.width=.033
        bevel.segments=4
        o.data.materials.append(shell)
    else:
        b.ops.mesh.primitive_torus_add(major_segments=128,minor_segments=20,major_radius=1,minor_radius=.047)
        o=obj()
        smooth(o,gold if i in (0,1,n-2,n-1,n//2) else shell)
    o.name=f'Latitude {i:02}'
    rings.append((o,t))
for frame in range(1,302,3):
    a=tau*(frame-1)/300
    for o,t in rings:
        phase=pi*t+a
        radius=1.48+.29*cos(phase*2)+.1*cos(pi*t)
        o.location=(.22*sin(phase),.12*cos(phase),t*(2.32+.38*cos(a)))
        o.rotation_euler=(.15*cos(phase),.24*sin(a+1.3*t),(-1 if '反转' in prompt else 1)*a+t*(2.2+1.6*sin(a)))
        o.scale=(radius,radius*.59,.92*35/n) if '方块' not in prompt else (radius/1.6,1,35/n)
        for prop in ('rotation_euler','location','scale'):o.keyframe_insert(data_path=prop,frame=frame)
    core.location.z=1.4*sin(a)
    core.keyframe_insert(data_path='location',frame=frame)
    cam.location=(2.3*sin(a) if '环绕' in prompt else 0,-12,3.2+1.6*cos(a))
    aim(cam)
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=frame)
    cam.data.ortho_scale=(10.1 if '远景' in prompt else 9.25)+(.55*cos(a) if '推近' in prompt else 0)
    cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
s.frame_set(1)
s['brief']=prompt
r.filepath='//frames/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Orbit.blend'))
def render(f,path):
    s.frame_set(f)
    r.filepath=str(path)
    t=time.perf_counter()
    b.ops.render.render(write_still=True)
    with (out/'times.csv').open('a') as h:print(r.engine,f,round(time.perf_counter()-t,3),sep=',',file=h)
if mode!='build':
    r.resolution_x,r.resolution_y={'smoke':(144,256),'preview':(270,480),'full':(1080,1920)}[mode]
    step={'smoke':100,'preview':5,'full':1}[mode]
    for i,f in enumerate(range(1,301,step),1):
        path=frames/f'{i:04}.png'
        if path.exists(): continue
        temp=frames/'partial.png'
        render(f,temp)
        temp.replace(path)
print('TOTAL',time.perf_counter()-start)
