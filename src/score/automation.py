"""Sample/tick-accurate DAW automation curves: sidechain, chord bends, filters, risers, and master dynamics."""
from __future__ import annotations
from typing import Dict, List
import numpy as np
from src.config import AUTO_LEN, BEAT_SEC, BAR_SEC, STEP16_SEC, T0_SEC
from src.score.theory import bar_time, sec_to_tick

def _apply_sc_duck(arr: np.ndarray, t_sec: float, depth: float = 0.94, hold_ms: float = 38.0, rel_ms: float = 250.0, curve: float = 1.25):
    """Stamp phase-matched LFO-Tool/Kickstart sidechain curve at time t_sec."""
    k0 = sec_to_tick(t_sec)
    n_hold = max(1, int(round((hold_ms / 1000.0) * 240.0)))
    n_rel  = max(1, int(round((rel_ms / 1000.0) * 240.0)))
    floor = max(0.015, 1.0 - depth)
    for i in range(n_hold + n_rel):
        idx = k0 + i
        if idx >= AUTO_LEN:
            break
        if i < n_hold:
            val = floor
        else:
            u = (i - n_hold) / float(n_rel)
            # Convex-s-curve recovery keeps +150ms deep breath intact even under OTT/master limiting!
            val = floor + (1.0 - floor) * (u ** curve)
        arr[idx] = min(arr[idx], val)

def build_sidechain_automation(drum_hits: Dict[str, list]) -> Dict[str, np.ndarray]:
    """Generate dedicated sidechain ducking curves for Chords/Leads vs Bass."""
    sc_synth = np.ones(AUTO_LEN, dtype=np.float32)
    sc_bass  = np.ones(AUTO_LEN, dtype=np.float32)

    for cyc in [0, 64]:
        # Drop 1A / 2A: exact 25ms-measured sidechain!
        # Bass kicks duck sharply (42ms hold + 165ms smooth recovery); Beat 3 snare only ducks bass -2dB (depth 0.22)!
        for bar, s16, vel in drum_hits["kick"]:
            if (25 + cyc) <= bar <= (40 + cyc):
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.96,  hold_ms=110.0, rel_ms=145.0, curve=1.45)
                _apply_sc_duck(sc_bass,  bar_time(bar, s16), depth=0.985, hold_ms=42.0,  rel_ms=165.0, curve=1.85)
        for bar, s16, vel in drum_hits["snare"]:
            if (25 + cyc) <= bar <= (40 + cyc) and s16 == 8:
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.86,  hold_ms=80.0,  rel_ms=130.0, curve=1.35)
                _apply_sc_duck(sc_bass,  bar_time(bar, s16), depth=0.22,  hold_ms=20.0,  rel_ms=65.0,  curve=1.20)

        # Build 2 / Build 4 (B41-B48): PROGRESSIVE sidechain pumping measured from B41-B48 LO envelope!
        # B41-B44: 1/2-bar deep pump (s00, s08)
        for i in range(4):
            bar = 41 + cyc + i
            for s16 in [0, 8]:
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.84, hold_ms=75.0, rel_ms=175.0, curve=1.35)
        # B45-B46: 1/4-note pump locked to giant 183Hz Build Snare (deeper on s00, s08; tighter on s04, s12!)
        for i in range(2):
            bar = 45 + cyc + i
            for s16 in [0, 8]:
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.86, hold_ms=70.0, rel_ms=145.0, curve=1.35)
            for s16 in [4, 12]:
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.72, hold_ms=42.0, rel_ms=115.0, curve=1.30)
        # B47: 1/8th-note pump locked directly to 1/8th Build Snare!
        for s16 in range(0, 16, 2):
            _apply_sc_duck(sc_synth, bar_time(47 + cyc, s16), depth=0.80, hold_ms=30.0, rel_ms=85.0, curve=1.30)
        # B48 s00..s07: quick 1/8th pump, then WIDE OPEN at s08..s15 for giant F5->Ab5 call!
        for s16 in [0, 2, 4, 6]:
            _apply_sc_duck(sc_synth, bar_time(48 + cyc, s16), depth=0.72, hold_ms=25.0, rel_ms=75.0, curve=1.25)

        # Drop 1B / 2B: EXACT 25ms-measured EDM sidechain!
        for i in range(15):
            bar = 49 + cyc + i
            for s16 in [0, 8]:
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.97, hold_ms=142.0, rel_ms=155.0, curve=1.55)
                _apply_sc_duck(sc_bass,  bar_time(bar, s16), depth=0.94, hold_ms=105.0, rel_ms=195.0, curve=1.45)

        # Build 1 / Build 3: progressive pumping on B21-B22 (1/4) and B23 (1/8) matching measured CHD envelope!
        for bar, s16, vel in drum_hits["kick"]:
            if (21 + cyc) <= bar <= (22 + cyc):
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.68, hold_ms=55.0, rel_ms=135.0, curve=1.30)
            elif bar == (23 + cyc):
                _apply_sc_duck(sc_synth, bar_time(bar, s16), depth=0.64, hold_ms=28.0, rel_ms=78.0, curve=1.25)

    return {"sc_synth": sc_synth, "sc_bass": sc_bass}

