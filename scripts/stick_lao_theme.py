#!/usr/bin/env python3
"""stick_lao_theme.py TOTAL_SEC MORAL_AT_SEC OUT.wav [nithan|molam]

Stick Lao signature background theme, synthesised (no samples, no licensing).
Lead instrument: khaen (Lao free-reed mouth organ) in lai yai (A minor pentatonic,
drone A + E). Two grooves share one signature motif so the channel always sounds the same:

  nithan  84 BPM storytelling: soft klong on 1, open ching on 3, sparse phin answers
  molam   126 BPM lam ploen drive: low drum on every beat, rim on offbeats,
          ching-chap pattern, phin bass ostinato, busier khaen riffs

Arc (both styles), stretched to the episode:
  0.0 s          sting: ching-ching + khaen chord swell (the channel's audio logo)
  ~1 s           khaen drone + signature melody
  +2 bars        groove enters
  4 bars before  tension: chap doubles, rising sweep, khaen climbs an octave
  MORAL-0.45 s   everything but the drone drops out (a breath before the moral)
  MORAL          resolve: khaen turns major (A C# E), slow phrase, light groove
  TOTAL-3        sting again under the end card, fade
"""
import sys
import wave

import numpy as np

SR = 48000
A4 = 440.0
STYLES = {
    "nithan": {"bpm": 84.0, "gain_lead": 0.34, "busy": False},
    "molam": {"bpm": 126.0, "gain_lead": 0.30, "busy": True},
}


def midi(n: float) -> float:
    return A4 * 2.0 ** ((n - 69) / 12.0)


def add(buf: np.ndarray, sig: np.ndarray, at: float, gain: float) -> None:
    i = int(at * SR)
    if i >= len(buf) or i < 0 or gain == 0:
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def reed(freq: float, n: int, t: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Khaen reed: bright buzzy partials, two slightly detuned reeds beating, breath noise."""
    out = np.zeros(n)
    for det in (-0.0009, 0.0009):
        f = freq * (1 + det)
        for k in range(1, 12):
            if f * k > SR / 2.3:
                break
            amp = (1.0 / k ** 0.85) * (0.7 if k % 2 == 0 else 1.0)
            out += amp * np.sin(2 * np.pi * f * k * t + k * 0.3)
    breath = np.diff(rng.standard_normal(n + 1)) * 0.012
    return out * 0.5 + breath


def khaen_note(freq: float, dur: float, rng: np.random.Generator, grace: float | None = None) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = reed(freq, n, t, rng)
    env = np.minimum(1, t / 0.035) * np.minimum(1, (dur - t) / 0.06).clip(0, 1)
    if grace:                                            # khaen ornament: flick from the note above
        g = int(0.06 * SR)
        gt = np.arange(g) / SR
        sig[:g] = reed(grace, g, gt, rng) * np.minimum(1, gt / 0.01)
    return sig * env


def khaen_drone(freqs: list[float], n: int, t0: np.ndarray, beat: float, rng: np.random.Generator) -> np.ndarray:
    out = sum(reed(f, n, t0, rng) for f in freqs) / len(freqs)
    # breathing in / out every 2 beats: a soft dip where the player changes direction
    ph = (t0 / (2 * beat)) % 1.0
    breath = 0.82 + 0.18 * np.sin(np.pi * ph) ** 0.5
    return out * breath


def pluck(freq: float, dur: float, bright: float = 0.9) -> np.ndarray:
    """Phin: plucked lute, quick decay of upper partials."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for k in range(1, 9):
        if freq * k > SR / 2.2:
            break
        out += (bright ** (k - 1)) / k * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * (3.0 + 1.8 * k))
    return out * np.minimum(1.0, t / 0.003)


