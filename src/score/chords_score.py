"""Symbolic supersaw chord voicings, Build 1/2/4 harmonic wall, and rising pluck/arpeggio score."""
from __future__ import annotations
from typing import List
from src.config import STEP16_SEC
from src.score.theory import Note, n, bar_time

# Exact Drop 1A / Build 1 4-bar chord voicings (in Db Major):
CHORD_GB_A  = ["Gb3", "Db4", "Gb4", "Ab4", "Bb4", "Db5"]
CHORD_DB_A  = ["Ab3", "Db4", "Eb4", "F4", "Ab4", "Db5", "F5"]
CHORD_AB_A  = ["Ab3", "Eb4", "Ab4", "Bb4", "C5"]
CHORD_ABC_A = ["Ab3", "C4", "Eb4", "Ab4", "C5"]
CHORD_BBM_A = ["Bb3", "F4", "Ab4", "Bb4", "Db5", "F5"]

# Build 2 / Build 4 lush sustained pad/saw chord progression (verified from B41-B48 per-half-bar chroma!):
BUILD2_PAD_CHORDS = [
    ["Gb2", "Gb3", "Db4", "Gb4", "Bb4", "Db5", "F5"],         # B41: Gbmaj7
    ["Gb2", "Gb3", "Db4", "Ab4", "Bb4", "Db5", "F5"],         # B42: Gbmaj9 / Bbm7
    ["Gb2", "Bb3", "Db4", "Gb4", "Bb4", "Db5", "F5"],         # B43: Gbmaj7/Bb
    ["Gb2", "Bb3", "Db4", "Gb4", "Ab4", "Bb4", "Db5", "F5"],  # B44: Gbmaj9 swell
    ["Gb2", "Gb3", "Db4", "Gb4", "Bb4", "Db5", "F5"],         # B45: Gbmaj7 (1/4 pump)
    ["Gb2", "Ab3", "Db4", "Eb4", "Ab4", "Bb4", "Db5", "F5"],  # B46: Dbadd9/Gb tension
    ["Gb2", "Ab3", "Db4", "Eb4", "Gb4", "Ab4", "Bb4", "Db5"], # B47: Ab11/Gb climax (1/8 pump)
    ["Gb2", "Ab3", "Db4", "Gb4", "Ab4", "Bb4", "Db5", "F5"],  # B48 H1 (s00..s07)
]

# Exact Drop 1B 16-bar Anthem chord voicings:
DROP1B_CHORDS = [
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],               # B49: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5"],                      # B50: Ab(add9)
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5", "Eb5"],        # B51: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],               # B52: Bbm7
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],               # B53: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5",  "Eb5"],              # B54: Ab
    ["Db3", "Ab3", "Db4", "Eb4", "F4",  "Ab4", "Db5", "F5"], # B55: Dbadd9
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],               # B56: Bbm7
    ["Gb3", "Db4", "F4", "Gb4", "Bb4", "Db5"],               # B57: Gbmaj7
    ["Ab3", "Eb4", "Ab4", "Bb4", "C5"],                      # B58: Ab(add9)
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5", "Eb5"],        # B59: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],               # B60: Bbm7
    ["Eb3", "Bb3", "Eb4", "Gb4", "Bb4", "Db5"],              # B61: Ebm7
    ["F3",  "C4",  "Eb4", "F4",  "Ab4", "C5"],               # B62: Fm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5"],               # B63: Bbm7
    ["Bb3", "F4",  "Ab4", "Bb4", "Db5", "F5", "Bb5"],        # B64: Bbm7 hold
]

def _add_chord(notes: List[Note], bar: int, s16: float, dur16: float, chord: List[str], vel: int = 100):
    t = bar_time(bar, s16)
    d = dur16 * STEP16_SEC
    for pname in chord:
        notes.append(Note(n(pname), t, d, vel))

def _build1_supersaw(start_bar: int) -> List[Note]:
    """Build 1 (B17-B24) & Build 3 (B81-B88) supersaw chords rising smoothly toward Drop 1A."""
    notes: List[Note] = []
    for rep in [0, 4]:
        b = start_bar + rep
        vel = 88 if rep == 0 else 98
        _add_chord(notes, b + 0, 0,  11.8, CHORD_GB_A, vel)
        _add_chord(notes, b + 0, 12, 19.8, CHORD_DB_A, vel)
        _add_chord(notes, b + 2, 0,  5.8,  CHORD_AB_A, vel)
        _add_chord(notes, b + 2, 6,  5.8,  CHORD_ABC_A, vel)
        if rep == 0:
            _add_chord(notes, b + 2, 12, 19.8, CHORD_BBM_A, vel)
        else:
            # Cut cleanly on B24 beat 3 (s08) for pre-drop Kawaii pickup!
            _add_chord(notes, b + 2, 12, 12.0, CHORD_BBM_A, vel + 4)
    return notes

