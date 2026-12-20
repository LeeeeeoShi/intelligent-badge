"""Write KiCad sources and validate the passive 16-pin Lite bench adapter."""

from itertools import combinations
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
import json

from sexpdata import Symbol, dumps, loads
from shapely.geometry import LineString, Point, box


DEST = Path(__file__).parent / "lite-adapter"
NAME = "badge-lite-16p-lab"
PINS = ("LEDK", "LEDA", "GND", "CS", "SCLK", "RESET", "IO3", "IO2", "IO1", "IO0",
        "TE", "VCC", "IOVCC", "GND", "GND", "GND")
NETS = {name: index for index, name in enumerate(dict.fromkeys(PINS), 1)}
WIDTH = 0.18
ORIGIN_X = 100
Y_FPC = 50
Y_HEADER = 21
LEFT, TOP, RIGHT, BOTTOM = (77, 15.0, 123, 55.8)


def uid(name):
    return str(uuid5(NAMESPACE_URL, f"badge-revc-lite-adapter/{name}"))


def fpc_x(index):
    return ORIGIN_X + (index - 7.5) * 0.5


def header_x(index):
    return ORIGIN_X + (index - 7.5) * 2.54


def xy(point):
    return " ".join(f"{value:.4f}" for value in point)


def trace_geometry():
    for index, name in enumerate(PINS):
        start = fpc_x(index)
        end = header_x(index)
        points = [(start, Y_FPC - 1.85), (start, 46.8),
                  (ORIGIN_X + (index - 7.5) * 1.25, 34.0),
                  (end, 24.0), (end, Y_HEADER)]
        yield name, "F.Cu", points
    ground_x = [header_x(index) for index, name in enumerate(PINS) if name == "GND"]
    for x in ground_x:
        yield "GND", "B.Cu", [(x, Y_HEADER), (x, 18.1)]
    yield "GND", "B.Cu", [(x, 18.1) for x in ground_x]


def verify_board():
    clearance = 1.0
    route_copper = []
    for name, layer, points in trace_geometry():
        route_copper.append((name, layer, LineString(points).buffer(WIDTH / 2)))
    pads = []
    for index, name in enumerate(PINS):
        x, y = fpc_x(index), Y_FPC - 1.85
        pads.append((name, "F.Cu", box(x - 0.15, y - 0.65, x + 0.15, y + 0.65)))
        x = header_x(index)
        header_pad = box(x - 0.9, Y_HEADER - 0.9, x + 0.9, Y_HEADER + 0.9)
        if index != 0:
            header_pad = Point(x, Y_HEADER).buffer(0.9)
        for layer in ("F.Cu", "B.Cu"):
            pads.append((name, layer, header_pad))
    for x in [94.35, 105.65]:
        pads.append(("MECH", "F.Cu", box(x - 0.9, 50.3, x + 0.9, 52.5)))
    all_copper = route_copper + pads
    boundary = box(LEFT, TOP, RIGHT, BOTTOM)
    for _, _, geometry in all_copper:
        assert boundary.contains(geometry) and boundary.boundary.distance(geometry) > 0.45
    for (a, side_a, left), (b, side_b, right) in combinations(all_copper, 2):
        if a != b and side_a == side_b:
            clearance = min(clearance, left.distance(right))
    assert clearance >= 0.18, clearance
    return {"mapped_pins": len(PINS), "min_different_net_clearance_mm": round(clearance, 3),
            "native_KiCad_DRC": "pending"}


