"""Shared geometry in millimeters. Axes are right, away from viewer, up."""
from pathlib import Path
import sys
from functools import lru_cache
import numpy as np
import trimesh as tm
from shapely.geometry import box as rect
from trimesh.transformations import euler_matrix

ROOT = Path(__file__).resolve().parents[2]
# Standalone scripts under assembly/ share the millwork with the cut drawings.
sys.path.insert(0, str(ROOT/'tools'))
parts = []


def add(group, name, mat, mesh):
    if isinstance(mesh, (list, tuple)):
        mesh = tm.util.concatenate(mesh)
    if not isinstance(mesh, tm.Trimesh) or not len(mesh.faces):
        raise ValueError(name)
    parts.append((group, name, mat, mesh))
    return mesh


def box(center, size):
    return tm.creation.box(extents=size).apply_translation(center)


def orient(mesh, axis):
    if axis == 'y':
        mesh.apply_transform(euler_matrix(-np.pi/2, 0, 0))
    elif axis == 'x':
        mesh.apply_transform(euler_matrix(0, np.pi/2, 0))
    else:
        assert axis == 'z'
    return mesh


def extrude(poly, center, length, axis='z'):
    mesh = tm.creation.extrude_polygon(poly, length, engine='earcut')
    mesh.apply_translation([0, 0, -length/2])
    # Project local (u,v) to (x,z) for front faces, (y,z) for sides.
    if axis == 'y':
        mesh.apply_transform(euler_matrix(np.pi/2, 0, 0))
    if axis == 'x':
        mesh.apply_transform(euler_matrix(np.pi/2, 0, np.pi/2))
    return mesh.apply_translation(center)


def outline(w, h, r, x=0, y=0, n=8):
    u, v = max(1e-6, w/2-r), max(1e-6, h/2-r)
    return rect(x-u, y-v, x+u, y+v).buffer(r, quad_segs=n)


def rounded(center, size, r, axis='z'):
    w, h, d = [size['xyz'.index(a)] for a in dict(z='xyz',y='xzy',x='yzx')[axis]]
    return extrude(outline(w, h, min(r,w/2,h/2)), center, d, axis)


def cyl(center, r, length, axis='y', n=48):
    return orient(tm.creation.cylinder(radius=r, height=length, sections=n), axis).apply_translation(center)


def ring(center, r_outer, r_inner, length, axis='y', n=48):
    mesh = tm.creation.annulus(r_min=r_inner, r_max=r_outer, height=length, sections=n)
    return orient(mesh, axis).apply_translation(center)


def ball(center, r):
    return tm.creation.icosphere(subdivisions=2, radius=r).apply_translation(center)


def tube(points, r, n=10):
    """Sweep circular sections along a polyline using parallel transport."""
    p = np.asarray(points, dtype=float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-7]]
    tangent = np.diff(p, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:,None]
    tangent = np.vstack([tangent[0], tangent[1:]+tangent[:-1], tangent[-1]])
    tangent /= np.linalg.norm(tangent, axis=1)[:,None]
    u = np.eye(3)[np.argmin(np.abs(tangent[0]))]
    theta = np.arange(n)[:,None] * (2*np.pi/n)
    a, b = r*np.cos(theta), r*np.sin(theta)
    verts, faces = [], []
    for i, t in enumerate(tangent):
        u = u - np.dot(u, t)*t
        u /= np.linalg.norm(u)
        verts.extend(p[i]+a*u+b*np.cross(t,u))
        if i:
            for j in range(n):
                k, l = (i-1)*n+j, (i-1)*n+(j+1)%n
                faces.extend([(k,l,l+n), (k,l+n,k+n)])
    o = (len(p)-1)*n
    for j in range(1,n-1):
        faces.extend([(0,j+1,j),(o,j+o,j+1+o)])
    return tm.Trimesh(verts, faces, process=False)


@lru_cache(None)
def original(name):
    return tm.load_mesh(ROOT/'hardware'/(name.removesuffix('.stl')+'.stl'))


def stl(name, origin=(0,0,0), rotation=(0,0,0)):
    mesh = original(name).copy()
    mesh.apply_transform(euler_matrix(*np.radians(rotation)))
    return mesh.apply_translation(origin)
