#!/usr/bin/env python3
# Copyright (c) 2026 Bryce Boe
"""Wiring diagrams for the Echo Dot (3rd gen) programming dock.

Draws one diagram per USB-C board, from the same geometry as the STLs:
  echo-dot-gen3-dock-wiring[-adafruit|-diann].png

Run:   python3 make_wiring_diagrams.py [out_dir]  (default: images)
Needs: what make_echo_dot_gen3_dock.py needs, plus matplotlib.
Licensed CC BY-NC-SA.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from matplotlib import patheffects
from matplotlib.figure import Figure
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import LineString, Point, box

from make_echo_dot_gen3_dock import (
    BC_Y,
    BOARDS,
    CLEAT_D,
    CLEAT_LIP_D,
    DOCK_R,
    ECHO_PEGS,
    EPS,
    INS_PX,
    INS_PY,
    PITCH,
    TOWER_C,
    WIRE_HOLE_D,
    WIRE_HOLE_W,
    Board,
    isogrid,
    rrect,
    sled_frame,
    wire_route,
)

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from shapely.geometry.base import BaseGeometry

MINUS = "\u2212"
PAD_PITCH = 2.54
PAD_R = 1.0
# Data wires, from the slot nearest the sled's peg: pad name and color.
WIRES = [("GND", "#222222"), ("D-", "#ffffff"), ("D+", "#1a9e3a")]
WIRE_SPACING = 0.45
BASE_COLOR, SLED_COLOR = "#d7ddf0", "#e9b6a2"
BOARD_COLOR, PAD_COLOR, DATA_PAD_COLOR = "#c9d6e6", "#cccccc", "#d9a21b"
TITLE = (
    "Looking DOWN on the dock from above (Echo removed), USB-C jack pointing"
    " right.\nWires run on the underside (seen through the base): out of the"
    " tower slots, once round the post,\nout the sled's inner end, along the"
    " channel into the board cavity, up to the pads."
)


def cleat_loop(i: int, pin: np.ndarray, exit_pt: np.ndarray) -> np.ndarray:
    """Points of one wire's turn round the post, from its pin to the exit.

    Returns:
        The (x, y) points.

    """
    cleat = np.array([TOWER_C[0] - PITCH / 2, TOWER_C[1]]) + wire_route()["d"] * 3.0
    r = CLEAT_D / 2 + 0.35 + 0.3 * i
    a0 = np.arctan2(*(pin - cleat)[::-1])
    a1 = np.arctan2(*(exit_pt - cleat)[::-1])
    while a1 < a0 + np.pi:
        a1 += 2 * np.pi
    a = np.linspace(a0, a1, 90)
    return cleat + r * np.column_stack([np.cos(a), np.sin(a)])


def draw(board: Board, out: Path) -> None:
    """Draw one board's wiring diagram to `out`."""
    fig = Figure(dpi=100, figsize=(12.04, 9.03))
    ax = fig.add_axes((0.23, 0.02, 0.54, 0.9))
    ax.set_aspect("equal")
    ax.set_xlim(2, 42)
    ax.set_ylim(-37, 13)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.text(0.5, 0.995, TITLE, fontsize=11, ha="center", va="top")
    draw_dock(ax, board)
    pad_ys = draw_pads(ax, board)
    tx, ty = TOWER_C
    for i, (name, color) in enumerate(WIRES):
        y = ty + (i - 1) * PITCH
        slot = rrect(tx - PITCH / 2, y, WIRE_HOLE_W, WIRE_HOLE_D, WIRE_HOLE_D / 2 - EPS)
        ax.add_patch(patch(slot, edgecolor="#555555", facecolor="white", lw=0.6))
        ax.add_patch(Circle((tx + PITCH / 2, y), 0.4, color="#999999"))
        label = name.replace("-", MINUS)
        ax.text(tx - 2.5, y, label, fontsize=10, ha="right", va="center", weight="bold")
        xy = wire_path(i, board, pad_ys[name])
        stroke = patheffects.withStroke(foreground="#333333", linewidth=3.4)
        ax.plot(*xy.T, color=color, lw=2.2, path_effects=[stroke])
        ax.add_patch(
            Circle(xy[0], 0.45, edgecolor="#333333", facecolor=color, zorder=5),
        )
    fig.savefig(out)


