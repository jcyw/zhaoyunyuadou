#!/usr/bin/env python3
"""合成《平安夜护礼》圣诞风格循环 BGM（八音盒/钟琴 + 温暖和弦 + 雪橇铃铛），通过 ffmpeg 编码为 MP3。"""

from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "christmas-theme" / "resources" / "music"
SR = 44100

NOTE_INDEX = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4,
    "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
    "A#": 10, "Bb": 10, "B": 11,
}


def note_freq(name: str) -> float:
    if name in ("R", "-", ""):
        return 0.0
    pitch = name[:-1]
    octave = int(name[-1])
    midi = (octave + 1) * 12 + NOTE_INDEX[pitch]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def synth_bell(freq: float, dur: float, amp: float = 0.28) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    if freq <= 0:
        return np.zeros(n, dtype=np.float32)
    env = np.exp(-t * 4.2) * (1.0 - np.exp(-t * 180.0))
    sig = (
        0.65 * np.sin(2 * np.pi * freq * t)
        + 0.25 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 6.5)
        + 0.12 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 9.0)
        + 0.06 * np.sin(2 * np.pi * freq * 4.02 * t) * np.exp(-t * 12.0)
    )
    return (sig * env * amp).astype(np.float32)


def synth_pad(freqs: list[float], dur: float, amp: float = 0.09) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    fade_in = np.minimum(1.0, t / 0.06)
    fade_out = np.minimum(1.0, (dur - t) / 0.08)
    env = np.clip(fade_in * fade_out, 0.0, 1.0)
    sig = np.zeros(n, dtype=np.float32)
    for f in freqs:
        if f > 0:
            sig += (
                0.7 * np.sin(2 * np.pi * f * t)
                + 0.2 * np.sin(2 * np.pi * f * 2.0 * t)
                + 0.1 * np.sin(2 * np.pi * f * 0.5 * t)
            )
    if freqs:
        sig /= len(freqs)
    return (sig * env * amp).astype(np.float32)


def synth_bass(freq: float, dur: float, amp: float = 0.18) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    if freq <= 0:
        return np.zeros(n, dtype=np.float32)
    env = np.exp(-t * 3.0) * (1.0 - np.exp(-t * 90.0))
    sig = 0.75 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2.0 * t)
    return (sig * env * amp).astype(np.float32)


def synth_sleigh_bell(dur: float = 0.12, amp: float = 0.055, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = rng.normal(0.0, 1.0, n)
    # High metallic shimmer around 4k-8kHz
    shimmer = (
        np.sin(2 * np.pi * 4320 * t)
        + np.sin(2 * np.pi * 5870 * t)
        + np.sin(2 * np.pi * 7410 * t)
    ) / 3.0
    env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 400.0))
    return (((0.45 * noise + 0.55 * shimmer) * env) * amp).astype(np.float32)