def build_supersaw_automation() -> Dict[str, np.ndarray]:
    """Global pitch-bend (-12st chord dives & +2st upward scoops!) and filter cutoff for supersaw_chords."""
    bend   = np.zeros(AUTO_LEN, dtype=np.float32)
    cutoff = np.full(AUTO_LEN, 14500.0, dtype=np.float32)

    for cyc in [0, 64]:
        # Intro B B09-B12 / Break 2B B73-B76: ultra-warm low-passed pad verified by phase-cancellation (320Hz -> 540Hz)
        k0 = sec_to_tick(bar_time(9 + cyc, 0))
        k1 = sec_to_tick(bar_time(13 + cyc, 0))
        cutoff[k0:k1] = np.geomspace(320.0, 540.0, k1 - k0).astype(np.float32)

        # Intro B B13-B16 / Break 2B B77-B80: warm pad swelling open (540Hz -> 3600Hz)
        k0 = sec_to_tick(bar_time(13 + cyc, 0))
        k1 = sec_to_tick(bar_time(17 + cyc, 0))
        cutoff[k0:k1] = np.geomspace(540.0, 3600.0, k1 - k0).astype(np.float32)

        # Build 1 B17-B24 / Build 3 B81-B88: filter sweeps open from 3200Hz -> 14500Hz!
        k0 = sec_to_tick(bar_time(17 + cyc, 0))
        k1 = sec_to_tick(bar_time(25 + cyc, 0))
        cutoff[k0:k1] = np.geomspace(3200.0, 14500.0, k1 - k0).astype(np.float32)

        # Drop 1A / 2A (B25-B40, B89-B104):
        # 1) Exact pitch-dive chord on Bar +0 s00.8..s03.4 (returns cleanly to 0st before s04.2 chord re-entry!)
        # 2) Exact upward pitch scoop on Bar +0 s12 (Dbadd9) & Bar +2 s12 (Bbm7)!
        for rep in range(4):
            b = 25 + cyc + rep * 4
            # Pitch dive spans cleanly across s00.8..s04.2 (note gates off at s03.75 + 60ms release = s04.35 -> zero snap-back!)
            kd0 = sec_to_tick(bar_time(b + 0, 0.8))
            kd1 = sec_to_tick(bar_time(b + 0, 4.35))
            bend[kd0:kd1] = np.linspace(0.0, -9.0, kd1 - kd0, dtype=np.float32)
            # Upward scoop into Dbadd9 at Bar +0 s12 (-2.5st -> 0st over 1.2 steps = 120ms)
            ks0 = sec_to_tick(bar_time(b + 0, 12.0))
            ks1 = sec_to_tick(bar_time(b + 0, 13.3))
            bend[ks0:ks1] = np.linspace(-2.5, 0.0, ks1 - ks0, dtype=np.float32)
            # Upward scoop into Bbm7 at Bar +2 s12 (-2.5st -> 0st over 1.2 steps = 120ms)
            kb0 = sec_to_tick(bar_time(b + 2, 12.0))
            kb1 = sec_to_tick(bar_time(b + 2, 13.3))
            bend[kb0:kb1] = np.linspace(-2.5, 0.0, kb1 - kb0, dtype=np.float32)

        # Build 2 / Build 4 (B41-B48 s08): sustained supersaw wall sweeps smoothly 1100Hz -> 14500Hz!
        k0 = sec_to_tick(bar_time(41 + cyc, 0))
        k1 = sec_to_tick(bar_time(48 + cyc, 8))
        cutoff[k0:k1] = np.geomspace(1100.0, 14500.0, k1 - k0).astype(np.float32)

        # Drop 1B / 2B: wide open bright 16.5kHz wall!
        k0 = sec_to_tick(bar_time(48 + cyc, 8))
        k1 = sec_to_tick(bar_time(65 + cyc, 0))
        cutoff[k0:k1] = 16500.0

    return {"bend": bend, "cutoff": cutoff}

