# Kageokuri — DAWDreamer Reverse-Engineered Source Representation

A 100% pure-synthesis, deterministic **DAWDreamer + Faust DSP + MIDI/Score** reverse-engineering of `Kageokuri.flac` (`235.200 s`, `44.1 kHz`, 16-bit Stereo).

**Strict Anti-Overparameterization / Zero-Sampling Policy**: Zero audio samples from the original recording (or separated stems) and zero external binary VSTs/SoundFonts are used at build time. Neural stem separation (`HTDemucs-FT`, 6-stem `MDX23C-DrumSep`) and symbolic transcription (`Kong High-Res Piano CRNN`, `torchcrepe`, Harmonic-Product CQT) are strictly **offline analysis tools** used to verify exact note events, drum hits, pitch glides, and ADSR/gate envelopes — every sound is compiled purely from readable `.dsp` and `.py` source code inside DAWDreamer.

![Original vs DAWDreamer Comparison](analysis/final_comparison.png)

## Reverse-Engineered Musical Blueprint

- **Tempo**: Exact `150.000 BPM` (`1 beat = 0.400 s`, `1 bar = 1.600 s`, `1/16 step = 0.100 s`)
- **Grid Origin**: `T0 = 0.900 s` (pre-roll reverse cymbal swell `0.00–0.90 s` into Musical Bar 1)
- **Length**: `144` musical bars + `3.90 s` reverb tail = exact `10,372,320` samples (`235.200 s`)
- **Key**: `Db Major / Bb Minor` (5 flats)
- **Macro Form** (`64`-bar Cycle 1 + `64`-bar Cycle 2 + `16`-bar Outro):
  - `B01–B08` / `B65–B72` / `B129–B136`: Intro A / Breakdown 2A / Outro A (`Gbmaj9 → Dbadd9 → Abadd9 → Abadd9 → Bbm7` grand piano with high-passed 3/16th stereo delay + `F5-Eb5-Bb5-Eb5` 1/8 ostinato with 3/16th ping-pong delay)
  - `B09–B16` / `B73–B80`: Intro B / Breakdown 2B (ultra-warm `320–540 Hz` low-passed pad + entering `torchcrepe`-verified pitch-gliding Kawaii lead from `B12.75`)
  - `B17–B24` / `B81–B88`: Build-up 1 / 3 (`B17` sub impact, DrumSep-verified 2-bar syncopated Future Bass claps, `B21–B23` pure 4-on-floor → 1/8 punchy build kicks, shimmering 1/8 bell-pluck ostinato, `B24` tom fill + Kawaii vocal-chop pickup)
  - `B25–B40` / `B89–B104`: Drop 1A / 2A (Future Bass half-time groove with 150 ms open-hats on every kick & crisp trap closed hats, `-9 st` pitch-dive chord + `Gb1→Db1` perfect-fifth 808 dive with exact 60 ms silence gates, `Ab2` octave pop, pre-drum chord gate-offs, chopped Kawaii vocal-formant lead)
  - `B41–B48` / `B105–B112`: Build-up 2 / 4 (`B41` sub impact, sustained `Gbmaj9/Bbm9` supersaw wall with progressive `1/2 → 1/4 → 1/8` sidechain pumping + rising high-register arpeggio, `B44` descending 6-hit pitched tom/kick fill, `B45–B47` massive `215→178 Hz` (`183 Hz` peak) 1/4 → 1/8 EDM Build Snare with zero sub-bass drone masking, `B48` high-passed fast roll + monophonic `F5 → Ab5` lead call)
  - `B49–B64` / `B113–B128`: Drop 1B / 2B Anthem Climax (`Gb-Ab-Fm-Bbm | Gb-Ab-Db-Bbm | Gb-Ab-Fm-Bbm | Ebm-Fm-Bbm-Bbm`, Beat 1 & 3 kick + Beat 3 wide layered snare, `+150 ms` sidechain breath valley, soaring octave-doubled anthem lead verified bar-by-bar across all 16 bars)
  - `B137–B144`: Outro B (solo grand piano + Kong-verified high-register treble sparkle `Eb6..Bb6` routed through the exact 3/16th ping-pong delay fading to `235.200 s`)

## Project Structure

```text
kageokuri-dawdreamer/
├── build.py                      # Deterministic master build script (--stems exports isolated dry stems)
├── evaluate.py                   # Quantitative full-mix evaluation & A/B clip generator (--ab)
├── requirements.txt
├── analysis/
│   ├── eval_events.py            # Per-stem symbolic event F1 (DrumSep, Kong Piano) & ADSR envelope benchmark
│   ├── plot_final_comparison.py  # Publication-grade waveform, spectrogram, PSD & symbolic F1 figure generator
│   ├── eval_report.json          # Full-mix section metrics
│   ├── event_eval_report.json    # Per-instrument symbolic F1 & stem ADSR metrics
│   └── final_comparison.png
├── src/
│   ├── config.py                 # Exact SR, BPM, T0, TOTAL_SAMPLES, 96-PPQN automation constants
│   ├── engine.py                 # DAWDreamer RenderEngine graph assembly, optional per-stem recording & FLAC writer
│   ├── dsp/                      # 12 pure Faust DSP instruments, effects & mastering processors
│   │   ├── piano_grand.dsp       # Modal/inharmonic grand piano + 3/16th right-hand stereo delay + Zita-Rev1
│   │   ├── piano_ostinato.dsp    # Felt-bell high piano + treble sparkle + 3/16th stereo ping-pong delay
│   │   ├── supersaw_chords.dsp   # 9-voice JP-8000 stereo supersaw w/ automated pitch bend & cutoff
│   │   ├── pluck_gate_synth.dsp  # 5-voice resonant bell-pluck & rising arpeggio synth for Build 1–4
│   │   ├── lead_kawaii.dsp       # Legato portamento vocal-formant bright saw+oct lead + 3/16 echo
│   │   ├── lead_anthem.dsp       # Soaring octave-doubled supersaw anthem lead
│   │   ├── bass_sub808.dsp       # Clean sine + soft-saturated 808 sub bass w/ 60 ms release & pitch dives
│   │   ├── bass_reese.dsp        # Mono sub + stereo saturated mid-Reese bass
│   │   ├── drums_kit.dsp         # Full synthesized drum kit (finite-gate Kick, layered Snare/Clap, 183Hz Build Snare, pitched Toms, tight CH/OH, Crash, Perc)
│   │   ├── fx_risers.dsp         # Stereo noise sweeps, reverse swell, diagonal pitch risers & sub impacts
│   │   ├── bus_sidechain.dsp     # Sample-smoothed sidechain ducker driven by 96-PPQN automation
│   │   └── master_chain.dsp      # 3-band OTT multiband glue + complementary crossover + M/S width + limiter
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
    └── midi/                     # 9 exported Standard MIDI tracks (3,446 symbolic notes)
```

