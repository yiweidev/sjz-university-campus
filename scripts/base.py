import bpy,sys,math,json,random,os
from math import pi,cos,sin,atan2,hypot
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
from flora import create_trees
from detail import portal
from levels12 import cutlist, subtract
R=random.Random(2612)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='石家庄学院 · 双校区'
sc.unit_settings.system='METRIC'
sc.render.engine='BLENDER_EEVEE'
sc.eevee.taa_render_samples=10
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.1
bpy.context.preferences.filepaths.save_version=0
mats={}
palette=dict(roof='979898',slate='555f6b',ivory='f1ecdc',brick='ad5744',stone='cabfaf',metal='798794',gold='f5cb6f',glass='377891',pane='609bb1',dark='284758',lamp='fff1be',lawn='90ac65',walk='d9d3c3',road='757d80',curb='c6c1b5',hedge='4d7e45',pearl='fffff6',rim='e7decc',stem='614e3b',marble='e0c9ad',red='bd392c',blueglass='2a79a8',jadeglass='2b7a69',tile='f2f0ea',granite='dfd0b8',roofred='8f382a',pebble='bcb3a3',signblue='183f78')
def srgb(x):return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
def material(k):
 if k in mats:return mats[k]
 color=tuple(srgb(c/255) for c in bytes.fromhex(palette.get(k,k).lstrip('#')))+(1,)
 m=mats[k]=bpy.data.materials.new('SJ_'+k.replace('#','rgb'))
 m.use_nodes=True;m.diffuse_color=color;m.use_backface_culling=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color
 glass=k in ['glass','dark','pane','blueglass','jadeglass']
 p.inputs['Roughness'].default_value=.18 if glass else .30 if k in ['metal','gold'] else .42 if k in ['tile','roofred'] else .79
 p.inputs['Metallic'].default_value=.36 if glass else .55 if k in ['metal','gold'] else .02
 if k=='lamp':
  p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=.35
 return m
def collection(s,parent=None):
 c=bpy.data.collections.new(s); (parent or sc.collection).children.link(c);return c
info=[];font=bpy.data.fonts.load(os.environ.get('CAMPUS_FONT',r'C:\Windows\Fonts\simkai.ttf'))
def camera(name,eye,target,lens=44):
 cd=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,cd);sc.collection.objects.link(o)
 o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler();cd.lens=lens;cd.clip_end=5500;cd.clip_start=(72 if "全景" in name else 11 if name!="校门" else .72);return o
