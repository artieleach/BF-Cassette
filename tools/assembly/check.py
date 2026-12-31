"""Check nominal static clearances between the separately named parts."""
from itertools import combinations
import numpy as np
import manifold3d as mf
from shapely.geometry import Point
import case
from build import model

parts = model()
solids = []
bounds = []
for layer, name, mat, mesh in parts:
    assert mesh.is_volume, name
    bounds.append(mesh.bounds)
    solid = mf.Manifold(mf.Mesh(vert_properties=np.array(mesh.vertices, np.float32),
                                tri_verts=np.array(mesh.faces, np.uint32)))
    assert solid.status() == mf.Error.NoError, (name,solid.status())
    solids.append(solid)

# The full-size artwork reaches under the bezels, while the model trims the
# occluded patches so the controls seat directly against the removable face.
assert sum(mat == 'walnutPly' for _, _, mat, _ in parts) == 7
assert sum(mat == 'blackEdgedDeck' for _, _, mat, _ in parts) == 1
assert [group for group, _, mat, _ in parts if mat == 'brassScrew'] == ['front'] * 4
art = {mat: shape for _, mat, shape, _, _ in case.decals()}
strip = art['espresso']
assert strip.bounds == (32, 13, 458, 92)
assert len(strip.interiors) == 6 and not strip.intersects(art['cream'])
for x, z in [(75,37), (97,37), (119,37), (141,37), (371,37), (245,73)]:
    assert not strip.contains(Point(x,z))
for x in (case.SCREW_X,case.W-case.SCREW_X):
    for z in (22,288):
        assert all(g.distance(Point(x,z)) > 4.3 for g in (strip, art['cream']))

# The Pi and its USB-C cable must remain inside. Only one DC lead runs
# outside the case beyond the plug and strain relief.
external = []
for (layer, name, _, _), (_, high) in zip(parts, bounds):
    if layer == 'adapter':
        continue
    if layer == 'electronics' or name.startswith(('PowerBlock · captive', 'PowerBlock · right-angle')):
        assert high[1] <= 220, name
    if high[1] > 255:
        external.append((layer, name))
assert len(external) == 1 and external[0][1].startswith('Single external cable'), external
adapter = [m for layer, _, _, m in parts if layer == 'adapter']
assert adapter and all(m.bounds[0,1] > 220 for m in adapter)
assert sum(name.startswith('Insulated socket ·') for _,name,_,_ in parts) == 4

# The case has one two-pole rocker and a separate status LED. The USB-C
# plug must meet the PowerBlock receptacle while the Pi port stays free.
power = {name: mesh for layer, name, _, mesh in parts if layer == 'power'}
def component(prefix):
    matches = [m for name, m in power.items() if name.startswith(prefix)]
    assert len(matches) == 1, prefix
    return matches[0]

assert len(component('DPST · pole A ·').split()) == 2
assert len(component('DPST · pole B ·').split()) == 2
assert sum(name.startswith('PowerBlock · SWITCH ') for name in power) == 2
assert sum(name.startswith('STATUS · LED ') for name in power) == 2
assert np.isclose(component('PowerBlock · yellow').bounds[:,0].mean(),333)
assert np.allclose(component('PowerBlock · 22 × 56').extents, (22,1.6,56))
plug = component('PowerBlock · right-angle').bounds
socket = component('PowerBlock · 5 V input').bounds
assert np.isclose(plug[1,0],socket[0,0])
assert np.all(plug[0,1:] <= socket[0,1:]) and np.all(plug[1,1:] >= socket[1,1:])

tested = errors = 0
for i, j in combinations(range(len(parts)),2):
    a,b = bounds[i],bounds[j]
    if np.min(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])) < .0001:
        continue
    tested += 1
    overlap = (solids[i]^solids[j]).volume()
    if overlap > .001:
        print(f'{parts[i][1]} / {parts[j][1]} overlap by {overlap:.5f} mm³')
        errors += 1
print(f'{len(parts)} objects, {tested} candidate pairs, {errors} overlaps above 0.001 mm³')
assert not errors
