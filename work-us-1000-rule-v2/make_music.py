import sys, wave
from pathlib import Path
import numpy as np

SKILL = Path(r"/home/lnp/PROJECTS/2d-animation")
sys.path.insert(0, str(SKILL / "scripts"))
from techcm.audio import SR, band, noise, tone, sweep, env, reverb, norm

N = int(59.5 * SR)
C = [(261.63, 329.63, 392.0), (196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63)]
R = [65.41, 98.0, 110.0, 87.31]
P, L, B, D = [np.zeros(N) for _ in range(4)]
E = lambda d, a=.005, h=0., c=2.: env(int(d * SR), a, 0, h, c)


def add(x, s, t, g):
    p = int(t * SR + .5)
    if p < N:
        s = s[:N - p]
        x[p:p + len(s)] += g * s


for b in range(29):
    t0 = 2. * b
    ci = b % 4
    ch = C[ci]
    pad = sum(tone(f * d, 2., "saw") for f in ch for d in (.997, 1.003))
    add(P, band(pad, 50, 1500) * E(2., .22, 1.33, 1.5), t0, .055)
    for k in range(8):
        g = 1. if k in (0, 4) else (.55 if k % 2 else .75)
        f = R[ci] * (2 if k == 7 else 1)
        add(B, band((tone(f, .24) + .35 * tone(f, .24, "tri")) * E(.24, .004, c=2.5), 35, 500), t0 + k * .25, .34 * g)
    for k, i in enumerate((0, 1, 2, 1, 0, 2, 1, 2)):
        f = 2 * ch[i]
        add(L, (tone(f, .16, "tri") + .25 * tone(2 * f, .16)) * E(.16, .002, c=3.), t0 + k * .25, .32 * (1. if k % 4 == 0 else .75))
    for beat in range(4):
        tb = t0 + beat * .5
        add(D, tone(sweep(140, 48, .26, .35), .26) * E(.26, .002, c=3.) + .3 * noise(.26, 100, 900, 100 + b * 4 + beat) * E(.26, .001), tb, .62)
        for j, dt in enumerate((0, .25)):
            add(D, noise(.045, 7000, 14000, 200 + b * 8 + beat * 2 + j) * E(.045, .001, c=3.), tb + dt, .11 * (.55 if j == 0 else 1.))
        for j in range(4):
            add(D, noise(.09, 3200, 8500, 300 + b * 16 + beat * 4 + j) * E(.09, .012, c=2.), tb + j * .125, .08 * ((1., .45, .75, .45)[j]))
    for beat in (1, 3):
        c = np.zeros(int(.18 * SR))
        for j, dt in enumerate((0, .012, .024)):
            q = noise(.18, 900, 5000, 400 + b * 8 + beat * 4 + j) * E(.18, .001, c=3.)
            p = int(dt * SR)
            c[p:] += q[:len(c) - p] * (.7 if j < 2 else 1.)
        add(D, c, t0 + beat * .5, .28)

arc = np.interp(np.arange(N) / SR, [0, 4, 12, 24, 48, 56, 59.5], [.62, .82, .93, 1, 1, .92, .78])
mix = np.zeros(N)
for s in (reverb(P, 1.4, .25, seed=11, dark=3500), reverb(L, 1.1, .22, seed=12, dark=5000), B, D):
    m = min(N, len(s))
    mix[:m] += s[:m]
mix *= arc
fi = int(.15 * SR)
fo = int(2. * SR)
mix[:fi] *= np.hanning(2 * fi)[:fi]
mix[-fo:] *= np.hanning(2 * fo)[fo:]
mix = norm(mix, .89)
out = Path(__file__).with_name("business_bed.wav")
with wave.open(str(out), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
rms = 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(mix ** 2)))))
print(f"wrote {out} frames={N} dur={N / SR:.2f}s rms={rms:.1f} dBFS peak={20 * np.log10(np.abs(mix).max() + 1e-9):.1f} dBFS")
