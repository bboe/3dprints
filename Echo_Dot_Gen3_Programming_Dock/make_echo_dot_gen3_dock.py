#!/usr/bin/env python3
# Copyright (c) 2026 Bryce Boe
"""Echo Dot (3rd gen) programming dock, pogo-pin version.

Generates the printable parts:
  echo-dot-gen3-dock-base.stl   the base (80 mm disk)
  echo-dot-gen3-dock-sled.stl   the sled carrying the tower and connector
                                (pins pressed in SLED_COMP mm when docked)

Parts needed (not printed):
  1 x Mill-Max 838-22-006-10-001101  6-pin (2 x 3) 2 mm-pitch pogo connector
  1 x Adafruit 4090                  USB Type-C breakout, downstream/peripheral
  3 x thin wire, 28-30 AWG (must pass a 1.0 mm slot): about 90 mm (GND),
  85 mm (D-) and 80 mm (D+)

Wiring (3 wires; the other three pogo pins are not connected):
  connector data column (the slotted holes), starting from the pin nearest
  the sled's peg: GND, D-, D+  ->  breakout pads GND, D-, D+.
  The wires run straight to the board without crossing. Confirm with a
  multimeter before soldering the board end.

How it fits together:
  - The Echo sits on the base, located by four pegs in its
    screw recesses.
  - The tower on the sled goes into the Echo's ~7 x 5 mm test-pad opening;
    the connector sits in a pocket on top of the tower. The sled slides in
    from the rim and snaps into place.
  - Wires: pre-solder to the connector's three data pins, push them down the
    slots in the tower, loop round the post under the sled, out the sled's
    inner end, along the base's lipped channel to the board cavity (leave
    ~15 mm spare there), then trim and solder to the breakout from below.
  - The USB-C breakout sits component-side down in its recess, pressed onto
    two crush-rib pegs.

Printing: 0.12 mm layers, Arachne walls, sled 100% infill, no supports, no
brim. The base can use 0.2 mm layers, 4 walls, 15% infill.

All dimensions are the named parameters below (mm).
Run:   python3 make_echo_dot_gen3_dock.py [out_dir]
Needs: numpy, trimesh, shapely, manifold3d, scipy.

Coordinates: z = 0 is the base's top surface (where the Echo sits), +z goes
into the Echo. Thanks to user_1390421408, whose "Echo Dot Gen 3 Donut
Programming Dock" gave me the idea of using pogo pins for this application.
Licensed CC BY-NC-SA.
"""

from __future__ import annotations

import logging
import sys
from itertools import starmap
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

DOCK_T = 7.0  # base thickness

LOG = logging.getLogger(__name__)
# ---------------- Echo and connector (measured) ----------------
PAD_DEPTH = 14.0  # Echo pads above the surface the Echo rests on
SLED_COMP = 0.55  # pogo-pin compression when docked; mid-stroke 0.7, max 1.4
INSERT_COMPS = [SLED_COMP]  # one sled per entry
DOCK_TOWER_X, DOCK_TOWER_Y = 5.05, 7.1  # tower: snug in the pad opening
INS_PX, INS_PY = 4.2, 6.2  # pocket for the 4 x 6 (+/-0.13) connector body
INS_H = 2.8  # connector body height (for the report only)
INS_POCKET_D = 2.0  # how far the body (2.8 tall) sits down in the tower
TOWER_CHAMFER = 0.2
# Mill-Max 838 pin: tip above seat, body bottom above seat, tail below seat
# (measured 10.66 tip to tail end, 4.0 tail below the body)
TIP_ABOVE_SEAT, INS_BOT, TAIL = 7.48, 0.82, 3.18
COLLAR_D = 1.95  # pockets for the pin shoulders under the body
PITCH = 2.0
POWER_TAIL_D = 1.0  # blind holes for the unused column's tails
# Pad-opening centre and the Echo's four screw recesses (5.28 dia):
# 36.08 x 47.06 mm centre to centre, nearest 8.2 mm from the opening.
TOWER_C = np.array([27.65, -17.85])
WIRE_HOLE_D = 1.4  # data-pin slots, along the column (0.6 mm walls between)

