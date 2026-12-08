"""Symbolic bass score & sample-accurate 50ms-verified pitch-dive automation for 808 Sub and Drop 1B Reese Bass."""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from src.config import AUTO_LEN, STEP16_SEC
from src.score.theory import Note, n, midi_to_hz, bar_time, sec_to_tick

# Event: (bar, step16, dur16, start_note, vel, end_note_or_None, bend_start_frac)
BassEvent = Tuple[int, float, float, str, int, str | None, float]

def build_sub808_events() -> List[BassEvent]:
    """Drop 1A (B25-B40) & Drop 2A (B89-B104) 808 sub bass verified to 25ms/50ms on htdemucs_ft bass stem."""
    events: List[BassEvent] = []
    for cycle_off in [0, 64]:
        for rep in range(4):
            b = 25 + cycle_off + rep * 4
            # Bar +0 s00..s04.1: Gb1 -> Db1 (-7st perfect-fifth dive over s02.0..s04.0), then CLEAN SILENCE s04.5..s12.2!
            events.append((b + 0, 0.0,  4.1, "Gb1", 122, "Db1", 0.48))
            # Bar +0 s12.2..s14.0: upward scoop Bb1 -> Db2, then Db2 sustained cleanly across all of Bar +1!
            events.append((b + 0, 12.2, 1.9, "Bb1", 118, "Db2", 0.10))
            events.append((b + 0, 14.0, 17.8,"Db2", 122, None,  1.0))
            # Bar +2 s00..s04.1: Ab1 held clean -> CLEAN 60ms GATE-OFF (silence s04.5..s06.0, NO dip!)
            events.append((b + 2, 0.0,  4.1, "Ab1", 120, None,  1.0))
            # Bar +2 s06..s08.1: Ab1 punch -> CLEAN GATE-OFF (silence s08.5..s09.8)
            events.append((b + 2, 6.0,  2.1, "Ab1", 116, None,  1.0))
            # Bar +2 s10.0..s12.0: Iconic instant full-level octave pop UP to Ab2!
            events.append((b + 2, 10.0, 2.0, "Ab2", 122, None,  1.0))
            # Bar +2 s12.2..s14.0: upward scoop A1 -> Bb1 -> sustains into Bar +3!
            events.append((b + 2, 12.2, 1.9, "A1",  116, "Bb1", 0.10))
            if rep == 3:
                # Bar 40 / 104: sustains Bb1 continuously all the way through bar 40 into Build 2!
                events.append((b + 2, 14.0, 17.9, "Bb1", 120, None, 1.0))
            else:
                # Holds Bb1 cleanly through B+3 s08.1, then CLEAN 60ms GATE-OFF (silence s08.5..s12.0, NO Eb1 drop!)
                events.append((b + 2, 14.0, 10.1, "Bb1", 122, None, 1.0))
                if rep != 1:
                    # Bar +3 beat 4 pickup Bb1 (omitted on B32/B96 clean break!)
                    events.append((b + 3, 12.0, 3.9, "Bb1", 118, None, 1.0))
    return events

def build_reese_events() -> List[BassEvent]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) 16-bar Reese/Sub bass (zero Build2 sub drone!)."""
    roots_1b = [
        "Gb1", "Ab1", "F1",  "Bb1",
        "Gb1", "Ab1", "Db2", "Bb1",
        "Gb1", "Ab1", "F1",  "Bb1",
        "Eb1", "F1",  "Bb1", "Bb1",
    ]
    events: List[BassEvent] = []
    for cycle_off in [0, 64]:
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
