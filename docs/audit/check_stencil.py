"""Measure U1.41 on the Rev B X2 exports. Not a general Gerber reader."""
from itertools import combinations
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2] / 'hardware/rev-b'
NAME = 'intelligent-badge-rev-b'


def flashes(text, tag, size):
    # These KiCad files use absolute coordinates, mm, no image transforms,
    # full XY positions and rectangular flashes for the exposed pad.
    if '%FSLAX46Y46*%' not in text or '%MOMM*%' not in text or text.count(tag) != 1:
        raise ValueError('Expected the Rev B KiCad X2 format and one U1 section')
    apertures = {n: (float(w), float(h)) for n, w, h in
                 re.findall(r'%ADD(\d+)R,([\d.]+)X([\d.]+)\*%', text)}
    result = []
    enabled = False
    code = None
    for line in text.splitlines():
        if line == tag:
            enabled = True
        elif enabled and line == '%TD*%':
            break
        elif m := re.fullmatch(r'D(\d+)\*', line):
            code = m[1]
        elif enabled and (m := re.fullmatch(r'X(\d+)Y-(\d+)D03\*', line)):
            if apertures.get(code) == (size, size):
                result.append((int(m[1]) / 1e6, int(m[2]) / 1e6, size))
    if not result:
        raise ValueError('EP flash pattern changed; review dimensions and parser')
    return result


def overlap(a, b):
    def span(x, w, y, h):
        return max(0, min(x + w / 2, y + h / 2) - max(x - w / 2, y - h / 2))
    return span(a[0], a[2], b[0], b[2]) * span(a[1], a[2], b[1], b[2])


def read_layers():
    with ZipFile(ROOT / (NAME + '-gerber.zip')) as z:
        copper = flashes(z.read(NAME + '-F_Cu.gtl').decode(), '%TO.P,U1,41*%', 0.9)
        mask = flashes(z.read(NAME + '-F_Mask.gts').decode(), '%TO.C,U1*%', 0.9)
        pro = flashes(z.read(NAME + '-F_Paste.gtp').decode(), '%TO.C,U1*%', 1.3)
    lite = flashes((ROOT / (NAME + '-lite-top-stencil.gtp')).read_text(encoding='utf-8'),
                   '%TO.C,U1*%', 1.3)
    if set(mask) != set(copper):
        raise ValueError('Mask and EP pads differ; recalculate exposed copper')
    for layer in (set(copper), pro, lite):
        if len(layer) != 9 or any(overlap(a, b) > 0 for a, b in combinations(layer, 2)):
            raise ValueError('Not the nine disjoint rectangles assumed by this audit')
    return copper, {'Pro': pro, 'Lite': lite}


if __name__ == '__main__':
    copper, stencils = read_layers()
    pads = set(copper)
    print(f'Copper: {len(copper)} flashes, {len(pads)} unique; mask aligned')
    for variant, windows in stencils.items():
        areas = [sum(overlap(w, p) for p in pads) for w in windows]
        print(variant, 'X, Y (KiCad mm), intersection (mm^2)')
        for (x, y, _), area in zip(windows, areas):
            print(f'{x:7.2f} {y:7.2f} {area:6.2f}')
        print(f'Zero overlap: {areas.count(0)}/{len(areas)}; overlap: {sum(areas):.2f} mm^2')
