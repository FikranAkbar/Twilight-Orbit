#!/usr/bin/env python3
"""extract_v2.py — slice the 6 hand-drawn v2 sheets in art/twilight_v2/raw/ into clean RGBA PNGs.

Run with a Python that has Pillow + NumPy:
  /Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 \
      ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_v2.py

Outputs (staged, then copied to assets/ by hand):
  art/twilight_v2/sprites/*.png   art/twilight_v2/tiles/*.png
  art/twilight_v2/ui/*.png        art/twilight_v2/vfx/*.png
  art/twilight_v2/manifest.json   art/twilight_v2/preview_cutouts.png (QA contact sheet)

Cutout rules (proposal rombak_total_v2 §3.1):
  * white sheets: exterior border flood-fill (near-white, 4-connected) -> alpha 0; interior whites
    (skeleton bones, eyes, mushroom spots, flower petals) stay opaque; 1-2 px anti-fringe pass
    un-blends light edge pixels toward the ink colour so there is no white halo.
  * orbit_blade: extra flood seed at the hub centre so the centre hole is transparent.
  * landmark_shrine (active): cyan glow pixels near the crystal become translucent cyan.
  * black VFX sheet: RGB kept, near-black noise zeroed, alpha 255 (BLEND_MODE_ADD kills black).
  * tile_floor: 768x768, rolled by half + blurred band over the centre cross -> 4-way seamless.
  * tile_wall: cliff block cut out, 256x144, rolled horizontally + blurred band -> horizontal seamless.
  * player_run (Flow 4-frame sheet, raw/player_run_4f_flow.jpg): exterior border flood-fill + enclosed
    near-white holes >= 500 px (the white gap between the arm and the staff) cleared too; the 4 frames
    are packed into one strip (4 x 220x260) with a shared scale (widest frame fits), all feet on the
    same bottom row and the hood centre anchored on the same x so the cycle does not jitter.
"""
import json
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
OUT = HERE
INK = np.array([0x25, 0x1D, 0x2B], dtype=np.float32)
FLOOR_SIZE = 1024


# ----------------------------------------------------------------------------- helpers
def bands(v, thr, min_gap=6, min_len=8):
    out = []
    start = None
    for i, x in enumerate(v):
        if x > thr and start is None:
            start = i
        elif x <= thr and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(v) - 1))
    merged = []
    for b in out:
        if merged and b[0] - merged[-1][1] <= min_gap:
            merged[-1] = (merged[-1][0], b[1])
        else:
            merged.append(b)
    return [b for b in merged if b[1] - b[0] >= min_len]


def find_cells(fg, rows, cols):
    """Split a foreground mask into rows x cols cells using projection gaps."""
    rb = bands(fg.sum(axis=1), 2)
    if len(rb) != rows:
        raise SystemExit("expected %d row bands, got %s" % (rows, rb))
    cells = []
    for (y0, y1) in rb:
        cb = bands(fg[y0:y1 + 1].sum(axis=0), 1)
        if len(cb) != cols:
            raise SystemExit("row %d..%d expected %d col bands, got %s" % (y0, y1, cols, cb))
        cells.append([(x0, y0, x1, y1) for (x0, x1) in cb])
    return cells


def flood_exterior(near_white, seeds=()):
    h, w = near_white.shape
    ext = np.zeros((h, w), dtype=bool)
    dq = deque()

    def push(y, x):
        if 0 <= y < h and 0 <= x < w and near_white[y, x] and not ext[y, x]:
            ext[y, x] = True
            dq.append((y, x))

    for x in range(w):
        push(0, x)
        push(h - 1, x)
    for y in range(h):
        push(y, 0)
        push(y, w - 1)
    for (y, x) in seeds:
        push(y, x)
    while dq:
        y, x = dq.popleft()
        push(y - 1, x)
        push(y + 1, x)
        push(y, x - 1)
        push(y, x + 1)
    return ext


