"""Symbolic supersaw chord voicings and Build 2/4 gated pluck score."""
from __future__ import annotations
from typing import List, Tuple
from src.config import STEP16_SEC
from src.score.theory import Note, n, bar_time

# Exact Drop 1A / Build 1 4-bar chord voicings (from 08_drop1a_chords.png):
CHORD_GB_A  = ["Gb3", "Db4", "Gb4", "Bb4", "Db5"]
CHORD_DB_A  = ["Ab3", "Db4", "Eb4", "F4", "Ab4", "Db5", "F5"]
CHORD_AB_A  = ["Ab3", "Eb4", "Ab4", "Bb4", "C5"]
CHORD_ABC_A = ["Ab3", "C4", "Eb4", "Ab4", "C5"]
CHORD_BBM_A = ["Bb3", "F4", "Ab4", "Bb4", "Db5", "F5"]

# Exact Drop 1B 16-bar Anthem chord voicings (from 09_drop1b_chords.png):
DROP1B_CHORDS = [
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],           # B49: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5"],                  # B50: Ab(add9)
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5", "Eb5"],    # B51: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],           # B52: Bbm7
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],           # B53: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5",  "Eb5"],          # B54: Ab
    ["Db3", "Ab3", "Db4", "Eb4", "F4",  "Ab4", "Db5", "F5"], # B55: Dbadd9
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],           # B56: Bbm7
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],           # B57: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5"],                  # B58: Ab(add9)
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5", "Eb5"],    # B59: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],           # B60: Bbm7
    ["Eb3", "Bb3", "Eb4", "Gb4", "Bb4", "Db5"],          # B61: Ebm7
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5"],           # B62: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],           # B63: Bbm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5", "Bb5"],    # B64: Bbm7 hold
]

def _add_chord(notes: List[Note], bar: int, s16: float, dur16: float, chord: List[str], vel: int = 100):
    t = bar_time(bar, s16)
    d = dur16 * STEP16_SEC
    for pname in chord:
        notes.append(Note(n(pname), t, d, vel))

def _build1_supersaw(start_bar: int) -> List[Note]:
    """Build 1 (B17-B24) & Build 3 (B81-B88) supersaw chord stabs rising toward drop."""
    notes: List[Note] = []
    for rep in [0, 4]:
        b = start_bar + rep
        vel = 88 if rep == 0 else 98
        # Bar +0: Gb (0..12), Db (12..32)
        _add_chord(notes, b + 0, 0,  11.5, CHORD_GB_A, vel)
        _add_chord(notes, b + 0, 12, 19.5, CHORD_DB_A, vel)
        # Bar +2: Ab (0..6), Ab/C (6..12), Bbm7 (12..24 or 12..31)
        _add_chord(notes, b + 2, 0,  5.6,  CHORD_AB_A, vel)
        _add_chord(notes, b + 2, 6,  5.6,  CHORD_ABC_A, vel)
        if rep == 0:
            _add_chord(notes, b + 2, 12, 19.5, CHORD_BBM_A, vel)
        else:
            # Cut cleanly on B24 beat 3 (s08) before pre-drop fill!
            _add_chord(notes, b + 2, 12, 12.0, CHORD_BBM_A, vel + 4)
    return notes

def _drop1a_supersaw(start_bar: int) -> List[Note]:
    """Drop 1A (B25-B40) & Drop 2A (B89-B104) supersaw chords with tight pitch-dive & upward-scoop rhythm."""
    notes: List[Note] = []
    for rep in range(4):
        b = start_bar + rep * 4
        # Bar +0 s00: Tight Gbmaj7 pitch-dive stab (2.6 steps = 260ms, no muddy chromatic tail!)
        _add_chord(notes, b + 0, 0,  2.6, CHORD_GB_A, 114)
        # Bar +0 s12: Dbadd9 upward scoop -> sustained through all of Bar +1 (19.5 steps)
        _add_chord(notes, b + 0, 12, 19.5, CHORD_DB_A, 110)
        # Bar +2 s00: Ab stab (4.2 steps)
        _add_chord(notes, b + 2, 0,  4.2, CHORD_AB_A, 110)
        # Bar +2 s06: Ab/C punch stab (2.0 steps, cuts cleanly at snare beat 3!)
        _add_chord(notes, b + 2, 6,  2.0, CHORD_ABC_A, 108)
        # Bar +2 s12: Bbm7 upward scoop -> sustained through Bar +3 beat 2.5 (10.5 steps)
        if rep < 3:
            _add_chord(notes, b + 2, 12, 10.5, CHORD_BBM_A, 112)
            # Small Bar +3 beat 4 pickup chord (except rep==1 B32 which has lead ascending run)
            if rep != 1:
                _add_chord(notes, b + 3, 12, 3.6, CHORD_BBM_A, 96)
        else:
            # Final bar B40 / B104 sustains softly into Build 2 / Build 4
            _add_chord(notes, b + 2, 12, 19.0, CHORD_BBM_A, 106)
    return notes

