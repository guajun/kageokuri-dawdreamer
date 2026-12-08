# Kageokuri — DAWDreamer Reverse-Engineered Source Representation

A 100% pure-synthesis, deterministic **DAWDreamer + Faust DSP + MIDI/Score** reverse-engineering of `Kageokuri.flac` (`235.200 s`, `44.1 kHz`, 16-bit Stereo).

Zero audio samples from the original recording (or separated stems) and zero external binary VSTs/SoundFonts are used at build time — every sound (modal/inharmonic grand piano, stereo ping-pong ostinato, 9-voice JP-8000 supersaws with pitch dives & scoops, gated build plucks, expressive legato vocal-formant Kawaii lead, octave-layered Anthem lead, 808 sub bass, saturated Reese bass, full synthesized Future Bass drum kit, sweeps/risers/impacts, phase-aligned sidechain ducking, and 3-band OTT + brickwall mastering chain) is compiled from readable `.dsp` and `.py` source code inside DAWDreamer.

## Reverse-Engineered Musical Blueprint

- **Tempo**: Exact `150.000 BPM` (`1 beat = 0.400 s`, `1 bar = 1.600 s`, `1/16 step = 0.100 s`)
- **Grid Origin**: `T0 = 0.900 s` (pre-roll reverse cymbal swell `0.00–0.90 s` into Musical Bar 1)
- **Length**: `144` musical bars + `3.90 s` reverb tail = exact `10,372,320` samples (`235.200 s`)
- **Key**: `Db Major / Bb Minor` (5 flats)
- **Macro Form** (`64`-bar Cycle 1 + `64`-bar Cycle 2 + `16`-bar Outro):
  - `B01–B08` / `B65–B72` / `B129–B136`: Intro A / Breakdown 2A / Outro A (`Gbmaj7 → Dbadd9 → Ab → Ab/C → Bbm7` + `F5-Eb5-Bb5-Eb5` 1/8 ostinato w/ 3/16 stereo ping-pong delay)
  - `B09–B16` / `B73–B80`: Intro B / Breakdown 2B (warm low-passed pad + counter-melody + entering pitch-gliding Kawaii lead)
  - `B17–B24` / `B81–B88`: Build-up 1 / 3 (B17 sub impact, syncopated percussion, 4-on-floor → 1/8 → 1/32 pitch-ramped snare roll, 2-octave diagonal pitch riser)
  - `B25–B40` / `B89–B104`: Drop 1A / 2A (Future Bass half-time groove, `-10 st` pitch-dive chord & `Gb1→B0` 808 dive, `+2.5 st` upward chord scoops, `Ab2` bass octave pop, chopped Kawaii vocal-formant lead)
  - `B41–B48` / `B105–B112`: Build-up 2 / 4 (B41 sub impact, rhythmic gated `Gbmaj7/Bbm9` pluck cluster w/ 1/2-bar pumping, accelerating snare roll, `F5 → Ab5` pre-drop synth call)
  - `B49–B64` / `B113–B128`: Drop 1B / 2B Anthem Climax (`Gb-Ab-Fm-Bbm | Gb-Ab-Db-Bbm | Gb-Ab-Fm-Bbm | Ebm-Fm-Bbm-Bbm`, Beat 1 & 3 kick + Beat 3 wide layered snare, `+150 ms` sidechain breath valley, soaring octave-doubled supersaw lead)
  - `B137–B144`: Outro B (solo grand piano + high-register sparkle resolution fading to exact `235.200 s`)

## Project Structure