def _drop1a_supersaw(start_bar: int) -> List[Note]:
    """Drop 1A (B25-B40) & Drop 2A (B89-B104) supersaw chords: exact B25-B28 envelope + clean pre-drum gate-offs!"""
    notes: List[Note] = []
    for rep in range(4):
        b = start_bar + rep * 4
        # Bar +0: s00..s03.75 Gbmaj7 pitch-dive -> s05.0..s07.6 chord bounce -> s10.0..s11.6 pickup (clean gaps before s08 & s12!)
        _add_chord(notes, b + 0, 0.0,  3.75, CHORD_GB_A, 114)
        _add_chord(notes, b + 0, 5.0,  2.6,  CHORD_GB_A, 106)
        _add_chord(notes, b + 0, 10.0, 1.6,  CHORD_GB_A, 96)
        # Bar +0 s12: Dbadd9 upward scoop -> sustains across Bar +1 (clean 0.3-step breath before Bar +2 s00 kick!)
        _add_chord(notes, b + 0, 12.0, 19.5, CHORD_DB_A, 110)
        # Bar +2: s00..s05.5 Ab (cuts cleanly before s06 kick!) -> s06..s07.6 Ab/C (cuts cleanly before s08 snare!)
        _add_chord(notes, b + 2, 0.0,  5.5,  CHORD_AB_A, 110)
        _add_chord(notes, b + 2, 6.0,  1.6,  CHORD_ABC_A, 106)
        # Bar +2 s12: Bbm7 upward scoop -> cuts cleanly before Bar +3 s08 snare (except B40 sustain!)
        if rep < 3:
            _add_chord(notes, b + 2, 12.0, 11.6, CHORD_BBM_A, 110)
            if rep != 1:
                # Bar +3 s12..s15.5 crisp Bbm7 pickup (omitted on B32/B96 ascending lead break!)
                _add_chord(notes, b + 3, 12.0, 3.5, CHORD_BBM_A, 98)
        else:
            # Final bar B40 / B104 sustains softly into Build 2 / Build 4
            _add_chord(notes, b + 2, 12.0, 19.2, CHORD_BBM_A, 104)
    return notes

def _build2_supersaw(start_bar: int) -> List[Note]:
    """Build 2 (B41-B48) & Build 4 (B105-B112) lush sustained supersaw chord wall pumped by 1/2 -> 1/4 -> 1/8 sidechain!"""
    notes: List[Note] = []
    for idx, chord in enumerate(BUILD2_PAD_CHORDS):
        bar = start_bar + idx
        dur = 15.8 if idx < 7 else 7.8 # B48 cuts cleanly at s08 for giant F5 -> Ab5 call!
        vel = min(122, 92 + idx * 4)
        _add_chord(notes, bar, 0.0, dur, chord, vel)
    return notes

def _drop1b_supersaw(start_bar: int) -> List[Note]:
    """Drop 1B (B49-B64) & Drop 2B (B113-B128) huge 16-bar euphoric supersaw anthem wall + B48 F5->Ab5 call."""
    notes: List[Note] = []
    # Pre-drop chord call at B48 beat 3 & beat 4 (paired with monophonic F5->Ab5 call in lead_anthem!)
    _add_chord(notes, start_bar - 1, 8,  3.8, ["F4", "C5", "F5", "C6"], 110)
    _add_chord(notes, start_bar - 1, 12, 3.8, ["Ab4", "Eb5", "Ab5", "Eb6"], 114)

    for idx, chord in enumerate(DROP1B_CHORDS):
        bar = start_bar + idx
        dur = 15.8 if idx < 15 else 15.5
        vel = 114 if idx < 15 else 108
        _add_chord(notes, bar, 0, dur, chord, vel)
    return notes