def pcb_text():
    rows = ['(kicad_pcb (version 20221018) (generator pcbnew)',
            '  (general (thickness 1.6)) (paper "A4")',
            '  (title_block (title "Badge Lite 16P bench adapter") (rev "Rev C lab"))',
            '  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (35 "F.Paste" user) '
            '(37 "F.SilkS" user) (38 "B.Mask" user) (39 "F.Mask" user) '
            '(44 "Edge.Cuts" user) (47 "F.CrtYd" user) (49 "F.Fab" user))',
            '  (setup (pad_to_mask_clearance 0))', '  (net 0 "")']
    rows.extend(f'  (net {number} "{name}")' for name, number in NETS.items())
    rows += [
        f'  (footprint "BadgeLite:FH12-16P" (layer "F.Cu") (tstamp {uid("J1")}) '
        f'(at {ORIGIN_X} {Y_FPC}) (attr smd) (path "/{uid("sch-J1")}")',
        '    (fp_text reference "J1" (at 0 -3.6) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.12))))',
        '    (fp_text value "16P 0.5MM" (at 0 1.1) (layer "F.Fab") (effects (font (size 0.9 0.9) (thickness 0.12))))',
        '    (fp_rect (start -5.5 -1.2) (end 5.5 4.4) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab"))',
        '    (fp_rect (start -7.05 -3) (end 7.05 4.9) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
    ]
    for index, name in enumerate(PINS, 1):
        rows.append(f'    (pad "{index}" smd rect (at {(index - 8.5) * 0.5:.2f} -1.85) '
                    f'(size 0.30 1.30) (layers "F.Cu" "F.Paste" "F.Mask") (net {NETS[name]} "{name}"))')
    for x in [-5.65, 5.65]:
        rows.append(f'    (pad "MP" smd rect (at {x} 1.4) '
                    '(size 1.80 2.20) (layers "F.Cu" "F.Paste" "F.Mask"))')
    rows += [
        '  )',
        f'  (footprint "BadgeLite:Header-16P" (layer "F.Cu") (tstamp {uid("J2")}) '
        f'(at {header_x(0):.2f} {Y_HEADER}) (attr through_hole) (path "/{uid("sch-J2")}")',
        '    (fp_text reference "J2" (at 0 -2.2) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.12))))',
        '    (fp_text value "1X16 2.54MM" (at 18 -2.2) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.12))))',
        '    (fp_rect (start -1.55 -1.55) (end 39.65 1.55) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
    ]
    for index, name in enumerate(PINS):
        shape = "rect" if index == 0 else "circle"
        rows.append(f'    (pad "{index + 1}" thru_hole {shape} (at {index * 2.54:.2f} 0) '
                    f'(size 1.8 1.8) (drill 1) (layers "*.Cu" "*.Mask") (net {NETS[name]} "{name}"))')
    rows.append('  )')
    rows.append(f'  (gr_rect (start {LEFT} {TOP}) (end {RIGHT} {BOTTOM}) '
                f'(stroke (width 0.05) (type default)) (fill none) (layer "Edge.Cuts") (tstamp {uid("outline")}))')
    for trace, (name, layer, points) in enumerate(trace_geometry()):
        for segment, (start, end) in enumerate(zip(points, points[1:])):
            rows.append(f'  (segment (start {xy(start)}) (end {xy(end)}) (width {WIDTH}) '
                        f'(layer "{layer}") (net {NETS[name]}) (tstamp {uid(f"trace-{trace}-{segment}")}))')
    for index in range(16):
        rows.append(f'  (gr_text "{index + 1}" (at {header_x(index):.2f} 23.1) (layer "F.SilkS") '
                    f'(effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp {uid(f"legend-{index}")}))')
    rows.append(f'  (gr_text "16P LAB ONLY" (at 87 51) (layer "F.SilkS") '
                f'(effects (font (size 1 1) (thickness 0.15))) (tstamp {uid("legend")}))')
    vertices = [(LEFT + 0.4, TOP + 0.4), (RIGHT - 0.4, TOP + 0.4),
                (RIGHT - 0.4, BOTTOM - 0.4), (LEFT + 0.4, BOTTOM - 0.4)]
    points = " ".join(f'(xy {xy(point)})' for point in vertices)
    rows.append(f'  (zone (net {NETS["GND"]}) (net_name "GND") (layer "B.Cu") (tstamp {uid("gnd-zone")}) '
                '(hatch edge 0.5) (connect_pads (clearance 0.25)) (min_thickness 0.2) '
                '(fill yes (thermal_gap 0.25) (thermal_bridge_width 0.3)) '
                f'(polygon (pts {points})))')
    return "\n".join([*rows, ")", ""])


def property_line(name, value, index, x, y, hidden=False):
    hide = " hide" if hidden else ""
    return (f'(property "{name}" "{value}" (id {index}) (at {x} {y} 0) '
            f'(effects (font (size 1 1)){hide}))')


