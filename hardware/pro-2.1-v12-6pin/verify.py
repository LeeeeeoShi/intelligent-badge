"""Run with KiCad 10 Python and KICAD_CLI or kicad-cli in PATH."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pcbnew as k

if sys.platform == "darwin":
    import wx
    app = wx.GetApp() or wx.App(False)

ROOT = Path(__file__).resolve().parent
CLI = os.getenv('KICAD_CLI', 'kicad-cli')
MAIN = 'Pro21_c50'
FG = 'FG-FPC0509-18RL-TAG'
if not __debug__:
    raise RuntimeError('Run without -O')


def read_csv(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))[1:]


def check_project(name, expected_nodes):
    folder = ROOT / name
    sch = name + '.kicad_sch'
    pcb = name + '.kicad_pcb'
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        for action, src, flags in [('sch erc', sch, []),
                                   ('pcb drc', pcb, ['--refill-zones', '--schematic-parity'])]:
            report = out / 'report.json'
            subprocess.run([CLI, *action.split(), *flags, '--format', 'json', '--severity-all',
                            '--exit-code-violations', '-o', report, src], check=True, cwd=folder)
            data = json.loads(report.read_text())
            assert not data['ignored_checks'], data['ignored_checks']
            if src == pcb:
                for key in ('violations', 'unconnected_items', 'schematic_parity'):
                    assert not data[key], (name, key, data[key][:1])
            else:
                assert data['sheets'] and not any(s['violations'] for s in data['sheets'])
        xml = out / 'net.xml'
        subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml',
                        '-o', xml, sch], check=True, cwd=folder)
        nets = {(node.get('ref'), node.get('pin')): net.get('name')
                for net in ET.parse(xml).findall('.//net') for node in net.findall('node')}
        assert len(nets) == expected_nodes, (name, len(nets))
    board = k.LoadBoard(str(folder / pcb))
    for f in board.GetFootprints():
        for pad in f.Pads():
            key = f.GetReference(), pad.GetNumber()
            if key in nets:
                assert nets[key] == pad.GetNetname(), (name, key)
    print(name, len(nets), 'nodes, ERC/DRC/open/parity = 0/0/0/0')
    return board, nets


def close_mm(actual, expected):
    assert len(actual) == len(expected) and all(
        abs(a - e) < 0.00001 for a, e in zip(actual, expected)), (actual, expected)


def check_connector(board, ref, side, part, pitch, y_offset, size, drill, pins):
    fp = board.FindFootprintByReference(ref)
    assert fp.GetLayer() == side and fp.GetOrientationDegrees() == 0
    assert fp.GetFPIDAsString() == 'BoardParts:' + part
    x, y = k.ToMM(fp.GetPosition())
    pads = list(fp.Pads())
    numbered = {int(p.GetNumber()): p for p in pads if p.GetNumber().isdigit()}
    assert set(numbered) == set(range(1, pins + 1))
    for i, pad in numbered.items():
        close_mm(k.ToMM(pad.GetPosition()), (x + pitch * (i - (pins + 1)/2), y + y_offset))
        close_mm(k.ToMM(pad.GetSize()), size)
        close_mm(k.ToMM(pad.GetDrillSize()), (drill, drill))
        if drill:
            assert pad.GetAttribute() == k.PAD_ATTRIB_PTH and pad.GetShape() == k.PAD_SHAPE_CIRCLE
        else:
            assert pad.GetAttribute() == k.PAD_ATTRIB_SMD and pad.IsOnLayer(k.F_Cu)
    return fp, numbered


board, main = check_project(MAIN, 571)
link_board, link = check_project('Link51', 57)
wires = read_csv('六针核线.csv')
assert {r[3] for r in wires} == {f'{ref}.{n}' for ref, count in
                                  [('J2', 6), ('J9', 6), ('J10', 2)] for n in range(1, count+1)}
for row in wires:
    ref, pin = row[3].split('.')
    assert main[ref, pin] == row[5]
    if ref != 'J2':
        assert row[7] == row[3] and link[ref, pin] == row[8] == row[5]
assert main['J2', '1'] == main['J9', '3'] == 'DOCK_RETURN_RAW'
assert main['J2', '6'] == 'DOCK_RAW' and main['J9', '2'] == 'GND'
j2, holes = check_connector(board, 'J2', k.B_Cu, 'MAG6_N1', -2.54, 0, (1.3, 1.3), .85, 6)
assert len(list(j2.Pads())) == 6
j5, contacts = check_connector(board, 'J5', k.F_Cu, FG, .5, -1.85, (.3, .8), 0, 18)
screen = read_csv('J5逐脚.csv')
assert [r[0] for r in screen] == list(map(str, range(1, 19)))
for i, xy, label, net, *_ in screen:
    assert main['J5', i] == net
    close_mm(k.ToMM(contacts[int(i)].GetPosition()), tuple(map(float, xy.split(','))))
bom = {r[0]: r for r in read_csv(MAIN + '/位号BOM.csv')}
assert bom['J5'][2:6] == [FG, 'BoardParts:' + FG, FG, 'C53457434']
assert bom['J2'][2:4] == ['0615240400-F-6P', 'BoardParts:MAG6_N1']
x, y = k.ToMM(j5.GetPosition())
mp = sorted([p for p in j5.Pads() if p.GetNumber() == 'MP'], key=lambda p: p.GetPosition().x)
assert len(mp) == 2 and len(list(j5.Pads())) == 20
for p, offset in zip(mp, (-5.195, 5.195)):
    assert p.GetNetname() == 'GND' and p.IsOnLayer(k.F_Cu)
    close_mm(k.ToMM(p.GetPosition()), (x + offset, y + .65))
    close_mm(k.ToMM(p.GetSize()), (.35, .8))
subprocess.run([sys.executable, ROOT / 'check_paste.py', ROOT / MAIN], check=True)

# Include solder tails of back-mounted connectors in the front-side check.
left, right = x - 4.75, x + 4.75
start = k.ToMM(j5.GetBoundingBox(False, False).GetBottom())
hits = []
for f in board.GetFootprints():
    if f.GetReference() == 'J5':
        continue
    if f.GetLayer() == k.F_Cu:
        box = f.GetBoundingBox(False, False)
        if k.ToMM(box.GetBottom()) >= start:
            gap = max(k.ToMM(box.GetLeft()) - right, left - k.ToMM(box.GetRight()))
            assert gap > 0, (f.GetReference(), gap)
    for p in f.Pads():
        if p.GetAttribute() != k.PAD_ATTRIB_PTH:
            continue
        u, v = k.ToMM(p.GetPosition())
        w, h = k.ToMM(p.GetSize())
        if left-w/2 <= u <= right+w/2 and v+h/2 >= start:
            hits.append((f.GetReference(), p.GetNumber()))
assert sorted(hits) == [('J2', n) for n in '456'], hits
thickness = k.ToMM(board.GetDesignSettings().GetBoardThickness())
close_mm([thickness], [1.0])
print('J2/J5 pads and nets OK. FPC projection overlaps', hits,
      'nominal tail above PCB', 1.5 - thickness, 'mm before solder. Mechanical review required.')
