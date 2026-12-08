"""DAWDreamer RenderEngine graph assembly, MIDI export, and deterministic FLAC builder."""
from __future__ import annotations
import os, time
from typing import Dict, List
import numpy as np
import soundfile as sf
import pretty_midi
import dawdreamer as daw

from src.config import SAMPLE_RATE, BUFFER_SIZE, BPM, DURATION_SEC, TOTAL_SAMPLES, AUTO_PPQN
from src.score.theory import Note
from src.score.piano_score import build_piano_chords_score, build_piano_ostinato_score
from src.score.chords_score import build_supersaw_score, build_pluck_gate_score
from src.score.leads_score import (
    build_kawaii_lead_events, build_anthem_lead_events,
    events_to_midi_notes, render_mono_lead_automation,
)
from src.score.bass_score import (
    build_sub808_events, build_reese_events,
    bass_events_to_midi, render_bass_automation,
)
from src.score.drums_score import build_drum_hits, drum_hits_to_midi, render_drums_automation
from src.score.automation import (
    build_sidechain_automation, build_supersaw_automation,
    build_pluck_and_lead_filters, build_fx_risers_automation,
    build_master_automation,
)

DSP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "dsp"))

# Mix bus gains (linear) — systematically calibrated against Kageokuri.flac!
DEFAULT_MIX_GAINS = {
    "piano_grand":      0.92,
    "piano_ostinato":   1.18,
    "supersaw_chords":  0.86,
    "pluck_gate_synth": 1.02,
    "lead_kawaii":      0.92,
    "lead_anthem":      1.02,
    "bass_sub808":      0.92,
    "bass_reese":       0.94,
    "drums_kit":        1.32,
    "fx_risers":        0.84,
}

def _export_midi(notes: List[Note], path: str, program: int = 0, is_drum: bool = False):
    pm = pretty_midi.PrettyMIDI(initial_tempo=BPM)
    inst = pretty_midi.Instrument(program=program, is_drum=is_drum)
    for nt in notes:
        inst.notes.append(pretty_midi.Note(
            velocity=max(1, min(127, nt.vel)),
            pitch=max(0, min(127, nt.pitch)),
            start=max(0.0, nt.start_sec),
            end=max(nt.start_sec + 0.01, nt.start_sec + nt.dur_sec),
        ))
    pm.instruments.append(inst)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pm.write(path)

def _load_poly_faust(eng: daw.RenderEngine, name: str, dsp_file: str, voices: int, notes: List[Note]):
    p = eng.make_faust_processor(name)
    p.set_dsp(os.path.join(DSP_DIR, dsp_file))
    p.num_voices = voices
    p.group_voices = True
    p.dynamic_voices = True
    p.compile()
    for nt in notes:
        p.add_midi_note(nt.pitch, nt.vel, nt.start_sec, nt.dur_sec, beats=False)
    return p

def _load_mono_faust(eng: daw.RenderEngine, name: str, dsp_file: str):
    p = eng.make_faust_processor(name)
    p.set_dsp(os.path.join(DSP_DIR, dsp_file))
    p.compile()
    return p

