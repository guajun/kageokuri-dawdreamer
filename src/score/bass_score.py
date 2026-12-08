"""Symbolic bass score & sample-accurate pitch-dive automation for 808 Sub and Drop 1B Reese Bass."""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from src.config import AUTO_LEN, STEP16_SEC
from src.score.theory import Note, n, midi_to_hz, bar_time, sec_to_tick

# Event: (bar, step16, dur16, start_note, vel, end_note_or_None, bend_start_frac)
BassEvent = Tuple[int, float, float, str, int, str | None, float]

def build_sub808_events() -> List[BassEvent]:
    """Drop 1A (B25-B40) & Drop 2A (B89-B104) 808 sub bass with exact pitch dives & octave pops."""
    events: List[BassEvent] = []
    for cycle_off in [0, 64]:
        for rep in range(4):
            b = 25 + cycle_off + rep * 4
            # Bar +0 s00: Gb1 diving down an octave (Gb1 -> B0) over 4.5 steps!
            events.append((b + 0, 0.5, 4.5, "Gb1", 122, "B0",  0.22))
            # Bar +0 s12: scoop B1 -> Db2, sustains across all of Bar +1!
            events.append((b + 0, 12.2, 2.0, "B1",  118, "Db2", 0.05))
            events.append((b + 0, 14.0, 17.8,"Db2", 122, None,  1.0))
            # Bar +2 s00: Ab1 (beats 1-1.75) + quick pitch dip on s04!
            events.append((b + 2, 0.4, 3.6, "Ab1", 120, None,  1.0))
            events.append((b + 2, 4.0, 1.8, "Ab1", 104, "Db1", 0.05))
            # Bar +2 s06: Ab1 hit -> s10: iconic octave jump UP to Ab2!
            events.append((b + 2, 6.2, 1.8, "Ab1", 116, None,  1.0))
            events.append((b + 2, 10.0,2.0, "Ab2", 112, None,  1.0))
            # Bar +2 s12: scoop Ab1 -> Bb1, sustains through Bar +3!
            events.append((b + 2, 12.2,1.8, "Ab1", 116, "Bb1", 0.05))
            if rep == 3:
                # Bar 40 / 104: sustains Bb1 all the way through bar 40 into Build 2!
                events.append((b + 2, 14.0,17.8,"Bb1", 120, None,  1.0))
            else:
                events.append((b + 2, 14.0,9.8, "Bb1", 122, None,  1.0))
                # Quick drop at beat 3 snare
                events.append((b + 3, 8.0, 1.5, "Bb1", 92,  "Eb1", 0.05))
                if rep != 1:
                    # Bar +3 beat 4 pickup Bb1 (omitted on B32/B96 break fill!)
                    events.append((b + 3, 12.2,3.6, "Bb1", 114, None,  1.0))
    return events

def build_reese_events() -> List[BassEvent]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) 16-bar Reese/Sub bass + Build 2/4 low swell."""
    roots_1b = [
        "Gb1", "Ab1", "F1",  "Bb1",
        "Gb1", "Ab1", "Db2", "Bb1",
        "Gb1", "Ab1", "F1",  "Bb1",
        "Eb1", "F1",  "Bb1", "Bb1",
    ]
    events: List[BassEvent] = []
    for cycle_off in [0, 64]:
        # Subtle pulsing low bass entering in Build 2 (B45-B48) / Build 4 (B109-B112)
        for i, rt in enumerate(["Gb1", "Ab1", "Bb1"]):
            events.append((45 + cycle_off + i, 0, 15.8, rt, 64 + i * 10, None, 1.0))
        events.append((48 + cycle_off, 0, 7.8, "Bb1", 86, None, 1.0))

        # Full Drop 1B / Drop 2B 16-bar progression
        for idx, rt in enumerate(roots_1b):
            bar = 49 + cycle_off + idx
            dur = 15.85 if idx < 15 else 15.4
            vel = 124 if idx < 15 else 114
            events.append((bar, 0.0, dur, rt, vel, None, 1.0))
    return events

def bass_events_to_midi(events: List[BassEvent]) -> List[Note]:
    return [Note(n(p0), bar_time(b, s), d * STEP16_SEC, v) for b, s, d, p0, v, _, _ in events]

def render_bass_automation(events: List[BassEvent], default_hz: float = 58.27) -> dict[str, np.ndarray]:
    freq_arr = np.full(AUTO_LEN, default_hz, dtype=np.float32)
    gate_arr = np.zeros(AUTO_LEN, dtype=np.float32)
    vel_arr  = np.zeros(AUTO_LEN, dtype=np.float32)

    for b, s, d, p0, vel, p1, bfrac in sorted(events, key=lambda e: bar_time(e[0], e[1])):
        t0 = bar_time(b, s)
        t1 = t0 + d * STEP16_SEC
        k0 = sec_to_tick(t0)
        k1 = max(k0 + 1, sec_to_tick(t1))
        m0 = float(n(p0))
        m1 = float(n(p1)) if p1 is not None else m0

        if p1 is not None and k1 > k0 + 1:
            kb = k0 + int((k1 - k0) * bfrac)
            freq_arr[k0:kb] = midi_to_hz(m0)
            ms = np.linspace(m0, m1, max(1, k1 - kb), dtype=np.float32)
            freq_arr[kb:k1] = 440.0 * (2.0 ** ((ms - 69.0) / 12.0))
        else:
            freq_arr[k0:k1] = midi_to_hz(m0)

        gate_arr[k0:k1] = 1.0
        vel_arr[k0:k1]  = vel / 127.0
        freq_arr[k1:min(AUTO_LEN, k1 + 16)] = midi_to_hz(m1)

    return {"freq_hz": freq_arr, "gate": gate_arr, "vel": vel_arr}
