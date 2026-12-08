"""Complete 144-bar drum transcription compiled into DAWDreamer trigger lanes and GM MIDI."""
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
        # --- PRE-BUILD PICKUP FILL (B16 / B80) ---
        b16 = 16 + cyc
        for s, v in [(10, 0.55), (11, 0.65), (12, 0.78), (14, 0.85)]:
            add("perc", b16, s, v)
            add("ch",   b16, s, v * 0.65)

        # --- BUILD 1 (B17-B24) / BUILD 3 (B81-B88) ---
        # B17-B20: Opening kick on B17 s00 + syncopated Future Bass clap/perc/hat groove
        add("kick",  17 + cyc, 0, 0.88)
        add("crash", 17 + cyc, 0, 0.72)
        for i in range(4):
            bar = 17 + cyc + i
            # Syncopated clap/perc accents matching drum_grid.json
            for s in [0, 4, 6, 8, 12]:
                add("clap", bar, s, 0.52 + 0.05 * i)
            for s in [2, 5, 7, 10, 14, 15]:
                add("perc", bar, s, 0.42 + 0.04 * i)
            for s in range(0, 16, 2):
                add("ch", bar, s, 0.55 if s % 4 == 0 else 0.38)
            add("oh", bar, 14, 0.42)

        # B21-B22: 4-on-the-floor Kicks + solid 183Hz 1/4 Build Snare + crisp offbeat hats
        for i in range(2):
            bar = 21 + cyc + i
            for s in [0, 4, 8, 12]:
                add("kick",   bar, s, 0.90 + 0.04 * i)
                add("bsnare", bar, s, 0.88 + 0.05 * i)
            for s in [2, 6, 10, 14]:
                add("perc", bar, s, 0.46)
                add("ch",   bar, s, 0.62)
            for s in [0, 4, 8, 12]:
                add("ch", bar, s, 0.52)

        # B23: 1/8th Kicks + 1/8th 183Hz Build Snare
        b23 = 23 + cyc
        for s in range(0, 16, 2):
            add("kick",   b23, s, 0.88)
            add("bsnare", b23, s, 0.92 + 0.005 * s)
        for s in range(0, 16):
            add("ch",     b23, s, 0.55 + 0.015 * s)

        # B24: Kick on s00 + high-passed fast roll on s02..s07 + beat 3 accent + pickup kick on s15!
        b24 = 24 + cyc
        add("kick",  b24, 0,  0.90)
        for s in [2.0, 2.5, 3.0, 4.0, 5.0, 5.5, 6.5, 7.0]:
            add("bsnare", b24, s, 0.85)
        add("snare", b24, 8,  0.84)
        add("tom",   b24, 12, 0.78)
        add("kick",  b24, 15, 0.94)

        # --- DROP 1A (B25-B40) / DROP 2A (B89-B104) ---
        # Exact 4-bar Future Bass half-time groove repeating 4 times!
        for rep in range(4):
            b = 25 + cyc + rep * 4
            # Crash on 8-bar downbeats (B25, B33, B89, B97)
            if rep in (0, 2):
                add("crash", b + 0, 0, 0.88)

            # Bar +0: Kick on s00, s12 | Huge Snare on s08
            add("kick",  b + 0, 0,  1.00)
            add("snare", b + 0, 8,  1.00)
            add("kick",  b + 0, 12, 0.96)
            for s in [0, 4, 6, 8, 10, 12, 15]:
                add("ch", b + 0, s, 0.62 if s % 4 == 0 else 0.45)
            add("oh", b + 0, 14, 0.50)

            # Bar +1: Kick on s04 | Huge Snare on s08
            add("kick",  b + 1, 4,  0.98)
            add("snare", b + 1, 8,  1.00)
            for s in [0, 2, 3, 4, 8, 10, 11, 12, 14]:
                add("ch", b + 1, s, 0.58 if s % 2 == 0 else 0.36)
            add("oh", b + 1, 6, 0.48)

            # Bar +2: Kick on s00, s06, s12 | Huge Snare on s08
            add("kick",  b + 2, 0,  1.00)
            add("kick",  b + 2, 6,  0.92)
            add("snare", b + 2, 8,  1.00)
            add("kick",  b + 2, 12, 0.96)
            for s in [0, 3, 4, 6, 10, 12, 15]:
                add("ch", b + 2, s, 0.58 if s % 4 == 0 else 0.42)

            # Bar +3: Kick on s02, s04, (s12 except B32/B40) | Snare on s08 (+ fills on B32/B40)
            add("kick",  b + 3, 2,  0.92)
            add("kick",  b + 3, 4,  0.98)
            add("snare", b + 3, 8,  1.00)
            if rep in (0, 2):
                add("kick", b + 3, 12, 0.94)
            elif rep == 1:
                # Bar 32 / 96 fill into second 8 bars
                add("perc",  b + 3, 14, 0.68)
                add("snare", b + 3, 15, 0.85)
            else:
                # Bar 40 / 104 turnaround snare fill into Build 2
                for s, v in [(10, 0.65), (11, 0.72), (12, 0.80), (14, 0.88)]:
                    add("snare", b + 3, s, v)
            for s in [0, 2, 4, 8, 10, 11, 12, 14]:
                add("ch", b + 3, s, 0.55 if s % 2 == 0 else 0.36)

        # --- BUILD 2 (B41-B48) / BUILD 4 (B105-B112) ---
        add("kick",  41 + cyc, 0, 0.88)
        add("crash", 41 + cyc, 0, 0.70)
        for i in range(4):
            bar = 41 + cyc + i
            for s in [0, 4, 6, 8, 12]:
                add("clap", bar, s, 0.56 + 0.05 * i)
            for s in [2, 5, 7, 10, 14]:
                add("perc", bar, s, 0.45 + 0.04 * i)
            for s in [0, 4, 6, 8, 11, 12, 15]:
                add("ch", bar, s, 0.50)
        # Bar 44 / 108 exact 6-hit descending tom/kick fill (70.70s-71.30s) launching into Build 2 snare!
        b44 = 44 + cyc
        add("tom",  b44, 10, 0.88)
        add("tom",  b44, 11, 0.76)
        add("tom",  b44, 12, 0.82)
        add("tom",  b44, 13, 0.92)
        add("kick", b44, 14, 0.92)
        add("tom",  b44, 14, 0.72)
        add("kick", b44, 15, 0.96)

        # B45-B46 / B109-B110 (01:11.30-01:14.50): MASSIVE 4-on-floor 183Hz Build Snare + syncopated perc/hats!
        for i in range(2):
            bar = 45 + cyc + i
            if i == 0:
                add("kick", bar, 0, 0.96) # downbeat punch kick on B45 s00 only (B46 has NO sub kick!)
            for s in [0, 4, 8, 12]:
                add("bsnare", bar, s, 0.98)
            # Crisp syncopated 624Hz rim/perc & hat accents between the giant 1/4 build snares
            for s in [3, 6, 10, 14, 15]:
                add("perc", bar, s, 0.56)
            for s in [0, 4, 6, 8, 10, 12, 14]:
                add("ch", bar, s, 0.54)

        # B47 / B111 (01:14.50-01:16.10): 1/8th-note MASSIVE 183Hz Build Snare (8 exact hits!) + B47 s00 kick
        b47 = 47 + cyc
        add("kick", b47, 0, 0.94)
        for s in range(0, 16, 2):
            add("bsnare", b47, s, 0.96)
            add("ch",     b47, s, 0.62)

        # B48 / B112 (01:16.10-01:17.70): Kick+Snare on s00, high-passed fast roll s02..s07, accent on s08 (F5->Ab5 call)!
        b48 = 48 + cyc
        add("kick",   b48, 0, 0.96)
        add("bsnare", b48, 0, 0.92)
        for s, v in [(2.0, 0.92), (2.5, 0.85), (3.0, 0.84), (4.0, 0.86), (5.0, 0.76), (5.5, 0.86), (6.5, 0.90), (7.0, 0.84)]:
            add("bsnare", b48, s, v)
        add("snare",  b48, 8, 0.88) # accents F5 call!

        # --- DROP 1B (B49-B64) / DROP 2B (B113-B128) ---
        # Massive Anthem Drop: Kick on Beat 1 (s00) AND Beat 3 (s08) + Huge Layered Snare on Beat 3 (s08)!
        for i in range(15): # B49..B63
            bar = 49 + cyc + i
            add("kick",  bar, 0, 1.00)
            add("kick",  bar, 8, 0.96)
            add("snare", bar, 8, 1.00)
            # Crash on B49, B57 (every 8 bars) + bright half-time ride/hat wash!
            if i in (0, 8):
                add("crash", bar, 0, 0.95)
            # Crisp driving hi-hat / ride pattern matching drum_grid: H[H...|H.H.|H...|H...]
            add("ride", bar, 0,  0.65)
            add("ride", bar, 4,  0.72)
            add("ch",   bar, 6,  0.58)
            add("ride", bar, 8,  0.65)
            add("oh",   bar, 12, 0.66)
            add("ch",   bar, 14, 0.45)

        # B64 / B128: Kick drops out! Dramatic snare accents + build into Breakdown 2 / Outro
        b64 = 64 + cyc
        add("snare", b64, 0,  0.86)
        add("snare", b64, 8,  0.90)
        add("snare", b64, 12, 0.94)
        add("oh",    b64, 0,  0.60)
        add("oh",    b64, 8,  0.60)

        # Bar 65 / Bar 129: Downbeat Impact Kick + Crash into Breakdown 2 / Outro!
        add("kick",  65 + cyc, 0, 0.94)
        add("crash", 65 + cyc, 0, 0.90)

    return hits

