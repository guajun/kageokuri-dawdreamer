"""Symbolic lead melodies & expressive glide curves verified via torchcrepe and Harmonic-Product CQT."""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from src.config import AUTO_LEN, BAR_SEC, STEP16_SEC
from src.score.theory import Note, n, midi_to_hz, bar_time, sec_to_tick

# Event format: (bar, step16, dur16, pitch_name, vel, glide_ms, end_pitch_name_or_None)
LeadEvent = Tuple[int, float, float, str, int, float, str | None]

def _kawaii_4bar_motif(start_bar: int, mode: str = "drop") -> List[LeadEvent]:
    """Core 4-bar Kawaii melody appearing in Intro B (B13-16), Build 1 (B17-24), Drop 1A/2A."""
    b = start_bar
    if mode == "introB":
        # Grid-locked onsets (compensating torchcrepe's 40ms window lag) with torchcrepe-verified exact pitches!
        return [
            (b - 1, 12.0, 3.8, "Gb5", 90,  22.0, "Bb4"),
            (b + 0, 0.0,  3.5, "Bb4", 102, 18.0, None),
            (b + 0, 4.0,  1.0, "Ab5", 108, 22.0, None),
            (b + 0, 5.0,  1.0, "Bb5", 112, 15.0, None),
            (b + 0, 6.0,  2.0, "Ab5", 108, 15.0, None),
            (b + 0, 8.0,  2.0, "F5",  112, 16.0, None),
            (b + 0, 10.0, 2.0, "Eb5", 110, 16.0, None),
            (b + 0, 12.0, 3.8, "Eb5", 114, 14.0, "F5"),
            (b + 1, 0.0,  9.8, "F5",  116, 14.0, None),
            (b + 1, 10.0, 2.0, "Db5", 110, 15.0, None),
            (b + 1, 12.0, 2.0, "Eb5", 112, 14.0, "F5"),  # torchcrepe verified upward scoop into F5!
            (b + 1, 14.0, 2.0, "Ab5", 116, 16.0, None),
            (b + 2, 0.0,  3.8, "Eb5", 114, 20.0, None),
            (b + 2, 4.0,  2.0, "F5",  114, 15.0, None),
            (b + 2, 6.0,  4.0, "Eb5", 110, 15.0, None),
            (b + 2, 10.0, 2.0, "Db5", 110, 16.0, None),
            (b + 2, 12.0, 3.8, "Bb4", 112, 18.0, None),
            (b + 3, 0.0,  11.0,"Bb4", 108, 15.0, None),
        ]
    elif mode == "build1":
        # Verified via HPS CQT on Build 1 (B17-20 and B21-24)
        return [
            (b + 0, 0.0,  2.0, "F5",  98,  12.0, None),
            (b + 0, 2.0,  1.8, "Eb5", 96,  12.0, None),
            (b + 0, 4.0,  1.0, "Ab5", 102, 20.0, None),
            (b + 0, 5.0,  1.0, "Bb5", 106, 14.0, None),
            (b + 0, 6.0,  2.0, "Ab5", 102, 14.0, None),
            (b + 0, 8.0,  2.0, "F5",  104, 15.0, None),
            (b + 0, 10.0, 2.0, "Eb5", 100, 14.0, None),
            (b + 0, 12.0, 3.8, "Eb5", 104, 14.0, "F5"),
            (b + 1, 0.0,  9.5, "F5",  106, 12.0, None),
            (b + 1, 10.0, 2.0, "Db5", 100, 14.0, None),
            (b + 1, 12.0, 2.0, "F5",  104, 14.0, None),
            (b + 1, 14.0, 2.0, "Ab5", 108, 16.0, None),
            (b + 2, 0.0,  3.6, "Eb5", 104, 20.0, None),
            (b + 2, 4.0,  2.0, "F5",  104, 14.0, None),
            (b + 2, 6.0,  2.0, "Eb5", 100, 14.0, None),
            (b + 2, 8.0,  2.0, "Db5", 102, 16.0, None),
            (b + 2, 10.0, 2.0, "Eb5", 102, 14.0, None),
            (b + 2, 12.0, 3.8, "Eb5", 104, 14.0, "F5"),
            (b + 3, 0.0,  7.5, "F5",  106, 12.0, None),
            (b + 3, 8.0,  2.0, "Eb5", 98,  14.0, None),
            (b + 3, 10.0, 2.0, "Db5", 96,  14.0, None),
            (b + 3, 12.0, 3.5, "Bb4", 98,  18.0, None),
        ]
    else:
        # Drop 1A / Drop 2A snappy grid-locked chopped Kawaii lead
        return [
            (b + 0, 2.0,  1.0, "Bb5", 116, 16.0, None),
            (b + 0, 3.0,  2.5, "Ab5", 114, 20.0, None),
            (b + 0, 6.0,  2.0, "F5",  112, 16.0, None),
            (b + 0, 8.0,  2.5, "Eb5", 112, 18.0, None),
            (b + 0, 12.0, 3.8, "Eb5", 114, 16.0, "F5"),
            (b + 1, 0.0,  3.8, "F5",  118, 12.0, None),
            (b + 1, 5.0,  2.8, "F5",  114, 12.0, None),
            (b + 1, 10.0, 2.0, "Db5", 112, 16.0, None),
            (b + 1, 12.0, 2.0, "F5",  114, 14.0, None),
            (b + 1, 14.0, 2.0, "Ab5", 118, 16.0, None),
            (b + 2, 1.0,  2.5, "Eb5", 114, 18.0, None),
            (b + 2, 4.0,  2.0, "F5",  116, 14.0, None),
            (b + 2, 8.0,  2.0, "Db5", 112, 16.0, None),
            (b + 2, 10.0, 2.0, "Eb5", 112, 14.0, None),
            (b + 2, 12.0, 3.8, "Eb5", 116, 16.0, "F5"),
            (b + 3, 0.0,  2.0, "F5",  114, 12.0, None),
            (b + 3, 5.0,  2.6, "F5",  114, 12.0, None),
            (b + 3, 9.0,  2.2, "Db5", 110, 14.0, None),
            (b + 3, 12.0, 3.5, "Bb4", 112, 16.0, None),
        ]

