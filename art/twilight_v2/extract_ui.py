#!/usr/bin/env python3
"""extract_ui.py — slice art/twilight_v2/raw/sheet_main_menu_ui.jpg into the 8 UI/logo PNGs.

Run with the Pillow+NumPy venv:
  /Users/fikranakbar/.hermes/installs/90aa735833317daa/environments/bf4115123e9b4928ba124e120a5c8597/venv/bin/python3 \
      ~/Projects/games/dungeon-orbit/art/twilight_v2/extract_ui.py

Outputs (staged; copied to assets/ui/ by hand after probing):
  art/twilight_v2/ui/ui_logo_twilight_orbit.png  640x240  (aspect kept, trimmed + padded)
  art/twilight_v2/ui/ui_btn_primary.png          440x120  (gold CTA, blank)
  art/twilight_v2/ui/ui_card_bg.png              640x200  (dark slate carved card, 9-slice)
  art/twilight_v2/ui/ui_btn_sound_on.png          96x96
  art/twilight_v2/ui/ui_btn_sound_off.png         96x96
  art/twilight_v2/ui/ui_btn_guide.png             96x96
  art/twilight_v2/ui/ui_icon_trophy.png           64x64
  art/twilight_v2/ui/ui_btn_secondary.png        340x104  (slate stone button, blank)
  art/twilight_v2/preview_ui.png                  QA contact sheet
  art/twilight_v2/manifest.json                   + 8 ui rows

Cutout rules: same pipeline as extract_v2.py — exterior border flood-fill on near-white, 1-2 px
anti-fringe un-blend toward the ink colour; the logo additionally clears enclosed near-white
blobs >= 40 px (letter counters O/B/R, slit in the T/W, ring gaps); nothing else gets hole clearing
so the blank button/card/icon interiors and the trophy highlights stay opaque.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_v2 as E  # noqa: E402

SHEET = os.path.join(HERE, "raw", "sheet_main_menu_ui.jpg")
UI_DIR = os.path.join(HERE, "ui")

# (row, col) in the 3-row projection grid -> (id, out_w, out_h, mode, hole_min_area, notes)
SPEC = [
    ((0, 0), "ui_logo_twilight_orbit", 640, 240, "fit", 40.0, "title logo + rune ring, 640x240 canvas (aspect kept)"),
    ((1, 0), "ui_btn_primary", 440, 120, "fill", 0.0, "gold storybook CTA button, blank, PLAY/RETRY/RESUME"),
    ((1, 1), "ui_card_bg", 640, 200, "fill", 0.0, "dark slate carved card, 9-slice margins L/R 64 T/B 56, blank"),
    ((2, 0), "ui_btn_sound_on", 96, 96, "fit", 0.0, "stone sound-on icon button"),
    ((2, 1), "ui_btn_sound_off", 96, 96, "fit", 0.0, "stone sound-off icon button"),
    ((2, 2), "ui_btn_guide", 96, 96, "fit", 0.0, "stone book/guide icon button"),
    ((2, 3), "ui_icon_trophy", 64, 64, "fit", 0.0, "golden trophy, drawn 34 px in the Best pill"),
    ((2, 4), "ui_btn_secondary", 340, 104, "fill", 0.0, "slate stone button, blank, RETRY/MAIN MENU/CLOSE"),
]


def main():
    rgb = np.asarray(Image.open(SHEET).convert("RGB")).astype(np.float32)
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    fg = np.logical_not(np.logical_and(mn > 236.0, (mx - mn) < 26.0))
    rows = E.bands(fg.sum(axis=1), 2)
    if len(rows) != 3:
        raise SystemExit("expected 3 rows, got %s" % (rows,))
    cells = []
    for (y0, y1) in rows:
        cols = E.bands(fg[y0:y1 + 1].sum(axis=0), 1)
        cells.append([(x0, y0, x1, y1) for (x0, x1) in cols])
    if [len(c) for c in cells] != [1, 2, 5]:
        raise SystemExit("unexpected column counts: %s" % ([len(c) for c in cells],))

    os.makedirs(UI_DIR, exist_ok=True)
    outs = {}
    for (r, c), aid, tw, th, mode, hole, notes in SPEC:
        x0, y0, x1, y1 = cells[r][c]
        pad = 8
        xa, ya = max(0, x0 - pad), max(0, y0 - pad)
        xb, yb = min(rgb.shape[1], x1 + pad + 1), min(rgb.shape[0], y1 + pad + 1)
        cell = rgb[ya:yb, xa:xb, :]
        rgba = E.cutout_white(cell, hole_min_area=hole) if hole > 0 else E.cutout_white(cell)
        rgba = E.trim(rgba, 4.0)
        ih, iw = rgba.shape[0], rgba.shape[1]
        if mode == "fit":
            m = 3.0
            sc = min((tw - 2 * m) / iw, (th - 2 * m) / ih)
            nw, nh = max(1, int(round(iw * sc))), max(1, int(round(ih * sc)))
            small = E.resize_rgba(rgba, nw, nh)
            canvas = np.zeros((th, tw, 4), dtype=np.float32)
            ox, oy = (tw - nw) // 2, (th - nh) // 2
            canvas[oy:oy + nh, ox:ox + nw, :] = small
        else:
            canvas = E.resize_rgba(rgba, tw, th)
        E.to_img(canvas).save(os.path.join(UI_DIR, aid + ".png"), optimize=True)
        outs[aid] = canvas
        # stats
        al = canvas[:, :, 3]
        corners = [float(al[0, 0]), float(al[0, -1]), float(al[-1, 0]), float(al[-1, -1])]
        trans = float((al < 8.0).mean() * 100.0)
        # light fringe: opaque pixels next to transparency that are light + low saturation
        a_l = canvas[:, :, :3]
        luma = 0.299 * a_l[:, :, 0] + 0.587 * a_l[:, :, 1] + 0.114 * a_l[:, :, 2]
        sat = a_l.max(axis=2) - a_l.min(axis=2)
        op = al > 8.0
        tr = np.logical_not(op)
        adj = np.zeros_like(op)
        adj[1:, :] = np.logical_or(adj[1:, :], tr[:-1, :])
        adj[:-1, :] = np.logical_or(adj[:-1, :], tr[1:, :])
        adj[:, 1:] = np.logical_or(adj[:, 1:], tr[:, :-1])
        adj[:, :-1] = np.logical_or(adj[:, :-1], tr[:, 1:])
        fringe = float((np.logical_and(np.logical_and(op, adj), np.logical_and(luma > 225.0, sat < 40.0))).sum())
        print("%-26s %4dx%-4d  src %dx%-4d  transparent %5.1f%%  corners_alpha %s  light_fringe_px %d" % (aid, tw, th, iw, ih, trans, corners, int(fringe)))

    # QA contact sheet: dark teal backdrop, items laid out in two rows
    W, H = 1400, 860
    bg = np.zeros((H, W, 4), dtype=np.float32)
    bg[:, :, 0], bg[:, :, 1], bg[:, :, 2], bg[:, :, 3] = 0.13 * 255, 0.20 * 255, 0.22 * 255, 255.0
    def paste(aid, x, y):
        a = outs[aid]
        h, w = a.shape[0], a.shape[1]
        al = a[:, :, 3:4] / 255.0
        dst = bg[y:y + h, x:x + w, :3]
        bg[y:y + h, x:x + w, :3] = a[:, :, :3] * al + dst * (1.0 - al)
    paste("ui_logo_twilight_orbit", 20, 20)
    paste("ui_card_bg", 700, 20)
    paste("ui_btn_primary", 20, 280)
    paste("ui_btn_secondary", 500, 290)
    x = 40
    for aid in ("ui_btn_sound_on", "ui_btn_sound_off", "ui_btn_guide"):
        paste(aid, x, 440)
        x += 120
    paste("ui_icon_trophy", 420, 456)
    # 2x zoom row of the icons on dark for halo inspection
    zoom = 2
    x = 40
    for aid in ("ui_btn_sound_on", "ui_btn_guide"):
        a = outs[aid]
        big = E.resize_rgba(a, a.shape[1] * zoom, a.shape[0] * zoom)
        h, w = big.shape[0], big.shape[1]
        al = big[:, :, 3:4] / 255.0
        dst = bg[600:600 + h, x:x + w, :3]
        bg[600:600 + h, x:x + w, :3] = big[:, :, :3] * al + dst * (1.0 - al)
        x += w + 30
    E.to_img(bg).save(os.path.join(HERE, "preview_ui.png"), optimize=True)

    # manifest: replace/append the 8 ui rows
    mp = os.path.join(HERE, "manifest.json")
    man = json.load(open(mp))
    assets = man["assets"]
    for (r, c), aid, tw, th, mode, hole, notes in SPEC:
        row = {"id": aid, "file": "ui/%s.png" % aid, "kind": "ui", "frame_w": tw, "frame_h": th,
               "frames": 1, "sheet_w": tw, "sheet_h": th, "fps": 0.0, "motion": "still",
               "seamless": "none", "world_px": "%dx%d HUD" % (tw, th), "notes": notes}
        assets[:] = [a for a in assets if a.get("id") != aid]
        assets.append(row)
    man["source"] = "art/twilight_v2/raw/*.jpg (6 hand-drawn Nano Banana sheets + 4-frame Flow run sheet + sheet_main_menu_ui.jpg, sliced by extract_v2.py / extract_ui.py)"
    json.dump(man, open(mp, "w"), indent=2)
    print("assets in manifest:", len(man["assets"]))


if __name__ == "__main__":
    main()