WIRE_HOLE_W = 2.0  # ...and across it: room for pin + wire + solder
PEG_X0, PEG_Y0 = -5.55, -6.06  # nearest recess, relative to the opening
PEG_DX, PEG_DY = -36.08, 47.06
PEG_DIA = 5.20
ECHO_PEGS = [
    (TOWER_C[0] + PEG_X0, TOWER_C[1] + PEG_Y0, PEG_DIA),
    (TOWER_C[0] + PEG_X0 + PEG_DX, TOWER_C[1] + PEG_Y0, PEG_DIA),
    (TOWER_C[0] + PEG_X0, TOWER_C[1] + PEG_Y0 + PEG_DY, PEG_DIA),
    (TOWER_C[0] + PEG_X0 + PEG_DX, TOWER_C[1] + PEG_Y0 + PEG_DY, PEG_DIA),
]
PEG_H, PEG_TAPER = 5.8, 0.6
# Base outline, triangle pattern and USB-C board are centred on the peg
# rectangle in y (the screw pattern is taken as the Echo's centre line).
BC_Y = float(np.mean([p[1] for p in ECHO_PEGS]))

# ---------------- USB-C breakout (Adafruit 4090) ----------------
BOARD_W, BOARD_D, PCB_T = 20.32, 13.97, 1.6
BOARD_TOP = -0.75  # face towards the Echo; room for solder left on the pads
R_EDGE = 37.5  # radius of the board's jack edge
BOARD_HOLE_IN, BOARD_HOLE_Y = 2.54, 7.62  # mounting holes from the jack edge
HEADER_IN, HEADER_END_Y = 2.54, 8.89  # header row; end pads (CC2 / GND)
BPEG_CORE, BPEG_RIB_D = 2.3, 2.62  # crush-rib pegs for the 2.5 mm holes
BPEG_RIB_W, BPEG_LEADIN = 0.45, 0.45  # rib width; rib taper over the top
BPEG_RIB_TIP_W = 0.12  # rib width at its outer edge
DOCK_R = 40.0

# ---------------- triangle cut-outs ----------------
GRID_L, GRID_RIB, GRID_RIM = 20.0, 1.6, 2.0  # side, rib width, solid bands
GRID_CORNER_R, GRID_MIN_AREA = 1.0, 8.0

SLED_GROW = 0.075  # sled this much bigger: 0.025 side gap, 0.05 up/down
# ---------------- sled and its slot ----------------
SLED_MARGIN = 1.6  # solid sled material round the tower and the peg
SLED_SWEEP = 25.0  # how far the sled outline is swept out past the rim
SLIDE_FIT = 0.1  # clearance per side cut into the base's slot
TONGUE = 1.0  # 45-degree side tongue that locks the sled vertically
TONGUE_Z = (-5.0, -2.0)  # tongue root, bottom..top
TOWER_TIP_DROP = 0.4  # inset starts this far below the pocket floor
TOWER_TIP_INSET = 0.05  # upper tower slimmer per side (thin walls print fat)
SNAP_R, SNAP_P = 0.6, 0.15  # snap ribs: radius, protrusion past the face
SNAP_CLEAR = 0.05  # matching dimples in the base are this much bigger
SNAP_FROM_RIM = 1.5  # rib centre this far in from the rim
SNAP_Z = (-1.7, -0.25)  # above the tongue groove, under the top surface

# ---------------- wire route ----------------
WIRE_W = 2.8  # channel width
CLEAT_D, CLEAT_U = 2.2, 3.0  # strain-relief post: dia, offset past the holes
CLEAT_GAP = 2.0  # channel width around the post
CLEAT_LIP_D, CLEAT_LIP_H = 3.4, 0.6  # flange on the post's free end
FLARE_R = 1.9  # rounded pocket where the channel crosses the seam
SLED_WIRE_DEPTH, SLED_FLARE_DEPTH = 2.5, 2.9
DOCK_WIRE_DEPTH, DOCK_FLARE_DEPTH = 2.5, 2.9
LIP_T, LIP_OPEN = 0.6, 1.0  # base channel lips leave a 1.0 mm slot
BEND_R = 2.0  # rounds the inside corner of the channel bend
EPS = 0.01  # thin slice used to build hulls and overlaps
EXIT_SEARCH = 30.0  # length of the ray used to find the sled's inner end
HOLE_BAND = 0.4  # extra width of the channel under the wire slots

SLACK_RUN = 4.0  # base channel runs straight along the slide this far


