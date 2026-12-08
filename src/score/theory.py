"""Symbolic music theory and exact grid-to-seconds conversion helpers."""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple
from src.config import T0_SEC, BAR_SEC, BEAT_SEC, STEP16_SEC, AUTO_PPQN, AUTO_LEN, DURATION_SEC

_PITCH_MAP = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10, "B": 11,
}

def n(name: str) -> int:
    """Convert note name like 'Gb4', 'Db3', 'Bb5' to MIDI pitch integer."""
    if len(name) >= 3 and name[1] in ("#", "b"):
        pc = _PITCH_MAP[name[:2]]
        octv = int(name[2:])
    else:
        pc = _PITCH_MAP[name[0]]
        octv = int(name[1:])
    return (octv + 1) * 12 + pc

def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

def bar_time(bar: int, step16: float = 0.0) -> float:
    """Convert 1-indexed musical bar + 0-indexed 1/16th step (0..16) to exact seconds."""
    return T0_SEC + (bar - 1) * BAR_SEC + step16 * STEP16_SEC

def sec_to_tick(t: float) -> int:
    """Convert seconds to automation tick index (clamped to [0, AUTO_LEN-1])."""
    idx = int(round((t / BEAT_SEC) * AUTO_PPQN))
    return max(0, min(AUTO_LEN - 1, idx))

@dataclass
class Note:
    pitch: int
    start_sec: float
    dur_sec: float
    vel: int = 100

    def shifted_bars(self, bar_offset: int) -> "Note":
        return Note(self.pitch, self.start_sec + bar_offset * BAR_SEC, self.dur_sec, self.vel)
