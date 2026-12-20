#!/usr/bin/env python3
"""extract_ui_s8b.py — slice art/twilight_v2/raw/sheet_ui_s8b.jpg into the 3 remaining UI PNGs.

Run with the Pillow+NumPy venv:
  /Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 \
      ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_ui_s8b.py

Outputs (staged in art/twilight_v2/ui/, copied to assets/ui/ after probing):
  ui_joystick_base.png   256x256  carved stone + cyan-notched compass ring, hollow center alpha=0
  ui_joystick_knob.png   128x128  twilight-slate thumb medallion with glowing cyan rune
  ui_hp_bar.png          320x36   2 frames x 160x36: f0 housing/track, f1 pale fill capsule

Cutout rules: same pipeline as extract_ui.py / extract_v2.py (exterior-border BFS flood-fill on
near-white + anti-fringe un-blend toward ink). The ring additionally seeds the BFS at the exact
cell centre so the donut interior becomes transparent.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_v2 as E  # noqa: E402

SHEET = os.path.join(HERE, "raw", "sheet_ui_s8b.jpg")
UI_DIR = os.path.join(HERE, "ui")
PAD = 8


def fit(rgba, tw, th, m=3.0):
    """Aspect-preserving fit, centred on a transparent tw x th canvas."""
    ih, iw = rgba.shape[0], rgba.shape[1]
    sc = min((tw - 2 * m) / iw, (th - 2 * m) / ih)
    nw, nh = max(1, int(round(iw * sc))), max(1, int(round(ih * sc)))
    small = E.resize_rgba(rgba, nw, nh)
    canvas = np.zeros((th, tw, 4), dtype=np.float32)
    ox, oy = (tw - nw) // 2, (th - nh) // 2
    canvas[oy:oy + nh, ox:ox + nw, :] = small
    return canvas


def stats(name, canvas, extra=""):
    al = canvas[:, :, 3]
    rgb = canvas[:, :, :3]
    luma = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    op = al > 8.0
    tr = np.logical_not(op)
    adj = np.zeros_like(op)
    adj[1:, :] |= tr[:-1, :]
    adj[:-1, :] |= tr[1:, :]
    adj[:, 1:] |= tr[:, :-1]
    adj[:, :-1] |= tr[:, 1:]
    fringe = int((op & adj & (luma > 225.0) & (sat < 40.0)).sum())
    corners = [float(al[0, 0]), float(al[0, -1]), float(al[-1, 0]), float(al[-1, -1])]
    cy, cx = canvas.shape[0] // 2, canvas.shape[1] // 2
    print("%-22s %3dx%-3d  opaque %5.1f%%  corners_alpha %s  center_alpha %.2f  light_fringe_px %d %s" % (
        name, canvas.shape[1], canvas.shape[0], float(op.mean() * 100.0), corners,
        float(al[cy, cx]) / 255.0, fringe, extra))


def main():
    rgb = np.asarray(Image.open(SHEET).convert("RGB")).astype(np.float32)
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    fg = np.logical_not(np.logical_and(mn > 236.0, (mx - mn) < 26.0))
    rows = E.bands(fg.sum(axis=1), 2)
    if len(rows) != 2:
        raise SystemExit("expected 2 rows, got %s" % (rows,))
    cells = []
    for (y0, y1) in rows:
        cols = E.bands(fg[y0:y1 + 1].sum(axis=0), 1)
        cells.append([(x0, y0, x1, y1) for (x0, x1) in cols])
    print("row bands:", rows, "cells:", cells)
    if [len(c) for c in cells] != [2, 2]:
        raise SystemExit("unexpected column counts: %s" % ([len(c) for c in cells],))

    def crop(r, c):
        x0, y0, x1, y1 = cells[r][c]
        xa, ya = max(0, x0 - PAD), max(0, y0 - PAD)
        xb, yb = min(rgb.shape[1], x1 + PAD + 1), min(rgb.shape[0], y1 + PAD + 1)
        return rgb[ya:yb, xa:xb, :], (x0 - xa, y0 - ya, x1 - xa, y1 - ya)

    os.makedirs(UI_DIR, exist_ok=True)
    outs = {}

    # --- ring (top-left): exterior flood + exact-centre seed -> hollow donut ---
    cell, (bx0, by0, bx1, by1) = crop(0, 0)
    seed = ((by0 + by1) // 2, (bx0 + bx1) // 2)
    print("ring seed px", seed, "rgb", cell[seed[0], seed[1]].astype(int).tolist())
    ring = E.cutout_white(cell, extra_seeds=[seed])
    ring = E.trim(ring, 4.0)
    canvas = fit(ring, 256, 256, 3.0)
    outs["ui_joystick_base"] = canvas
    E.to_img(canvas).save(os.path.join(UI_DIR, "ui_joystick_base.png"), optimize=True)

    # --- knob (top-right): exterior flood only ---
    cell, _ = crop(0, 1)
    knob = E.cutout_white(cell)
    knob = E.trim(knob, 4.0)
    canvas = fit(knob, 128, 128, 3.0)
    outs["ui_joystick_knob"] = canvas
    E.to_img(canvas).save(os.path.join(UI_DIR, "ui_joystick_knob.png"), optimize=True)

    # --- hp bar frames (bottom-left = f0 track, bottom-right = f1 fill) ---
    fw, fh = 160, 36
    strip = np.zeros((fh, fw * 2, 4), dtype=np.float32)
    for i, c in enumerate((0, 1)):
        cell, _ = crop(1, c)
        fr = E.cutout_white(cell)
        fr = E.trim(fr, 4.0)
        # fill the 160x36 cell edge-to-edge so the 9-slice caps sit at the texture borders
        canvas = E.resize_rgba(fr, fw, fh)
        strip[:, i * fw:(i + 1) * fw, :] = canvas
    outs["ui_hp_bar"] = strip
    E.to_img(strip).save(os.path.join(UI_DIR, "ui_hp_bar.png"), optimize=True)

    for aid, canvas in outs.items():
        stats(aid, canvas)

    # center-alpha + frame-interior checks
    fb = outs["ui_hp_bar"]
    print("hp f0 centre alpha %.2f  f1 centre alpha %.2f" % (
        float(fb[fh // 2, fw // 2, 3]), float(fb[fh // 2, fw + fw // 2, 3])))

    # --- QA contact sheet on dark teal backdrop (1:1 for bars, ring+knob at 1:1 and 2x) ---
    W, H = 1000, 740
    bg = np.zeros((H, W, 4), dtype=np.float32)
    bg[:, :, 0], bg[:, :, 1], bg[:, :, 2], bg[:, :, 3] = 0.13 * 255, 0.20 * 255, 0.22 * 255, 255.0

    def paste(a, x, y):
        h, w = a.shape[0], a.shape[1]
        al = a[:, :, 3:4] / 255.0
        dst = bg[y:y + h, x:x + w, :3]
        bg[y:y + h, x:x + w, :3] = a[:, :, :3] * al + dst * (1.0 - al)

    paste(outs["ui_joystick_base"], 24, 24)
    paste(outs["ui_joystick_knob"], 320, 88)
    # 9-slice simulation for the bar: corners 14/6 at 80x18 and 52x10
    def ninepatch(tex, tw, th, ml, mr, mt, mb):
        sh, sw = tex.shape[0], tex.shape[1]
        out = np.zeros((th, tw, 4), dtype=np.float32)
        xs = [(0, ml, 0, ml), (ml, sw - mr, ml, tw - mr), (sw - mr, sw, tw - mr, tw)]
        ys = [(0, mt, 0, mt), (mt, sh - mb, mt, th - mb), (sh - mb, sh, th - mb, th)]
        for (sy0, sy1, dy0, dy1) in ys:
            for (sx0, sx1, dx0, dx1) in xs:
                if sy1 <= sy0 or sx1 <= sx0 or dy1 <= dy0 or dx1 <= dx0:
                    continue
                src = tex[sy0:sy1, sx0:sx1, :]
                out[dy0:dy1, dx0:dx1, :] = E.resize_rgba(src, dx1 - dx0, dy1 - dy0)
        return out

    f0 = fb[:, 0:fw, :]
    f1 = fb[:, fw:fw * 2, :].copy()
    f1[:, :, 0] *= 0.341
    f1[:, :, 1] *= 0.843
    f1[:, :, 2] *= 0.420
    paste(ninepatch(f0, 80, 18, 14, 14, 6, 6), 60, 330)
    paste(ninepatch(f1, 72, 12, 14, 14, 6, 6), 64, 333)
    paste(ninepatch(f0, 52, 10, 14, 14, 6, 6), 260, 334)
    paste(ninepatch(f1, 46, 6, 14, 14, 6, 6), 263, 336)
    paste(fb, 60, 420)
    paste(E.resize_rgba(outs["ui_joystick_knob"], 256, 256), 600, 20)
    paste(E.resize_rgba(outs["ui_joystick_base"], 512, 512), 440, 210)
    E.to_img(bg).save(os.path.join(HERE, "preview_ui_s8b.png"), optimize=True)

    # --- manifest: append/replace the 3 rows ---
    spec = [
        ("ui_joystick_base", 256, 256, 1, 256, 256, "240x240 HUD", "carved stone + cyan-notched compass ring, hollow centre alpha=0, joystick rest/active base"),
        ("ui_joystick_knob", 128, 128, 1, 128, 128, "96x96 HUD", "twilight-slate thumb medallion, glowing cyan rune core"),
        ("ui_hp_bar", 160, 36, 2, 320, 36, "80x18 HUD" if False else "160x36 strip HUD", "2-frame strip: f0 housing/track + f1 pale fill capsule (tinted #57D76B player, #EB4B59 enemy); 9-slice 14/14/6/6"),
    ]
    mp = os.path.join(HERE, "manifest.json")
    man = json.load(open(mp))
    assets = man["assets"]
    for aid, fw_, fh_, nframes, sw, sh, wpx, notes in spec:
        row = {"id": aid, "file": "ui/%s.png" % aid, "kind": "ui", "frame_w": fw_, "frame_h": fh_,
               "frames": nframes, "sheet_w": sw, "sheet_h": sh, "fps": 0.0, "motion": "still",
               "seamless": "none", "world_px": wpx, "notes": notes}
        assets[:] = [a for a in assets if a.get("id") != aid]
        assets.append(row)
    man["source"] = ("art/twilight_v2/raw/*.jpg (6 hand-drawn Nano Banana sheets + 4-frame Flow run sheet "
                     "+ sheet_main_menu_ui.jpg + sheet_ui_s8b.jpg, sliced by extract_v2.py / extract_ui.py / extract_ui_s8b.py)")
    json.dump(man, open(mp, "w"), indent=2)
    print("assets in manifest:", len(assets))


if __name__ == "__main__":
    main()