def board_cavity_cuts() -> list[trimesh.Trimesh]:
    """Recess, under-board cavity and plug slot for the USB-C breakout.

    The board sits component-side down, so its +x runs along the base's +y.
    Header pads (8 x 1.0 mm holes, 2.54 in from the inner edge): CC2 -8.89,
    SBU1 -6.35, D+ -3.81, D- -1.27, CC1 +1.27, SBU2 +3.81, VBUS +6.35,
    GND +8.89. The two end pads would sit half on the side ledges, so the
    ledge is cleared round them.

    Returns:
        The meshes to cut from the base.

    """
    v0, v1 = R_EDGE - BOARD_D, R_EDGE
    recess = ext(
        box(v0 - 0.1, BC_Y - BOARD_W / 2 - 0.1, v1 + 0.1, BC_Y + BOARD_W / 2 + 0.1),
        BOARD_TOP - PCB_T - 0.05,
        1,
    )
    cavity = box(v0 + 0.8, BC_Y - 9.3, v1 + 0.1, BC_Y + 9.3)
    for s in (-1, 1):
        cavity = cavity.difference(
            Point(R_EDGE - BOARD_HOLE_IN, BC_Y + s * BOARD_HOLE_Y).buffer(
                2.1,
                resolution=32,
            ),
        )
    for s in (-1, 1):
        cavity = cavity.union(
            Point(v0 + HEADER_IN, BC_Y + s * HEADER_END_Y).buffer(1.25, resolution=32),
        )
    plug_slot = ext(
        box(v1 - 0.5, BC_Y - 6.6, DOCK_R + 2, BC_Y + 6.6),
        -DOCK_T - 1,
        1,
    )
    return [recess, ext(cavity, -DOCK_T - 1, BOARD_TOP - PCB_T + EPS), plug_slot]


def board_peg(x: float, y: float, z0: float, z1: float) -> trimesh.Trimesh:
    """Crush-rib peg for one of the breakout's plated 2.5 mm mounting holes.

    A 2.3 mm core with three ribs out to 2.62 mm (about 0.06 mm interference
    per rib). The ribs taper to the core over the top BPEG_LEADIN so the
    board starts on easily; the core top has a small chamfer.

    Returns:
        The peg mesh.

    """
    c = 0.2
    centre = np.array([x, y])
    parts = [
        ext(Point(x, y).buffer(BPEG_CORE / 2, resolution=48), z0, z1 - c),
        hull_slices(
            [
                ext(
                    Point(x, y).buffer(BPEG_CORE / 2, resolution=48),
                    z1 - c - EPS,
                    z1 - c,
                ),
                ext(Point(x, y).buffer(BPEG_CORE / 2 - c, resolution=48), z1 - EPS, z1),
            ],
        ),
    ]
    r0, r1 = BPEG_CORE / 2 - 0.15, BPEG_RIB_D / 2
    w0, w1 = BPEG_RIB_W / 2, BPEG_RIB_TIP_W
    r_tip = BPEG_CORE / 2 - c
    for k in range(3):
        t = np.radians(90 + 120 * k)
        u = np.array([np.cos(t), np.sin(t)])
        v = np.array([-u[1], u[0]])
        prof = Polygon(
            [
                tuple(centre + u * r0 - v * w0),
                tuple(centre + u * r1 - v * w1),
                tuple(centre + u * r1 + v * w1),
                tuple(centre + u * r0 + v * w0),
            ],
        )
        tip = Polygon(
            [
                tuple(centre + u * r0 - v * w0),
                tuple(centre + u * r_tip - v * 0.05),
                tuple(centre + u * r_tip + v * 0.05),
                tuple(centre + u * r0 + v * w0),
            ],
        )
        parts += [
            ext(prof, z0, z1 - BPEG_LEADIN),
            hull_slices(
                [
                    ext(prof, z1 - BPEG_LEADIN - EPS, z1 - BPEG_LEADIN),
                    ext(tip, z1 - EPS, z1),
                ],
            ),
        ]
    return union(*parts)