def ching(open_: bool, rng: np.random.Generator) -> np.ndarray:
    """Small Lao cymbals: open 'ching' rings, damped 'chap' is short."""
    dur = 0.9 if open_ else 0.09
    t = np.arange(int(dur * SR)) / SR
    decay = 4.5 if open_ else 45.0
    parts = [(2850, 1.0), (4120, 0.7), (5630, 0.5), (7390, 0.35), (9120, 0.2)]
    tone = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) for f, a in parts)
    noise = np.diff(rng.standard_normal(len(t) + 1)) * 0.4
    return (tone * 0.5 + noise) * np.exp(-t * decay) * np.minimum(1, t / 0.001)


def drum(low: bool = True) -> np.ndarray:
    dur = 0.4 if low else 0.12
    t = np.arange(int(dur * SR)) / SR
    if low:
        f = 70 + 60 * np.exp(-t * 25)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
    f = 320 + 120 * np.exp(-t * 60)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)


# signature motif (lai yai, A minor pentatonic): (beat, midi, length beats, grace?)
MOTIF = [(0, 76, 1.5, 79), (1.5, 74, 0.5, None), (2, 72, 1, None), (3, 74, 1, None),
         (4, 76, 2, 79), (6, 72, 1, None), (7, 69, 1, None),
         (8, 72, 1, 74), (9, 74, 0.5, None), (9.5, 76, 0.5, None), (10, 79, 1.5, 81), (11.5, 76, 0.5, None),
         (12, 74, 1, None), (13, 72, 1, None), (14, 69, 2, 72)]
MOTIF_BUSY = [(0, 76, 0.5, 79), (0.5, 76, 0.5, None), (1, 74, 0.5, None), (1.5, 72, 0.5, None), (2, 74, 1, None), (3, 76, 1, None),
              (4, 79, 0.5, 81), (4.5, 76, 0.5, None), (5, 74, 0.5, None), (5.5, 72, 0.5, None), (6, 69, 2, 72),
              (8, 72, 0.5, 74), (8.5, 74, 0.5, None), (9, 76, 1, None), (10, 79, 0.5, None), (10.5, 81, 0.5, None), (11, 79, 1, None),
              (12, 76, 0.5, None), (12.5, 74, 0.5, None), (13, 72, 1, None), (14, 69, 2, 72)]
RESOLVE = [(0, 69, 2, None), (2, 73, 2, 76), (4, 76, 2, None), (6, 78, 2, None), (8, 76, 2, 78), (10, 73, 2, None), (12, 69, 4, 73)]
BASS_RIFF = [(0, 45), (1, 45), (1.5, 52), (2, 55), (3, 52)]          # phin bass ostinato (mor lam)


