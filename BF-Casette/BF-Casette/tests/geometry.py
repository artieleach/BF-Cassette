from pathlib import Path
import trimesh as tm
import numpy as np
import math
counts={'reel-male':2,'reel-female':2,'bearing-gauge':1,'capstan':1,'feed-post':2,'center-spacer':1,'side-spacer':2,'dancer-roller':2,'dancer-post':4}
meshes={};volume=0
for p in list(Path('hardware/drive').glob('*.stl'))+list(Path('hardware/reels').glob('*.stl')):
 m=tm.load(p)
 assert m.is_volume and m.is_watertight and len(m.split())==1
 print(p.name, m.extents, round(m.volume/1000,1), counts[p.stem])
 meshes[p.stem]=m
 volume+=m.volume*counts[p.stem]/1000
print("total volume cm3, g if solid",volume, volume*1.24)
def setat(m,xyz):return m.copy().apply_translation(xyz)
def cylinder(radius,length):return tm.creation.cylinder(radius=radius,height=length,sections=60)
def ring(ri,ro,h):return tm.creation.annulus(r_min=ri,r_max=ro,height=h,sections=100)
def check(parts):
 for i,x in enumerate(parts):
  for j,y in enumerate(parts[:i]):
   if not np.all(x.bounds[1]>y.bounds[0]+.0005) or not np.all(y.bounds[1]>x.bounds[0]+.0005):continue
   overlap=tm.boolean.intersection([x,y],engine="manifold").volume
   assert abs(overlap)<.002,(i,j,overlap)
 print('Passed assembly overlaps',len(parts),'parts')
def post(name,side,ofs):
 m=meshes[name].copy()
 if side==-1:
  m.apply_transform(tm.transformations.rotation_matrix(math.pi,[0,1,0]))
 return setat(m,[0,0,side*ofs])
d=[setat(cylinder(3.99,120),[0,32,0]),setat(meshes['capstan'],[0,32,-27]),
   setat(cylinder(3.99,120),[0,51,0]),setat(meshes['center-spacer'],[0,51,-16.5]),setat(cylinder(9,25),[0,32,72.5])]
for s in [-1,1]:
 d.extend([post('feed-post',s,34),setat(ring(4,11,7),[0,32,40.5*s]),setat(ring(4,11,7),[0,51,20*s]),
 setat(meshes['side-spacer'],[0,51,28.5*s-5])])
check(d)
d=[setat(meshes['dancer-roller'],[0,40,-31]),setat(cylinder(3.99,120),[0,40,0])]
for s in [-1,1]:
 d.extend([post('dancer-post',s,31.5),setat(ring(4,11,7),[0,40,27.5*s])])
check(d)