def render_song(
    out_flac: str = "build/Kageokuri.flac",
    export_midi: bool = True,
    mix_gains: Dict[str, float] | None = None,
    master_params: Dict[str, float] | None = None,
    export_stems_dir: str | None = None,
) -> np.ndarray:
    t_start = time.time()
    gains = dict(DEFAULT_MIX_GAINS)
    if mix_gains:
        gains.update(mix_gains)

    # 1. Generate all symbolic scores
    piano_notes   = build_piano_chords_score()
    ost_notes     = build_piano_ostinato_score()
    saw_notes     = build_supersaw_score()
    pluck_notes   = build_pluck_gate_score()
    kawaii_events = build_kawaii_lead_events()
    anthem_events = build_anthem_lead_events()
    sub808_events = build_sub808_events()
    reese_events  = build_reese_events()
    drum_hits     = build_drum_hits()

    if export_midi:
        _export_midi(piano_notes, "build/midi/01_piano_grand.mid", program=0)
        _export_midi(ost_notes,   "build/midi/02_piano_ostinato.mid", program=0)
        _export_midi(saw_notes,   "build/midi/03_supersaw_chords.mid", program=81)
        _export_midi(pluck_notes, "build/midi/04_pluck_gate_synth.mid", program=81)
        _export_midi(events_to_midi_notes(kawaii_events), "build/midi/05_lead_kawaii.mid", program=80)
        _export_midi(events_to_midi_notes(anthem_events), "build/midi/06_lead_anthem.mid", program=81)
        _export_midi(bass_events_to_midi(sub808_events),  "build/midi/07_bass_sub808.mid", program=38)
        _export_midi(bass_events_to_midi(reese_events),   "build/midi/08_bass_reese.mid", program=39)
        _export_midi(drum_hits_to_midi(drum_hits),        "build/midi/09_drums_kit.mid", is_drum=True)

    # 2. Generate all DAW automation curves (96 PPQN)
    kawaii_auto = render_mono_lead_automation(kawaii_events, default_hz=698.46)
    anthem_auto = render_mono_lead_automation(anthem_events, default_hz=466.16)
    sub808_auto = render_bass_automation(sub808_events, default_hz=58.27)
    reese_auto  = render_bass_automation(reese_events,  default_hz=46.25)
    drums_auto  = render_drums_automation(drum_hits)
    sc_auto     = build_sidechain_automation(drum_hits)
    saw_auto    = build_supersaw_automation()
    flt_auto    = build_pluck_and_lead_filters()
    fx_auto     = build_fx_risers_automation()
    mst_auto    = build_master_automation()

    # 3. Assemble DAWDreamer RenderEngine Graph
    eng = daw.RenderEngine(SAMPLE_RATE, BUFFER_SIZE)
    eng.set_bpm(BPM)

    # Polyphonic instruments
    p_piano = _load_poly_faust(eng, "piano_grand",      "piano_grand.dsp",      24, piano_notes)
    p_ost   = _load_poly_faust(eng, "piano_ostinato",   "piano_ostinato.dsp",   16, ost_notes)
    p_saw   = _load_poly_faust(eng, "supersaw_chords",  "supersaw_chords.dsp",  16, saw_notes)
    p_pluck = _load_poly_faust(eng, "pluck_gate_synth", "pluck_gate_synth.dsp", 16, pluck_notes)

    p_saw.set_automation("/Sequencer/DSP1/Polyphonic/Voices/dawdreamer/bend",   saw_auto["bend"],   ppqn=AUTO_PPQN)
    p_saw.set_automation("/Sequencer/DSP1/Polyphonic/Voices/dawdreamer/cutoff", saw_auto["cutoff"], ppqn=AUTO_PPQN)
    p_pluck.set_automation("/Sequencer/DSP1/Polyphonic/Voices/dawdreamer/cutoff", flt_auto["pluck_cutoff"], ppqn=AUTO_PPQN)

    # Monophonic continuous-glide instruments & drums & FX
    p_kawaii = _load_mono_faust(eng, "lead_kawaii", "lead_kawaii.dsp")
    p_kawaii.set_automation("/dawdreamer/freq_hz", kawaii_auto["freq_hz"], ppqn=AUTO_PPQN)
    p_kawaii.set_automation("/dawdreamer/gate",    kawaii_auto["gate"],    ppqn=AUTO_PPQN)
    p_kawaii.set_automation("/dawdreamer/vel",     kawaii_auto["vel"],     ppqn=AUTO_PPQN)
    p_kawaii.set_automation("/dawdreamer/cutoff",  flt_auto["kawaii_cutoff"], ppqn=AUTO_PPQN)

    p_anthem = _load_mono_faust(eng, "lead_anthem", "lead_anthem.dsp")
    p_anthem.set_automation("/dawdreamer/freq_hz", anthem_auto["freq_hz"], ppqn=AUTO_PPQN)
    p_anthem.set_automation("/dawdreamer/gate",    anthem_auto["gate"],    ppqn=AUTO_PPQN)
    p_anthem.set_automation("/dawdreamer/vel",     anthem_auto["vel"],     ppqn=AUTO_PPQN)

    p_sub = _load_mono_faust(eng, "bass_sub808", "bass_sub808.dsp")
    p_sub.set_automation("/dawdreamer/freq_hz", sub808_auto["freq_hz"], ppqn=AUTO_PPQN)
    p_sub.set_automation("/dawdreamer/gate",    sub808_auto["gate"],    ppqn=AUTO_PPQN)
    p_sub.set_automation("/dawdreamer/vel",     sub808_auto["vel"],     ppqn=AUTO_PPQN)

    p_reese = _load_mono_faust(eng, "bass_reese", "bass_reese.dsp")
    p_reese.set_automation("/dawdreamer/freq_hz", reese_auto["freq_hz"],   ppqn=AUTO_PPQN)
    p_reese.set_automation("/dawdreamer/gate",    reese_auto["gate"],      ppqn=AUTO_PPQN)
    p_reese.set_automation("/dawdreamer/vel",     reese_auto["vel"],       ppqn=AUTO_PPQN)
    p_reese.set_automation("/dawdreamer/cutoff",  flt_auto["reese_cutoff"], ppqn=AUTO_PPQN)

    p_drums = _load_mono_faust(eng, "drums_kit", "drums_kit.dsp")
    for k, arr in drums_auto.items():
        p_drums.set_automation(f"/dawdreamer/{k}", arr, ppqn=AUTO_PPQN)

    p_fx = _load_mono_faust(eng, "fx_risers", "fx_risers.dsp")
    for k, arr in fx_auto.items():
        p_fx.set_automation(f"/dawdreamer/{k}", arr, ppqn=AUTO_PPQN)

    # Bus mixing & sidechain routing
    bus_synth_pre = eng.make_add_processor("bus_synth_pre", [
        gains["supersaw_chords"], gains["pluck_gate_synth"],
        gains["lead_kawaii"], gains["lead_anthem"],
    ])
    sc_synth = _load_mono_faust(eng, "sc_synth", "bus_sidechain.dsp")
    sc_synth.set_automation("/dawdreamer/sc", sc_auto["sc_synth"], ppqn=AUTO_PPQN)

    bus_bass_pre = eng.make_add_processor("bus_bass_pre", [gains["bass_sub808"], gains["bass_reese"]])
    sc_bass = _load_mono_faust(eng, "sc_bass", "bus_sidechain.dsp")
    sc_bass.set_automation("/dawdreamer/sc", sc_auto["sc_bass"], ppqn=AUTO_PPQN)

    bus_master_pre = eng.make_add_processor("bus_master_pre", [
        gains["piano_grand"], gains["piano_ostinato"],
        1.0, 1.0, gains["drums_kit"], gains["fx_risers"],
    ])

    p_master = _load_mono_faust(eng, "master_chain", "master_chain.dsp")
    p_master.set_automation("/dawdreamer/ott_mix",  mst_auto["ott_mix"],  ppqn=AUTO_PPQN)
    p_master.set_automation("/dawdreamer/drive_db", mst_auto["drive_db"], ppqn=AUTO_PPQN)
    p_master.set_automation("/dawdreamer/width",    mst_auto["width"],    ppqn=AUTO_PPQN)
    if master_params:
        for k, v in master_params.items():
            p_master.set_parameter(f"/dawdreamer/{k}", float(v))

    graph = [
        (p_piano,  []),
        (p_ost,    []),
        (p_saw,    []),
        (p_pluck,  []),
        (p_kawaii, []),
        (p_anthem, []),
        (p_sub,    []),
        (p_reese,  []),
        (p_drums,  []),
        (p_fx,     []),
        (bus_synth_pre, ["supersaw_chords", "pluck_gate_synth", "lead_kawaii", "lead_anthem"]),
        (sc_synth,      ["bus_synth_pre"]),
        (bus_bass_pre,  ["bass_sub808", "bass_reese"]),
        (sc_bass,       ["bus_bass_pre"]),
        (bus_master_pre, ["piano_grand", "piano_ostinato", "sc_synth", "sc_bass", "drums_kit", "fx_risers"]),
        (p_master,      ["bus_master_pre"]),
    ]

    if export_stems_dir:
        for proc in [p_piano, p_ost, p_saw, p_pluck, p_kawaii, p_anthem, sc_synth, sc_bass, p_drums, p_fx]:
            proc.record = True

    eng.load_graph(graph)
    eng.render(DURATION_SEC)
    audio = eng.get_audio().T  # (samples, 2)

    if export_stems_dir:
        os.makedirs(export_stems_dir, exist_ok=True)
        def _fit(arr: np.ndarray) -> np.ndarray:
            arr = arr.T
            if len(arr) > TOTAL_SAMPLES:
                return arr[:TOTAL_SAMPLES]
            if len(arr) < TOTAL_SAMPLES:
                return np.concatenate([arr, np.zeros((TOTAL_SAMPLES - len(arr), 2), dtype=np.float32)], axis=0)
            return arr
        stem_map = {
            "drums": _fit(p_drums.get_audio()) * gains["drums_kit"],
            "bass":  _fit(sc_bass.get_audio()),
            "piano": _fit(p_piano.get_audio()) * gains["piano_grand"] + _fit(p_ost.get_audio()) * gains["piano_ostinato"],
            "synth": _fit(sc_synth.get_audio()),
            "fx":    _fit(p_fx.get_audio()) * gains["fx_risers"],
        }
        for sname, sdata in stem_map.items():
            sdata = np.clip(np.nan_to_num(sdata, nan=0.0), -0.999, 0.999)
            sf.write(os.path.join(export_stems_dir, f"{sname}.wav"), sdata, SAMPLE_RATE, subtype="PCM_16")

    # Guarantee exact 10,372,320 sample length matching original Kageokuri.flac
    if len(audio) > TOTAL_SAMPLES:
        audio = audio[:TOTAL_SAMPLES]
    elif len(audio) < TOTAL_SAMPLES:
        pad = np.zeros((TOTAL_SAMPLES - len(audio), 2), dtype=np.float32)
        audio = np.concatenate([audio, pad], axis=0)

    # Guard against NaN/Inf and clip safely
    audio = np.nan_to_num(audio, nan=0.0, posinf=0.9988, neginf=-0.9988)
    audio = np.clip(audio, -0.999, 0.999)

    os.makedirs(os.path.dirname(out_flac), exist_ok=True)
    sf.write(out_flac, audio, SAMPLE_RATE, format="FLAC", subtype="PCM_16")
    elapsed = time.time() - t_start
    print(f"Built {out_flac} ({len(audio)} samples, {len(audio)/SAMPLE_RATE:.3f}s) in {elapsed:.2f}s | peak={np.max(np.abs(audio)):.4f}")
    return audio