def build_supersaw_score() -> List[Note]:
    notes: List[Note] = []
    # Ultra-warm low-passed pad entering in Intro B (B09-B16) & Break 2B (B73-B80)
    for start_b in [9, 13, 73, 77]:
        v = 40 if start_b in (9, 73) else 48
        _add_chord(notes, start_b + 0, 0,  11.8, CHORD_GB_A, v)
        _add_chord(notes, start_b + 0, 12, 19.8, CHORD_DB_A, v + 3)
        _add_chord(notes, start_b + 2, 0,  5.8,  CHORD_AB_A, v + 4)
        _add_chord(notes, start_b + 2, 6,  5.8,  CHORD_ABC_A, v + 5)
        _add_chord(notes, start_b + 2, 12, 19.5, CHORD_BBM_A, v + 6)

    # Cycle 1
    notes.extend(_build1_supersaw(17))
    notes.extend(_drop1a_supersaw(25))
    notes.extend(_build2_supersaw(41))
    notes.extend(_drop1b_supersaw(49))

    # Cycle 2 (exact 64-bar mirror)
    notes.extend(_build1_supersaw(81))
    notes.extend(_drop1a_supersaw(89))
    notes.extend(_build2_supersaw(105))
    notes.extend(_drop1b_supersaw(113))
    return notes

def build_pluck_gate_score() -> List[Note]:
    """High-register sparkling synth ostinato/arpeggio in Build 1/3 (B17-B23) and Build 2/4 (B41-B48)."""
    notes: List[Note] = []

    # 1. Build 1 (B17-B23) & Build 3 (B81-B87): sparkling 1/8th F5-Eb5-Bb5-Eb5 bell-pluck ostinato continuing under lead!
    ost_b1 = [(0, "F5"), (2, "Eb5"), (4, "Bb5"), (6, "Eb5"), (8, "F5"), (10, "Eb5"), (12, "Bb5"), (14, "Eb5")]
    for base in [17, 81]:
        for b_off in range(7): # B17..B23
            bar = base + b_off
            vel = 68 + b_off * 3
            for s, pname in ost_b1:
                notes.append(Note(n(pname), bar_time(bar, s), 1.6 * STEP16_SEC, vel))

    # 2. Build 2 (B41-B48) & Build 4 (B105-B112): exact high-register arpeggiated pluck motif riding on top of Build 2 pad!
    # Transcribed directly from B41-B48 HI/PK spectral peaks & build2_other_B41_48.mp3:
    # Emphasizes F5 -> Eb5 -> Db5/Bb4 -> Ab5 -> Bb5 -> Db6 climbing steadily into B48!
    arp_low = [
        (0, "F5"), (2, "Eb5"), (3, "Db5"), (4, "Bb4"), (6, "Db5"), (7, "Bb4"),
        (8, "F5"), (9, "Db6"), (10, "Eb5"), (11, "Bb4"), (12, "Bb4"), (14, "Db5"), (15, "Bb4"),
    ]
    arp_mid = [
        (0, "F5"), (1, "F5"), (2, "Eb5"), (3, "Db5"), (4, "Bb4"), (5, "Db5"), (6, "Eb5"), (7, "Bb5"),
        (8, "F5"), (9, "Db5"), (10, "Eb5"), (11, "Db5"), (12, "Db5"), (13, "F5"), (14, "Ab5"), (15, "Bb5"),
    ]
    arp_hi = [
        (0, "F5"), (1, "Bb5"), (2, "Eb5"), (3, "Db6"), (4, "Bb5"), (5, "Db5"), (6, "Eb5"), (7, "Ab5"),
        (8, "F5"), (9, "Bb5"), (10, "Eb5"), (11, "Db6"), (12, "Bb5"), (13, "Ab5"), (14, "Bb5"), (15, "Db6"),
    ]

    for base in [41, 105]:
        for b_off in range(8):
            bar = base + b_off
            if b_off < 4:
                pat, d16, vel = arp_low, 1.15, 78 + b_off * 4
            elif b_off < 6:
                pat, d16, vel = arp_mid, 0.95, 92 + (b_off - 4) * 5
            elif b_off == 6:
                pat, d16, vel = arp_hi, 0.85, 104
            else:
                # Bar 48 / 112: urgent climbing 1/16ths on s00..s07, cutting cleanly at s08 for F5->Ab5 call!
                pat, d16, vel = [p for p in arp_hi if p[0] < 8], 0.85, 110
            for s, pname in pat:
                notes.append(Note(n(pname), bar_time(bar, s), d16 * STEP16_SEC, min(127, vel)))
    return notes