def render_track(
    bpm: float,
    melody: list[tuple[str, float]],
    chords: list[tuple[list[str], float]],
    bass_line: list[tuple[str, float]],
    sleigh_every_beats: float = 1.0,
    repeats: int = 2,
) -> np.ndarray:
    beat_sec = 60.0 / bpm
    total_beats = sum(d for _, d in melody)
    total_sec = total_beats * beat_sec * repeats
    total_samples = int(SR * total_sec)
    left = np.zeros(total_samples, dtype=np.float32)
    right = np.zeros(total_samples, dtype=np.float32)

    for rep in range(repeats):
        base_sec = rep * total_beats * beat_sec

        # Melody (slightly panned for stereo warmth)
        cur = base_sec
        for note, beats in melody:
            dur = beats * beat_sec
            seg = synth_bell(note_freq(note), max(dur * 1.15, 0.22), amp=0.30)
            i0 = int(cur * SR)
            i1 = min(total_samples, i0 + len(seg))
            if i1 > i0:
                left[i0:i1] += seg[: i1 - i0] * 0.92
                right[i0:i1] += seg[: i1 - i0] * 1.0
            cur += dur

        # Chords
        cur = base_sec
        for chord_notes, beats in chords:
            dur = beats * beat_sec
            seg = synth_pad([note_freq(n) for n in chord_notes], dur, amp=0.14)
            i0 = int(cur * SR)
            i1 = min(total_samples, i0 + len(seg))
            if i1 > i0:
                left[i0:i1] += seg[: i1 - i0] * 1.0
                right[i0:i1] += seg[: i1 - i0] * 0.92
            cur += dur

        # Bass
        cur = base_sec
        for note, beats in bass_line:
            dur = beats * beat_sec
            seg = synth_bass(note_freq(note), dur, amp=0.20)
            i0 = int(cur * SR)
            i1 = min(total_samples, i0 + len(seg))
            if i1 > i0:
                left[i0:i1] += seg[: i1 - i0]
                right[i0:i1] += seg[: i1 - i0]
            cur += dur

        # Sleigh bells
        if sleigh_every_beats > 0:
            b = 0.0
            idx = 0
            while b < total_beats - 1e-6:
                pos = int((base_sec + b * beat_sec) * SR)
                bell = synth_sleigh_bell(0.11, amp=0.055 if idx % 2 == 0 else 0.032, seed=rep * 100 + idx)
                i1 = min(total_samples, pos + len(bell))
                if i1 > pos:
                    pan_l = 0.75 if idx % 2 == 0 else 1.0
                    pan_r = 1.0 if idx % 2 == 0 else 0.75
                    left[pos:i1] += bell[: i1 - pos] * pan_l
                    right[pos:i1] += bell[: i1 - pos] * pan_r
                b += sleigh_every_beats
                idx += 1

    # Gentle fade at very start/end for click-free looping
    fade = int(SR * 0.02)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
    left[:fade] *= ramp
    right[:fade] *= ramp
    left[-fade:] *= ramp[::-1]
    right[-fade:] *= ramp[::-1]

    stereo = np.stack([left, right], axis=1)
    peak = float(np.max(np.abs(stereo))) or 1.0
    stereo = stereo / max(peak, 1.0) * 0.88
    return (stereo * 32767.0).astype(np.int16)


def save_mp3(pcm: np.ndarray, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = Path(tf.name)
    try:
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-codec:a", "libmp3lame", "-b:a", "128k", str(dst)],
            check=True,
        )
    finally:
        wav_path.unlink(missing_ok=True)