def build_kawaii_lead_events() -> List[LeadEvent]:
    events: List[LeadEvent] = []
    for cycle_off in [0, 64]:
        # Intro B (B13-16) / Break 2B (B77-80)
        events.extend(_kawaii_4bar_motif(13 + cycle_off, "introB"))
        # Build 1 (B17-24) / Build 3 (B81-88)
        events.extend(_kawaii_4bar_motif(17 + cycle_off, "build1"))
        # Second half of Build 1 (B21-24) + verified B24 s08..s15 vocal-chop pickup into Drop 1A!
        b2 = [e for e in _kawaii_4bar_motif(21 + cycle_off, "build1") if not (e[0] == 24 + cycle_off and e[1] >= 8)]
        b2.extend([
            (24 + cycle_off, 8.0,  1.8, "Bb5", 104, 14.0, None),
            (24 + cycle_off, 10.0, 1.8, "Bb5", 108, 14.0, None),
            (24 + cycle_off, 13.0, 1.4, "Eb5", 110, 14.0, None),
            (24 + cycle_off, 14.5, 1.3, "Bb5", 114, 14.0, None),
        ])
        events.extend(b2)
        # Drop 1A (B25-40) / Drop 2A (B89-104)
        for rep in range(4):
            base = 25 + cycle_off + rep * 4
            m = _kawaii_4bar_motif(base, "drop")
            if rep == 1:
                # Bar 32 / 96: iconic ascending scale run Ab4 -> Bb4 -> C5 -> Db5 -> Eb5!
                m = [e for e in m if not (e[0] == base + 3 and e[1] >= 8)]
                m.extend([
                    (base + 3, 8.0,  2.0, "Ab4", 110, 18.0, None),
                    (base + 3, 10.0, 2.0, "Bb4", 114, 16.0, None),
                    (base + 3, 12.0, 1.5, "C5",  116, 14.0, None),
                    (base + 3, 13.5, 1.5, "Db5", 118, 14.0, None),
                    (base + 3, 15.0, 1.2, "Eb5", 120, 12.0, None),
                ])
            elif rep == 3:
                # Bar 40 / 104: resolve onto held Bb4 into Build 2!
                m = [e for e in m if not (e[0] == base + 3 and e[1] >= 8)]
                m.append((base + 3, 8.0, 7.5, "Bb4", 108, 18.0, None))
            events.extend(m)
    return events

