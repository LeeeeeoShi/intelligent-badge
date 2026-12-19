"""Reproduce the nominal Rev B bare-board fit check against the shipped STLs."""
from itertools import combinations
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2] / 'hardware/rev-b/mechanical'


def part(name, z):
    mesh = trimesh.load(ROOT / (name + '.stl'))
    if not mesh.is_volume:
        raise ValueError(f'Invalid mesh: {name}')
    solid = md.Manifold(md.Mesh(np.ascontiguousarray(mesh.vertices, dtype='float32'),
                                np.ascontiguousarray(mesh.faces, dtype='uint32')))
    if solid.status() != md.Error.NoError or solid.is_empty():
        raise ValueError(f'Cannot import {name}')
    return solid.translate((0, 0, z))


def board():
    # Fixed Rev B dock Edge.Cuts minus (63, 45) mm. Update if the PCB changes.
    outline = [(4, 34), (70, 34), (71, 35), (71, 81), (70, 82), (4, 82), (3, 81), (3, 35)]
    pcb = md.CrossSection([outline]).extrude(1).translate((0, 0, 7.4))
    for x in (7, 67):
        for y in (38, 78):
            pcb -= md.Manifold.cylinder(2, 1.5, circular_segments=128).translate((x, y, 7))
    return pcb


if __name__ == '__main__':
    # generate.py translated the lowest point of each print to Z=0.
    parts = {'floor': part('01-dock-floor', 0), 'diffuser': part('02-light-diffuser', 2),
             'cradle': part('03-dock-cradle', 8.8), 'back': part('04-badge-rear-fit', 13.4),
             'PCB': board()}
    for (left, a), (right, b) in combinations(parts.items(), 2):
        common = a ^ b  # Manifold intersection
        if common.status() != md.Error.NoError:
            raise ValueError(f'Boolean failed: {left}, {right}')
        print(f'{left} / {right}: {common.volume():.4f} mm^3')
        for piece in common.decompose():
            # Ignore numerical slivers from single-precision STL coordinates.
            if piece.volume() > 1e-4:
                print('    bounds (mm):', tuple(round(t, 3) for t in piece.bounding_box()))
