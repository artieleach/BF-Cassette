"""UV layout for the walnut sheet, iron-on edge strips and black-edged deck."""
from io import BytesIO

import numpy as np
from PIL import Image
from scipy.ndimage import zoom

from shell import PANELS

WIDTH, HEIGHT = 2048, 1536
MAPPED = ('walnutPly', 'walnutEdge', 'blackEdgedDeck')


def texture():
    """An illustrative plain-sliced walnut face, utility back and poplar deck."""
    rng = np.random.default_rng(1975)

    def noise(rows, cols):
        return zoom(rng.standard_normal((rows, cols)).astype('f'),
                    (HEIGHT/rows, WIDTH/cols), order=1)

    y, x = np.ogrid[:HEIGHT, :WIDTH]
    # Tangential cuts through successive growth rings produce shallow arches.
    # Each leaf of veneer has its own figure and slight tone variation.
    row = y + 2.4*np.sin(.012*x+.009*y) + 1.25*np.cos(.034*x+.038*y)
    leaf = np.floor(row/302)
    local = row - 302*leaf
    center = 141 + 38*np.cos(x*.0034+leaf*.54) + 18*np.sin(x*.0058+leaf)
    radius = np.sqrt((local-center)**2 + (76+45*np.cos(x*.0042+leaf*1.7))**2)
    phase = radius*.43 + .64*np.sin(.13*radius) + .4*noise(160,16)
    grain = 3.8*np.sin(phase) - 7.8*np.maximum(0, np.cos(phase))**9
    fibres = noise(1210,112)
    grain += (9*noise(120,9) + 3.4*noise(16,7) + 6.3*fibres
              + 6*noise(385,21) + 3.3*rng.standard_normal((HEIGHT,WIDTH))
              + 3.2*np.sin(leaf*2.2))
    pixels = np.empty((HEIGHT, WIDTH, 3), dtype='u1')
    pixels[:1216] = np.clip([110,63,40]+grain[:1216,:,None]*[1,.78,.54],0,255)
    pixels[1216:1352] = [209,176,137] + fibres[1216:1352,:,None]*4
    pixels[1352:1472] = [199,155,108] + fibres[1352:1472,:,None]*3
    pixels[1472:] = [25,24,26]
    buf = BytesIO()
    Image.fromarray(pixels).save(buf, format='JPEG', quality=95, subsampling=0)
    return buf.getvalue()


def coordinates(group, name, material, pos, normal):
    """Sample each piece at its actual cut-list position on the veneer sheet."""
    x, height, depth = pos.T * [[1000], [1000], [-1000]]
    nx, up, front = normal.T
    if group == 'base':
        u = 32 + 3*x
        v = np.where(abs(up)>.8, 1364+.42*depth, 1504)
    elif material == 'walnutEdge':
        # Grain runs along each strip, including the short vertical ends.
        lengths = np.ptp([x, height, depth], axis=1)
        along = (x, height, depth)[np.argmax(lengths)]
        across = height if lengths[1]<1 else depth
        u = 64 + 3.6*along
        v = 1190 + 2*(across-across.min())
    else:
        key = next(k for k, p in PANELS.items() if name.startswith(p.name+' ·'))
        if group == 'sides':
            a, b = (-depth if key=='left' else depth), height
            face = (-nx if key=='left' else nx) > .99
        elif key in ('lid','return'):
            a, b, face = x, depth, up > .99
        else:
            a, b = (x if key=='front' else -x), height
            face = (front if key=='front' else -front) > .99
        ox, oy = PANELS[key].origin
        u = 32 + 2*(ox+a-a.min())
        # Bare inner faces and sawn edges, including the walls of apertures.
        v = np.where(face, 16+2*(oy+b-b.min()), 1228+.38*(b-b.min()))
    uv = np.column_stack([u/WIDTH, v/HEIGHT]).astype('<f4')
    assert np.all((uv>0) & (uv<1)), name
    return uv
