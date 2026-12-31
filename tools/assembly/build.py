"""Build a portable, named GLB and optionally a self-contained viewer."""
import argparse
import base64
import csv
import json
from pathlib import Path
import struct
import zlib

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import case
import optics
import power
import transport
import walnut
from geometry import ROOT, parts

OUT = ROOT/'docs/assembly'
NAME = 'Turing-01'
# sRGB, roughness, metallic fraction, opacity
PALETTE = {
    'wood': ('#d9b386', .48), 'ply': ('#c79b6c', .5),
    'walnutPly': ('#ffffff', .39), 'walnutEdge': ('#ffffff', .40), 'blackEdgedDeck': ('#ffffff', .46),
    'espresso': ('#282422', .47), 'champagne': ('#d7af70', .39, .18),
    'faceCream': ('#ffebc8', .50), 'faceInk': ('#302521', .42),
    'sunRed': ('#ad381d', .42), 'sunOrange': ('#e8641e', .42), 'sunGold': ('#f3ac2a', .42),
    'brassScrew': ('#cba269', .32, .73),
    'cream': ('#ffe9bd', .53), 'ivory': ('#f4dcb0', .33), 'paper': ('#fffaf0', .74),
    'pla': ('#323539', .42), 'black': ('#232529', .38), 'rubber': ('#17191c', .72),
    'ink': ('#292423', .45), 'white': ('#fffaf1', .34), 'pcb': ('#147862', .39, .15),
    'steel': ('#99a2a9', .32, .65), 'aluminum': ('#c4cbd1', .29, .7),
    'brass': ('#c69b50', .32, .6), 'chrome': ('#d8dee0', .22, .83),
    'gold': ('#f2ad22', .41), 'orange': ('#ef5719', .42), 'red': ('#bf311b', .43),
    'clear': ('#bae6f0', .15, .04, .13), 'knob': ('#b9c7c8', .26, .15, .52),
    'smoke': ('#352824', .23, .06, .38), 'amber': ('#b35813', .23),
    'light': ('#fff5cd', .33), 'lit': ('#ffc22a', .19), 'mirror': ('#c5dcda', .05, .94)
}


def linear(color):
    rgb = np.array(list(bytes.fromhex(color.lstrip('#'))))/255.
    return np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4).tolist()


def material(key):
    color, rough, *extras = PALETTE.get(key, (key, .42))
    metal = extras[0] if extras else 0
    opacity = extras[1] if len(extras)>1 else 1
    data = dict(name=key, pbrMetallicRoughness=dict(
        baseColorFactor=[*linear(color),opacity], metallicFactor=metal, roughnessFactor=rough))
    if opacity < 1:
        data.update(alphaMode='BLEND')
    if key in walnut.MAPPED:
        data['pbrMetallicRoughness']['baseColorTexture'] = dict(index=0)
    if key in ['lit','light']:
        data.update(emissiveFactor=[1,.43,.02] if key=='lit' else [1,.94,.79])
    return data


def smooth(mesh):
    """Separate sharp edges without rounding over the ends of shafts or plates."""
    adj = mesh.face_adjacency[mesh.face_adjacency_angles < np.radians(38)]
    n = len(mesh.faces)
    links = coo_matrix((np.ones(len(adj)), adj.T), (n,n))
    _, regions = connected_components(links, directed=False)
    keys = mesh.faces.astype('int64') + regions[:, None].astype('int64') * len(mesh.vertices)
    vertices, index = np.unique(keys.flatten(), return_inverse=True)
    pos = mesh.vertices[vertices % len(mesh.vertices)]
    normals = np.zeros_like(pos)
    np.add.at(normals, index, (mesh.face_angles[:,:,None] * mesh.face_normals[:,None,:]).reshape(-1,3))
    normals /= np.maximum(np.linalg.norm(normals, axis=1)[:,None],1e-12)
    # Convert right/depth/up in millimeters to glTF (right/up/back) in meters.
    return pos[:,[0,2,1]]*[.001,.001,-.001], normals[:,[0,2,1]]*[1,1,-1], index


def model():
    parts.clear()
    for module in [case, power, transport, optics]:
        module.build()
    return parts