def schematic_text():
    rows = ['(kicad_sch (version 20211123) (generator eeschema)',
            f'  (uuid {uid("sch-root")}) (paper "A4")',
            '  (title_block (title "Badge Lite 16P bench adapter") (rev "Rev C lab"))',
            '  (lib_symbols']
    connectors = [("J1", "FH12-16P", "FH12-16S-0.5SH", 78.74),
                  ("J2", "Header-16P", "PinHeader 1x16 2.54mm", 177.80)]
    for ref, footprint, value, _ in connectors:
        rows.append(f'    (symbol "BadgeLite:{footprint}" (pin_names (offset 0.65)) (in_bom yes) (on_board yes)')
        rows.append(property_line("Reference", "J", 0, 0, 24.13))
        rows.append(property_line("Value", value, 1, 0, -24.13))
        rows.append(property_line("Footprint", "BadgeLite:" + footprint, 2, 0, 0, True))
        rows.append(f'      (symbol "{footprint}_0_1" (rectangle (start -12.7 21.59) (end 12.7 -21.59) '
                    '(stroke (width 0.2) (type default)) (fill (type background))))')
        rows.append(f'      (symbol "{footprint}_1_1"')
        for index, name in enumerate(PINS):
            rows.append(f'        (pin passive line (at -15.24 {19.05 - 2.54 * index:.2f} 0) (length 2.54) '
                        f'(name "{name}" (effects (font (size 0.9 0.9)))) '
                        f'(number "{index + 1}" (effects (font (size 0.9 0.9)))))')
        rows.append('      ))')
    rows.append('  )')
    for ref, footprint, value, x in connectors:
        y = 78.74
        rows.append(f'  (symbol (lib_id "BadgeLite:{footprint}") (at {x} {y} 0) (unit 1) '
                    f'(in_bom yes) (on_board yes) (uuid {uid(f"sch-{ref}")})')
        rows.append(property_line("Reference", ref, 0, x, y - 23))
        rows.append(property_line("Value", value, 1, x, y + 23))
        rows.append(property_line("Footprint", "BadgeLite:" + footprint, 2, x, y, True))
        for index in range(len(PINS)):
            rows.append(f'    (pin "{index + 1}" (uuid {uid(f"{ref}-{index}")}))')
        rows.append('  )')
        for index, name in enumerate(PINS):
            sy = y - 19.05 + index * 2.54
            left = x - 27.94
            rows.append(f'  (wire (pts (xy {left:.2f} {sy:.2f}) (xy {x - 15.24:.2f} {sy:.2f})) '
                        f'(stroke (width 0) (type default)) (uuid {uid(f"wire-{ref}-{index}")}))')
            rows.append(f'  (label "{name}" (at {left:.2f} {sy:.2f} 0) '
                        f'(effects (font (size 0.9 0.9)) (justify left bottom)) (uuid {uid(f"label-{ref}-{index}")}))')
    rows.append(f'  (text "Passive breakout. Verify pin 1 and contact side first. Use a separate current-limited backlight supply." '
                f'(at 50.8 111.76 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid {uid("schematic-note")}))')
    rows.append(f'  (sheet_instances (path "/" (page "1")))')
    rows.append('  (symbol_instances')
    for ref, footprint, value, _ in connectors:
        rows.append(f'    (path "/{uid(f"sch-{ref}")}" (reference "{ref}") (unit 1) '
                    f'(value "{value}") (footprint "BadgeLite:{footprint}"))')
    return "\n".join([*rows, "  )", ")", ""])


def main():
    result = verify_board()
    DEST.mkdir(parents=True, exist_ok=True)
    pcb, schematic = pcb_text(), schematic_text()
    board_tree, schematic_tree = loads(pcb), loads(schematic)
    children = lambda tree, name: [node for node in tree if isinstance(node, list) and node[0] == Symbol(name)]
    footprint_library = DEST / "BadgeLite.pretty"
    footprint_library.mkdir(exist_ok=True)
    for footprint in children(board_tree, "footprint"):
        name = footprint[1].split(":", 1)[1]
        library_items = []
        for item in footprint[2:]:
            if item[0] in [Symbol(key) for key in ("at", "path", "tstamp")]:
                continue
            if item[0] == Symbol("pad"):
                item = [field for field in item if not isinstance(field, list) or field[0] != Symbol("net")]
            if item[0] == Symbol("fp_text") and item[1] == Symbol("reference"):
                item = [*item[:2], "REF**", *item[3:]]
            library_items.append(item)
        module = [Symbol("footprint"), name, [Symbol("version"), 20221018],
                  [Symbol("generator"), Symbol("pcbnew")], *library_items]
        (footprint_library / f"{name}.kicad_mod").write_text(dumps(module) + "\n")
    library_symbols = children(schematic_tree, "lib_symbols")[0][1:]
    for symbol in library_symbols:
        symbol[1] = symbol[1].split(":", 1)[1]
    (DEST / "BadgeLite.kicad_sym").write_text(dumps([
        Symbol("kicad_symbol_lib"), [Symbol("version"), 20211014],
        [Symbol("generator"), Symbol("kicad_symbol_editor")], *library_symbols,
    ]) + "\n")
    (DEST / "fp-lib-table").write_text(
        '(fp_lib_table (version 7) (lib (name "BadgeLite")(type "KiCad")'
        '(uri "${KIPRJMOD}/BadgeLite.pretty")(options "")(descr "")))\n'
    )
    (DEST / "sym-lib-table").write_text(
        '(sym_lib_table (version 7) (lib (name "BadgeLite")(type "KiCad")'
        '(uri "${KIPRJMOD}/BadgeLite.kicad_sym")(options "")(descr "")))\n'
    )
    (DEST / f"{NAME}.kicad_pcb").write_text(pcb)
    (DEST / f"{NAME}.kicad_sch").write_text(schematic)
    (DEST / "geometry-check.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
