"""Symbolic Kong-verified piano score for Intro A/B, Breakdown 2A/2B, and Outro A/B."""
from __future__ import annotations
from typing import List, Tuple
from src.config import BAR_SEC, STEP16_SEC
from src.score.theory import Note, n, bar_time

# Exact 4-bar chord progression in Db Major (verified via Kong High-Resolution Piano Transcription):
# Bar +0 s00: Gbmaj9 (IV9, 12 steps) -> Bar +0 s12: Dbadd9 (Iadd9, 20 steps held across Bar +1)
# Bar +2 s00: Abadd9 (Vadd9, 6 steps) -> Bar +2 s06: Abadd9 re-hit (bass stays Ab2!, 6 steps)
# Bar +2 s12: Bbm7 (vi7 with Db4 & Ab4, 20 steps held across Bar +3)
def _piano_4bar_chords(start_bar: int, vel_scale: float = 1.0) -> List[Note]:
    notes: List[Note] = []
    def add_chord(b_off: int, s16: float, dur_steps: float, chord: List[Tuple[str, int]]):
        t = bar_time(start_bar + b_off, s16)
        d = dur_steps * STEP16_SEC
        for pname, vel in chord:
            v = max(1, min(127, int(round(vel * vel_scale))))
            notes.append(Note(n(pname), t, d, v))

    # Bar +0 beat 1.0 (s00): Gbmaj9 (12.0 steps = 1.20s, exact pedal release at s12)
    add_chord(0, 0, 12.0, [
        ("Gb2", 92), ("Db3", 82), ("Gb3", 86), ("Db4", 80), ("Ab4", 84), ("Bb4", 92), ("Db5", 76),
    ])
    # Bar +0 beat 4.0 (s12): Dbadd9 (20.0 steps = 2.00s, sustains across Bar +1)
    add_chord(0, 12, 20.0, [
        ("Db3", 92), ("Db4", 78), ("Eb4", 80), ("F4", 78), ("Ab4", 84), ("Db5", 90),
    ])
    # Bar +2 beat 1.0 (s00): Abadd9 (6.0 steps = 0.60s)
    add_chord(2, 0, 6.0, [
        ("Ab2", 88), ("Ab3", 82), ("C4", 84), ("Eb4", 80), ("Ab4", 88), ("Bb4", 90),
    ])
    # Bar +2 beat 2.5 (s06): Abadd9 re-hit (bass stays Ab2, verified in Kong B003/B007/B139/B143!)
    add_chord(2, 6, 6.0, [
        ("Ab2", 86), ("C4", 84), ("Eb4", 80), ("Ab4", 88), ("Bb4", 88), ("C5", 80),
    ])
    # Bar +2 beat 4.0 (s12): Bbm7 (20.0 steps = 2.00s, sustains across Bar +3 with full 7th Ab4 + Db4!)
    add_chord(2, 12, 20.0, [
        ("Bb2", 90), ("Bb3", 86), ("Db4", 80), ("F4", 82), ("Ab4", 88), ("Bb4", 90), ("Db5", 92),
    ])
    return notes

def _outroB_sparkle_delayed(start_bar: int) -> List[Note]:
    """Sparse high-register Outro B sparkle (B137-B144), routed through 3/16th ping-pong delay (piano_ostinato)!"""
    # Exact dry events verified by Kong High-Res Piano Transcription (all +3/+6/+9 echoes come purely from DSP delay!)
    seq = [
        # Bars 137-140
        (0, 0,  3.2, "Bb5", 84),
        (0, 0,  3.5, "Eb6", 96),
        (0, 12, 3.5, "F6",  100),
        (1, 8,  4.0, "Db6", 98),
        (2, 0,  4.0, "Eb6", 98),
        (2, 12, 4.0, "Ab6", 104),
        (3, 8,  4.0, "F6",  102),
        # Bars 141-144 (second 4-bar resolution into final Bbm7)
        (4, 0,  3.5, "Eb6", 96),
        (4, 12, 3.5, "F6",  102),
        (5, 8,  4.0, "Db6", 98),
        (6, 0,  3.5, "Eb6", 100),
        (6, 6,  3.5, "Ab6", 106),
        (6, 12, 12.0,"Bb6", 108),
    ]
    out = []
    for b_off, s16, d16, pname, vel in seq:
        out.append(Note(n(pname), bar_time(start_bar + b_off, s16), d16 * STEP16_SEC, vel))
    return out

def build_piano_chords_score() -> List[Note]:
    """Generate full grand-piano chords score across Intro A/B, Breakdown 2A/2B, and Outro A/B."""
    notes: List[Note] = []

    # Intro A (B01-B08) & Intro B (B09-B16) — phase-cancellation confirmed NO spurious counter-melody in B09-12!
    for b in [1, 5, 9, 13]:
        v = 0.98 if b < 9 else (1.06 if b == 9 else 1.04)
        notes.extend(_piano_4bar_chords(b, vel_scale=v))

    # Breakdown 2A (B65-B72) & Breakdown 2B (B73-B80)
    for b in [65, 69, 73, 77]:
        v = 0.98 if b < 73 else (1.06 if b == 73 else 1.04)
        notes.extend(_piano_4bar_chords(b, vel_scale=v))

    # Outro A (B129-B136): exact repeat of Breakdown 2A
    notes.extend(_piano_4bar_chords(129, vel_scale=0.98))
    notes.extend(_piano_4bar_chords(133, vel_scale=0.96))

    # Outro B (B137-B144): intimate solo piano chords fading into final Bbm7
    notes.extend(_piano_4bar_chords(137, vel_scale=0.98))
    notes.extend(_piano_4bar_chords(141, vel_scale=0.94))

    return notes

def build_piano_ostinato_score() -> List[Note]:
    """Generate 1/8th-note ostinato (F5-Eb5-Bb5-Eb5) AND Outro B delayed treble sparkle (both share 3/16th delay!)."""
    pattern = [
        (0,  "F5",  90),
        (2,  "Eb5", 92),
        (4,  "Bb5", 88),
        (6,  "Eb5", 92),
        (8,  "F5",  88),
        (10, "Eb5", 92),
        (12, "Bb5", 92),
        (14, "Eb5", 92),
    ]
    notes: List[Note] = []

    # Active in Intro A/B (B01-B16), Breakdown 2A/2B (B65-B80), Outro A (B129-B136)
    active_ranges = [
        (1, 16, 1.00),
        (65, 80, 1.00),
        (129, 136, 1.00),
    ]
    for b_start, b_end, vscale in active_ranges:
        for bar in range(b_start, b_end + 1):
            bar_v = vscale
            if bar == 136:
                bar_v = 0.85
            for s16, pname, vel in pattern:
                if bar == 136 and s16 >= 12:
                    bar_v = 0.45
                # Kong measured sympathetic sustain ~3.6 steps (360ms) with percussive decay inside DSP!
                notes.append(Note(
                    n(pname),
                    bar_time(bar, s16),
                    3.6 * STEP16_SEC,
                    max(1, min(127, int(round(vel * bar_v)))),
                ))

    # Outro B (B137-B144): sparse treble sparkle routed cleanly through exact 3/16th ping-pong delay!
    notes.extend(_outroB_sparkle_delayed(137))
    return notes
