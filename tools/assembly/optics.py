"""Revision B viewing station, in deck coordinates.

The tray transform is the one in mirror.scad. Bed supports, camera rails,
brackets and lamp cradles are suggested mounting arrangements. The camera
uses a B0292 board envelope and the lens stack shown in Section B.
"""
from math import cos, radians, sin, sqrt

import trimesh as tm
from shapely.geometry import Point

from geometry import add, box, cyl, extrude, outline, ring, rounded, stl, tube
from shell import UPPER_IN


def part(name, mat, meshes):
    add('optics', name, mat, meshes)


def reading_bed():
    # The paper is 0.10 thick. The finished sliding surface is at 52.9.
    part('Reader bed base', 'ply', rounded((245, 72, 18), (108, 68, 10), 1.5))
    part('Reader bed risers', 'wood', [
        box((x, 72, 34), (12.7, 64, 22)) for x in (202, 288)])
    part('Reader bed platen', 'ply', rounded((245, 72, 48.25), (108, 68, 6.5), 2))
    part('Smooth paper support', 'white', rounded((245, 72, 52.2), (108, 68, 1.4), .9))


def viewing_mirror():
    depth = 53 - .4 / sqrt(2)
    height = depth + 20
    pose = tm.transformations.rotation_matrix(radians(135), [1, 0, 0])

    def tilt(mesh):
        return (mesh.apply_translation((0, 0, -4)).apply_transform(pose)
                .apply_translation((245, depth, height)))

    part('Printed mirror tray', 'pla', tilt(stl('mirror/tray')))
    # Reflective plane y + z = 126. Its center is directly above the symbol.
    part('First-surface mirror', 'mirror', tilt(box((0, 0, 2.65), (100, 17, 1.9))))
    for side, label, x in [(-1, 'Left', 181), (1, 'Right', 304.5)]:
        part(label + ' printed mirror arm', 'pla', stl(
            'mirror/arm', (x, depth, height), (90, 0, 90)))
        h = height - 18.3 - 13
        part(label + ' mirror arm support', 'wood', [
            box((245 + side*57.65, 14.35, 13 + h/2), (12.7, 12.7, h)),
            box((245 + side*55.4, 14.35, 20 + h), (8.2, 12.7, 14))])
        # Hex faces parallel to the walls of the pocket before the tray rotates.
        center = (side*54.85, 0, 4)
        nut = tm.boolean.difference([
            cyl(center, 5.5 / sqrt(3), 2.4, 'x', 6),
            cyl(center, 1.53, 3, 'x', 24)], engine='manifold')
        part(label + ' captive M3 nut', 'steel', tilt(nut))

        def pivot(offset):
            return (245 + side*offset, depth, height)

        part(label + ' pivot washer', 'aluminum', ring(pivot(64.25), 3.5, 1.6, .5, 'x', 32))
        head = tm.boolean.difference([
            cyl(pivot(65.5), 2.75, 2, 'x', 32),
            box(pivot(66.45), (1.4, 3.4, .65)),
            box(pivot(66.45), (1.4, .65, 3.4))], engine='manifold')
        part(label + ' M3 × 12 pivot', 'chrome', [
            head, cyl(pivot(58.5), 1.48, 12, 'x', 24)])

    part('Clear cursor bridge', 'clear', box((245, 53, 56.665), (128, 10, 2.03)))
    part('Cursor lines at 7 mm spacing', 'red', [
        box((x, 53, 55.63), (.46, 10, .04)) for x in (241.5, 248.5)])


def lamp(name, y, z, angle, support_y):
    """Three LEDs in a cradle whose local +Y faces the web."""
    pose = tm.transformations.rotation_matrix(radians(angle), [1, 0, 0])

    def mount(mesh):
        return mesh.apply_transform(pose).apply_translation((245, y, z))

    part(name + ' lamp cradle', 'black', [
        mount(box((0, -3.55, 0), (37, .9, 8.5))),
        *[mount(box((x, .815, 0), (2, 9.63, 8.5))) for x in (-19.5, 19.5)]])
    part(name + ' Mini3 module', 'cream',
         mount(rounded((0, -1.55, 0), (33, 3.1, 6.3), 1.1, 'y')))
    part(name + ' LED packages', 'white', [
        mount(box((x, 1, 0), (4.2, 2, 3.8))) for x in (-11, 0, 11)])
    part(name + ' Ice White LEDs', 'light', [
        mount(cyl((x, 2.35, 0), 1.45, .7, 'y', 20)) for x in (-11, 0, 11)])
    part(name + ' frosted diffuser', 'light',
         mount(box((0, 4.615, 0), (37, 2.03, 8.5))))
    part(name + ' lamp bracket', 'steel', [
        box((245, support_y, 14.25), (53, 8, 2.5)),
        *[box((x, support_y, (z + 17.5)/2), (2, 6, z - 13.5)) for x in (223.5, 266.5)]])
    part(name + ' bracket fasteners', 'aluminum', [
        cyl((x, support_y, 16.25), 2.4, 1.5, 'z', 6) for x in (230, 260)])