def build_anthem_lead_events() -> List[LeadEvent]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) soaring anthem melody + B48/B112 F5->Ab5 call.
    Verified bar-by-bar via Harmonic-Product CQT: unified Db4..Bb4 pitch notation (lead_anthem.dsp doubles f0 -> f0*2 = Db5..Bb5!).
    """
    def _16bar_anthem(start_bar: int) -> List[LeadEvent]:
        b = start_bar
        return [
            # B48 / B112 s08..s15: Iconic pre-drop monophonic lead call F5 -> Ab5 (verified in build2_guitar_B44_48.mp3!)
            (b - 1,  8.0,  3.8, "F4",  116, 20.0, None),
            (b - 1,  12.0, 3.8, "Ab4", 120, 18.0, None),
            # B49: Bb4 (b1-2.5), F4 (b3), Ab4 (b4) -> sounds Bb5 -> F5 -> Ab5!
            (b + 0,  0.0,  7.5, "Bb4", 116, 22.0, None),
            (b + 0,  8.0,  3.5, "F4",  112, 18.0, None),
            (b + 0,  12.0, 3.8, "Ab4", 114, 18.0, None),
            # B50: Bb4 (b1-2.5), Ab4 (b3), F4 (b4)
            (b + 1,  0.0,  7.5, "Bb4", 116, 18.0, None),
            (b + 1,  8.0,  3.5, "Ab4", 114, 18.0, None),
            (b + 1,  12.0, 3.8, "F4",  112, 18.0, None),
            # B51: Eb4 -> F4 -> Eb4 -> Db4 -> Eb4 (fixed octave & Db4 verified via HPS CQT!)
            (b + 2,  0.0,  3.8, "Eb4", 116, 20.0, None),
            (b + 2,  4.0,  2.0, "F4",  118, 16.0, None),
            (b + 2,  6.0,  2.0, "Eb4", 114, 16.0, None),
            (b + 2,  8.0,  3.5, "Db4", 114, 18.0, None),
            (b + 2,  12.0, 3.8, "Eb4", 116, 18.0, None),
            # B52: F4 (b1-3), Ab4 (b4) — fixed octave!
            (b + 3,  0.0,  11.5,"F4",  116, 20.0, None),
            (b + 3,  12.0, 3.8, "Ab4", 116, 18.0, None),
            # B53: Bb4 (b1-2.5), F4 (b3), Ab4 (b4)
            (b + 4,  0.0,  7.5, "Bb4", 116, 18.0, None),
            (b + 4,  8.0,  3.5, "F4",  112, 18.0, None),
            (b + 4,  12.0, 3.8, "Ab4", 114, 18.0, None),
            # B54: Bb4 -> Db5 -> Eb5 -> Ab5 (verified A/B upward climax!)
            (b + 5,  0.0,  3.8, "Bb4", 116, 18.0, None),
            (b + 5,  4.0,  3.8, "Db5", 118, 18.0, None),
            (b + 5,  8.0,  3.8, "Eb5", 118, 18.0, None),
            (b + 5,  12.0, 3.8, "Ab5", 122, 20.0, None),
            # B55: F5 high soaring peak!
            (b + 6,  0.0,  15.5,"F5",  120, 22.0, None),
            # B56: F5 (b1-3), Ab4 (b4)
            (b + 7,  0.0,  11.5,"F5",  116, 18.0, None),
            (b + 7,  12.0, 3.8, "Ab4", 116, 18.0, None),
            # B57: Bb4 (b1-2.5), Ab4 (b3), F4 (b4)
            (b + 8,  0.0,  7.5, "Bb4", 118, 18.0, None),
            (b + 8,  8.0,  3.5, "Ab4", 120, 20.0, None),
            (b + 8,  12.0, 3.8, "F4",  118, 18.0, None),
            # B58: Eb4 (b1-2), Db4 (b3), Eb4 (b4)
            (b + 9,  0.0,  7.5, "Eb4", 118, 18.0, None),
            (b + 9,  8.0,  3.5, "Db4", 116, 18.0, None),
            (b + 9,  12.0, 3.8, "Eb4", 118, 18.0, None),
            # B59: F4 (b1), Ab4 (b2), Eb4 (b3), F4 (b4)
            (b + 10, 0.0,  3.8, "F4",  118, 16.0, None),
            (b + 10, 4.0,  3.8, "Ab4", 122, 18.0, None),
            (b + 10, 8.0,  3.8, "Eb4", 116, 18.0, None),
            (b + 10, 12.0, 3.8, "F4",  118, 18.0, None),
            # B60: Db4 (b1-2) -> Bb3 (b3, true downward -m3 step!) -> F4 (b4)
            (b + 11, 0.0,  7.5, "Db4", 118, 18.0, None),
            (b + 11, 8.0,  3.5, "Bb3", 116, 18.0, None),
            (b + 11, 12.0, 3.8, "F4",  118, 18.0, None),
            # B61: Eb4 (b1-3), F4 (b4)
            (b + 12, 0.0,  11.5,"Eb4", 118, 18.0, None),
            (b + 12, 12.0, 3.8, "F4",  120, 18.0, None),
            # B62: Ab4 (b1), F4 (b2), Eb4 (b3), Ab4 (b4) — added verified F4 on beat 2!
            (b + 13, 0.0,  3.8, "Ab4", 122, 20.0, None),
            (b + 13, 4.0,  3.8, "F4",  120, 16.0, None),
            (b + 13, 8.0,  3.8, "Eb4", 116, 18.0, None),
            (b + 13, 12.0, 3.8, "Ab4", 116, 18.0, None),
            # B63: Bb4 (b1-3.5), Ab4 (b3.75)
            (b + 14, 0.0,  13.0,"Bb4", 118, 20.0, None),
            (b + 14, 13.0, 2.8, "Ab4", 114, 16.0, None),
            # B64: Bb4 (b1-2) -> Ab4 (b3-4) resolving cleanly into Breakdown 2 / Outro!
            (b + 15, 0.0,  7.6, "Bb4", 114, 22.0, None),
            (b + 15, 8.0,  7.4, "Ab4", 110, 20.0, None),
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

        if p_end is not None and k1 > k0 + 2:
            b_start = k0 + int((k1 - k0) * 0.25)
            ms = np.linspace(m0, m1, k1 - b_start, dtype=np.float32)
            freq_arr[b_start:k1] = 440.0 * (2.0 ** ((ms - 69.0) / 12.0))

        gate_arr[k0:max(k0 + 1, k1 - 1)] = 1.0
        vel_arr[k0:k1] = vel / 127.0

        tail_end = min(AUTO_LEN, k1 + 24)
        freq_arr[k1:tail_end] = midi_to_hz(m1)
        prev_midi = m1
        prev_end_tick = k1

    return {"freq_hz": freq_arr, "gate": gate_arr, "vel": vel_arr}