def main() -> None:
    # 1. Main Scene: Jingle Bells (C major, 128 BPM, cozy music-box)
    jb_melody = [
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
        ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
        ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
        ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("E5", 1), ("E5", 2),
        ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5), ("E5", 4),
        ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
        ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
        ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4),
    ]
    jb_chords = [
        (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4),
        (["F4", "A4", "C5"], 4), (["C4", "E4", "G4"], 4), (["D4", "F#4", "A4"], 4), (["G3", "B3", "D4"], 4),
        (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4), (["C4", "E4", "G4"], 4),
        (["F4", "A4", "C5"], 4), (["C4", "E4", "G4"], 4), (["G3", "B3", "D4"], 4), (["C4", "E4", "G4"], 4),
    ]
    jb_bass = [
        ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2),
        ("F2", 2), ("C3", 2), ("C3", 2), ("G2", 2), ("D3", 2), ("A2", 2), ("G2", 2), ("B2", 2),
        ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2), ("C3", 2), ("G2", 2),
        ("F2", 2), ("C3", 2), ("C3", 2), ("G2", 2), ("G2", 2), ("D3", 2), ("C3", 4),
    ]
    save_mp3(render_track(128, jb_melody, jb_chords, jb_bass, sleigh_every_beats=1.0, repeats=2), OUT_DIR / "bg_mainScene.mp3")

    # 2. Battle Scene 0: We Wish You a Merry Christmas (G major, upbeat 142 BPM)
    ww_melody = [
        ("D5", 1), ("G5", 1), ("G5", 0.5), ("A5", 0.5), ("G5", 0.5), ("F#5", 0.5),
        ("E5", 1), ("E5", 1), ("E5", 1), ("A5", 1), ("A5", 0.5), ("B5", 0.5), ("A5", 0.5), ("G5", 0.5),
        ("F#5", 1), ("D5", 1), ("D5", 1), ("B5", 1), ("B5", 0.5), ("C6", 0.5), ("B5", 0.5), ("A5", 0.5),
        ("G5", 1), ("E5", 1), ("D5", 0.5), ("D5", 0.5), ("E5", 1), ("A5", 1), ("F#5", 1), ("G5", 2),
    ]
    ww_chords = [
        (["G3", "B3", "D4"], 4), (["C4", "E4", "G4"], 4),
        (["A3", "C4", "E4"], 4), (["D4", "F#4", "A4"], 4),
        (["B3", "D4", "G4"], 4), (["E4", "G4", "B4"], 3),
        (["C4", "E4", "G4"], 2), (["D4", "F#4", "A4"], 1), (["G3", "B3", "D4"], 2),
    ]
    ww_bass = [
        ("G2", 2), ("D3", 2), ("C3", 2), ("G2", 2),
        ("A2", 2), ("E3", 2), ("D3", 2), ("A2", 2),
        ("B2", 2), ("G2", 2), ("E2", 2), ("B2", 1),
        ("C3", 2), ("D3", 1), ("G2", 2),
    ]
    save_mp3(render_track(142, ww_melody, ww_chords, ww_bass, sleigh_every_beats=0.5, repeats=3), OUT_DIR / "bg_battleScene_0.mp3")

    # 3. Battle Scene 3: Deck the Halls (F major, energetic 148 BPM)
    dh_melody = [
        ("C5", 1.5), ("Bb4", 0.5), ("A4", 1), ("G4", 1),
        ("F4", 1), ("G4", 1), ("A4", 1), ("F4", 1),
        ("G4", 0.5), ("A4", 0.5), ("Bb4", 0.5), ("G4", 0.5), ("A4", 1.5), ("G4", 0.5),
        ("F4", 1), ("E4", 1), ("F4", 2),
        ("C5", 1.5), ("Bb4", 0.5), ("A4", 1), ("G4", 1),
        ("F4", 1), ("G4", 1), ("A4", 1), ("F4", 1),
        ("G4", 0.5), ("A4", 0.5), ("Bb4", 0.5), ("G4", 0.5), ("A4", 1.5), ("G4", 0.5),
        ("F4", 1), ("E4", 1), ("F4", 2),
        ("G4", 1.5), ("A4", 0.5), ("Bb4", 1), ("G4", 1),
        ("A4", 1.5), ("Bb4", 0.5), ("C5", 1), ("G4", 1),
        ("A4", 0.5), ("B4", 0.5), ("C5", 1), ("D5", 0.5), ("E5", 0.5), ("F5", 1),
        ("E5", 1), ("D5", 1), ("C5", 2),
        ("C5", 1.5), ("Bb4", 0.5), ("A4", 1), ("G4", 1),
        ("F4", 1), ("G4", 1), ("A4", 1), ("F4", 1),
        ("D5", 0.5), ("D5", 0.5), ("D5", 0.5), ("D5", 0.5), ("C5", 1.5), ("Bb4", 0.5),
        ("A4", 1), ("G4", 1), ("F4", 2),
    ]
    dh_chords = [
        (["F3", "A3", "C4"], 4), (["F3", "A3", "C4"], 4), (["Bb3", "D4", "F4"], 2), (["C4", "E4", "G4"], 2), (["F3", "A3", "C4"], 4),
        (["F3", "A3", "C4"], 4), (["F3", "A3", "C4"], 4), (["Bb3", "D4", "F4"], 2), (["C4", "E4", "G4"], 2), (["F3", "A3", "C4"], 4),
        (["C4", "E4", "G4"], 4), (["F3", "A3", "C4"], 4), (["G3", "B3", "D4"], 4), (["C4", "E4", "G4"], 4),
        (["F3", "A3", "C4"], 4), (["F3", "A3", "C4"], 4), (["Bb3", "D4", "F4"], 2), (["C4", "E4", "G4"], 2), (["F3", "A3", "C4"], 4),
    ]
    dh_bass = [("F2", 2), ("C3", 2)] * 8 + [("C3", 2), ("G2", 2), ("F2", 2), ("C3", 2), ("G2", 2), ("D3", 2), ("C3", 2), ("G2", 2)] + [("F2", 2), ("C3", 2)] * 4
    save_mp3(render_track(148, dh_melody, dh_chords, dh_bass, sleigh_every_beats=0.5, repeats=2), OUT_DIR / "bg_battleScene_3.mp3")

    for name in ["bg_mainScene.mp3", "bg_battleScene_0.mp3", "bg_battleScene_3.mp3"]:
        p = OUT_DIR / name
        print(f"Generated {p.relative_to(ROOT).as_posix()} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