def build_pluck_and_lead_filters() -> Dict[str, np.ndarray]:
    """Filter sweeps for Build 2/4 gated pluck and Intro B entering Kawaii lead."""
    pluck_cut = np.full(AUTO_LEN, 2400.0, dtype=np.float32)
    kawaii_cut = np.full(AUTO_LEN, 16500.0, dtype=np.float32)
    reese_cut  = np.full(AUTO_LEN, 560.0, dtype=np.float32)

    for cyc in [0, 64]:
        # Intro B (B12.75..B17): Kawaii lead opens swiftly (3200Hz -> 17000Hz) so IntroB 1.8-5kHz shines cleanly!
        k0 = sec_to_tick(bar_time(12 + cyc, 12))
        k1 = sec_to_tick(bar_time(17 + cyc, 0))
        kawaii_cut[k0:k1] = np.geomspace(3600.0, 17000.0, k1 - k0).astype(np.float32)

        # Build 1 / Build 3 (B17..B24, B81..B88): subtle shimmering 1/8th bell-pluck filter opens 2800Hz -> 8500Hz!
        k0 = sec_to_tick(bar_time(17 + cyc, 0))
        k1 = sec_to_tick(bar_time(24 + cyc, 0))
        pluck_cut[k0:k1] = np.geomspace(2800.0, 8500.0, k1 - k0).astype(np.float32)

        # Build 2 / Build 4 (B41..B48, B105..B112): rising arpeggio pluck filter climbs 2000Hz -> 15000Hz!
        k0 = sec_to_tick(bar_time(41 + cyc, 0))
        k1 = sec_to_tick(bar_time(48 + cyc, 8))
        pluck_cut[k0:k1] = np.geomspace(2000.0, 15000.0, k1 - k0).astype(np.float32)

        # Build 2 Reese low swell filter opens gently 220Hz -> 620Hz
        k0 = sec_to_tick(bar_time(45 + cyc, 0))
        k1 = sec_to_tick(bar_time(48 + cyc, 8))
        reese_cut[k0:k1] = np.geomspace(200.0, 650.0, k1 - k0).astype(np.float32)

    return {"pluck_cutoff": pluck_cut, "kawaii_cutoff": kawaii_cut, "reese_cutoff": reese_cut}