def lamp_wiring():
    """Parallel feed under the platen to the switched pair in power.py."""
    def exit_leads(y, z, angle, u, sign):
        a = radians(angle)
        return [(x, y + u*cos(a) - v*sin(a), z + u*sin(a) + v*cos(a))
                for x, v in [(261.5, 0), (262.15, 0), (262.5, sign*.5), (262.5, sign*6)]]

    for i, mat in enumerate(('orange', 'black')):
        x, z = 260 + 2.5*i, 31 + 2*i
        y, terminal = 133 - 3*i, 319.5 + 5*i
        front = exit_leads(17, 58, -7, -2.3 + 1.5*i, -1)
        depth = front[-1][1]
        front.extend([(262.5, depth, z + 6), (262.5, depth + 1.2, z + 2),
                      (262.5, depth + 4, z), (x, 40, z), (x, y - 6, z),
                      (x + 1.5, y - 1.5, z), (x + 6, y, z),
                      (terminal - 7, y, z), (terminal - 2, y + 2, z),
                      (terminal, y + 7, z + 3), (terminal, 150, 41.5), (terminal, 162, 41.5)])
        rear = exit_leads(107, 78, -138, -.8 - 1.5*i, 1)
        rear.extend([(262.5, 115 + 2*i, 70), (x, 116 + 2*i, 64), (x, 116 + 2*i, z)])
        part('Lamp leads ' + ('positive' if i == 0 else 'return'), mat,
             [tube(front, .45, 8), tube(rear, .45, 8)])


def camera():
    # Arducam B0292 datasheet, pp. 3–4. Use the 28 mm mounting pattern.
    # https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0292_8MP_IMX219_Autofocus_USB_Camera_Datasheet.pdf
    board = outline(38, 38, 1.5, 245, 77)
    corners = [(x, y) for x in (231, 259) for y in (63, 91)]
    for x, y in corners:
        board = board.difference(Point(x, y).buffer(1.15, quad_segs=5))
    part('Arducam B0292 camera board', 'pcb', extrude(board, (0, 0, 128.8), 1.6))
    part('Camera mounting pads', 'gold', [
        ring((x, y, 127.95), 2.25, 1.15, .1, 'z', 24) for x, y in corners])
    part('Camera board screws', 'steel', [
        cyl((x, y, 127.3), 1.82, 1.2, 'z', 6) for x, y in corners] + [
        cyl((x, y, 128.75), 1, 1.7, 'z', 20) for x, y in corners])

    # Keep the rails' front ends fixed relative to the camera mounting holes.
    rail_front = 59
    part('Camera cantilever rails', 'aluminum', [
        rounded((x, (rail_front+UPPER_IN)/2, 132.8), (5, UPPER_IN-rail_front, 6.4), 1)
        for x in (231, 259)])
    part('Camera rear angle brackets', 'steel', [
        box((x, UPPER_IN-8, 128.6), (11, 16, 2)) for x in (231, 259)] + [
        box((x, UPPER_IN-1, 117.3), (11, 2, 20.6)) for x in (231, 259)])
    part('Camera bracket bolts', 'aluminum', [
        cyl((x, UPPER_IN-2.9, z), 2.65, 1.8, 'y', 6) for x in (231, 259) for z in (112, 122)] + [
        cyl((x, UPPER_IN-9.4, 136.85), 2.4, 1.7, 'z', 6) for x in (231, 259)])

    part('Image processor', 'black', rounded((245, 72, 130.35), (12, 12, 1.5), .6))
    part('Camera IC contacts', 'gold', [
        box((x, y, 129.8), (1.25, .45, .4))
        for x in (238.375, 251.625) for y in range(67, 78)])
    part('Camera passives', 'steel', [
        box((x, y, 127.5), (1.8, 1, 1))
        for x in (230, 260) for y in range(68, 87, 3)])
    part('Camera four-pin connector', 'cream', [
        rounded((245, 93, 132.8), (10, 6, 6.4), .5, 'y'),
        box((245, 97.5, 133), (8, 3, 5))])
    part('Camera connector leads', 'ink', [
        cyl((245 + i*1.5, 101, 133), .58, 4, 'y', 12)
        for i in (-1.5, -.5, .5, 1.5)])
    part('Camera cable strain relief', 'rubber', cyl((245, 105, 133), 3, 4, 'y', 24))

    part('Camera sensor block', 'steel', rounded((245, 77, 127.2), (16, 16, 1.6), .5))
    part('Autofocus module', 'black', rounded((245, 77, 123.8), (20, 20, 5.2), 1.2))
    part('Camera lens barrel', 'ink', cyl((245, 77, 118.65), 7.5, 5.1, 'z'))
    part('Lens barrel rings', 'steel', [
        ring((245, 77, z), 7.85, 7.5, .45, 'z') for z in (117, 118.5, 120)])
    part('Lens retaining ring', 'black', ring((245, 77, 115.65), 8.3, 5.9, .9, 'z'))
    part('Lens at 62 mm working distance', '#185867', cyl((245, 77, 115.55), 5.9, 1.1, 'z'))


def build():
    reading_bed()
    viewing_mirror()
    lamp('Symbol', 17, 58, -7, 17)
    lamp('Code', 107, 78, -138, 110)
    lamp_wiring()
    camera()
