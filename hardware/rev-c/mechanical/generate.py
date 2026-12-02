"""Generate Rev C screen fit parts, with dimensions in millimetres."""

from pathlib import Path
import json

from build123d import Align, Box, Cone, Cylinder, Ellipse, Pos, export_step, export_stl, extrude
import trimesh


OUTPUT = Path(__file__).parent
ACTIVE_DIAMETER = 52.92
OPENING = ACTIVE_DIAMETER - 0.60
GAUGE_DIAMETER = 58.30
AMOLED_VISIBLE = 54.696
AMOLED_GAUGE_DIAMETER = 60.30
BODY_DIAMETER = 62.00
DOCK_SEAT = 58.00
BACK_HEIGHT = 14.50
POGO_X = (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)
POGO_Y = 20.50
LITE_P0_PINS = ((-20.8, -6.5), (12.6, 21.0))
TARGETS = ((-19.0, 5.5), (18.0, 12.5))
CENTER_BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


def disk(diameter, lo, hi, x=0, y=0):
    return Pos(x, y, lo) * Cylinder(diameter / 2, hi - lo, align=CENTER_BOTTOM)


def block(width, depth, lo, hi, x=0, y=0):
    return Pos(x, y, lo) * Box(width, depth, hi - lo, align=CENTER_BOTTOM)


def taper(bottom, top, lo, hi):
    return Pos(0, 0, lo) * Cone(bottom / 2, top / 2, hi - lo, align=CENTER_BOTTOM)


def front(width, length, thick, panel_offset, tail_width):
    # The ellipse is a bounding approximation for fitting, not a vendor DXF.
    # Positive Y faces the dock key; the screen FPC exits toward negative Y.
    clearance = 0.40  # per edge, including outline tolerance and print clearance
    seat_height = thick + 0.40
    rim_height = seat_height + 0.90
    shell = disk(BODY_DIAMETER, 0, seat_height + 0.04)
    shell += taper(BODY_DIAMETER, GAUGE_DIAMETER, seat_height, rim_height)
    pocket = Pos(0, panel_offset, -0.1) * extrude(
        Ellipse(width / 2 + clearance, length / 2 + clearance), seat_height + 0.1
    )
    shell -= pocket
    shell -= block(tail_width, 7, -0.1, seat_height - 0.35, y=-28.5)
    shell -= disk(OPENING, -0.1, rim_height + 0.1)
    return shell


def amoled_front():
    # Glass follows the drawing's oval envelope. Leave a tail opening at -Y.
    seat_height = 1.15
    ring = disk(AMOLED_GAUGE_DIAMETER, 0, seat_height + 0.85)
    ring -= Pos(0, 0, -0.1) * extrude(Ellipse(57.396 / 2 + 0.40,
                                             57.796 / 2 + 0.40), seat_height + 0.1)
    ring -= block(25.0, 10.0, -0.1, seat_height - 0.25, y=-29.0)
    ring -= disk(AMOLED_VISIBLE, -0.1, seat_height + 0.95)
    return ring


def rear():
    body = disk(DOCK_SEAT, 0, 4.0)
    body += taper(DOCK_SEAT, BODY_DIAMETER, 3.9, 6.2)
    body += disk(BODY_DIAMETER, 6.1, BACK_HEIGHT)
    body += block(4.10, 2.75, 0, 1.30, y=29.375)
    body -= disk(54.50, 1.30, BACK_HEIGHT + 0.1)
    body -= taper(54.50, 59.50, 4.0, 6.4)
    body -= disk(59.50, 6.3, BACK_HEIGHT + 0.1)
    for x in POGO_X:
        body -= disk(2.75, -0.10, 1.40, x, POGO_Y)
    for x, y in TARGETS:
        body -= disk(8.30, 0.38, 1.40, x, y)
    return body


def lite_p0_rear():
    shell = rear()
    for x, y in LITE_P0_PINS:
        shell += disk(1.50, 1.20, 2.45, x=x, y=y)
    # Rectangular clearance for the wired side-key actuator.
    shell -= block(6.8, 5.4, 3.25, 7.2, x=-30.0, y=-1.0)
    return shell


def lite_p0_front():
    shell = front(55.91, 57.58, 2.07, -0.83, 9.3)
    collar = disk(59.05, -0.85, 0.10) - disk(56.90, -0.91, 0.11)
    # Side tabs locate the two pieces without impeding the FPC.
    for x in (-29.0, 29.0):
        shell += collar & block(5.0, 14.0, -0.86, 0.11, x=x)
    return shell


def cable_fit():
    # A press-free clearance coupon for the two suppliers' visible tail widths.
    part = block(43, 13, 0, 2.5)
    part -= block(9.3, 7, -0.1, 2.6, -12.0, -4.0)
    part -= block(21.3, 7, -0.1, 2.6, 9.0, -4.0)
    return part


def main():
    parts = {
        "01-58mm-bezel-gauge": disk(GAUGE_DIAMETER, 0, 1.2) - disk(OPENING, -0.1, 1.3),
        "02-lite-front-fit": front(55.91, 57.58, 2.07, -0.83, 9.3),
        "03-pro-bare-front-fit": front(55.92, 57.58, 2.18, -0.83, 21.3),
        "04-dock-compatible-rear-fit": rear(),
        "05-flex-clearance-gauge": cable_fit(),
        "06-amoled-60p3-bezel-gauge": disk(AMOLED_GAUGE_DIAMETER, 0, 1.2)
        - disk(AMOLED_VISIBLE, -0.1, 1.3),
        "07-amoled-60p3-front-fit": amoled_front(),
        "08-lite-p0-rear": lite_p0_rear(),
        "09-lite-p0-front": lite_p0_front(),
    }
    report = {}
    for name, part in parts.items():
        assert part.is_valid and len(part.solids()) == 1, name
        stl = OUTPUT / f"{name}.stl"
        step = OUTPUT / f"{name}.step"
        export_step(part, step)
        step.write_bytes(b"\n".join(line.rstrip() for line in step.read_bytes().splitlines()) + b"\n")
        export_stl(part, stl, tolerance=0.01, angular_tolerance=0.08)
        mesh = trimesh.load_mesh(stl)
        assert mesh.is_watertight and mesh.is_winding_consistent, name
        assert mesh.volume > 0 and len(mesh.split()) == 1, name
        report[name] = {
            "size_mm": [round(float(value), 2) for value in mesh.extents],
            "volume_mm3": round(part.volume, 2),
            "watertight": True,
        }
    report["bezel_mm"] = {
        "visible_aperture": round(OPENING, 2),
        "standalone_gauge_radial": round((GAUGE_DIAMETER - OPENING) / 2, 2),
        "whole_fit_shell_radial": round((BODY_DIAMETER - OPENING) / 2, 2),
        "amoled_gauge_radial": round((AMOLED_GAUGE_DIAMETER - AMOLED_VISIBLE) / 2, 3),
    }
    (OUTPUT / "geometry-check.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
