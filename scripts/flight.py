"""Render from A in Blender 5.2. All camera and paper glider transforms are baked."""
import bpy,math,sys,json,os,time
from math import sin,cos,pi,radians
from mathutils import Vector,Quaternion
from pathlib import Path
root=Path(__file__).resolve().parents[1]; s=bpy.context.scene
(root/'qa/film').mkdir(parents=True,exist_ok=True)
s.name='纸飞机的三十秒 · 石家庄学院'
s.render.fps=30;s.render.fps_base=1;s.frame_start=1;s.frame_end=900
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.render.engine='BLENDER_EEVEE';s.render.use_motion_blur=False
s.eevee.taa_render_samples=10;s.eevee.shadow_ray_count=1;s.eevee.shadow_step_count=4
s.eevee.use_fast_gi=True;s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY';s.eevee.fast_gi_distance=3.8
s.eevee.fast_gi_step_count=6;s.eevee.fast_gi_ray_count=2
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=14
s.render.filepath='//../frames/';s.render.use_file_extension=True
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.32;s.render.film_transparent=False
s.render.use_stamp=False;s.render.use_persistent_data=True
bpy.context.preferences.filepaths.save_version=0
n=bpy.data.collections['02 北校区'];n.hide_render=n.hide_viewport=True
col=bpy.data.collections.new('03 纸飞机 · 分镜与航线');s.collection.children.link(col)
def obj(label,data):
 o=bpy.data.objects.new(label,data);col.objects.link(o);return o
def mtl(name,color,emit=0,rough=.65):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=emit
 return m
def mesh(name,vs,fs,mats,idx):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs)
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',idx);me.update();return obj(name,me)
def at(x,y,z):return Vector((x-400,600-y,z))
def v(q):return at(*q)
def curve(points,t):
 a,b,c,d=map(v,points);q=1-t
 return a*q**3+3*q*q*t*b+3*q*t*t*c+d*t**3
def interp(a,b,t):return a+(b-a)*t
def sky():
 sun=bpy.data.objects['晨曦'];sun.data.energy=5.95;sun.data.angle=.065
 sun.data.color=(1,.845,.655);sun.rotation_euler=Vector((-.80,.88,-1.02)).to_track_quat('-Z','Y').to_euler()
 w=s.world;nt=w.node_tree;nt.nodes.clear()
 def node(name):return nt.nodes.new(name)
 coords=node('ShaderNodeTexCoord');sep=node('ShaderNodeSeparateXYZ');nt.links.new(coords.outputs['Normal'],sep.inputs[0])
 rng=node('ShaderNodeMapRange');rng.inputs['From Min'].default_value=-.6;rng.inputs['From Max'].default_value=.16
 nt.links.new(sep.outputs['Z'],rng.inputs['Value'])
 cr=node('ShaderNodeValToRGB');ramp=cr.color_ramp;ramp.elements[0].color=(.045,.265,.66,1)
 ramp.elements[1].color=(1.15,.92,.7,1)
 for pos,color in [(.46,(.19,.53,.99,1)),(.73,(.87,.89,.85,1))]:ramp.elements.new(pos).color=color
 nt.links.new(rng.outputs[0],cr.inputs[0])
 bk=node('ShaderNodeBackground');bk.inputs[1].default_value=.72;nt.links.new(cr.outputs[0],bk.inputs[0]);out=node('ShaderNodeOutputWorld');nt.links.new(bk.outputs[0],out.inputs[0])
 for i,k in enumerate(['SJ_pane','SJ_dark','SJ_glass']):
  m=bpy.data.materials[k];p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Metallic'].default_value=.43;p.inputs['Roughness'].default_value=.24
  p.inputs['Coat Weight'].default_value=.35
 for k in ['SJ_marble','SJ_brick','SJ_walk','SJ_lawn','SJ_roof']:
  m=bpy.data.materials[k];nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
  tc=nt.nodes.new('ShaderNodeTexCoord');noise=nt.nodes.new('ShaderNodeTexNoise')
  nt.links.new(tc.outputs['Object'],noise.inputs['Vector'])
  noise.inputs['Scale'].default_value={'SJ_marble':6.,'SJ_lawn':.22,'SJ_walk':3.7,'SJ_brick':3.5,'SJ_roof':.8}[k]
  noise.inputs['Detail'].default_value=3
  shade=nt.nodes.new('ShaderNodeValToRGB');color=m.diffuse_color[:3]
  shade.color_ramp.elements[0].color=tuple(c*.52 for c in color)+(1,)
  shade.color_ramp.elements[1].color=tuple(c*1.24 for c in color)+(1,)
  nt.links.new(noise.outputs['Fac'],shade.inputs[0]);nt.links.new(shade.outputs[0],p.inputs['Base Color'])
  if k=='SJ_marble':
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.048
   nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
 # Tabletop cyclorama. Under the plinth, with a quiet drafting grid.
 table=mtl('画台 · 青瓷',(.43,.62,.62),.08)
 mesh('青瓷底景',[(-7400,-7400,-20.12),(7400,-7400,-20.12),(7400,7400,-20.12),(-7400,7400,-20.12)],[(0,1,2,3)],[table],[0])
 nt=table.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');tex=nt.nodes.new('ShaderNodeTexBrick')
 tex.offset=0;tex.inputs['Scale'].default_value=.01;tex.inputs['Mortar Size'].default_value=.004
 tex.inputs['Mortar Smooth'].default_value=1;tex.inputs['Brick Width'].default_value=.75;tex.inputs['Row Height'].default_value=.75
 tex.inputs['Color1'].default_value=(.405,.59,.55,1);tex.inputs['Color2'].default_value=(.445,.61,.57,1);tex.inputs['Mortar'].default_value=(.65,.83,.79,1)
 nt.links.new(tc.outputs['Object'],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],nt.nodes['Principled BSDF'].inputs[0])
 # Soft mist behind the paper model.
 s.world.mist_settings.start=800