def build_fx_risers_automation() -> Dict[str, np.ndarray]:
    """Pre-roll reverse noise swell, build risers, diagonal 2-octave pitch risers, impacts & downlifters."""
    noise_amp  = np.zeros(AUTO_LEN, dtype=np.float32)
    noise_freq = np.full(AUTO_LEN, 1200.0, dtype=np.float32)
    pitch_amp  = np.zeros(AUTO_LEN, dtype=np.float32)
    pitch_hz   = np.full(AUTO_LEN, 740.0, dtype=np.float32)
    t_impact   = np.zeros(AUTO_LEN, dtype=np.float32)

    def add_noise_riser(t0: float, t1: float, amp_max: float, f0: float, f1: float, curve: float = 2.2):
        k0, k1 = sec_to_tick(t0), sec_to_tick(t1)
        if k1 <= k0: return
        u = np.linspace(0.0, 1.0, k1 - k0, dtype=np.float32)
        noise_amp[k0:k1] = np.maximum(noise_amp[k0:k1], amp_max * (u ** curve))
        noise_freq[k0:k1] = f0 * ((f1 / f0) ** u)

    def add_downlifter(t0: float, dur_s: float, amp_max: float, f0: float = 11000.0, f1: float = 280.0):
        k0, k1 = sec_to_tick(t0), sec_to_tick(t0 + dur_s)
        if k1 <= k0: return
        u = np.linspace(0.0, 1.0, k1 - k0, dtype=np.float32)
        noise_amp[k0:k1] = np.maximum(noise_amp[k0:k1], amp_max * ((1.0 - u) ** 2.4))
        noise_freq[k0:k1] = f0 * ((f1 / f0) ** u)

    def add_pitch_riser(b0: int, s0: float, b1: int, s1: float, amp_max: float, f0: float = 740.0, f1: float = 2960.0):
        k0, k1 = sec_to_tick(bar_time(b0, s0)), sec_to_tick(bar_time(b1, s1))
        if k1 <= k0: return
        u = np.linspace(0.0, 1.0, k1 - k0, dtype=np.float32)
        env = np.sin(np.pi * np.minimum(1.0, u * 1.05)) * (u ** 0.6)
        pitch_amp[k0:k1] = np.maximum(pitch_amp[k0:k1], amp_max * env)
        pitch_hz[k0:k1]  = f0 * ((f1 / f0) ** u)

    def add_impact(bar: int, vel: float = 0.85):
        k0 = sec_to_tick(bar_time(bar, 0))
        t_impact[k0:min(AUTO_LEN, k0 + 5)] = vel

    # 1. Pre-roll Reverse Cymbal/Noise Swell (0.05s .. 0.90s -> crisp bright shimmer right into Bar 1!)
    add_noise_riser(0.05, T0_SEC, amp_max=0.95, f0=3000.0, f1=15500.0, curve=2.4)
    add_downlifter(T0_SEC, 1.8, amp_max=0.28, f0=10500.0, f1=1400.0)

    for cyc in [0, 64]:
        # Intro B B15-B16 shimmer pitch riser & noise sweep into Build 1
        add_noise_riser(bar_time(15 + cyc, 0), bar_time(17 + cyc, 0), amp_max=0.52, f0=800.0, f1=13500.0, curve=2.0)
        add_pitch_riser(16 + cyc, 0, 17 + cyc, 0, amp_max=0.40, f0=932.0, f1=2800.0)

        # Build 1 B17 Sub Impact Boom (measured -9.5 dB low-end hit on B17!)
        add_impact(17 + cyc, 0.95)
        add_downlifter(bar_time(17 + cyc, 0), 1.6, amp_max=0.38)

        # Build 1 B21-B24 huge noise riser + diagonal 2-octave pitch riser (B23.0..B24.6)!
        add_noise_riser(bar_time(21 + cyc, 0), bar_time(24 + cyc, 8), amp_max=0.82, f0=500.0, f1=15000.0, curve=2.2)
        add_pitch_riser(23 + cyc, 0, 24 + cyc, 10, amp_max=0.75, f0=740.0, f1=3136.0)

        # Drop 1A: Downlifter air splash (keep sub clean so B25 kick+808 punch cuts through!)
        add_downlifter(bar_time(25 + cyc, 0), 2.4, amp_max=0.58)

        # End of Drop 1A B39-B40 diagonal pitch riser into Build 2 (seen in 04_drop1a_p2.png!)
        add_pitch_riser(39 + cyc, 0, 40 + cyc, 8, amp_max=0.65, f0=740.0, f1=2960.0)
        add_noise_riser(bar_time(39 + cyc, 0), bar_time(41 + cyc, 0), amp_max=0.45, f0=900.0, f1=11500.0)

        # Build 2 B41 Sub Impact Boom (measured -9.1 dB low-end hit on B41!)
        add_impact(41 + cyc, 0.95)
        add_downlifter(bar_time(41 + cyc, 0), 1.6, amp_max=0.40)

        # Build 2 B45-B48 noise riser + diagonal pitch riser (B47.0..B48.5, seen in 05_build2_arp.png!)
        add_noise_riser(bar_time(45 + cyc, 0), bar_time(48 + cyc, 8), amp_max=0.82, f0=500.0, f1=15000.0, curve=2.2)
        add_pitch_riser(47 + cyc, 0, 48 + cyc, 8, amp_max=0.72, f0=740.0, f1=2960.0)

        # Drop 1B: Huge Downlifter splash (no extra sub impact colliding with B49 kick +150ms valley!)
        add_downlifter(bar_time(49 + cyc, 0), 2.8, amp_max=0.62)

        # End of Drop 1B B63-B64 diagonal pitch riser (seen in 07_drop1b_p2.png!)
        add_pitch_riser(63 + cyc, 0, 64 + cyc, 8, amp_max=0.68, f0=740.0, f1=3136.0)

        # Breakdown 2 (B65) / Outro (B129) warm impact + calibrated airy wash (balanced 1.8-14kHz!)
        add_impact(65 + cyc, 0.76)
        add_downlifter(bar_time(65 + cyc, 0), 2.6, amp_max=0.33, f0=6200.0, f1=260.0)

    return {
        "noise_amp": noise_amp, "noise_freq": noise_freq,
        "pitch_amp": pitch_amp, "pitch_hz": pitch_hz, "t_impact": t_impact,
    }

