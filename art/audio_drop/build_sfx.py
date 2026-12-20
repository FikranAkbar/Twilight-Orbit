#!/usr/bin/env python3
"""
build_sfx.py — Twilight Orbit S9 Audio Drop (8 SFX WAV: 44.1 kHz / 16-bit / mono)
Warm, musical, low-fatigue Twilight Storybook sound design (celesta/harp bells,
airy arcane whooshes, crisp metallic chakram shimmer, soft tactile thumps).
Zero external dependencies (pure Python math + wave + struct).
"""

import math
import os
import random
import struct
import wave

SR = 44100
OUT_DIR = "/Users/fikranakbar/Projects/games/dungeon-orbit/art/audio_drop/sfx"


def save_wav(filename, samples, peak=0.88):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    mx = max((abs(s) for s in samples), default=1.0)
    scale = peak / mx if mx > 1e-6 else 1.0
    # Smooth 4ms fade-out at tail to guarantee zero click
    fade_n = min(int(SR * 0.004), len(samples))
    for i in range(fade_n):
        idx = len(samples) - 1 - i
        samples[idx] *= i / float(max(1, fade_n))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s * scale))
            raw.extend(struct.pack("<h", int(round(v * 32767.0))))
        wf.writeframes(bytes(raw))
    print(f"wrote {filename:18s} {len(samples)/SR:.2f}s ({len(samples)} frames, 44.1k/16b/mono)")


def one_pole_lp(samples, cutoff_hz):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    a = dt / (rc + dt)
    out = [0.0] * len(samples)
    y = 0.0
    for i, x in enumerate(samples):
        y += a * (x - y)
        out[i] = y
    return out


def one_pole_hp(samples, cutoff_hz):
    lp = one_pole_lp(samples, cutoff_hz)
    return [samples[i] - lp[i] for i in range(len(samples))]


def add_bell_note(buf, start_s, freq, dur_s, amp=0.5, bright=0.35):
    """Warm celesta / storybook harp pluck."""
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    for i in range(n):
        idx = i0 + i
        if idx >= len(buf):
            break
        t = i / float(SR)
        attack = min(1.0, t / 0.005)
        env1 = attack * math.exp(-t * (4.2 / max(0.08, dur_s)))
        env2 = attack * math.exp(-t * (9.5 / max(0.08, dur_s)))
        env3 = attack * math.exp(-t * (16.0 / max(0.08, dur_s)))
        s = (
            math.sin(2.0 * math.pi * freq * t) * env1
            + bright * 0.45 * math.sin(2.0 * math.pi * (freq * 2.0) * t) * env2
            + bright * 0.22 * math.sin(2.0 * math.pi * (freq * 3.0) * t) * env3
        )
        buf[idx] += s * amp


def gen_sfx_shoot():
    """Airy crystalline arcane bolt cast (0.13s, gentle at rapid fire)."""
    dur = 0.13
    n = int(SR * dur)
    rng = random.Random(101)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    whoosh = one_pole_hp(one_pole_lp(noise, 3400.0), 900.0)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / float(SR)
        # Soft crystalline frequency glide up then down
        f = 920.0 + 480.0 * math.exp(-t * 28.0) - 240.0 * (t / dur)
        phase += 2.0 * math.pi * f / SR
        env = min(1.0, t / 0.004) * math.exp(-t * 26.0)
        w_env = min(1.0, t / 0.006) * math.exp(-t * 32.0)
        tone = (math.sin(phase) * 0.7 + math.sin(phase * 2.0) * 0.25) * env
        out[i] = tone * 0.65 + whoosh[i] * w_env * 0.55
    save_wav("sfx_shoot.wav", out, peak=0.72)


def gen_sfx_hit():
    """Soft tactile impact pop + crisp arcane crack (0.10s)."""
    dur = 0.10
    n = int(SR * dur)
    rng = random.Random(202)
    noise = one_pole_lp([rng.uniform(-1.0, 1.0) for _ in range(n)], 2200.0)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / float(SR)
        f = 95.0 + 165.0 * math.exp(-t * 42.0)
        phase += 2.0 * math.pi * f / SR
        env = min(1.0, t / 0.002) * math.exp(-t * 34.0)
        n_env = min(1.0, t / 0.002) * math.exp(-t * 55.0)
        out[i] = math.sin(phase) * env * 0.85 + noise[i] * n_env * 0.45
    save_wav("sfx_hit.wav", out, peak=0.80)


def gen_sfx_orb_hit():
    """Crisp metallic chakram slice + crystalline shimmer (0.15s)."""
    dur = 0.15
    n = int(SR * dur)
    rng = random.Random(303)
    noise = one_pole_hp(one_pole_lp([rng.uniform(-1.0, 1.0) for _ in range(n)], 6500.0), 2200.0)
    out = [0.0] * n
    for i in range(n):
        t = i / float(SR)
        att = min(1.0, t / 0.002)
        env = att * math.exp(-t * 22.0)
        s_env = att * math.exp(-t * 38.0)
        # Inharmonic steel-ring chime frequencies
        ring = (
            math.sin(2.0 * math.pi * 1240.0 * t) * 0.55
            + math.sin(2.0 * math.pi * 1960.0 * t) * 0.35
            + math.sin(2.0 * math.pi * 2980.0 * t) * 0.20
        ) * env
        out[i] = ring * 0.65 + noise[i] * s_env * 0.55
    save_wav("sfx_orb_hit.wav", out, peak=0.78)