```text
kageokuri-dawdreamer/
├── build.py                      # Deterministic master build script -> build/Kageokuri.flac + build/midi/*.mid
├── evaluate.py                   # Quantitative multi-metric evaluation & A/B clip generator
├── requirements.txt
├── src/
│   ├── config.py                 # Exact SR, BPM, T0, TOTAL_SAMPLES, 96-PPQN automation constants
│   ├── engine.py                 # DAWDreamer RenderEngine graph assembly, MIDI export & FLAC writer
│   ├── dsp/                      # 12 pure Faust DSP instruments, effects & mastering processors
│   │   ├── piano_grand.dsp       # Keyboard-tracked modal/inharmonic grand piano + Zita-Rev1 hall
│   │   ├── piano_ostinato.dsp    # Felt-bell high piano + 3/16th (300 ms) stereo ping-pong delay
│   │   ├── supersaw_chords.dsp   # 9-voice JP-8000 stereo supersaw w/ automated pitch bend & cutoff
│   │   ├── pluck_gate_synth.dsp  # 5-voice resonant gated chord pluck for Build 2/4
│   │   ├── lead_kawaii.dsp       # Legato portamento vocal-formant bright saw+oct lead + 3/16 echo
│   │   ├── lead_anthem.dsp       # Soaring octave-doubled supersaw anthem lead
│   │   ├── bass_sub808.dsp       # Clean sine + soft-saturated 808 sub bass w/ pitch dives
│   │   ├── bass_reese.dsp        # Mono sub + stereo saturated mid-Reese bass
│   │   ├── drums_kit.dsp         # Full synthesized drum kit (finite-gate Kick, layered Snare/Clap, Build Snare, Hats, Crash, Ride, Perc, Tom)
│   │   ├── fx_risers.dsp         # Stereo noise sweeps, reverse swell, diagonal pitch risers & sub impacts
│   │   ├── bus_sidechain.dsp     # Sample-smoothed sidechain ducker driven by 96-PPQN automation
│   │   └── master_chain.dsp      # 3-band OTT multiband glue + mastering EQ + M/S stereo width + brickwall limiter
│   └── score/                    # Symbolic musical scores & 96-PPQN DAW automation generators
│       ├── theory.py
│       ├── piano_score.py
│       ├── chords_score.py
│       ├── leads_score.py
│       ├── bass_score.py
│       ├── drums_score.py
│       └── automation.py
└── build/
    ├── Kageokuri.flac            # Rendered artifact (44100 Hz, 16-bit Stereo, 10,372,320 samples)
    └── midi/                     # 9 exported Standard MIDI tracks (4,229 total notes)
```

## Build & Verify

```powershell
.venv\Scripts\python.exe build.py
.venv\Scripts\python.exe evaluate.py --ab
```

## Final Verification Metrics (`v9` vs Original `Kageokuri.flac`)

| Metric | Original | DAWDreamer Build (`v9`) | Diff / Score |
|---|---:|---:|---:|
| Sample Rate / Channels / Bit Depth | 44100 Hz / 2ch / PCM_16 | 44100 Hz / 2ch / PCM_16 | Exact parity |
| Total Samples / Duration | 10,372,320 / 235.200 s | 10,372,320 / 235.200 s | 0 samples diff |
| Peak Amplitude | 0.9989 | 0.9988 | -0.0001 |
| Full-Mix RMS | -9.49 dB | -9.35 dB | **+0.14 dB** |
| Stereo Side/Mid Ratio | 0.522 | 0.571 | +0.049 |
| **6-Band Octave Spectral MAE** | — | — | **0.82 dB** (all 6 bands within `±1.2 dB`; `Drop2B: 0.76 dB`) |
| **Log-Mel Cosine Similarity** | — | — | **0.8970** (`Drop1B: 0.9365`, `Build1: 0.9154`, `IntroB: 0.8950`) |
| **Chroma Cosine Similarity** | — | — | **0.8399** (`IntroA: 0.8850`, `OutroA: 0.8696`, `Drop2B: 0.8674`) |
| **RMS Envelope Correlation** | — | — | **0.8947** (`OutroB: 0.9013`, `Break2A: 0.8759`, `Drop2B: 0.7728`) |
| **Onset Strength Correlation** | — | — | **0.6511** (`OutroB: 0.7777`, `Break2B: 0.7147`, `Build4: 0.7105`) |
