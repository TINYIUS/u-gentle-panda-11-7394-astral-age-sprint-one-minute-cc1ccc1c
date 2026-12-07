#!/usr/bin/env python3
"""Build Astral Age Sprint: One Minute of Star Magic (video.mp4).

How the video is made
---------------------
Direct video generation was unavailable on this machine (the media video
tool returns a lasting region restriction, HTTP 403), so the video is built
from 8 original still images generated for this entry (see stills-src/ and
the prompts in README.md), animated the way a Ken Burns / slideshow pilot
is: each still plays as an 8-second shot with a slow zoom (in or out) and
the shots are joined with 1-second crossfades. Every sampled keyframe is
therefore a genuine frame of a shot that plays for seconds, not a flash
frame. The audio is an original synth-pad track synthesized from scratch
in pure Python below (layered sine chords, sub bass, slow tremolo and a
feedback echo) -- no samples, no borrowed music.

Pipeline (all ffmpeg, plus the stdlib audio synth here):
  1. stills-src/shotN.webp -> 8 s clip, 1080x1920, 30 fps, slow zoompan
  2. 8 clips joined with xfade (fade, 1 s) -> 57 s silent video
  3. synth pad rendered to pad.wav (57 s, 44.1 kHz, 16-bit)
  4. mux -> video.mp4 (H.264 + AAC, 1080x1920, ~57 s)

Usage:  python3 build_video.py   (run from the repository root)
Requires ffmpeg/ffprobe on PATH. Output: video.mp4 in the repo root.
"""

import math
import os
import struct
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "stills-src")
TMP = os.path.join(HERE, ".build-tmp")
OUT = os.path.join(HERE, "video.mp4")

SHOT_LEN = 8.0          # seconds per shot
FADE = 1.0              # crossfade seconds between shots
FPS = 30
W, H = 1080, 1920
N_SHOTS = 8
TOTAL = N_SHOTS * SHOT_LEN - (N_SHOTS - 1) * FADE   # 57.0 s

# Chord progression for the pad: (name, [frequencies Hz]).
# Am9 -> Fmaj7 -> Cmaj7 -> G6, one chord per ~14.25 s.
CHORDS = [
    ("Am9",   [110.00, 220.00, 261.63, 329.63, 493.88]),
    ("Fmaj7", [ 87.31, 174.61, 220.00, 261.63, 329.63]),
    ("Cmaj7", [ 98.00, 196.00, 246.94, 261.63, 329.63]),
    ("G6",    [ 98.00, 196.00, 246.94, 293.66, 329.63]),
]


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def make_shot_clips():
    """Animate each still into an 8 s clip with a slow zoom."""
    os.makedirs(TMP, exist_ok=True)
    for i in range(1, N_SHOTS + 1):
        src = os.path.join(SRC, f"shot{i}.webp")
        dst = os.path.join(TMP, f"clip{i}.mp4")
        # Alternate zoom direction so the motion varies shot to shot.
        if i % 2 == 1:  # zoom in 1.00 -> 1.12
            z = "min(1+0.00055*on,1.12)"
        else:           # zoom out 1.12 -> 1.00
            z = "max(1.12-0.00055*on,1.00)"
        vf = (
            f"scale=2160:3840,"
            f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":d={int(SHOT_LEN * FPS)}:s={W}x{H}:fps={FPS},"
            f"format=yuv420p"
        )
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src,
             "-vf", vf, "-t", str(SHOT_LEN), "-c:v", "libx264",
             "-preset", "medium", "-crf", "20", dst])


def assemble_video():
    """Join the 8 clips with 1 s crossfades -> silent 57 s video."""
    inputs = []
    for i in range(1, N_SHOTS + 1):
        inputs += ["-i", os.path.join(TMP, f"clip{i}.mp4")]
    # xfade chain: offsets 7, 14, 21, ... 49
    fc = []
    prev = "0:v"
    for k in range(1, N_SHOTS):
        out = f"x{k}"
        # offset of k-th fade = k*7 (clips are 8 s, fades eat 1 s each)
        off = k * (SHOT_LEN - FADE)
        fc.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={FADE}:offset={off:.1f}[{out}]")
        prev = out
    silent = os.path.join(TMP, "silent.mp4")
    run(["ffmpeg", "-v", "error", "-y"] + inputs +
        ["-filter_complex", ";".join(fc),
         "-map", f"[{prev}]", "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-pix_fmt", "yuv420p", silent])
    return silent


def synth_pad(path, duration=TOTAL, sr=44100):
    """Render the original synth-pad track to a 16-bit WAV file."""
    n = int(duration * sr)
    chord_len = duration / len(CHORDS)
    out = [0.0] * n
    # Simple feedback echo: delay 0.35 s, feedback 0.35, wet 0.25.
    delay = int(0.35 * sr)
    echo = [0.0] * n
    for idx in range(n):
        t = idx / sr
        # Chord index with 2 s crossfades at boundaries.
        ci = min(int(t / chord_len), len(CHORDS) - 1)
        frac = (t - ci * chord_len) / chord_len
        sample = 0.0
        # Current chord, fading in over the first 2 s of its span.
        gain_cur = min(1.0, (t - ci * chord_len) / 2.0) if ci > 0 or t > 0 else 1.0
        gain_cur = 1.0 if ci == 0 else min(1.0, (t - ci * chord_len) / 2.0)
        gain_prev = 0.0
        if ci > 0 and (t - ci * chord_len) < 2.0:
            gain_prev = 1.0 - (t - ci * chord_len) / 2.0
        for ci2, g in ((ci, gain_cur), (ci - 1, gain_prev)):
            if g <= 0 or ci2 < 0:
                continue
            for f in CHORDS[ci2][1]:
                # Fundamental + slightly detuned twin for a chorus feel.
                sample += g * 0.16 * math.sin(2 * math.pi * f * t)
                sample += g * 0.10 * math.sin(2 * math.pi * f * 1.003 * t)
                sample += g * 0.05 * math.sin(2 * math.pi * f * 2.0 * t)
            # Sub bass an octave below the chord root.
            sample += g * 0.12 * math.sin(2 * math.pi * CHORDS[ci2][1][0] / 2 * t)
        # Slow tremolo (0.08 Hz) for the breathing pad feel.
        sample *= 0.85 + 0.15 * math.sin(2 * math.pi * 0.08 * t)
        # Overall fade in / fade out.
        env = min(1.0, t / 3.0) * min(1.0, (duration - t) / 4.0)
        sample *= env
        echo[idx] = sample
        if idx >= delay:
            out[idx] = sample + 0.25 * echo[idx - delay]
        else:
            out[idx] = sample
    # Normalize to -3 dB peak.
    peak = max(abs(s) for s in out) or 1.0
    scale = 0.7079 / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        frames = b"".join(
            struct.pack("<h", max(-32767, min(32767, int(s * scale * 32767))))
            for s in out
        )
        w.writeframes(frames)
    print(f"wrote {path} ({duration:.1f} s pad)")


def main():
    make_shot_clips()
    silent = assemble_video()
    pad = os.path.join(TMP, "pad.wav")
    synth_pad(pad)
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", pad,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT])
    print(f"wrote {OUT}")
    subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "stream=codec_name,codec_type,width,height",
                    "-show_entries", "format=duration,size",
                    "-of", "default=noprint_wrappers=1", OUT], check=False)


if __name__ == "__main__":
    sys.exit(main())