def build_master_automation() -> Dict[str, np.ndarray]:
    """Section-adaptive mastering dynamics: intimate dynamic Intro/Break/Outro vs dense loud EDM Drops."""
    ott_mix  = np.full(AUTO_LEN, 0.08, dtype=np.float32)
    drive_db = np.full(AUTO_LEN, -2.0, dtype=np.float32)
    width    = np.full(AUTO_LEN, 1.12, dtype=np.float32)

    def set_range(b0: int, b1: int, ott: float, drv: float, wid: float):
        k0, k1 = sec_to_tick(bar_time(b0, 0)), sec_to_tick(bar_time(b1 + 1, 0))
        ott_mix[k0:k1]  = ott
        drive_db[k0:k1] = drv
        width[k0:k1]    = wid

    for cyc in [0, 64]:
        set_range(1 + cyc,  8 + cyc,  ott=0.02, drv=-2.8, wid=1.42) # Intro A / Break 2A
        set_range(9 + cyc,  16 + cyc, ott=0.18, drv=+1.2, wid=1.40) # Intro B / Break 2B
        set_range(17 + cyc, 24 + cyc, ott=0.52, drv=+5.5, wid=1.44) # Build 1 / Build 3
        set_range(25 + cyc, 40 + cyc, ott=0.54, drv=+5.2, wid=1.48) # Drop 1A / Drop 2A (exact Side/Mid ~0.52!)
        set_range(41 + cyc, 48 + cyc, ott=0.52, drv=+5.8, wid=1.44) # Build 2 / Build 4
        set_range(49 + cyc, 64 + cyc, ott=0.52, drv=+5.0, wid=1.46) # Drop 1B / Drop 2B

    set_range(129, 136, ott=0.02, drv=-2.4, wid=1.42) # Outro A
    set_range(137, 147, ott=0.00, drv=-2.8, wid=1.46) # Outro B

    # Smooth transitions slightly over ~60ms (14 ticks) to avoid abrupt level jumps
    kernel = np.ones(15, dtype=np.float32) / 15.0
    ott_mix  = np.convolve(ott_mix,  kernel, mode="same")
    drive_db = np.convolve(drive_db, kernel, mode="same")
    width    = np.convolve(width,    kernel, mode="same")
    return {"ott_mix": ott_mix, "drive_db": drive_db, "width": width}