def build(out: str) -> None:
    """Generate the base and sled STLs into the directory `out`."""
    out_dir = Path(out)
    out_dir.mkdir(exist_ok=True, parents=True)
    d, outline = sled_frame()
    base = make_base(outline)
    printable = base.copy()
    printable.apply_translation([0, 0, DOCK_T])
    printable.export(out_dir / "echo-dot-gen3-dock-base.stl")
    LOG.info(
        "base: watertight %s, %.1f cm3, slide direction %.1f deg",
        base.is_watertight,
        base.volume / 1000,
        np.degrees(np.arctan2(d[1], d[0])),
    )
    for comp in INSERT_COMPS:
        sled, _seat, ledge, top = make_sled(comp, outline)
        name = (
            "echo-dot-gen3-dock-sled.stl"
            if len(INSERT_COMPS) == 1
            else f"echo-dot-gen3-dock-sled-{comp:.2f}mm.stl"
        )
        printable = sled.copy()
        printable.apply_translation([0, 0, DOCK_T])
        printable.export(out_dir / name)
        LOG.info(
            "%s: compression %.2f, body %.2f..%.2f, top %.2f, watertight %s, "
            "%.2f cm3, overlap with base %.3f",
            name,
            comp,
            ledge,
            ledge + INS_H,
            top,
            sled.is_watertight,
            sled.volume / 1000,
            intersection(sled, base).volume,
        )


def cyl(cx: float, cy: float, d: float, z0: float, z1: float) -> trimesh.Trimesh:
    """Vertical cylinder of diameter d between two heights.

    Returns:
        The cylinder mesh.

    """
    return ext(Point(cx, cy).buffer(d / 2, resolution=48), z0, z1)


