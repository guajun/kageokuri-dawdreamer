"""Complete 144-bar DrumSep-verified drum transcription compiled into DAWDreamer trigger lanes and GM MIDI."""
from __future__ import annotations
from typing import Dict, List, Tuple
import numpy as np
from src.config import AUTO_LEN, STEP16_SEC
from src.score.theory import Note, bar_time, sec_to_tick

# Standard General MIDI drum note numbers for MIDI export
GM_MAP = {
    "kick": 36, "snare": 38, "clap": 39, "bsnare": 40,
    "ch": 42, "oh": 46, "crash": 49, "ride": 51, "perc": 37, "tom": 45,
}

# Hit tuple: (bar, step16, vel_0_to_1)
DrumHit = Tuple[int, float, float]

def build_drum_hits() -> Dict[str, List[DrumHit]]:
    hits: Dict[str, List[DrumHit]] = {k: [] for k in GM_MAP}

    def add(kind: str, bar: int, s16: float, vel: float = 0.9):
        hits[kind].append((bar, s16, max(0.05, min(1.0, vel))))

    for cyc in [0, 64]:
        # --- PRE-BUILD PICKUP FILL (B16 / B80) — verified from DrumSep hh/snare ---
        b16 = 16 + cyc
        for s, v in [(8, 0.72), (10, 0.60), (10.5, 0.48), (12, 0.56), (14, 0.74)]:
            add("ch", b16, s, v)
        for s, v in [(11, 0.58), (12, 0.54), (14, 0.48)]:
            add("perc", b16, s, v)

        # --- BUILD 1 (B17-B24) / BUILD 3 (B81-B88) — verified bar-by-bar via 6-stem DrumSep ---
        # B17-B20: Sub impact boom (in fx_risers) + exact 2-bar repeating syncopated Future Bass clap/rim groove!
        add("crash", 17 + cyc, 0, 0.58)
        # B17 / B81
        add("ch",   17 + cyc, 4,    0.58)
        add("clap", 17 + cyc, 6,    0.64)
        add("clap", 17 + cyc, 8,    0.84)
        add("clap", 17 + cyc, 11.5, 0.72)
        add("ch",   17 + cyc, 12,   0.58)
        # B18 / B82
        add("clap", 18 + cyc, 0,    0.54)
        add("clap", 18 + cyc, 2,    0.86)
        add("clap", 18 + cyc, 4,    0.94)
        add("clap", 18 + cyc, 8,    0.96)
        add("clap", 18 + cyc, 12,   0.92)
        add("clap", 18 + cyc, 15.5, 0.64)
        for s in [0, 5, 6, 7]:
            add("ch", 18 + cyc, s, 0.44)
        # B19 / B83
        add("ch",   19 + cyc, 0,    0.48)
        add("ch",   19 + cyc, 2,    0.48)
        add("ch",   19 + cyc, 6,    0.72)
        add("clap", 19 + cyc, 8,    0.88)
        add("clap", 19 + cyc, 11.5, 0.74)
        # B20 / B84
        add("clap", 20 + cyc, 0,    0.62)
        add("clap", 20 + cyc, 2,    0.84)
        add("clap", 20 + cyc, 4,    0.88)
        add("clap", 20 + cyc, 8,    0.94)
        add("clap", 20 + cyc, 12,   0.92)
        add("clap", 20 + cyc, 15.5, 0.60)

        # B21-B22: PURE 4-on-floor punchy Kick (calibrated velocity vs B18-20 claps!) + crisp clap/hat accents
        for i in range(2):
            bar = 21 + cyc + i
            for s in [0, 4, 8, 12]:
                add("kick", bar, s, 0.68 + 0.03 * i)
            if i == 0:
                for s, v in [(2, 0.62), (4, 0.50), (6, 0.64), (8, 0.58)]:
                    add("clap", bar, s, v)
            else:
                for s, v in [(0, 0.72), (4, 0.64), (8, 0.58)]:
                    add("clap", bar, s, v)
            for s, v in [(10, 0.66), (12, 0.50), (14, 0.64)]:
                add("ch", bar, s, v)

        # B23: 1/8th punchy Kicks + continuous 1/16th rising crisp hi-hat/snare tick rush!
        b23 = 23 + cyc
        for s in range(0, 16, 2):
            add("kick", b23, s, 0.66)
        add("clap", b23, 8, 0.66)
        for s in range(0, 16):
            add("ch", b23, s, 0.58 + 0.015 * s)

        # B24 / B88: Downbeat kick + rapid 1/16th high roll s00..s07 + crisp mid-high tom accents s02,s04,s06,s08,s12!
        b24 = 24 + cyc
        add("kick", b24, 0, 0.66)
        for s in [0, 1, 2, 3, 4, 5, 7]:
            add("ch", b24, s, 0.64)
        for s, v in [(2, 0.62), (4, 0.58), (6, 0.56), (8, 0.72), (12, 0.86)]:
            add("tom", b24, s, v)
        add("clap", b24, 8, 0.60)
        add("ch",   b24, 13, 0.55)

        # --- DROP 1A (B25-B40) / DROP 2A (B89-B104) ---
        # Exact 4-bar Future Bass half-time groove with DrumSep-verified OH-on-kick + crisp trap CH pattern!
        for rep in range(4):
            b = 25 + cyc + rep * 4
            if rep in (0, 2):
                add("crash", b + 0, 0, 0.68)

            # Bar +0: Kick+OH on s00, s12 | Huge Snare on s08 | exact CH ticks
            add("kick",  b + 0, 0,  1.00)
            add("oh",    b + 0, 0,  0.76)
            add("snare", b + 0, 8,  1.00)
            add("kick",  b + 0, 12, 0.96)
            add("oh",    b + 0, 12, 0.74)
            for s, v in [(3, 0.44), (4, 0.46), (6, 0.54), (8, 0.46), (10, 0.54), (15, 0.46)]:
                add("ch", b + 0, s, v)

            # Bar +1: Kick+OH on s04 | Huge Snare on s08 | exact CH ticks
            add("kick",  b + 1, 4,  0.98)
            add("oh",    b + 1, 4,  0.74)
            add("snare", b + 1, 8,  1.00)
            for s, v in [(0, 0.42), (2, 0.46), (3, 0.48), (8, 0.52), (10, 0.46), (11, 0.48), (12, 0.48), (14, 0.44)]:
                add("ch", b + 1, s, v)

            # Bar +2: Kick+OH on s00, s06, s12 | Huge Snare on s08 | exact CH ticks
            add("kick",  b + 2, 0,  1.00)
            add("oh",    b + 2, 0,  0.72)
            add("kick",  b + 2, 6,  0.94)
            add("oh",    b + 2, 6,  0.74)
            add("snare", b + 2, 8,  1.00)
            add("kick",  b + 2, 12, 0.96)
            add("oh",    b + 2, 12, 0.74)
            for s, v in [(3, 0.46), (4, 0.50), (10, 0.52), (15, 0.44)]:
                add("ch", b + 2, s, v)

            # Bar +3: Kick+OH on s02, s04, (s12 on reps 0,2) | Huge Snare on s08
            add("kick",  b + 3, 2,  0.94)
            add("oh",    b + 3, 2,  0.72)
            add("kick",  b + 3, 4,  0.98)
            add("oh",    b + 3, 4,  0.72)
            add("snare", b + 3, 8,  1.00)
            if rep in (0, 2):
                add("kick", b + 3, 12, 0.94)
                add("oh",   b + 3, 12, 0.68)
                for s, v in [(0, 0.44), (8, 0.48), (10, 0.52), (14, 0.52)]:
                    add("ch", b + 3, s, v)
            elif rep == 1:
                # Bar 32 / 96 clean break letting Kawaii lead ascending run shine (NO fake snare fill!)
                for s, v in [(0, 0.44), (8, 0.46), (10, 0.52), (12, 0.54), (14, 0.58)]:
                    add("ch", b + 3, s, v)
            else:
                # Bar 40 / 104 clean break into Build 2 (light s14 snare pickup only, NO 4-hit fill!)
                add("snare", b + 3, 14, 0.50)
                for s, v in [(0, 0.42), (6, 0.44), (10, 0.46), (12, 0.48)]:
                    add("ch", b + 3, s, v)

        # --- BUILD 2 (B41-B48) / BUILD 4 (B105-B112) — verified bar-by-bar via 6-stem DrumSep ---
        add("crash", 41 + cyc, 0, 0.56)
        # B41 / B105: Sub impact (fx_risers) + exact clap/rim accents
        add("clap", 41 + cyc, 4,    0.72)
        add("ch",   41 + cyc, 6,    0.66)
        add("clap", 41 + cyc, 8,    0.94)
        add("clap", 41 + cyc, 11.5, 0.66)
        if cyc == 64:
            add("clap", 41 + cyc, 12, 0.76)
        # B42 / B106
        for s, v in [(0, 0.82), (2, 0.68), (4, 0.94), (8, 0.98), (12, 0.82), (15.5, 0.54)]:
            add("clap", 42 + cyc, s, v)
        for s, v in [(2, 0.46), (12, 0.50)]:
            add("ch", 42 + cyc, s, v)
        # B43 / B107
        for s, v in [(0, 0.92), (4, 0.68), (8, 0.90), (11.5, 0.68), (12, 0.94)]:
            add("clap", 43 + cyc, s, v)
        add("ch", 43 + cyc, 6, 0.72)
        # B44 / B108: Claps s00,s04,s08 + descending 6-hit tom/kick fill s10..s15!
        for s, v in [(0, 0.74), (4, 0.94), (8, 0.92)]:
            add("clap", 44 + cyc, s, v)
        add("ch", 44 + cyc, 2, 0.66)
        b44 = 44 + cyc
        add("tom",  b44, 10, 0.86)
        add("tom",  b44, 11, 0.76)
        add("tom",  b44, 12, 0.82)
        add("tom",  b44, 13, 0.92)
        add("kick", b44, 14, 0.90)
        add("tom",  b44, 14, 0.72)
        add("kick", b44, 15, 0.94)

        # B45-B46 / B109-B110 (01:11.30-01:14.50): MASSIVE 4-on-floor 183Hz Build Snare + exact syncopated hh/perc!
        for i in range(2):
            bar = 45 + cyc + i
            if i == 0:
                add("kick", bar, 0, 0.92) # downbeat kick on B45 s00 only (B46 has ZERO sub kick!)
            for s in [0, 4, 8, 12]:
                add("bsnare", bar, s, 0.98)
            hh_steps = [3, 6, 10, 14, 15] if i == 0 else [3, 6, 10, 13, 14, 15]
            for s in hh_steps:
                add("perc", bar, s, 0.50)
                add("ch",   bar, s, 0.64)

        # B47 / B111 (01:14.50-01:16.10): 1/8th MASSIVE 183Hz Build Snare (8 hits) + 1/16th crisp hats + s00 kick
        b47 = 47 + cyc
        add("kick", b47, 0, 0.88)
        for s in range(0, 16, 2):
            add("bsnare", b47, s, 0.96)
        for s in range(0, 16):
            add("ch", b47, s, 0.64 if s % 2 == 0 else 0.54)

        # B48 / B112 (01:16.10-01:17.70): Kick+Snare s00, high-passed fast roll s02..s07, crisp accent s08!
        b48 = 48 + cyc
        add("kick",   b48, 0, 0.94)
        add("bsnare", b48, 0, 0.90)
        for s, v in [(2.0, 0.92), (2.5, 0.85), (3.0, 0.84), (4.0, 0.86), (5.0, 0.76), (5.5, 0.86), (6.5, 0.90), (7.0, 0.84)]:
            add("bsnare", b48, s, v)
        for s, v in [(0, 0.72), (2, 0.82), (4, 0.66), (5.5, 0.72), (6.75, 0.60)]:
            add("ch", b48, s, v)
        add("snare",  b48, 8, 0.72)

        # --- DROP 1B (B49-B64) / DROP 2B (B113-B128) — verified via 6-stem DrumSep (ZERO fake rides!) ---
        for i in range(15): # B49..B63
            bar = 49 + cyc + i
            add("kick",  bar, 0, 1.00)
            add("oh",    bar, 0, 0.76)   # 150ms bright open hat layered on beat 1 kick!
            add("kick",  bar, 8, 0.86)   # -3dB softer kick layered with giant beat 3 snare!
            add("snare", bar, 8, 1.00)
            if i in (0, 8):
                add("crash", bar, 0, 0.72)
            # Exact DrumSep-verified crisp trap hi-hat pattern (s04, s06, s08, s12)
            if i > 0:
                add("ch", bar, 4, 0.56)
            add("ch", bar, 6,  0.62)
            add("ch", bar, 8,  0.64)
            add("ch", bar, 12, 0.54)

        # B64 / B128: Kick drops out! Exact 4 snare accents (s00, s06, s08, s12) verified in DrumSep!
        b64 = 64 + cyc
        add("snare", b64, 0,  0.86)
        add("ch",    b64, 0,  0.62)
        add("snare", b64, 6,  0.68)
        add("snare", b64, 8,  0.88)
        add("snare", b64, 12, 0.84)

        # Bar 65 / Bar 129: Warm Downbeat Impact Kick + delicate soft crash air (balanced 5-14kHz!)
        add("kick",  65 + cyc, 0, 0.76)
        add("crash", 65 + cyc, 0, 0.36)

    return hits