def enclosed_blobs(mask, min_area):
    """4-connected components of `mask` with area >= min_area, returned as a bool mask."""
    h, w = mask.shape
    out = np.zeros((h, w), dtype=bool)
    seen = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                dq = deque([(y, x)])
                seen[y, x] = True
                pts = []
                while dq:
                    cy, cx = dq.popleft()
                    pts.append((cy, cx))
                    for (ny, nx) in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((ny, nx))
                if len(pts) >= min_area:
                    for (py, px) in pts:
                        out[py, px] = True
    return out


def cutout_white(rgb, extra_seeds=(), glow_cyan=False, hole_min_area=0.0):
    """rgb uint8 HxWx3 -> float32 HxWx4 RGBA with exterior white removed.

    hole_min_area > 0: also clear enclosed near-white blobs of at least that many pixels
    (background seen through a gap: arm + staff, hand on hip, ...), anti-fringe runs on them too.
    """
    a = rgb.astype(np.float32)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    luma = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
    sat = mx - mn
    near_white = (mn > 236.0) & (sat < 26.0)
    if glow_cyan:
        # the active shrine has a soft cyan aura painted on white: let the flood eat the aura
        # too (light + cyan-ish), it stops at the crystal's closed ink outline; the in-game
        # additive glow_cyan halo supplies the aura instead.
        near_white |= (luma > 168.0) & (sat < 95.0) & (a[:, :, 2] >= a[:, :, 0] - 6.0)
    ext = flood_exterior(near_white, extra_seeds)
    if hole_min_area > 0.0:
        enclosed = near_white & ~ext & (a[:, :, 0] + a[:, :, 1] + a[:, :, 2] > 660.0)
        ext |= enclosed_blobs(enclosed, hole_min_area)
    alpha = np.where(ext, 0.0, 255.0).astype(np.float32)

    # anti-fringe: opaque pixels touching transparency that are light + low saturation
    opaque = alpha > 0.0
    trans = ~opaque
    adj = np.zeros_like(opaque)
    adj[1:, :] |= trans[:-1, :]
    adj[:-1, :] |= trans[1:, :]
    adj[:, 1:] |= trans[:, :-1]
    adj[:, :-1] |= trans[:, 1:]
    ring = opaque & adj
    fringe = ring & (luma > 140.0) & (sat < 70.0)
    cov = np.clip((255.0 - luma) / (255.0 - 70.0), 0.0, 1.0)
    # un-blend the white matte: c = (c - (1-cov)*255) / cov, clamped
    for c in range(3):
        un = (a[:, :, c] - (1.0 - cov) * 255.0) / np.maximum(cov, 0.08)
        a[:, :, c] = np.where(fringe, np.clip(un, 0.0, 255.0), a[:, :, c])
    alpha = np.where(fringe, cov * 255.0, alpha)
    out = np.dstack([a, alpha])
    return out


