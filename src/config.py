"""Core timing, tuning, and build constants reverse-engineered from Kageokuri.flac."""

SAMPLE_RATE = 44100
BUFFER_SIZE = 128
BPM = 150.0
BEATS_PER_BAR = 4
BEAT_SEC = 60.0 / BPM             # 0.400000 s (17,640 samples)
BAR_SEC = BEATS_PER_BAR * BEAT_SEC # 1.600000 s (70,560 samples)
STEP16_SEC = BEAT_SEC / 4.0       # 0.100000 s (4,410 samples)
STEP32_SEC = BEAT_SEC / 8.0       # 0.050000 s (2,205 samples)

# Exact grid alignment measured to single-sample precision:
# 0.000s..0.900s is the pre-roll reverse noise swell; Musical Bar 1 Beat 1 starts at T0 = 0.900s.
T0_SEC = 0.900
TOTAL_SAMPLES = 10372320          # Exact sample count of Kageokuri.flac
DURATION_SEC = TOTAL_SAMPLES / SAMPLE_RATE  # 235.200000 s (147 bars = 588 beats)

# Automation resolution (96 PPQN at 150 BPM -> 240 Hz control rate = 4.167 ms per tick)
AUTO_PPQN = 96
TOTAL_BEATS = DURATION_SEC / BEAT_SEC  # 588.0 beats
AUTO_LEN = int(round(TOTAL_BEATS * AUTO_PPQN))  # 56,448 ticks

# Key: Db Major / Bb Minor (5 flats)
KEY_NAME = "Db Major / Bb Minor"