def drum_hits_to_midi(hits: Dict[str, List[DrumHit]]) -> List[Note]:
    notes: List[Note] = []
    for kind, lst in hits.items():
        pitch = GM_MAP[kind]
        for bar, s16, vel in lst:
            notes.append(Note(pitch, bar_time(bar, s16), 0.08, max(1, min(127, int(round(vel * 127))))))
    return sorted(notes, key=lambda x: x.start_sec)

def render_drums_automation(hits: Dict[str, List[DrumHit]]) -> Dict[str, np.ndarray]:
    """Convert symbolic drum hit list into 96-PPQN pulse trigger lanes, build-snare & tom pitch curves."""
    lanes = {f"t_{k}": np.zeros(AUTO_LEN, dtype=np.float32) for k in GM_MAP}

    for kind, lst in hits.items():
        arr = lanes[f"t_{kind}"]
        for bar, s16, vel in lst:
            k0 = sec_to_tick(bar_time(bar, s16))
            # 4-tick pulse (16.7ms) reliably crosses BUFFER_SIZE=128 blocks while keeping 1/32nd hits distinct!
            arr[k0:min(AUTO_LEN, k0 + 4)] = np.maximum(arr[k0:min(AUTO_LEN, k0 + 4)], vel)

    # Build Snare pitch automation: rock-solid 183Hz body across B45-47 / B109-111,
    # jumping into high-passed ~950Hz fast roll ONLY in B48 / B112 s01.5..s07.5!
    bs_pitch = np.full(AUTO_LEN, 183.0, dtype=np.float32)
    for b_roll in [48, 112]:
        k0 = sec_to_tick(bar_time(b_roll, 1.5))
        k1 = sec_to_tick(bar_time(b_roll, 8.0))
        if k1 > k0:
            bs_pitch[k0:k1] = np.linspace(920.0, 1080.0, k1 - k0, dtype=np.float32)

    # Tom pitch automation:
    # - B24 / B88 pre-drop fill: 193Hz -> 312Hz -> 322Hz tight mid-high toms
    # - B44 / B108 descending 6-hit tom fill: 245Hz -> 205Hz -> 170Hz -> 138Hz -> 108Hz!
    tom_pitch = np.full(AUTO_LEN, 145.0, dtype=np.float32)
    for cyc in [0, 64]:
        k0 = sec_to_tick(bar_time(24 + cyc, 0))
        k1 = sec_to_tick(bar_time(24 + cyc, 7.5))
        k2 = sec_to_tick(bar_time(25 + cyc, 0))
        tom_pitch[k0:k1] = 195.0
        tom_pitch[k1:k2] = 315.0

        for s0, s1, hz in [(9.5, 10.7, 245.0), (10.7, 11.7, 205.0), (11.7, 12.7, 170.0), (12.7, 13.7, 138.0), (13.7, 15.5, 108.0)]:
            a, b_idx = sec_to_tick(bar_time(44 + cyc, s0)), sec_to_tick(bar_time(44 + cyc, s1))
            tom_pitch[a:b_idx] = hz

    lanes["bs_pitch"] = bs_pitch
    lanes["tom_pitch"] = tom_pitch
    return lanes