class Model:
 def __init__(self,north):
  self.pivot=None;self.n=north;self.cx,self.cy=(310-508.7,310+1820) if north else (400,600)
  self.code='n' if north else 's';self.base=collection('02 北校区' if north else '01 南校区')
  self.buf={};self.count=0;self.trees=[];self.group(self.code+'_land','地景')
 def point(self,x,y,z):
  if self.pivot is not None:
   ox,oy,tx,ty=self.pivot
   x,y=tx+(y-oy),ty-(x-ox)
  return x-self.cx,self.cy-y,z
 def flush(self):
  for role,(verts,faces,inds,slots) in self.buf.items():
   if not verts:continue
   mesh=bpy.data.meshes.new(self.id+'_'+role)
   mesh.from_pydata(verts,[],faces)
   for m in slots:mesh.materials.append(material(m))
   mesh.polygons.foreach_set('material_index',inds);mesh.update()
   o=bpy.data.objects.new(self.id+'_'+role,mesh);o['pid']=self.id;o['campus']=self.code
   self.col.objects.link(o)
  self.buf={}
 def group(self,id,name,x=None,y=None,z=None,category='',desc='',view=None):
  self.flush();self.col=collection(name,self.base);self.id=id;self.cuts=cutlist().get(id,())
  if x!=None:info.append(dict(id=id,name=name,site=self.code,category=category,desc=desc,p=self.point(x,y,z),eye=self.point(*view[:3]),target=self.point(*view[3:])))
 def put(self,v,f,m):
  role=('玻璃' if m in ['glass','pane','dark','blueglass','jadeglass'] else '灯光' if m=='lamp' else '构件' if m in ['metal','gold','ivory','pearl','rim','tile'] else '主体')
  a,b,c,d=self.buf.setdefault(role,([],[],[],{}));i=len(a);a.extend(v)
  b.extend(tuple(j+i for j in u) for u in f);c.extend([d.setdefault(m,len(d))]*len(f))
 def box(self,x,y,z,w,d,h,mat,angle=0):
  if self.cuts:
   if angle and self.id in ('n_life','n_chem11','n_side'):
    from open14 import cut_rotated
    if cut_rotated(self,x,y,z,w,d,h,mat,angle):return
   elif not angle and subtract(self,x,y,z,w,d,h,mat,self.cuts):return
  self.rawbox(x,y,z,w,d,h,mat,angle)
 def rawbox(self,x,y,z,w,d,h,mat,angle=0):
  if self.pivot is not None:angle-=pi/2
  ca,sa=cos(angle),sin(angle);X,Y,Z=self.point(x,y,z)
  u,v=ca*w/2,-sa*w/2;q,r=sa*d/2,ca*d/2
  vs=[(X+a*u+b*q,Y+a*v+b*r,Z+t) for t in (0,h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
  self.put(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 def poly(self,points,z,h,mat):
  pts=[self.point(x,y,z) for x,y in points]
  n=len(pts)
  if sum(pts[i-1][0]*pts[i][1]-pts[i-1][1]*pts[i][0] for i in range(n))<0:pts.reverse()
  self.put(pts+[(x,y,z+h) for x,y,z in pts],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
 def tube(self,p1,p2,r,mat,n=8):
  a,b=Vector(self.point(*p1)),Vector(self.point(*p2));t=(b-a).normalized()
  if t.length==0:return
  u=t.orthogonal().normalized()*r;v=t.cross(u)
  off=[u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
  self.put([tuple(pt+x) for pt in (a,b) for x in off],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
 def text(self,body,x,y,z,size,mat,face='S'):
  cr=bpy.data.curves.new(self.id+'字牌','FONT');cr.body=body;cr.font=font;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=size;cr.extrude=.037;cr.resolution_u=4
  cr.materials.append(material(mat));obj=bpy.data.objects.new(self.id+'_type',cr);obj['pid']=self.id;self.col.objects.link(obj)
  obj.location=self.point(x,y,z);obj.rotation_euler=(pi/2,0,dict(S=0,E=pi/2,W=-pi/2,N=pi)[face]+(pi/2 if self.pivot is not None else 0))
 def block(self,x,y,w,d,floors,wall='ivory',angle=0,fh=3.6,z=0):
  self.count+=1
  h=floors*fh;c,s=cos(angle),sin(angle)
  def b(i,j,k,ww,dd,hh,mat):self.box(x+i*c-j*s,y+i*s+j*c,z+k,ww,dd,hh,mat,angle)
  b(0,0,0,w,d,h,wall);b(0,0,h,w+.42,d+.42,.4,'rim');b(0,0,h+.4,w-.62,d-.62,.14,'roof')
  b(0,0,0,w+.22,d+.22,.68,'slate')
  if floors>2:
   b(w*.23,0,h+.54,min(6,w*.32),min(6,d*.46),2.2,'stone');b(w*.23,0,h+2.74,min(6,w*.32)+.35,min(6,d*.46)+.35,.23,'rim')
   for m in range(int(w/14)):b(-w*.36+m*5,0,h+.54,2.6,1.9,.75,'metal')
  for edge in [-1,1]:
   for side,L,D in ((0,w,d),(1,d,w)):
    def face(a,t,k,l,dep,hei,color):
     if side:b(t*edge,a,k,dep,l,hei,color)
     else:b(a,t*edge,k,l,dep,hei,color)
    nn=max(1,round((L-1.8)/3.5));gw=(L-1.6)/nn
    if L<3:continue
    for i in range(floors):
     zz=i*fh
     if i>0:face(0,D*.5+.046,zz-.15,L-.12,.17,.21,'rim')
     for j in range(nn):
      xx=(j-(nn-1)/2)*gw
      if i==0 and j==nn//2 and not side:
       def entrance(u,v,bottom,span,depth,height,material):
        face(xx+u,D/2+v,bottom,span,depth,height,material)
       portal(entrance,min(gw*.928,3.27),min(3.16,fh*.85))
      else:
       face(xx,D/2+.03,zz+fh*.255,gw*.74,.115,fh*.56,R.choices(['glass','dark','pane'],[6,3,1])[0])
       face(xx,D/2+.104,zz+fh*.255,.083,.087,fh*.56,'slate')
       if i<2:
        # The lower floors have a transom, a deep sill and two side jambs.
        face(xx,D/2+.103,zz+fh*.659,gw*.74,.06,.063,'metal')
        face(xx,D/2+.144,zz+fh*.255-.086,gw*.74+.231,.335,.094,'rim')
        for k in (-1,1):
         face(xx+k*gw*.37,D/2+.057,zz+fh*.255,.079,.138,fh*.56,'slate')
 def tree(self,x,y,h=9,k='plane',z=0):
  seed=R.randrange(100000000)
  # Keep the RNG sequence even when a trunk is excluded at a junction.
  # Plaza hedges grow above buried sections of the road and stay in place.
  if z<=.02:
   for ax,ay,ux,uy,length,limit in getattr(self,'_roads',()):
    d=max(0,min(length,(x-ax)*ux+(y-ay)*uy))
    if (x-ax-ux*d)**2+(y-ay-uy*d)**2<limit: return
  if self.n:
   if (130<x<158 and 250<y<295) or (225<x<246 and 386<y<413) or (350<x<381 and 478<y<505) or (303<x<310 and 232<y<282):return
  elif (208<x<293 and 338<y<428) or (288<x<311 and 446<y<464) or (611<x<648 and 600<y<620) or (399<x<410 and 190<y<196):return
  self.trees.append((*self.point(x,y,z),h,k,seed))
 def row(self,a,b,spacing=8,h=8,k='plane',jitter=.36):
  x,y=a;dx,dy=b[0]-x,b[1]-y;n=max(1,round(hypot(dx,dy)/spacing))
  for i in range(n+1):
   self.tree(x+dx*i/n+R.uniform(-jitter,jitter),y+dy*i/n+R.uniform(-jitter,jitter),R.uniform(.85,1.15)*h,k)
 def grove(self,x,y,w,d,n,types=('plane','plane','poplar','pine'),h=9):
  for j in range(n):self.tree(x+R.random()*w,y+R.random()*d,R.uniform(.66,1.27)*h,R.choice(types))
 def stripe(self,a,b,w,z,h,m):
  x,y=a;X,Y=b;self.box((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y),w,h,m,atan2(Y-y,X-x))
 def road(self,pts,w=8,walk=False,lines=False):
  for i,(a,b) in enumerate(zip(pts,pts[1:])):
   if not walk:
    if not hasattr(self,'_roads'): self._roads=[]
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    if length>0:self._roads.append((*a,dx/length,dy/length,length,(w*.5+.39)**2))
   lv=(.006 if walk else .044)+.001*(i%3)
   if not walk:self.stripe(a,b,w+3,0,.028,'curb')
   self.stripe(a,b,w,lv-.004,.02,'walk' if walk else 'road')
   if i>0:self.tube((*a,0),(*a,lv+.023),w*.51,'walk' if walk else 'road',16)
   if lines:
    x,y=a;dx,dy=b[0]-x,b[1]-y;L=hypot(dx,dy);an=atan2(dy,dx)
    for j in range(2,int(L)-1,7):self.box(x+j*dx/L,y+j*dy/L,.074,3.3,.19,.012,'#efd99e',an)
 def pole(self,x,y,h=5):
  self.tube((x,y,-.015),(x,y,.302),.179,'slate',10)
  self.tube((x,y,.285),(x,y,.357),.143,'metal',10)
  self.tube((x,y,.35),(x,y,h),.099,'slate');self.tube((x,y,h-.36),(x,y,h+.08),.32,'lamp')
  self.tube((x,y,h+.08),(x,y,h+.18),.38,'metal')
 def finish(self):
  self.flush();treecol=collection('林荫与花木',self.base);create_trees(self.trees,treecol)
  print(self.code,len(self.trees),'linked trees',self.count,'general blocks',flush=True)