def glb():
    nodes, meshes, materials, accessors, views = [], [], [], [], []
    groups, mats = {}, {}
    buf = bytearray()
    def append_view(data):
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(data)))
        buf.extend(data)
        buf.extend(bytes(-len(buf)%4))
        return len(views)-1

    def attribute(arr, kind, component, bounds=False):
        item = dict(bufferView=append_view(arr.tobytes()), type=kind, count=len(arr), componentType=component)
        if bounds:
            item.update(min=arr.min(axis=0).astype(float).tolist(), max=arr.max(axis=0).astype(float).tolist())
        accessors.append(item)
        return len(accessors)-1

    for group, name, key, mesh in model():
        if group not in groups:
            groups[group] = len(nodes)
            nodes.append(dict(name=group, children=[]))
        if key not in mats:
            mats[key] = len(materials)
            materials.append(material(key))
        pos, norm, idx = smooth(mesh)
        assert np.isfinite(pos).all() and np.isfinite(norm).all(), name
        assert len(pos) < 65536
        p = attribute(pos.astype('<f4'),'VEC3',5126,True)
        n = attribute(norm.astype('<f4'),'VEC3',5126)
        f = attribute(idx.astype('<u2'),'SCALAR',5123)
        prim = dict(attributes=dict(POSITION=p,NORMAL=n),indices=f,material=mats[key])
        if key in walnut.MAPPED:
            uv = walnut.coordinates(group, name, key, pos, norm)
            prim['attributes']['TEXCOORD_0'] = attribute(uv, 'VEC2', 5126)
        if group == 'reels':
            # Shade the bottom of the 0.6 mm recesses to retain relief at low zoom.
            y = -1000*pos[:,2]
            relief = np.isclose(y,39.4) | np.isclose(y,104.6)
            rgb = np.ones_like(pos,dtype='<f4')
            rgb[relief] *= .64
            prim['attributes']['COLOR_0'] = attribute(rgb,'VEC3',5126)
        nodes[groups[group]]['children'].append(len(nodes))
        nodes.append(dict(name=name, mesh=len(meshes), extras=dict(part=name, layer=group)))
        meshes.append(dict(name=name, primitives=[prim]))
    image = dict(name='Satin walnut veneer, edging and poplar deck', mimeType='image/jpeg', bufferView=append_view(walnut.texture()))
    tree = dict(asset=dict(version='2.0',generator='BF-Casette · Revision B'),scene=0,
                images=[image],textures=[dict(source=0)],
                scenes=[dict(name='Turing 01',nodes=list(groups.values()))],nodes=nodes,
                meshes=meshes,materials=materials,accessors=accessors,bufferViews=views,
                buffers=[dict(byteLength=len(buf))])
    doc = json.dumps(tree,separators=(',',':'),ensure_ascii=False).encode()
    doc += b' '*(-len(doc)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(buf),len(doc),b'JSON')+doc+
            struct.pack('<I4s',len(buf),b'BIN\0')+buf)


def catalog_json():
    """Keep the offline parts list in sync with the purchasing sheet."""
    with (ROOT/'docs/Parts.csv').open(encoding='utf-8-sig', newline='') as source:
        rows = list(csv.DictReader(source))
    # HTML parses script end tags even when the contents are application/json.
    data = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
    return data.replace('&', r'\u0026').replace('<', r'\u003c').replace('>', r'\u003e')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--viewer',type=Path,help='Bundled, minified viewer script (see README)')
    args = ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    data = glb()
    (OUT/(NAME+'.glb')).write_bytes(data)
    case.write_decals(OUT/'Turing-01-Walnut.svg', PALETTE)
    print(f'{len(parts)} components, {sum(len(m.faces) for *_,m in parts):,} triangles')
    if args.viewer:
        template = Path(__file__).with_name('viewer.html').read_text()
        html = template.replace('/*BUNDLE*/',args.viewer.read_text()).replace(
            'MODEL_DATA',base64.b64encode(zlib.compress(data,9)).decode())
        (OUT/(NAME+'.html')).write_text(html.replace('PARTS_DATA', catalog_json()), encoding='utf-8')


if __name__ == '__main__':
    main()
