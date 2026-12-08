"""Symbolic lead melodies & expressive glide curves for Kawaii Lead and Anthem Lead."""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from src.config import AUTO_LEN, BAR_SEC, STEP16_SEC
from src.score.theory import Note, n, midi_to_hz, bar_time, sec_to_tick

# Event format: (bar, step16, dur16, pitch_name, vel, glide_ms, end_pitch_name_or_None)
# If end_pitch_name is given, pitch glides smoothly from pitch_name -> end_pitch_name over the last part of note!
LeadEvent = Tuple[int, float, float, str, int, float, str | None]

def _kawaii_4bar_motif(start_bar: int, mode: str = "drop") -> List[LeadEvent]:
    """Core 4-bar Kawaii melody appearing in Intro B (B13-16), Build 1 (B17-24), Drop 1A/2A."""
    b = start_bar
    if mode == "introB":
        # From 01_introB_lead.png (B12.75 scoop -> B13-B16): bright expressive entrance!
        return [
            (b - 1, 12, 3.8, "Gb5", 92,  20.0, "Bb4"), # dramatic downward swoop entering B13!
            (b + 0, 0,  3.5, "Bb4", 104, 18.0, None),
            (b + 0, 4,  1.0, "Ab5", 108, 25.0, None),
            (b + 0, 5,  1.0, "Bb5", 112, 15.0, None),
            (b + 0, 6,  2.0, "Ab5", 108, 15.0, None),
            (b + 0, 8,  2.0, "F5",  110, 18.0, None),
            (b + 0, 10, 2.0, "Eb5", 108, 18.0, None),
            (b + 0, 12, 3.8, "Eb5", 112, 15.0, "F5"),  # classic upward scoop Eb5 -> F5!
            (b + 1, 0,  9.5, "F5",  116, 15.0, None),
            (b + 1, 10, 2.0, "Db5", 108, 15.0, None),
            (b + 1, 12, 1.8, "Eb5", 110, 15.0, None),
            (b + 1, 14, 2.0, "Ab5", 116, 18.0, None),
            (b + 2, 0,  3.5, "Eb5", 114, 22.0, None),
            (b + 2, 4,  2.0, "F5",  114, 15.0, None),
            (b + 2, 6,  2.0, "Eb5", 110, 15.0, None),
            (b + 2, 8,  2.0, "Db5", 110, 18.0, None),
            (b + 2, 10, 2.0, "Db5", 108, 15.0, None),
            (b + 2, 12, 3.8, "Bb4", 112, 20.0, None),
            (b + 3, 0,  11.0,"Bb4", 110, 15.0, None),
        ]
    elif mode == "build1":
        # From 02_build1_lead.png (B17-20 and B21-24): energetic crisp syncopated lead
        return [
            (b + 0, 0,  2.0, "F5",  98, 12.0, None),
            (b + 0, 2,  1.8, "Eb5", 96, 12.0, None),
            (b + 0, 4,  1.0, "Ab5", 102, 20.0, None),
            (b + 0, 5,  1.0, "Bb5", 106, 14.0, None),
            (b + 0, 6,  2.0, "Ab5", 102, 14.0, None),
            (b + 0, 8,  2.0, "F5",  104, 15.0, None),
            (b + 0, 10, 2.0, "Eb5", 100, 14.0, None),
            (b + 0, 12, 3.8, "Eb5", 104, 14.0, "F5"),
            (b + 1, 0,  9.5, "F5",  106, 12.0, None),
            (b + 1, 10, 2.0, "Db5", 100, 14.0, None),
            (b + 1, 12, 1.8, "F5",  102, 14.0, None),
            (b + 1, 14, 2.0, "Ab5", 108, 16.0, None),
            (b + 2, 0,  3.6, "Eb5", 104, 20.0, None),
            (b + 2, 4,  2.0, "F5",  104, 14.0, None),
            (b + 2, 6,  1.8, "Eb5", 100, 14.0, "C5"),
            (b + 2, 8,  2.0, "Db5", 102, 16.0, None),
            (b + 2, 10, 2.0, "Eb5", 102, 14.0, None),
            (b + 2, 12, 3.8, "Eb5", 104, 14.0, "F5"),
            (b + 3, 0,  7.5, "F5",  106, 12.0, None),
            (b + 3, 8,  2.0, "Eb5", 98,  14.0, None),
            (b + 3, 10, 2.0, "Db5", 96,  14.0, None),
            (b + 3, 12, 3.5, "Bb4", 98,  18.0, None),
        ]
    else:
        # Drop 1A / Drop 2A iconic bouncy chopped Kawaii lead (from 03_drop1a_p1.png & 04_drop1a_p2.png!)
        return [
            # Bar +0: starts right after kick/chord-dive with snappy Bb5 -> Ab5 glide!
            (b + 0, 2,  1.2, "Bb5", 116, 18.0, None),
            (b + 0, 3.2,2.4, "Ab5", 114, 22.0, None),
            (b + 0, 6,  2.0, "F5",  112, 16.0, None),
            (b + 0, 8.5,2.2, "Eb5", 112, 18.0, None),
            (b + 0, 13, 2.8, "F5",  114, 18.0, None),
            # Bar +1: bright F5 sustained + bouncy syncopated Db5 -> F5 -> Ab5!
            (b + 1, 0,  3.8, "F5",  118, 12.0, None),
            (b + 1, 5,  2.8, "F5",  114, 12.0, None),
            (b + 1, 10, 2.2, "Db5", 112, 16.0, None),
            (b + 1, 13, 1.5, "F5",  114, 14.0, None),
            (b + 1, 14.5,1.5,"Ab5", 118, 16.0, None),
            # Bar +2: bouncy Eb5 -> F5 -> Db5 -> Eb5 -> F5!
            (b + 2, 1.5,2.2, "Eb5", 114, 18.0, None),
            (b + 2, 4,  1.8, "F5",  116, 14.0, None),
            (b + 2, 8,  2.2, "Db5", 112, 16.0, None),
            (b + 2, 10.2,1.8,"Eb5", 112, 14.0, None),
            (b + 2, 13, 2.8, "F5",  116, 16.0, None),
            # Bar +3: punchy F5 stabs -> Db5 -> Bb4 turnaround!
            (b + 3, 0,  1.8, "F5",  114, 12.0, None),
            (b + 3, 5,  2.6, "F5",  114, 12.0, None),
            (b + 3, 9,  2.2, "Db5", 110, 14.0, None),
            (b + 3, 13, 2.5, "Bb4", 112, 16.0, None),
        ]