def drum_hits_to_midi(hits: Dict[str, List[DrumHit]]) -> List[Note]:
    notes: List[Note] = []
    for kind, lst in hits.items():
        pitch = GM_MAP[kind]
        for bar, s16, vel in lst:
            notes.append(Note(pitch, bar_time(bar, s16), 0.08, max(1, min(127, int(round(vel * 127))))))
    return sorted(notes, key=lambda x: x.start_sec)

def render_drums_automation(hits: Dict[str, List[DrumHit]]) -> Dict[str, np.ndarray]:
    """Convert symbolic drum hit list into 96-PPQN pulse trigger lanes & build-snare pitch ramp."""
    lanes = {f"t_{k}": np.zeros(AUTO_LEN, dtype=np.float32) for k in GM_MAP}

    for kind, lst in hits.items():
        arr = lanes[f"t_{kind}"]
        for bar, s16, vel in lst:
            k0 = sec_to_tick(bar_time(bar, s16))
            # 4-tick pulse (16.7ms) hits 11 consecutive 64-sample blocks while leaving 33ms gap even on 1/32nd rolls!
            arr[k0:min(AUTO_LEN, k0 + 4)] = np.maximum(arr[k0:min(AUTO_LEN, k0 + 4)], vel)

    # Build Snare pitch automation: rock-solid 183Hz body across B21-23 / B45-47 / B85-87 / B109-111,
    # jumping into high-passed ~950Hz fast roll ONLY in B24 / B48 / B88 / B112 s01.5..s07.5!
    bs_pitch = np.full(AUTO_LEN, 183.0, dtype=np.float32)
    for b_roll in [24, 48, 88, 112]:
        k0 = sec_to_tick(bar_time(b_roll, 1.5))
        k1 = sec_to_tick(bar_time(b_roll, 8.0))
        if k1 > k0:
            bs_pitch[k0:k1] = np.linspace(920.0, 1080.0, k1 - k0, dtype=np.float32)

    lanes["bs_pitch"] = bs_pitch
    return lanes