def difference(a: trimesh.Trimesh, *cuts: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean difference: a minus all cuts.

    Returns:
        The remaining mesh.

    """
    return trimesh.boolean.difference([a, *cuts], engine="manifold")


def ext(poly: Polygon, z0: float, z1: float) -> trimesh.Trimesh:
    """Extrude a 2D polygon between two heights.

    Returns:
        The extruded mesh.

    """
    mesh = trimesh.creation.extrude_polygon(poly, z1 - z0)
    mesh.apply_translation([0, 0, z0])
    return mesh


def hull_slices(slices: list[trimesh.Trimesh]) -> trimesh.Trimesh:
    """Convex hull of several thin slices (for tapers and chamfers).

    Returns:
        The hull mesh.

    """
    return trimesh.convex.convex_hull(np.vstack([m.vertices for m in slices]))


def intersection(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean intersection.

    Returns:
        The overlapping mesh.

    """
    return trimesh.boolean.intersection([a, b], engine="manifold")


def isogrid(disk: Polygon) -> Polygon:
    """Cut triangular windows through the base.

    The centre six triangles merge into a hexagonal opening. Solid bands are
    left round the rim, the pegs, the sled slot, the wire channel and the
    USB-C board. The Echo rests on the ribs; nothing bridges.

    Returns:
        The disk with the windows cut out.

    """
    v0 = R_EDGE - BOARD_D
    keep = unary_union(
        [
            Point(0, BC_Y)
            .buffer(DOCK_R, resolution=128)
            .exterior.buffer(GRID_RIM, resolution=16),
            sled_frame()[1].buffer(SLIDE_FIT + TONGUE + GRID_RIM, resolution=16),
            wire_route()["dock"].buffer(GRID_RIM, resolution=16),
            box(
                v0 - 0.1,
                BC_Y - BOARD_W / 2 - 0.1,
                DOCK_R + 1,
                BC_Y + BOARD_W / 2 + 0.1,
            ).buffer(GRID_RIM, resolution=16),
            *[
                Point(x, y).buffer(d / 2 + GRID_RIM, resolution=48)
                for x, y, d in ECHO_PEGS
            ],
        ],
    )
    a1 = np.array([GRID_L, 0.0])
    a2 = np.array([GRID_L / 2, GRID_L * np.sqrt(3) / 2])
    hexagon = Polygon(
        [
            (GRID_L * np.cos(t), BC_Y + GRID_L * np.sin(t))
            for t in np.arange(6) * np.pi / 3
        ],
    )
    centre = hexagon.buffer(-GRID_RIB / 2, join_style=2)
    centre = centre.buffer(-GRID_CORNER_R).buffer(GRID_CORNER_R, resolution=16)
    holes = [centre]
    span = range(-8, 9)
    for i in span:
        for j in span:
            p0 = i * a1 + j * a2 + np.array([0.0, BC_Y])
            for tri in ([p0, p0 + a1, p0 + a2], [p0 + a1, p0 + a1 + a2, p0 + a2]):
                if Polygon(tri).centroid.within(hexagon):
                    continue  # part of the centre opening
                window = Polygon(tri).buffer(-GRID_RIB / 2, join_style=2)
                if window.is_empty:
                    continue
                window = window.buffer(-GRID_CORNER_R).buffer(
                    GRID_CORNER_R,
                    resolution=16,
                )
                cut = window.intersection(disk).difference(keep)
                pieces = [
                    piece.buffer(-0.5).buffer(0.5)
                    for piece in getattr(cut, "geoms", [cut])
                    if not piece.is_empty and piece.geom_type == "Polygon"
                ]
                holes.extend(p for p in pieces if p.area >= GRID_MIN_AREA)
    out = disk.difference(unary_union(holes))
    LOG.info(
        "isogrid: %d windows, area %.0f -> %.0f mm2",
        len(holes),
        disk.area,
        out.area,
    )
    return out


def make_base(outline: Polygon) -> trimesh.Trimesh:
    """Build the base: cut-outs, three pegs, sled slot, channel, board seat.

    Returns:
        The base mesh.

    """
    base = ext(isogrid(Point(0, BC_Y).buffer(DOCK_R, resolution=128)), -DOCK_T, 0)
    base = union(base, *starmap(peg, ECHO_PEGS[1:]))
    cuts = [tongued(outline, SLIDE_FIT, -DOCK_T - 1, 1)]  # slot, open at the rim
    cuts += [  # dimples the sled's snap ribs click into
        cyl(c[0], c[1], 2 * (SNAP_R + SNAP_CLEAR), SNAP_Z[0] - 0.1, 1)
        for c in snap_points()
    ]
    route = wire_route()
    # T-slot channel: full width above a pair of lips, only a 1.0 mm slot on
    # the underside. Prints without support (the void only widens going up).
    cuts += [
        ext(route["dock"], -DOCK_T + LIP_T, -DOCK_T + DOCK_WIRE_DEPTH),
        ext(route["dock_slot"], -DOCK_T - 1, -DOCK_T + LIP_T + EPS),
        ext(route["flare"], -DOCK_T - 1, -DOCK_T + DOCK_FLARE_DEPTH),
        *board_cavity_cuts(),
    ]
    base = difference(base, *cuts)
    pegs = [
        board_peg(
            R_EDGE - BOARD_HOLE_IN,
            BC_Y + s * BOARD_HOLE_Y,
            BOARD_TOP - PCB_T - 0.1,
            BOARD_TOP - 0.1,
        )
        for s in (-1, 1)
    ]
    return union(base, *pegs)


def make_sled(
    comp: float,
    outline: Polygon,
) -> tuple[trimesh.Trimesh, float, float, float]:
    """Sled: tower and the nearest peg on a block that slides in from the rim.

    Returns:
        The sled, the pin seat height, the pocket floor and the tower top.

    """
    tx, ty = TOWER_C
    seat = PAD_DEPTH + comp - TIP_ABOVE_SEAT
    ledge = seat + INS_BOT
    top = ledge + INS_POCKET_D
    disk = Point(0, BC_Y).buffer(DOCK_R, resolution=128)
    body = tongued(outline.intersection(disk), SLED_GROW)
    body = intersection(body, ext(disk, -DOCK_T - 1, 1))  # trim at the rim
    parts = [body, *tower_parts(top, ledge), peg(*ECHO_PEGS[0])]
    parts.extend(
        cyl(c[0], c[1], 2 * SNAP_R, SNAP_Z[0], SNAP_Z[1]) for c in snap_points()
    )
    sled = union(*parts)

    cuts = [ext(rrect(tx, ty, INS_PX, INS_PY, 0.2), ledge, top + 1)]  # body pocket
    for j in (-1, 0, 1):
        y = ty + j * PITCH
        cuts += [
            cyl(tx - PITCH / 2, y, COLLAR_D, seat - 0.05, ledge + EPS),
            cyl(tx + PITCH / 2, y, COLLAR_D, seat - 0.05, ledge + EPS),
            cyl(tx + PITCH / 2, y, POWER_TAIL_D, seat - TAIL - 0.5, seat),
            ext(  # data-pin slot, right through for the wire
                rrect(
                    tx - PITCH / 2,
                    y,
                    WIRE_HOLE_W,
                    WIRE_HOLE_D,
                    WIRE_HOLE_D / 2 - EPS,
                ),
                -DOCK_T - 1,
                seat,
            ),
        ]
    route = wire_route()
    cuts += [
        ext(  # channel round the post...
            route["sled"].difference(route["cleat"]),
            -DOCK_T + CLEAT_LIP_H,
            -DOCK_T + SLED_WIRE_DEPTH,
        ),
        ext(  # ...leaving a flange on its free end
            route["sled"].difference(route["cleat_lip"]),
            -DOCK_T - 1,
            -DOCK_T + CLEAT_LIP_H + EPS,
        ),
        ext(route["flare"], -DOCK_T - 1, -DOCK_T + SLED_FLARE_DEPTH),
    ]
    return difference(sled, *cuts), seat, ledge, top


def peg(px: float, py: float, dia: float) -> trimesh.Trimesh:
    """Locating peg for an Echo screw recess, with a tapered tip.

    Returns:
        The peg mesh.

    """
    top_ring = ext(
        Point(px, py).buffer(dia / 2, resolution=64),
        PEG_H - PEG_TAPER - EPS,
        PEG_H - PEG_TAPER,
    )
    tip = ext(
        Point(px, py).buffer(dia / 2 - 0.3, resolution=64),
        PEG_H - EPS,
        PEG_H,
    )
    return union(
        cyl(px, py, dia, -EPS, PEG_H - PEG_TAPER),
        hull_slices([top_ring, tip]),
    )


def rrect(cx: float, cy: float, w: float, h: float, r: float = 0.0) -> Polygon:
    """Make a rounded rectangle centred on (cx, cy).

    Returns:
        The rectangle polygon.

    """
    rect = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return rect.buffer(-r).buffer(r, resolution=16) if r > 0 else rect


def sled_frame() -> tuple[np.ndarray, Polygon]:
    """Return the slide direction (unit, outward) and the sled outline.

    The outline is convex and already swept out past the base's rim.

    Returns:
        The unit slide direction and the swept sled outline.

    """
    tx, ty = TOWER_C
    px, py, pd = ECHO_PEGS[0]  # the peg next to the tower rides on the sled
    mid = np.array([(tx + px) / 2, (ty + py) / 2])
    d = mid / np.linalg.norm(mid)
    core = unary_union(
        [
            rrect(
                tx,
                ty,
                DOCK_TOWER_X + 2 * SLED_MARGIN,
                DOCK_TOWER_Y + 2 * SLED_MARGIN,
                SLED_MARGIN,
            ),
            Point(px, py).buffer(pd / 2 + SLED_MARGIN, resolution=48),
        ],
    )
    far = affinity.translate(core, *(d * SLED_SWEEP))
    return d, unary_union([core, far]).convex_hull


def snap_points() -> list[np.ndarray]:
    """Snap-rib centres (x, y) on both long sides of the sled, near the rim.

    Returns:
        One rib centre per side.

    """
    d, outline = sled_frame()
    n = np.array([-d[1], d[0]])
    tower = np.array(TOWER_C)
    v = (np.array(outline.exterior.coords) - tower) @ n
    centre = np.array([0.0, BC_Y])
    out = []
    for vs, sgn in ((v.max(), 1), (v.min(), -1)):
        # furthest point along the side line v = vs still inside the rim
        b0 = tower + vs * n - centre
        bq = 2 * (b0 @ d)
        cq = b0 @ b0 - DOCK_R**2
        u_rim = (-bq + np.sqrt(bq * bq - 4 * cq)) / 2
        vc = vs + sgn * (SLED_GROW + SNAP_P - SNAP_R)
        out.append(tower + (u_rim - SNAP_FROM_RIM) * d + vc * n)
    return out


def tongued(
    outline: Polygon,
    grow: float,
    z0: float = -DOCK_T,
    z1: float = 0.0,
) -> trimesh.Trimesh:
    """Prism of `outline` grown by `grow`, plus a 45-degree side tongue.

    Returns:
        The prism-and-tongue mesh.

    """
    a, b = TONGUE_Z
    t = TONGUE
    body = ext(outline.buffer(grow, join_style=2), z0, z1)
    root = outline.buffer(grow, join_style=2)
    tip = outline.buffer(grow + t, join_style=2)
    slices = [
        ext(root, a - grow - EPS, a - grow),
        ext(root, b + grow, b + grow + EPS),
        ext(tip, a + t - grow - EPS, a + t - grow),
        ext(tip, b - t + grow, b - t + grow + EPS),
    ]
    return union(body, hull_slices(slices))


def tower_parts(top: float, ledge: float) -> list[trimesh.Trimesh]:
    """Tower: full size at the bottom, slightly slimmer round the pocket.

    The thin single-line walls round the pocket print slightly fat and left
    a bump that rubbed in the Echo's opening; the full-size lower part still
    does the locating. A 45-degree step joins the two so nothing catches.

    Returns:
        The tower pieces, to be unioned with the sled.

    """
    tx, ty = TOWER_C
    k = TOWER_TIP_INSET
    c = TOWER_CHAMFER
    zs = ledge - TOWER_TIP_DROP

    def full(z0: float, z1: float) -> trimesh.Trimesh:
        return ext(rrect(tx, ty, DOCK_TOWER_X, DOCK_TOWER_Y, 0.5), z0, z1)

    def slim(z0: float, z1: float, extra: float = 0.0) -> trimesh.Trimesh:
        e = k + extra
        shape = rrect(tx, ty, DOCK_TOWER_X - 2 * e, DOCK_TOWER_Y - 2 * e, 0.5 - e)
        return ext(shape, z0, z1)

    return [
        full(-EPS, zs),
        hull_slices([full(zs - EPS, zs), slim(zs + k, zs + k + EPS)]),
        slim(zs + k, top - c),
        hull_slices([slim(top - c - EPS, top - c), slim(top - EPS, top, c)]),
    ]


def union(*meshes: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean union.

    Returns:
        The combined mesh.

    """
    return trimesh.boolean.union(list(meshes), engine="manifold")


def wire_route() -> dict:
    """Underside wire path.

    The wires leave the sled through its inner end, straight along the slide
    line, so sliding the sled out pulls them along their own channel instead
    of across the seam.

    Returns:
        The sled and base channel outlines, the post and its flange, the seam
        pocket, the exit point and the slide direction, keyed by name.

    """
    tx, ty = TOWER_C
    d, outline = sled_frame()
    hole_mid = np.array([tx - PITCH / 2, ty])  # middle data slot
    ray = LineString([hole_mid, hole_mid - d * EXIT_SEARCH])
    exit_pt = np.array(ray.intersection(outline.exterior).coords[0])
    cleat = hole_mid + d * CLEAT_U  # the wires wrap round this post
    holes = LineString(
        [(tx - PITCH / 2, ty - PITCH), (tx - PITCH / 2, ty + PITCH)],
    ).buffer(WIRE_HOLE_D / 2 + HOLE_BAND)
    sled = unary_union(
        [
            LineString([cleat, exit_pt - d * 1.0]).buffer(WIRE_W / 2, cap_style=2),
            Point(*cleat).buffer(CLEAT_D / 2 + CLEAT_GAP, resolution=48),
            holes,
        ],
    )
    bend = exit_pt - d * SLACK_RUN
    cavity_pt = (R_EDGE - BOARD_D + 2.0, BC_Y - 8.0)  # in the board cavity
    path = LineString([exit_pt + d * 0.5, bend, cavity_pt])
    dock = (
        path.buffer(WIRE_W / 2, join_style=1)
        .buffer(BEND_R, join_style=1)
        .buffer(-BEND_R, join_style=1)
    )
    dock_slot = (
        path.buffer(LIP_OPEN / 2, join_style=1)
        .buffer(BEND_R, join_style=1)
        .buffer(-BEND_R, join_style=1)
    )
    return {
        "cleat": Point(*cleat).buffer(CLEAT_D / 2, resolution=32),
        "cleat_lip": Point(*cleat).buffer(CLEAT_LIP_D / 2, resolution=48),
        "d": d,
        "dock": dock,
        "dock_slot": dock_slot,
        "exit": exit_pt,
        "flare": Point(*exit_pt).buffer(FLARE_R, resolution=32),
        "sled": sled,
    }


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    build(sys.argv[1] if len(sys.argv) > 1 else "out")
