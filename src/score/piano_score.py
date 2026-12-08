"""Symbolic piano score for Intro A/B, Breakdown 2A/2B, and Outro A/B."""
from __future__ import annotations
from typing import List, Tuple
from src.config import BAR_SEC, STEP16_SEC
from src.score.theory import Note, n, bar_time

# Iconic 4-bar chord progression in Db Major:
# Bar +0 s00: Gbmaj7 (IV) -> Bar +0 s12: Dbadd9 (I, held through Bar +1)
# Bar +2 s00: Ab (V) -> Bar +2 s06: Ab/C (V6 passing) -> Bar +2 s12: Bbm7 (vi, held through Bar +3)
def _piano_4bar_chords(start_bar: int, vel_scale: float = 1.0) -> List[Note]:
    notes: List[Note] = []
    def add_chord(b_off: int, s16: float, dur_steps: float, chord: List[Tuple[str, int]]):
        t = bar_time(start_bar + b_off, s16)
        d = dur_steps * STEP16_SEC
        for pname, vel in chord:
            v = max(1, min(127, int(round(vel * vel_scale))))
            notes.append(Note(n(pname), t, d, v))

    # Bar +0 beat 1.0 (s00): Gbmaj7 (12 steps = 3 beats)
    add_chord(0, 0, 12.2, [
        ("Gb2", 90), ("Gb3", 92), ("Db4", 82), ("Gb4", 94), ("Bb4", 72), ("Db5", 86),
    ])
    # Bar +0 beat 4.0 (s12): Dbadd9 (20 steps = 5 beats, sustains across Bar +1!)
    add_chord(0, 12, 20.0, [
        ("Db3", 96), ("Eb4", 82), ("F4", 92), ("Ab4", 78), ("Db5", 85),
    ])
    # Bar +2 beat 1.0 (s00): Ab (6 steps = 1.5 beats)
    add_chord(2, 0, 6.2, [
        ("Ab2", 88), ("Ab3", 90), ("C4", 76), ("Eb4", 86), ("Ab4", 80), ("C5", 88),
    ])
    # Bar +2 beat 2.5 (s06): Ab/C passing chord (6 steps = 1.5 beats)
    add_chord(2, 6, 6.2, [
        ("C3", 78), ("C4", 84), ("Ab4", 74), ("C5", 94),
    ])
    # Bar +2 beat 4.0 (s12): Bbm7 (20 steps = 5 beats, sustains across Bar +3!)
    add_chord(2, 12, 20.0, [
        ("Bb2", 88), ("Bb3", 88), ("F4", 94), ("Bb4", 84), ("Db5", 86),
    ])
    return notes

def _introB_counter_melody(start_bar: int, vel_scale: float = 0.85) -> List[Note]:
    """Warm mid-register piano counter-melody entering in Intro B (B09-B12) / Break 2B (B73-B76)."""
    seq = [
        # Bar +0 (B09 / B73)
        (0, 0,  6, "Bb4", 82),
        (0, 12, 4, "Ab3", 72),
        (0, 13, 5, "Db5", 84),
        # Bar +1 (B10 / B74)
        (1, 10, 2, "Db5", 80),
        (1, 12, 2, "Eb5", 76),
        (1, 14, 2, "Ab5", 66),
        # Bar +2 (B11 / B75)
        (2, 0,  4, "Db5", 82),
        (2, 4,  2, "F5",  74),
        (2, 6,  2, "C5",  84),
        (2, 7,  3, "Bb4", 78),
        (2, 10, 2, "Eb5", 82),
        (2, 12, 4, "Bb4", 84),
        # Bar +3 (B12 / B76)
        (3, 12, 4, "C5",  88),
    ]
    out = []
    for b_off, s16, d16, pname, vel in seq:
        out.append(Note(n(pname), bar_time(start_bar + b_off, s16), d16 * STEP16_SEC, int(vel * vel_scale)))
    return out

def _outroB_sparkle(start_bar: int) -> List[Note]:
    """Sparse high-register piano sparkle melody in Outro B (B137-B144), transcribed from CQT."""
    seq = [
        # Bars 137-140
        (0, 0,  4, "Eb6", 76),
        (0, 12, 4, "F6",  82),
        (1, 8,  8, "Db6", 86),
        (2, 0,  5, "Eb6", 80),
        (2, 6,  5, "Eb6", 68),
        (2, 12, 5, "Ab6", 80),
        (3, 8,  8, "F6",  82),
        # Bars 141-144 (second 4-bar resolution, gentle diminuendo)
        (4, 0,  4, "Eb6", 74),
        (4, 12, 4, "F6",  80),
        (5, 8,  8, "Db6", 82),
        (6, 0,  5, "Eb6", 76),
        (6, 6,  5, "Ab6", 80),
        (6, 12, 16, "Bb6", 78),
    ]
    out = []
    for b_off, s16, d16, pname, vel in seq:
        out.append(Note(n(pname), bar_time(start_bar + b_off, s16), d16 * STEP16_SEC, vel))
    return out

def build_piano_chords_score() -> List[Note]:
    """Generate full grand-piano chords & counter-melody score across the 144-bar song."""
    notes: List[Note] = []

    # Intro A (B01-B08) & Intro B (B09-B16)
    for b in [1, 5, 9, 13]:
        v = 1.00 if b < 13 else 1.06
        notes.extend(_piano_4bar_chords(b, vel_scale=v))
    notes.extend(_introB_counter_melody(9, vel_scale=0.88))

    # Breakdown 2A (B65-B72) & Breakdown 2B (B73-B80)
    for b in [65, 69, 73, 77]:
        v = 1.00 if b < 77 else 1.06
        notes.extend(_piano_4bar_chords(b, vel_scale=v))
    notes.extend(_introB_counter_melody(73, vel_scale=0.88))

    # Outro A (B129-B136): exact repeat of Breakdown 2A
    notes.extend(_piano_4bar_chords(129, vel_scale=1.00))
    notes.extend(_piano_4bar_chords(133, vel_scale=0.98))

    # Outro B (B137-B144): intimate solo piano chords + high sparkle, fading into final Bbm7
    notes.extend(_piano_4bar_chords(137, vel_scale=0.98))
    notes.extend(_piano_4bar_chords(141, vel_scale=0.92))
    notes.extend(_outroB_sparkle(137))

    return notes

def build_piano_ostinato_score() -> List[Note]:
    """Generate iconic 1/8th-note ostinato: F5 - Eb5 - Bb5 - Eb5 - F5 - Eb5 - Bb5 - Eb5."""
    pattern = [
        (0,  "F5",  92),
        (2,  "Eb5", 96),
        (4,  "Bb5", 88),
        (6,  "Eb5", 96),
        (8,  "F5",  92),
        (10, "Eb5", 96),
        (12, "Bb5", 90),
        (14, "Eb5", 96),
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
            # Gentle fade-out on final bar of Outro A (B136)
            bar_v = vscale
            if bar == 136:
                bar_v = 0.85
            for s16, pname, vel in pattern:
                # Stop ostinato halfway through B136 beat 3 -> clean handoff to Outro B solo piano
                if bar == 136 and s16 >= 12:
                    bar_v = 0.50
                notes.append(Note(
                    n(pname),
                    bar_time(bar, s16),
                    1.85 * STEP16_SEC,
                    max(1, min(127, int(round(vel * bar_v)))),
                ))
    return notes