sky()
def plane():
 mats=[mtl('折纸 · 橘红',(1,.071,.005),.36),mtl('折纸 · 琥珀',(1,.27,.012),.3),mtl('折纸 · 奶白',(1,.88,.58),.20),mtl('折纸 · 暗褶',(.54,.021,.003),.12)]
 vs=[];fs=[];idx=[]
 def face(pts,i):
  l=len(vs);vs.extend(pts);fs.append(tuple(range(l,l+len(pts))));idx.append(i)
 for sign in [-1,1]:
  nose=Vector((0,3.28,.20));crease=Vector((sign*.28,-1.48,.04));wing=Vector((sign*2.22,-1.87,.47));belly=Vector((0,-1.04,-.87))
  face([nose,crease,wing],0 if sign<0 else 1);face([nose,crease,belly],3 if sign<0 else 0)
  for ua,ub in [(.17,.233),(.269,.291)]:
   edge=lambda pt,w:pt.lerp(nose,w)+Vector((0,0,.009))
   face([edge(crease,ua),edge(wing,ua),edge(wing,ub),edge(crease,ub)],2)
  face([nose,wing,wing.lerp(crease,.065)+Vector((0,0,.017))],2)
  face([wing,wing.lerp(nose,.56),wing+Vector((-.21*sign,.04,.23))],0)
 face([(.28,-1.48,.04),(-.28,-1.48,.04),(0,-1.04,-.87)],3)
 o=mesh('主角 · 暖橙纸飞机',vs,fs,mats,idx)
 solid=o.modifiers.new('折纸厚度','SOLIDIFY');solid.thickness=.014
 o.rotation_mode='QUATERNION'
 return o
