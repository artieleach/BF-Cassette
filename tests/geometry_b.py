import trimesh as tm, numpy as np, math
from pathlib import Path
from itertools import combinations
P=Path('hardware')
def mesh(p):
 m=tm.load(P/p)
 assert m.is_volume and m.is_watertight and len(m.split())==1
 return m
def box(p,q):
 a,b=np.array(p),np.array(q)
 return tm.creation.box(extents=b-a).apply_translation((a+b)/2)
for p in P.rglob('*.stl'):
 m=mesh(p.relative_to(P));print(p,m.extents,m.volume/1000)
d0=53-.4/(2**.5);h0=d0+20
for angle in range(43,48):
 t=tm.transformations.rotation_matrix(math.radians(180-angle),[1,0,0])
 def slide(m):return m.apply_translation([0,0,-4]).apply_transform(t).apply_translation([0,d0,h0])
 a=mesh('mirror/arm.stl').apply_transform(np.array([[0.,0,1,0],[1,0,0,d0],[0,1,0,h0],[0,0,0,1]]))
 b=[a.copy().apply_translation([x,0,0]) for x in [-64,59.5]]
 glass=slide(box([-50,-8.5,1.7],[50,8.5,3.6]))
 tray=slide(mesh('mirror/tray.stl'))
 bridge=box([-64,48,55.65],[64,58,57.68])
 tape=box([-72,43,52.9],[72,101,53])
 bounds=tm.convex.convex_hull(np.array([(x,y,53) for x in [-5,5] for y in (59.5,94.5)]+[(0,77,115)]))
 for i,j in combinations([*b,glass,tray,bridge,tape,bounds],2):
  overlap=tm.boolean.intersection([i,j],engine="manifold").volume
  assert abs(overlap)<.001,(angle,i.bounds,j.bounds,overlap)
 v=tray.vertices
 keep=v[abs(v[:,0])<=50.5]
 print(angle,'clearance to ideal ray, projected',min(59.5+(v[:,2]-53)/62*17.5-v[:,1]),'mm')
print('No clashes in ideal assembly. Testing leader...')
for y in (60,79,97):
 pts=[(133,191,30),(38,59.35,6.35),(83,y,-14),(128,59.35,6.35),(245,59.35,6.35)]
 lens=0;angs=[]
 for (x1,y1,r1),(x2,y2,r2) in zip(pts,pts[1:]):
  d=math.hypot(x2-x1,y2-y1)
  theta=math.atan2(y2-y1,x2-x1)-math.asin((r2-r1)/d)
  lens+=math.sqrt(d*d-(r2-r1)**2);angs.append(theta)
 turns=sum(abs(t2-t1)*abs(p[2]) for t1,t2,p in zip(angs,angs[1:],pts[1:]))
 print(y,'path',lens+turns,'total with 2 wraps',lens+turns+120*math.pi)