def _drop1b_supersaw(start_bar: int) -> List[Note]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) huge 16-bar euphoric supersaw anthem wall."""
    notes: List[Note] = []
    # Pre-drop chord call at B48 beat 3 & beat 4 (seen vividly in 05_build2_arp.png!)
    _add_chord(notes, start_bar - 1, 8,  3.8, ["F4", "C5", "F5", "C6", "F6"], 114)
    _add_chord(notes, start_bar - 1, 12, 3.8, ["Ab4", "Eb5", "Ab5", "Eb6", "Ab6"], 118)

    for idx, chord in enumerate(DROP1B_CHORDS):
        bar = start_bar + idx
        dur = 15.8 if idx < 15 else 15.5
        vel = 114 if idx < 15 else 108
        _add_chord(notes, bar, 0, dur, chord, vel)
    return notes

def build_supersaw_score() -> List[Note]:
    notes: List[Note] = []
    # Subtle warm low-passed pad entering in Intro B (B09-B16) & Break 2B (B73-B80) — kept delicate so Piano & Kawaii Lead shine!
    for start_b in [9, 13, 73, 77]:
        v = 38 if start_b in (9, 73) else 48
        _add_chord(notes, start_b + 0, 0,  11.8, CHORD_GB_A, v)
        _add_chord(notes, start_b + 0, 12, 19.8, CHORD_DB_A, v + 3)
        _add_chord(notes, start_b + 2, 0,  5.8,  CHORD_AB_A, v + 4)
        _add_chord(notes, start_b + 2, 6,  5.8,  CHORD_ABC_A, v + 5)
        _add_chord(notes, start_b + 2, 12, 19.5, CHORD_BBM_A, v + 6)

    # Cycle 1
    notes.extend(_build1_supersaw(17))
    notes.extend(_drop1a_supersaw(25))
    notes.extend(_drop1b_supersaw(49))

    # Cycle 2 (exact 64-bar mirror)
    notes.extend(_build1_supersaw(81))
    notes.extend(_drop1a_supersaw(89))
    notes.extend(_drop1b_supersaw(113))
    return notes

def build_pluck_gate_score() -> List[Note]:
    """Build 2 (B41-B48) & Build 4 (B105-B112) rhythmic gated supersaw-pluck chord cluster."""
    # From per-bar chroma analysis of B41-B47: stays strictly on Gbmaj7 / Bbm9 cluster (Gb, Bb, Db, F + Ab color)!
    chord_cluster_1 = ["Gb2", "Gb3", "Db4", "Gb4", "Bb4", "Db5", "F5"]
    chord_cluster_2 = ["Gb2", "Gb3", "Db4", "Gb4", "Ab4", "Bb4", "Db5", "F5"]
    chord_cluster_3 = ["Bb2", "Gb3", "Db4", "Gb4", "Bb4", "Db5", "F5"]
    chord_cluster_4 = ["Bb2", "Bb3", "Db4", "Gb4", "Ab4", "Bb4", "Db5", "F5"]

    # Rhythmic Future Bass trance-gate pattern (in 1/16th steps per bar)
    gate_steps_a = [0, 3, 6, 8, 10, 12, 14]      # syncopated driving bounce (B41-B44)
    gate_steps_b = [0, 2, 4, 6, 8, 10, 12, 14]   # straight 1/8th build (B45-B46)
    gate_steps_c = list(range(0, 16))             # urgent 1/16th rush (B47 & first half B48)

    notes: List[Note] = []
    for base in [41, 105]:
        for b_off in range(8):
            bar = base + b_off
            chord = [chord_cluster_1, chord_cluster_2, chord_cluster_3, chord_cluster_4][b_off % 4]
            if b_off < 4:
                steps, d16, vel = gate_steps_a, 1.4, 92 + b_off * 3
            elif b_off < 6:
                steps, d16, vel = gate_steps_b, 1.3, 102 + (b_off - 4) * 4
            elif b_off == 6:
                steps, d16, vel = gate_steps_c, 0.85, 110
            else:
                # Bar 48 / 112: 1/16ths for beats 1-2 (steps 0..7), then stops for giant F5->Ab5 call!
                steps, d16, vel = list(range(0, 8)), 0.85, 114
            for s in steps:
                _add_chord(notes, bar, s, d16, chord, min(127, vel))
    return notes