def build_kawaii_lead_events() -> List[LeadEvent]:
    events: List[LeadEvent] = []
    for cycle_off in [0, 64]:
        # Intro B (B13-16) / Break 2B (B77-80)
        events.extend(_kawaii_4bar_motif(13 + cycle_off, "introB"))
        # Build 1 (B17-24) / Build 3 (B81-88)
        events.extend(_kawaii_4bar_motif(17 + cycle_off, "build1"))
        # Second half of Build 1 (B21-24): cut final bar beat 3 for pre-drop silence/fill!
        b2 = [e for e in _kawaii_4bar_motif(21 + cycle_off, "build1") if not (e[0] == 24 + cycle_off and e[1] >= 8)]
        events.extend(b2)
        # Drop 1A (B25-40) / Drop 2A (B89-104)
        for rep in range(4):
            base = 25 + cycle_off + rep * 4
            m = _kawaii_4bar_motif(base, "drop")
            if rep == 1:
                # Bar 32 / 96: replace turnaround with iconic ascending scale run Ab4 -> Bb4 -> C5 -> Db5 -> Eb5!
                m = [e for e in m if not (e[0] == base + 3 and e[1] >= 8)]
                m.extend([
                    (base + 3, 8,  2.0, "Ab4", 110, 18.0, None),
                    (base + 3, 10, 2.0, "Bb4", 114, 16.0, None),
                    (base + 3, 12, 1.5, "C5",  116, 14.0, None),
                    (base + 3, 13.5,1.5,"Db5", 118, 14.0, None),
                    (base + 3, 15, 1.2, "Eb5", 120, 12.0, None),
                ])
            elif rep == 3:
                # Bar 40 / 104: resolve onto held Bb4 into Build 2!
                m = [e for e in m if not (e[0] == base + 3 and e[1] >= 8)]
                m.append((base + 3, 8, 7.5, "Bb4", 108, 18.0, None))
            events.extend(m)
    return events