glider=plane()
cd=bpy.data.cameras.new('追光 · 镜头');cam=obj('追光 · 六段航线',cd);cam.rotation_mode='QUATERNION';s.camera=cam;cd.clip_end=6500;cd.sensor_width=36
# Coordinates in local layout, with +Y toward the south. metres.
shots=[
('01 东门 · 启程',120,[(702,384,3.6),(698,381,4),(688,376,5.3),(665,371,9.1)],[(654,377,3.8),(653,377,4.2),(647,377,5.6),(617,375,9.8)],(38,30),(.72,.55)),
('02 广场 · 转向',150,[(643,371,9.2),(609,371,11),(557,389,15),(507,382,17)],[(566,380,7.5),(518,380,11),(498,347,12),(481,302,11.5)],(30,33),(1.1,1.6)),
('03 图书馆 · 翻页',150,[(461,363,15),(416,366,12),(364,393,19),(317,406,41)],[(257,385,19),(254,391,21),(254,396,25),(242,396,34)],(42,32),(2.2,2.8)),
('04 尚学楼 · 过顶',150,[(359,399,53),(455,406,59),(530,455,73),(505,581,84)],[(458,456,12),(529,453,9),(469,514,6),(350,744,3)],(28,29),(3.5,4.2)),
('05 田径场 · 追风',150,None,None,(26,30),(.75,1.3)),
('06 全景 · 回望',180,[(416,929,127),(677,1228,352),(1308,1191,776),(1595,948,1065)],[(337,757,3),(360,636,4),(406,595,6),(448,618,0)],(30,33),(6,83))]
def pose(k,u):
 name,N,E,A,lenses,clips=shots[k]
 if k==4:
  a=interp(-.49,2.68,u)
  eye=at(346+46*cos(a),837+46*sin(a),6.5+u*3.8+u**4*22)
  target=at(346+36*cos(a+1.25),837+36*sin(a+1.25),5+9*u*u)
 else:
  t=1-(1-u)**1.65 if k==5 else u
  eye=curve(E,t);target=curve(A,t)
 fwd=(target-eye).normalized();right=fwd.cross(Vector((0,0,1))).normalized();up=right.cross(fwd)
 lens=interp(*lenses,u);near=interp(*clips,u) if k!=5 else 6+77*u
 roll=[-2*sin(pi*u),-5*sin(pi*u),3.4*sin(pi*u),8*sin(pi*u),-9*sin(pi*u),-4.1*sin(pi*u)][k]
 qr=fwd.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
 if k==0:
  forward=13.6+5.6*u
  drift=-.82*(1-u)**3+.216*u+.022
  level=.078+.032*sin(u*pi*1.7)
 elif k==1:forward=19+6*u;drift=.145-.25*u;level=-.047-.051*sin(2*pi*u)
 elif k==2:forward=23+5*u;drift=-.13+.28*u;level=-.07+.17*u**2
 elif k==3:forward=30+5*u;drift=.12*cos(1.45*pi*u);level=-.036+.08*sin(2*pi*u)
 elif k==4:forward=16+3*u;drift=-.103+.035*sin(pi*2*u);level=-.022+.042*cos(pi*3*u)
 else:forward=42+195*u;drift=.075+.86*(min(u*1.9,1)**2);level=.02+.22*u
 gpos=eye+forward*(fwd+right*drift+up*level)
 return eye,qr,lens,near,gpos
def key(o,attrs,frame):
 for a in attrs:o.keyframe_insert(data_path=a,frame=frame)
start=1;trace=[];prevCam=None;prevGlide=None
for k,(name,N,*_) in enumerate(shots):
 s.timeline_markers.new(name,frame=start)
 for i in range(N):
  u=i/(N-1);fr=start+i
  e,q,l,near,pos=pose(k,u)
  if prevCam and q.dot(prevCam)<0:q.negate()
  cam.location=e;cam.rotation_quaternion=q;prevCam=q;cd.lens=l;cd.clip_start=near
  key(cam,['location','rotation_quaternion'],fr);key(cd,['lens','clip_start'],fr)
  direction=(pose(k,min(1,u+.025))[-1]-pose(k,max(0,u-.025))[-1]).normalized()
  horiz=Vector((direction.x,direction.y,0)).normalized()
  if k==5:
   # Bank into the sky as the camera pulls away.
   horiz=Vector((-.64,.73,0)).normalized()
  else:
   horiz=Quaternion((0,0,1),radians(10*sin(pi*1.8*u+k)))@horiz
  # A visible paper fold in chase views, slight banking through bends.
  angle=[-21,21,16,-24,27,-22][k]+14*sin(2*pi*u+.5)
  ori=horiz.to_track_quat('Y','Z')@Quaternion((1,0,0),radians(-18+4*sin(3*pi*u)+direction.z*21))@Quaternion((0,1,0),radians(angle))
  if prevGlide and ori.dot(prevGlide)<0:ori.negate()
  glider.rotation_quaternion=ori;glider.location=pos;prevGlide=ori
  key(glider,['location','rotation_quaternion'],fr)
  trace.append([fr,k+1,*e,*pos,near,l])
 start+=N
for o in [cam,glider,cd]:
 for layer in o.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for keyframe in fc.keyframe_points:keyframe.interpolation='LINEAR'
s.frame_set(1)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=6
(root/'qa/film/trajectory.json').write_text(json.dumps(trace))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'dist/B-纸飞机的三十秒.blend'),compress=True)
print('Flight saved',s.frame_end,flush=True)