def render(total: float, moral_at: float, style: str = "nithan", seed: int = 7) -> np.ndarray:
    cfg = STYLES[style]
    beat = 60.0 / cfg["bpm"]
    busy = cfg["busy"]
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    t0 = np.arange(n) / SR
    out = np.zeros(n)
    moral_at = min(max(moral_at, 6.0), total - 3.0)
    gap0 = moral_at - 0.45
    end_card = total - 3.0
    tension0 = max(2.0, moral_at - 16 * beat)

    # khaen drone: A + E (minor colour from the melody), adds C# after the moral
    minor = khaen_drone([midi(57), midi(64)], n, t0, beat, rng)
    major = khaen_drone([midi(57), midi(61), midi(64)], n, t0, beat, rng)
    xf = np.clip((t0 - moral_at) / 1.2, 0, 1)
    d = minor * (1 - xf) + major * xf
    swell = np.clip(t0 / 2.0, 0, 1)
    out += d * swell * 0.11

    # sting: ching-ching + khaen chord swell
    for at in (0.0, end_card):
        add(out, ching(True, rng), at, 0.30)
        add(out, ching(True, rng), at + 0.28, 0.36)
        chord = sum(khaen_note(midi(m), 1.8, rng) for m in (69, 76, 81)) / 3
        add(out, chord * np.linspace(0.2, 1, len(chord)) ** 0.5, at + 0.05, 0.30)

    # melody
    motif = MOTIF_BUSY if busy else MOTIF
    p = 1.2
    k = 0
    while p < gap0:
        lift = 12 if p >= tension0 and k % 2 == 1 else 0              # climb an octave in the tension
        for off, note, ln, gr in motif:
            at = p + off * beat
            if at >= gap0 - 0.05:
                break
            dur = min(ln * beat * 1.05, gap0 - at)
            add(out, khaen_note(midi(note + lift), dur, rng, midi(gr + lift) if gr else None), at, cfg["gain_lead"])
        p += 16 * beat
        k += 1
    p = moral_at + 0.15
    while p < total - 0.6:
        for off, note, ln, gr in RESOLVE:
            at = p + off * beat * (0.75 if busy else 1)
            if at >= total - 0.6:
                break
            add(out, khaen_note(midi(note), min(ln * beat, total - at), rng, midi(gr) if gr else None), at, 0.28)
        p += 16 * beat

    # groove
    g0 = 1.2 + 8 * beat
    b = g0
    i = 0
    while b < total - 0.3:
        pos = i % 4
        pre = b < gap0 - 0.05
        post = b >= moral_at and b < end_card
        tense = b >= tension0
        if pre and busy:
            add(out, drum(True), b, 0.55)
            add(out, drum(False), b + beat / 2, 0.22)
            add(out, ching(pos in (1, 3), rng), b, 0.16 if pos in (1, 3) else 0.10)
            add(out, ching(False, rng), b + beat / 2, 0.10)
            if tense:
                add(out, ching(False, rng), b + beat / 4, 0.07)
                add(out, ching(False, rng), b + 3 * beat / 4, 0.07)
            if pos == 0:
                for off, m in BASS_RIFF:
                    if b + off * beat < gap0 - 0.05:
                        add(out, pluck(midi(m), beat * 0.9, 0.7), b + off * beat, 0.32)
        elif pre:
            if pos == 0:
                add(out, drum(True), b, 0.50)
                add(out, pluck(midi(45), beat * 2, 0.6), b, 0.28)
            if pos == 2:
                add(out, ching(True, rng), b, 0.14)
                add(out, drum(True), b, 0.25)
            if pos in (1, 3):
                add(out, ching(False, rng), b + beat / 2, 0.07)
            if tense:
                add(out, ching(False, rng), b, 0.08)
            if pos == 3 and i % 8 == 7:                                   # phin answer at phrase ends
                add(out, pluck(midi(76), beat, 0.9), b, 0.20)
                add(out, pluck(midi(74), beat, 0.9), b + beat / 2, 0.18)
        elif post and pos == 0:
            add(out, drum(True), b, 0.30)
            add(out, ching(True, rng), b + 2 * beat, 0.10)
        b += beat
        i += 1

    # rising sweep into the breath
    rl = gap0 - tension0
    if rl > 1.0:
        tt = np.arange(int(rl * SR)) / SR
        f = 200 + 1000 * (tt / rl) ** 2
        sweep = np.sin(2 * np.pi * np.cumsum(f) / SR)
        noise = np.diff(rng.standard_normal(len(tt) + 1)) * 0.25
        add(out, (sweep * 0.4 + noise) * (tt / rl) ** 2, tension0, 0.09)

    # the breath before the moral
    duck = np.ones(n)
    duck[int(gap0 * SR):int(moral_at * SR)] = 0.1
    out = out * duck + d * swell * 0.11 * (1 - duck)

    out *= np.clip((total - t0) / 2.5, 0, 1)
    peak = np.max(np.abs(out)) or 1.0
    return out / peak * 0.89


def write_wav(path: str, x: np.ndarray) -> None:
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main() -> None:
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    style = sys.argv[4] if len(sys.argv) == 5 else "nithan"
    if style not in STYLES:
        sys.exit(f"style must be one of {sorted(STYLES)}")
    total, moral_at, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    write_wav(out, render(total, moral_at, style))
    print(f"wrote {out} ({total:.2f}s, moral at {moral_at:.2f}s, style {style})")


if __name__ == "__main__":
    main()