def draw_dock(ax: Axes, board: Board) -> None:
    """Draw the base, sled, board and the hidden underside channels."""
    v0, v1 = board.edge - board.depth, board.edge
    disk = Point(0, BC_Y).buffer(DOCK_R, resolution=128)
    base = isogrid(disk, board).difference(
        box(v1 - 0.5, BC_Y - 6.6, DOCK_R + 2, BC_Y + 6.6),  # plug slot
    )
    ax.add_patch(patch(base, edgecolor="#8a90a8", facecolor=BASE_COLOR, lw=0.6))
    sled = sled_frame()[1].intersection(disk)
    ax.add_patch(patch(sled, edgecolor="#8a7068", facecolor=SLED_COLOR, lw=0.6))
    pcb = box(v0, BC_Y - board.width / 2, v1, BC_Y + board.width / 2)
    recess = pcb.buffer(board.recess_clear, join_style="mitre")
    ax.add_patch(patch(recess, edgecolor="#aaaaaa", fill=False, lw=0.8))
    ax.add_patch(patch(pcb, edgecolor="#999999", facecolor=BOARD_COLOR, lw=0.8))
    ax.text(v1 + 1.3, BC_Y + 1.5, "USB-C\njack", fontsize=9, va="center")
    route = wire_route(board)
    for geom in (route["sled"], route["dock"], route["flare"]):
        ax.add_patch(
            patch(geom, edgecolor="#777777", fill=False, linestyle="--", lw=0.8),
        )
    px, py, _ = ECHO_PEGS[0]
    ax.text(px - 4, py - 4, "sled's\npeg", fontsize=8, ha="center", va="center")
    tx, ty = TOWER_C
    ax.add_patch(patch(rrect(tx, ty, INS_PX, INS_PY), fill=False, lw=1.0))
    cleat = np.array([tx - PITCH / 2, ty]) + route["d"] * 3.0
    ax.add_patch(Circle(cleat, CLEAT_LIP_D / 2, fill=False, lw=1.0))
    ax.add_patch(Circle(cleat, CLEAT_D / 2, facecolor="#a0522d", zorder=4))


def draw_pads(ax: Axes, board: Board) -> dict[str, float]:
    """Draw the board's header pads, data pads highlighted.

    Returns:
        Each pad's y, keyed by name.

    """
    pad_x = board.edge - board.depth + board.header_in
    pad_ys = {
        name: BC_Y - board.header_end_y + k * PAD_PITCH
        for k, name in enumerate(board.pads)
    }
    data = {name for name, _ in WIRES}
    for name, y in pad_ys.items():
        color = DATA_PAD_COLOR if name in data else PAD_COLOR
        ax.add_patch(Circle((pad_x, y), PAD_R, edgecolor="#333333", facecolor=color))
        weight = "bold" if name in data else "normal"
        label = name.replace("-", MINUS)
        ax.text(pad_x + 1.6, y, label, fontsize=9, va="center", weight=weight)
    return pad_ys


def patch(geom: BaseGeometry, **kwargs: object) -> PathPatch:
    """Turn a shapely (multi)polygon, holes included, into one patch.

    Returns:
        The patch.

    """
    verts, codes = [], []
    for poly in getattr(geom, "geoms", [geom]):
        if poly.is_empty or poly.geom_type != "Polygon":
            continue
        for ring in [poly.exterior, *poly.interiors]:
            xy = np.asarray(ring.coords)
            verts += [*xy, xy[0]]
            codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(xy) - 1)
            codes += [MplPath.CLOSEPOLY]
    return PathPatch(MplPath(verts, codes), **kwargs)


def wire_path(i: int, board: Board, pad_y: float) -> np.ndarray:
    """Points of one wire, from its tower slot to its board pad.

    Returns:
        The (x, y) points.

    """
    route = wire_route(board)
    d, exit_pt = route["d"], route["exit"]
    pin = np.array([TOWER_C[0] - PITCH / 2, TOWER_C[1] + (i - 1) * PITCH])
    # One trunk from the sled's inner end to the board cavity; each wire
    # runs parallel to it, GND outermost so no wires cross at the pads.
    pad_x = board.edge - board.depth + board.header_in
    run_x = pad_x - 1.6
    trunk = LineString(
        [exit_pt, exit_pt - d * 4.0, (run_x, BC_Y - 8.0), (run_x, BC_Y + 99)],
    )
    side = trunk.offset_curve((1 - i) * WIRE_SPACING, join_style="mitre")
    xy = np.asarray(side.coords)
    xy = xy[xy[:, 1] < pad_y]
    up = np.array([[xy[-1][0], pad_y], [pad_x, pad_y]])
    return np.vstack([pin, cleat_loop(i, pin, exit_pt), xy, up])


if __name__ == "__main__":
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "images")
    out_dir.mkdir(exist_ok=True, parents=True)
    for board in BOARDS:
        draw(board, out_dir / f"echo-dot-gen3-dock-wiring{board.suffix}.png")