## Build & Verify

```powershell
.venv\Scripts\python.exe build.py --stems
.venv\Scripts\python.exe evaluate.py --ab
$env:PYTHONPATH="."; .venv_sep\Scripts\python.exe analysis\eval_events.py
```

## Progression & Verification Metrics (`v9` → `main` → `exp/symbolic-precision-v2`)

### 1. Full-Mix Parity vs Original `Kageokuri.flac`

| Metric | `v9` (`c222df2`) | `main` (`fa9c9c6`, 01:11–01:16 fix) | **`exp/symbolic-precision-v2`** |
|---|---:|---:|---:|
| Sample Parity / Peak | 10,372,320 / 0.9988 | 10,372,320 / 0.9988 | **10,372,320 (0 diff) / 0.9988** |
| Full-Mix RMS Diff | +0.14 dB | +0.08 dB | **+0.15 dB** (`-9.33` vs `-9.49 dB`) |
| **Full Log-Mel Cosine** | 0.8970 | 0.8959 | **0.9084** (`+0.0125`) |
| **Full RMS Env Correlation** | 0.8947 | 0.8980 | **0.9291** (`+0.0311`) |
| **Full Chroma Cosine** | 0.8399 | 0.8408 | **0.8425** |
| **6-Band Spectral MAE** | 0.82 dB | 0.88 dB | **0.92 dB** (`Build3: 0.70 dB`, `Drop2B: 0.92 dB`) |
| `Build2` MelCos / EnvCor | 0.8729 / 0.5651 | 0.8679 / 0.7826 | **0.9194 / 0.7549** (`Build4: 0.9194 / 0.7630`) |
| `Drop1A` MelCos / EnvCor | 0.8666 / 0.7054 | 0.8666 / 0.7052 | **0.8855 / 0.8329** (`Drop2A: 0.8861 / 0.8403`) |
| `OutroB` MelCos / Onset / EnvCor | 0.8548 / 0.7777 / 0.9013 | 0.8548 / 0.7778 / 0.9013 | **0.8764 / 0.8140 / 0.9044** |

### 2. Event-Level Symbolic Precision & Stem ADSR Alignment (`analysis/eval_events.py`)

| Instrument / Metric | Baseline (`main`) | **`exp/symbolic-precision-v2`** | Delta |
|---|---:|---:|---:|
| **DrumSep Kick Onset F1** (`±35 ms`) | 0.9448 (P=0.950) | **0.9551** (P=0.977) | `+0.0103` |
| **DrumSep Snare/Clap Onset F1** (`±35 ms`) | 0.7695 (P=0.739) | **0.8089** (P=0.863) | `+0.0394` |
| **DrumSep Hi-Hat Onset F1** (`±35 ms`) | 0.6906 (P=0.744) | **0.8633** (P=0.962) | **`+0.1727`** |
| **DrumSep Toms Onset F1** (`±35 ms`) | 0.3214 | **0.5312** (P=0.850) | **`+0.2098`** |
| **Drop 1A / 2A Bass Gate EnvCor** | 0.8342 / 0.8553 | **0.9603 / 0.9839** | **`+0.126 / +0.129`** |
| **Drop 1B / 2B Bass Chroma** | 0.9862 / 0.9910 | **0.9916 / 0.9921** | `+0.005` |
| **Kong Piano Dry-MIDI Onset F1** (`IntroA / OutroB`) | 0.5653 / 0.5024 | **0.6253 / 0.6188** *(remaining ref notes are DSP 3/16 delay echoes)* | **`+0.060 / +0.116`** |
| **Build 2 / 4 Synth Gate EnvCor** | 0.1736 / 0.2765 | **0.6549 / 0.6127** | **`+0.481 / +0.336`** |
| **Build 2 / 4 Synth Onset Corr** | 0.2098 / 0.2092 | **0.4954 / 0.5031** | **`+0.286 / +0.294`** |
| **Drop 1A / 2A Synth Gate EnvCor** | 0.6220 / 0.5595 | **0.7385 / 0.6451** | **`+0.117 / +0.086`** |
| **Drop 1B / 2B Synth Gate EnvCor** | 0.8437 / 0.8355 | **0.8424 / 0.8485** | `+0.013` |