def trim(rgba, thr=8.0):
    m = rgba[:, :, 3] > thr
    if not m.any():
        raise SystemExit("empty sprite")
    ys = np.where(m.any(axis=1))[0]
    xs = np.where(m.any(axis=0))[0]
    return rgba[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def resize_rgba(rgba, w, h):
    """Lanczos resize in premultiplied alpha so edges do not pick up dark/white fringes."""
    a = np.clip(rgba, 0, 255).astype(np.float32)
    al = a[:, :, 3:4] / 255.0
    pm = np.concatenate([a[:, :, :3] * al, a[:, :, 3:4]], axis=2)
    img = Image.fromarray(np.clip(pm, 0, 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
    out = np.asarray(img).astype(np.float32)
    oa = out[:, :, 3:4] / 255.0
    rgb = np.where(oa > 0.004, out[:, :, :3] / np.maximum(oa, 0.004), 0.0)
    return np.concatenate([np.clip(rgb, 0, 255), out[:, :, 3:4]], axis=2)


def compose(frames, cw, ch, frames_n, align="bottom", margin=2.0):
    """frames: list of trimmed RGBA arrays. One shared scale, pasted into a horizontal strip."""
    uw = max(f.shape[1] for f in frames)
    uh = max(f.shape[0] for f in frames)
    sc = min((cw - 2 * margin) / uw, (ch - 2 * margin) / uh)
    sheet = np.zeros((ch, cw * frames_n, 4), dtype=np.float32)
    for i, f in enumerate(frames):
        nw = max(1, int(round(f.shape[1] * sc)))
        nh = max(1, int(round(f.shape[0] * sc)))
        r = resize_rgba(f, nw, nh)
        x0 = i * cw + int(round((cw - nw) * 0.5))
        if align == "bottom":
            y0 = int(round(ch - margin - nh))
        else:
            y0 = int(round((ch - nh) * 0.5))
        sheet[y0:y0 + nh, x0:x0 + nw] = r
    return sheet


def row_runs(row):
    """Contiguous True runs in a 1-D bool array -> [(x0, x1), ...]."""
    out = []
    start = None
    for i, v in enumerate(row):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(row) - 1))
    return out


def hood_center(rgba):
    """x of the middle of the hood's widest row (top 30% of the figure), ignoring the thin staff.

    Pose-invariant body anchor: the 4 run frames have the same hood width (190-193 px in the raw
    sheet) but their full bounding boxes differ (cape streams left, staff leans right).
    """
    m = rgba[:, :, 3] > 8.0
    rows = m.any(axis=1)
    ys = np.where(rows)[0]
    row_w = m.sum(axis=1)
    head = int(np.argmax(row_w >= row_w.max() * 0.28))
    bottom = int(ys[-1])
    band_end = head + max(1, int((bottom - head) * 0.30))
    r = head + int(np.argmax(row_w[head:band_end]))
    runs = sorted(row_runs(m[r]), key=lambda t: t[1] - t[0], reverse=True)
    l, rt = runs[0]
    return (float(l) + float(rt)) * 0.5


def run_flow_sheet(name="player_run_4f_flow.jpg", cw=220, ch=260, frames_n=4, bottom_row=257,
                   anchor_x=110.0, margin=3.0, hole_min_area=500.0):
    """Flow 4-frame run sheet -> one horizontal strip (4 x cw x ch) with a shared scale.

    * exterior border BFS flood-fill (+ enclosed near-white holes >= hole_min_area, e.g. the gap
      between the arm and the staff) and the 1 px anti-fringe un-blend keep edges free of white halo;
    * one scale for all frames (widest frame fits cw - 2*margin) -> character size does not pulse;
    * every frame's lowest opaque row lands on bottom_row (feet baseline, same as player_idle);
    * every frame's hood centre lands on anchor_x (no left/right jitter over the cycle).
    """
    rgb = load_rgb(name)
    a = rgb.astype(np.int16)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    fg = ~((mn > 235) & ((mx - mn) < 24))
    cb = bands(fg.sum(axis=0), 2, min_gap=6, min_len=8)
    if len(cb) != frames_n:
        raise SystemExit("%s: expected %d column bands, got %s" % (name, frames_n, cb))
    frames = []
    for (x0, x1) in cb:
        X0, X1 = max(0, x0 - 6), min(rgb.shape[1], x1 + 7)
        frames.append(trim(cutout_white(rgb[:, X0:X1], hole_min_area=hole_min_area)))
    uw = max(f.shape[1] for f in frames)
    uh = max(f.shape[0] for f in frames)
    sc = min((cw - 2.0 * margin) / uw, (ch - 2.0 * margin) / uh)
    sheet = np.zeros((ch, cw * frames_n, 4), dtype=np.float32)
    for i, f in enumerate(frames):
        nw = max(1, int(round(f.shape[1] * sc)))
        nh = max(1, int(round(f.shape[0] * sc)))
        r = resize_rgba(f, nw, nh)
        x0 = int(round(anchor_x - hood_center(f) * sc))
        x0 = max(0, min(cw - nw, x0))
        y0 = bottom_row + 1 - nh
        if y0 < 0:
            raise SystemExit("%s frame %d too tall for %d px" % (name, i, ch))
        sheet[y0:y0 + nh, i * cw + x0:i * cw + x0 + nw] = r
    return sheet


def save_png(arr, rel):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    to_img(arr).save(path, optimize=True)
    return path


# ----------------------------------------------------------------------------- sheets
def load_rgb(name):
    return np.asarray(Image.open(os.path.join(RAW, name)).convert("RGB"))


def white_sheet(name, rows, cols, glow_cells=(), seed_cells=()):
    rgb = load_rgb(name)
    a = rgb.astype(np.int16)
    mn = a.min(axis=2)
    mx = a.max(axis=2)
    fg = ~((mn > 235) & ((mx - mn) < 24))
    cells = find_cells(fg, rows, cols)
    out = []
    for r in range(rows):
        for c in range(cols):
            x0, y0, x1, y1 = cells[r][c]
            pad = 4
            X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
            X1, Y1 = min(rgb.shape[1], x1 + pad + 1), min(rgb.shape[0], y1 + pad + 1)
            cell = rgb[Y0:Y1, X0:X1]
            seeds = []
            if (r, c) in seed_cells:
                seeds.append((cell.shape[0] // 2, cell.shape[1] // 2))
            rgba = cutout_white(cell, extra_seeds=seeds, glow_cyan=(r, c) in glow_cells)
            out.append(trim(rgba))
    return out


def black_sheet(name, rows, cols):
    rgb = load_rgb(name)
    fg = rgb.max(axis=2) > 24
    cells = find_cells(fg, rows, cols)
    out = []
    for r in range(rows):
        for c in range(cols):
            x0, y0, x1, y1 = cells[r][c]
            pad = 8
            X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
            X1, Y1 = min(rgb.shape[1], x1 + pad + 1), min(rgb.shape[0], y1 + pad + 1)
            cell = rgb[Y0:Y1, X0:X1].astype(np.float32)
            cell[cell.max(axis=2) < 10.0] = 0.0
            rgba = np.dstack([cell, np.full(cell.shape[:2], 255.0, dtype=np.float32)])
            out.append(rgba)
    return out


def compose_black(frames, cw, ch, frames_n, margin=0.0, fade_edges=0):
    """Fit each frame into a black canvas (RGB, alpha 255); optional radial/edge fade."""
    uw = max(f.shape[1] for f in frames)
    uh = max(f.shape[0] for f in frames)
    sc = min((cw - 2 * margin) / uw, (ch - 2 * margin) / uh)
    sheet = np.zeros((ch, cw * frames_n, 4), dtype=np.float32)
    sheet[:, :, 3] = 255.0
    for i, f in enumerate(frames):
        nw = max(1, int(round(f.shape[1] * sc)))
        nh = max(1, int(round(f.shape[0] * sc)))
        r = resize_rgba(f, nw, nh)
        x0 = i * cw + int(round((cw - nw) * 0.5))
        y0 = int(round((ch - nh) * 0.5))
        sheet[y0:y0 + nh, x0:x0 + nw, :3] = r[:, :, :3]
        sheet[y0:y0 + nh, x0:x0 + nw, 3] = 255.0
    if fade_edges > 0:
        yy, xx = np.mgrid[0:ch, 0:cw * frames_n]
        for i in range(frames_n):
            cx = i * cw + (cw - 1) * 0.5
            cy = (ch - 1) * 0.5
            dx = np.abs(xx - cx) / (cw * 0.5)
            dy = np.abs(yy - cy) / (ch * 0.5)
            d = np.maximum(dx, dy)
            w = np.clip((1.0 - d) / (fade_edges / (cw * 0.5)), 0.0, 1.0)
            sheet[:, :, :3] *= w[:, :, None]
    return sheet


def make_floor():
    rgb = load_rgb("tile_floor_painted.jpg")
    img = Image.fromarray(rgb, "RGB").resize((FLOOR_SIZE, FLOOR_SIZE), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32)
    rolled = np.roll(np.roll(a, FLOOR_SIZE // 2, axis=0), FLOOR_SIZE // 2, axis=1)
    blurred = np.asarray(
        Image.fromarray(np.clip(rolled, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(14))
    ).astype(np.float32)
    yy, xx = np.mgrid[0:FLOOR_SIZE, 0:FLOOR_SIZE]
    band = 44.0
    wx = np.clip(1.0 - np.abs(xx - FLOOR_SIZE * 0.5) / band, 0.0, 1.0)
    wy = np.clip(1.0 - np.abs(yy - FLOOR_SIZE * 0.5) / band, 0.0, 1.0)
    w = np.maximum(wx, wy)
    w = w * w * (3.0 - 2.0 * w)  # smoothstep
    out = rolled * (1.0 - w[:, :, None]) + blurred * w[:, :, None]
    return np.clip(out, 0, 255)


def make_wall(cliff_rgba):
    """256x144 horizontally seamless cliff tile: grass lip on top, rock face below."""
    f = cliff_rgba
    m = f[:, :, 3] > 8.0
    ys = np.where(m.any(axis=1))[0]
    xs = np.where(m.any(axis=0))[0]
    f = f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    # drop the block's own left/right ink-outlined sides (8% each) so the repeat seam falls
    # between two interior rock columns instead of on a dark outline
    cut = int(round(f.shape[1] * 0.08))
    f = f[:, cut:f.shape[1] - cut]
    W, H = 256, 144
    nh = int(round(f.shape[0] * (W / f.shape[1])))
    r = resize_rgba(f, W, nh)
    r = r[:H, :, :]  # keep the grass lip + upper rock face, drop the rounded bottom
    if r.shape[0] < H:
        pad = np.zeros((H - r.shape[0], W, 4), dtype=np.float32)
        r = np.concatenate([r, pad], axis=0)
    # horizontal roll by half + horizontal-only blurred band over the centre seam
    # (1D blur keeps the grass/rock boundary crisp; a 2D blur smeared it into a haze)
    rolled = np.roll(r, W // 2, axis=1)
    k = 9
    acc = np.zeros_like(rolled)
    for d in range(-k, k + 1):
        acc += np.roll(rolled, d, axis=1)
    bl = acc / float(2 * k + 1)
    xx = np.arange(W, dtype=np.float32)
    band = 26.0
    wx = np.clip(1.0 - np.abs(xx - W * 0.5) / band, 0.0, 1.0)
    w = (wx * wx * (3.0 - 2.0 * wx))[None, :, None]
    out = rolled * (1.0 - w) + bl * w
    return np.clip(out, 0, 255)


# ----------------------------------------------------------------------------- main
def main():
    manifest = {
        "style": "twilight-storybook-v2",
        "screen_filter": "linear",
        "world_scale": 0.5,
        "reference": "art/reference/storybook_twilight_mockup.jpg",
        "source": "art/twilight_v2/raw/*.jpg (6 hand-drawn Nano Banana sheets + 4-frame Flow run sheet, sliced by extract_v2.py)",
        "assets": [],
    }

    def add(aid, rel, arr, frames, fps, motion, seamless, world_px, notes, kind):
        save_png(arr, rel)
        h, w = arr.shape[:2]
        manifest["assets"].append({
            "id": aid, "file": rel, "kind": kind,
            "frame_w": w // frames, "frame_h": h, "frames": frames,
            "sheet_w": w, "sheet_h": h, "fps": fps, "motion": motion,
            "seamless": seamless, "world_px": world_px, "notes": notes,
        })

    # --- characters (4 rows x 2 cols)
    ch = white_sheet("sheet_characters.jpg", 4, 2)
    C = lambda r, c: ch[r * 2 + c]
    add("player_idle", "sprites/player_idle.png", compose([C(0, 0)], 220, 260, 1), 1, 0.0, "still", "none", "110x130", "hooded teal-sage mage idle, staff crystal", "sprite")
    add("player_run", "sprites/player_run.png", run_flow_sheet(), 4, 10.0, "loop", "none", "110x130", "Flow 4-frame run cycle (stride, pass, stride, pass; same staff hand, legs do not alternate); hood centre x=110, feet row 257; flip_h", "sprite")
    add("enemy_slime", "sprites/enemy_slime.png", compose([C(1, 0), C(1, 1)], 180, 180, 2), 2, 5.0, "loop", "none", "90x90", "frame 0 idle, frame 1 squish", "sprite")
    add("enemy_imp", "sprites/enemy_imp.png", compose([C(2, 0), C(2, 1)], 180, 180, 2), 2, 7.0, "loop", "none", "90x90", "frame 0 idle, frame 1 sprint; flip_h", "sprite")
    add("enemy_skeleton", "sprites/enemy_skeleton.png", compose([C(3, 0), C(3, 1)], 240, 240, 2), 2, 5.5, "loop", "none", "120x120", "frame 0 idle, frame 1 march; flip_h", "sprite")

    # --- landmarks (2 rows x 3 cols)
    lm = white_sheet("sheet_landmarks.jpg", 2, 3, glow_cells=[(1, 1)])
    L = lambda r, c: lm[r * 3 + c]
    add("landmark_pillar", "sprites/landmark_pillar.png", compose([L(0, 0)], 240, 340, 1), 1, 0.0, "still", "none", "132x187", "monumental rune obelisk, base at bottom", "sprite")
    add("landmark_plaza", "sprites/landmark_plaza.png", compose([L(0, 1)], 560, 420, 1, align="center"), 1, 0.0, "decal", "none", "364x273", "3/4 oval carved rune plaza floor decal", "sprite")
    add("landmark_chest", "sprites/landmark_chest.png", compose([L(0, 2), L(1, 0)], 220, 220, 2), 2, 0.0, "still", "none", "110x110", "frame 0 closed, frame 1 opened gold", "sprite")
    add("landmark_shrine", "sprites/landmark_shrine.png", compose([L(1, 1), L(1, 2)], 220, 260, 2), 2, 0.0, "still", "none", "110x130", "frame 0 active crystal + cyan aura, frame 1 spent", "sprite")

    # --- env props (2 rows x 4 cols)
    ep = white_sheet("sheet_env_props.jpg", 2, 4)
    E = lambda r, c: ep[r * 4 + c]
    add("prop_pine_tree", "sprites/prop_pine_tree.png", compose([E(0, 0)], 260, 320, 1), 1, 0.0, "still", "none", "169x208", "evergreen pine, y-sorted", "sprite")
    add("prop_bush", "sprites/prop_bush.png", compose([E(0, 1)], 200, 180, 1), 1, 0.0, "still", "none", "100x90", "flowering bush, y-sorted", "sprite")
    add("prop_broken_column", "sprites/prop_broken_column.png", compose([E(0, 2)], 160, 220, 1), 1, 0.0, "still", "none", "80x110", "broken mossy column, y-sorted", "sprite")
    add("prop_boulder", "sprites/prop_boulder.png", compose([E(0, 3)], 200, 160, 1), 1, 0.0, "still", "none", "100x80", "mossy boulder cluster, y-sorted", "sprite")
    add("prop_brazier", "sprites/prop_brazier.png", compose([E(1, 0)], 140, 200, 1), 1, 0.0, "still", "none", "70x100", "stone fire brazier, y-sorted", "sprite")
    add("prop_flagstones", "sprites/prop_flagstones.png", compose([E(1, 1)], 240, 160, 1, align="center"), 1, 0.0, "decal", "none", "132x88", "weathered flagstone cluster decal", "sprite")
    add("prop_mushrooms", "sprites/prop_mushrooms.png", compose([E(1, 2)], 140, 120, 1), 1, 0.0, "decal", "none", "63x54", "red mushrooms + white wildflowers", "sprite")

    # --- tiles
    floor = make_floor()
    floor_rgba = np.dstack([floor, np.full(floor.shape[:2], 255.0, dtype=np.float32)])
    add("tile_floor", "tiles/tile_floor.png", floor_rgba, 1, 0.0, "decal", "4way", "512x512", "hand-painted twilight meadow, 4-way seamless (native 1024, no resample)", "tile")
    wall = make_wall(E(1, 3))
    add("tile_wall", "tiles/tile_wall.png", wall, 1, 0.0, "decal", "x", "128x72", "stepped ochre cliff + mossy grass lip, horizontal seamless", "tile")

    # --- combat / UI (2 rows x 4 cols)
    cu = white_sheet("sheet_combat_ui.jpg", 2, 4, seed_cells=[(0, 0)])
    U = lambda r, c: cu[r * 4 + c]
    add("orbit_blade", "sprites/orbit_blade.png", compose([U(0, 0)], 128, 128, 1, align="center"), 1, 0.0, "spin", "none", "64x64", "4-blade chakram, hub hole transparent, spins 11 rad/s", "sprite")
    add("xp_gem", "sprites/xp_gem.png", compose([U(0, 1)], 72, 96, 1, align="center"), 1, 0.0, "still", "none", "32x43", "emerald XP gem (xp < 4)", "sprite")
    add("xp_gem_cyan", "sprites/xp_gem_cyan.png", compose([U(0, 2)], 72, 96, 1, align="center"), 1, 0.0, "still", "none", "32x43", "cyan XP gem (xp >= 4)", "sprite")
    add("indicator_chest", "sprites/indicator_chest.png", compose([U(0, 3)], 96, 96, 1, align="center"), 1, 0.0, "still", "none", "40x40 HUD", "gold arrow pointing right", "sprite")
    add("indicator_shrine", "sprites/indicator_shrine.png", compose([U(1, 0)], 96, 96, 1, align="center"), 1, 0.0, "still", "none", "40x40 HUD", "silver-cyan arrow pointing right", "sprite")
    add("ui_icon_gem", "ui/ui_icon_gem.png", compose([U(1, 1)], 96, 96, 1, align="center"), 1, 0.0, "still", "none", "42x42 HUD", "HUD level gem icon", "ui")
    add("ui_icon_skull", "ui/ui_icon_skull.png", compose([U(1, 2)], 96, 96, 1, align="center"), 1, 0.0, "still", "none", "42x42 HUD", "HUD kill skull icon", "ui")
    add("ui_btn_pause", "ui/ui_btn_pause.png", compose([U(1, 3)], 96, 96, 1, align="center"), 1, 0.0, "still", "none", "96x96 HUD", "stone pause button", "ui")

    # --- VFX (2 rows x 2 cols, black bg, additive)
    vf = black_sheet("sheet_vfx_additive.jpg", 2, 2)
    V = lambda r, c: vf[r * 2 + c]
    add("projectile_bolt", "vfx/projectile_bolt.png", compose_black([V(0, 0)], 128, 220, 1, fade_edges=6), 1, 0.0, "still", "none", "58x99", "arcane bolt drawn pointing UP, BLEND_MODE_ADD", "vfx")
    add("orbit_ring", "vfx/orbit_ring.png", compose_black([V(0, 1)], 480, 480, 1, fade_edges=4), 1, 0.0, "still", "none", "480x480", "360 deg cyan orbit ring, BLEND_MODE_ADD", "vfx")
    add("glow_gold", "vfx/glow_gold.png", compose_black([V(1, 0)], 256, 256, 1, fade_edges=10), 1, 0.0, "still", "none", "varies", "warm gold radial halo, BLEND_MODE_ADD", "vfx")
    add("glow_cyan", "vfx/glow_cyan.png", compose_black([V(1, 1)], 256, 256, 1, fade_edges=10), 1, 0.0, "still", "none", "varies", "turquoise cyan radial halo, BLEND_MODE_ADD", "vfx")

    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")

    # QA contact sheet: every output on a dark twilight background
    files = [a["file"] for a in manifest["assets"]]
    cols = 6
    cell = 260
    rows_n = (len(files) + cols - 1) // cols
    bg = Image.new("RGB", (cols * cell, rows_n * cell), (38, 56, 58))
    for i, rel in enumerate(files):
        im = Image.open(os.path.join(OUT, rel)).convert("RGBA")
        im.thumbnail((cell - 12, cell - 12), Image.LANCZOS)
        x = (i % cols) * cell + (cell - im.width) // 2
        y = (i // cols) * cell + (cell - im.height) // 2
        bg.paste(im, (x, y), im)
    bg.save(os.path.join(OUT, "preview_cutouts.png"))

    print("wrote %d assets" % len(manifest["assets"]))
    for a in manifest["assets"]:
        print("  %-22s %4dx%-4d frames=%d  %s" % (a["id"], a["sheet_w"], a["sheet_h"], a["frames"], a["file"]))


if __name__ == "__main__":
    main()