def build_anthem_lead_events() -> List[LeadEvent]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) soaring anthem melody (from 06/07_drop1b spectrograms!)."""
    # Note: Fundamental sits in Eb4..F5 with loud octave-up supersaw layer (+12st) inside lead_anthem.dsp!
    def _16bar_anthem(start_bar: int) -> List[LeadEvent]:
        b = start_bar
        return [
            # B49: Bb4 (b1-2.5), F4 (b3), Ab4 (b3.5-4)
            (b + 0,  0,  7.5, "Bb4", 116, 22.0, None),
            (b + 0,  8,  3.5, "F4",  112, 18.0, None),
            (b + 0,  12, 3.8, "Ab4", 114, 18.0, None),
            # B50: Bb4 (b1-2.5), Ab4 (b3), F4 (b3.5-4)
            (b + 1,  0,  7.5, "Bb4", 116, 18.0, None),
            (b + 1,  8,  3.5, "Ab4", 114, 18.0, None),
            (b + 1,  12, 3.8, "F4",  112, 18.0, None),
            # B51: Eb5 (b1-1.75), F5 (b2), Eb5 (b2.5), C5 (b3), Eb5 (b3.5-4)
            (b + 2,  0,  3.8, "Eb5", 116, 20.0, None),
            (b + 2,  4,  2.0, "F5",  118, 16.0, None),
            (b + 2,  6,  2.0, "Eb5", 114, 16.0, None),
            (b + 2,  8,  3.5, "C5",  112, 18.0, None),
            (b + 2,  12, 3.8, "Eb5", 116, 18.0, None),
            # B52: F5 (b1-3), Ab4 (b4)
            (b + 3,  0,  11.5,"F5",  116, 20.0, None),
            (b + 3,  12, 3.8, "Ab4", 114, 18.0, None),
            # B53: Bb4 (b1-2.5), F4 (b3), Ab4 (b4)
            (b + 4,  0,  7.5, "Bb4", 116, 18.0, None),
            (b + 4,  8,  3.5, "F4",  112, 18.0, None),
            (b + 4,  12, 3.8, "Ab4", 114, 18.0, None),
            # B54: Bb4 (b1), Db5 (b2), Eb5 (b3), Ab5 (b4)
            (b + 5,  0,  3.8, "Bb4", 116, 18.0, None),
            (b + 5,  4,  3.8, "Db5", 118, 18.0, None),
            (b + 5,  8,  3.8, "Eb5", 120, 18.0, None),
            (b + 5,  12, 3.8, "Ab5", 122, 20.0, None),
            # B55: F5 sustained soaring all the way across B55 into B56 (vivid horizontal bar in 06_drop1b_p1.png!)
            (b + 6,  0,  15.5,"F5",  122, 22.0, None),
            # B56: F5 (b1-3), Ab4 (b4)
            (b + 7,  0,  11.5,"F5",  120, 18.0, None),
            (b + 7,  12, 3.8, "Ab4", 114, 18.0, None),
            # B57: Bb4 (b1-2.5), Ab5 (b3), F5 (b4)
            (b + 8,  0,  7.5, "Bb4", 118, 18.0, None),
            (b + 8,  8,  3.5, "Ab5", 120, 20.0, None),
            (b + 8,  12, 3.8, "F5",  116, 18.0, None),
            # B58: Eb5 (b1-2), Db5 (b3), Eb5 (b4)
            (b + 9,  0,  7.5, "Eb5", 118, 18.0, None),
            (b + 9,  8,  3.5, "Db5", 116, 18.0, None),
            (b + 9,  12, 3.8, "Eb5", 118, 18.0, None),
            # B59: F5 (b1), Ab5 (b2), Eb5 (b3), F5 (b4)
            (b + 10, 0,  3.8, "F5",  118, 16.0, None),
            (b + 10, 4,  3.8, "Ab5", 122, 18.0, None),
            (b + 10, 8,  3.8, "Eb5", 116, 18.0, None),
            (b + 10, 12, 3.8, "F5",  120, 18.0, None),
            # B60: Db5 (b1-2), Bb4 (b3), F5 (b4)
            (b + 11, 0,  7.5, "Db5", 118, 18.0, None),
            (b + 11, 8,  3.5, "Bb4", 116, 18.0, None),
            (b + 11, 12, 3.8, "F5",  120, 18.0, None),
            # B61: Eb5 (b1-3), F5 (b4)
            (b + 12, 0,  11.5,"Eb5", 118, 18.0, None),
            (b + 12, 12, 3.8, "F5",  120, 18.0, None),
            # B62: Ab5 (b1-2), Eb5 (b3), Ab4 (b4)
            (b + 13, 0,  7.5, "Ab5", 122, 20.0, None),
            (b + 13, 8,  3.5, "Eb5", 116, 18.0, None),
            (b + 13, 12, 3.8, "Ab4", 114, 18.0, None),
            # B63: Bb4 (b1-3.5), Ab4 (b3.75)
            (b + 14, 0,  13.0,"Bb4", 118, 20.0, None),
            (b + 14, 13, 2.8, "Ab4", 114, 16.0, None),
            # B64: Bb4 (sustained whole bar resolving into Breakdown 2 / Outro!)
            (b + 15, 0,  15.0,"Bb4", 114, 22.0, None),
        ]
    return _16bar_anthem(49) + _16bar_anthem(113)

def events_to_midi_notes(events: List[LeadEvent]) -> List[Note]:
    return [Note(n(p), bar_time(b, s), d * STEP16_SEC, v) for b, s, d, p, v, _, _ in events]

def render_mono_lead_automation(events: List[LeadEvent], default_hz: float = 698.46) -> dict[str, np.ndarray]:
    """Compile symbolic LeadEvent list (with glides!) into 96-PPQN DAWDreamer automation curves."""
    freq_arr = np.full(AUTO_LEN, default_hz, dtype=np.float32)
    gate_arr = np.zeros(AUTO_LEN, dtype=np.float32)
    vel_arr  = np.zeros(AUTO_LEN, dtype=np.float32)

    sorted_ev = sorted(events, key=lambda e: bar_time(e[0], e[1]))
    prev_midi = None
    prev_end_tick = -999

    for b, s, d, p_start, vel, glide_ms, p_end in sorted_ev:
        t0 = bar_time(b, s)
        t1 = t0 + d * STEP16_SEC
        k0 = sec_to_tick(t0)
        k1 = max(k0 + 1, sec_to_tick(t1))
        m0 = float(n(p_start))
        m1 = float(n(p_end)) if p_end is not None else m0

        # Smooth portamento glide from previous note if close in time (< 150ms)
        glide_ticks = max(1, int(round((glide_ms / 1000.0) * 240.0)))
        if prev_midi is not None and (k0 - prev_end_tick) <= 36 and abs(m0 - prev_midi) > 0.1:
            g_end = min(k1, k0 + glide_ticks)
            if g_end > k0:
                ms = np.linspace(prev_midi, m0, g_end - k0, dtype=np.float32)
                freq_arr[k0:g_end] = 440.0 * (2.0 ** ((ms - 69.0) / 12.0))
                freq_arr[g_end:k1] = midi_to_hz(m0)
            else:
                freq_arr[k0:k1] = midi_to_hz(m0)
        else:
            freq_arr[k0:k1] = midi_to_hz(m0)

        # Explicit intra-note pitch bend / scoop (e.g., Gb5 -> Bb4 or Eb5 -> F5)
        if p_end is not None and k1 > k0 + 2:
            b_start = k0 + int((k1 - k0) * 0.25)
            ms = np.linspace(m0, m1, k1 - b_start, dtype=np.float32)
            freq_arr[b_start:k1] = 440.0 * (2.0 ** ((ms - 69.0) / 12.0))

        # Slight 1-tick retrigger gap between distinct notes so attack envelope stays snappy
        gate_arr[k0:max(k0 + 1, k1 - 1)] = 1.0
        vel_arr[k0:k1] = vel / 127.0

        # Hold final pitch slightly past note end during release tail
        tail_end = min(AUTO_LEN, k1 + 24)
        freq_arr[k1:tail_end] = midi_to_hz(m1)
        prev_midi = m1
        prev_end_tick = k1

    return {"freq_hz": freq_arr, "gate": gate_arr, "vel": vel_arr}