def gen_sfx_hurt():
    """Warm heavy thump + descending warning tone (0.24s)."""
    dur = 0.24
    n = int(SR * dur)
    rng = random.Random(404)
    noise = one_pole_lp([rng.uniform(-1.0, 1.0) for _ in range(n)], 900.0)
    out = [0.0] * n
    p1 = 0.0
    p2 = 0.0
    for i in range(n):
        t = i / float(SR)
        f1 = 62.0 + 110.0 * math.exp(-t * 20.0)
        f2 = 230.0 - 95.0 * (t / dur)
        p1 += 2.0 * math.pi * f1 / SR
        p2 += 2.0 * math.pi * f2 / SR
        env1 = min(1.0, t / 0.003) * math.exp(-t * 14.0)
        env2 = min(1.0, t / 0.006) * math.exp(-t * 12.0)
        # Soft-saturated low body
        body = math.tanh((math.sin(p1) * 1.1 + math.sin(p2) * 0.45) * 1.3)
        out[i] = body * env1 * 0.78 + noise[i] * env2 * 0.32
    save_wav("sfx_hurt.wav", out, peak=0.88)


def gen_sfx_pickup():
    """Sparkly crystal XP gem ding (0.16s, quick grace harmonic)."""
    dur = 0.16
    buf = [0.0] * int(SR * dur)
    add_bell_note(buf, 0.00, 880.00, 0.09, amp=0.55, bright=0.55)  # A5
    add_bell_note(buf, 0.032, 1318.51, 0.13, amp=0.72, bright=0.65)  # E6
    save_wav("sfx_pickup.wav", buf, peak=0.75)


def gen_sfx_levelup():
    """Magical Twilight Storybook harp & celesta ascending arpeggio (0.78s)."""
    dur = 0.78
    buf = [0.0] * int(SR * dur)
    # D major 9 radiant climb: D5, F#5, A5, C#6, D6, E6
    notes = [
        (0.00, 587.33, 0.32, 0.50),
        (0.06, 739.99, 0.34, 0.52),
        (0.12, 880.00, 0.38, 0.56),
        (0.18, 1108.73, 0.42, 0.58),
        (0.24, 1174.66, 0.50, 0.70),
        (0.30, 1318.51, 0.48, 0.48),
    ]
    for st, fr, du, am in notes:
        add_bell_note(buf, st, fr, du, amp=am, bright=0.65)
    # Warm low root pad D4
    add_bell_note(buf, 0.00, 293.66, 0.65, amp=0.35, bright=0.20)
    save_wav("sfx_levelup.wav", buf, peak=0.85)


def gen_sfx_win():
    """Joyful storybook victory fanfare chime progression (1.35s)."""
    dur = 1.35
    buf = [0.0] * int(SR * dur)
    melody = [
        (0.00, 587.33, 0.35, 0.52),  # D5
        (0.11, 739.99, 0.35, 0.54),  # F#5
        (0.22, 880.00, 0.38, 0.58),  # A5
        (0.34, 987.77, 0.36, 0.58),  # B5
        (0.46, 1174.66, 0.85, 0.78), # D6 climax
        (0.50, 880.00, 0.82, 0.48),  # A5 chord
        (0.54, 739.99, 0.80, 0.44),  # F#5 chord
        (0.58, 1479.98, 0.75, 0.34), # F#6 sparkle
    ]
    for st, fr, du, am in melody:
        add_bell_note(buf, st, fr, du, amp=am, bright=0.62)
    add_bell_note(buf, 0.00, 293.66, 0.48, amp=0.36, bright=0.18)
    add_bell_note(buf, 0.46, 293.66, 0.88, amp=0.45, bright=0.20)
    save_wav("sfx_win.wav", buf, peak=0.88)


def gen_sfx_gameover():
    """Gentle melancholic descending twilight harp cadence (1.05s)."""
    dur = 1.05
    buf = [0.0] * int(SR * dur)
    notes = [
        (0.00, 440.00, 0.42, 0.55),  # A4
        (0.18, 349.23, 0.44, 0.54),  # F4
        (0.36, 329.63, 0.46, 0.52),  # E4
        (0.54, 293.66, 0.50, 0.62),  # D4
    ]
    for st, fr, du, am in notes:
        add_bell_note(buf, st, fr, du, amp=am, bright=0.28)
    add_bell_note(buf, 0.54, 146.83, 0.50, amp=0.42, bright=0.12)  # D3
    save_wav("sfx_gameover.wav", buf, peak=0.84)


def main():
    gen_sfx_shoot()
    gen_sfx_hit()
    gen_sfx_orb_hit()
    gen_sfx_hurt()
    gen_sfx_pickup()
    gen_sfx_levelup()
    gen_sfx_win()
    gen_sfx_gameover()


if __name__ == "__main__":
    main()
