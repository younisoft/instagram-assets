import numpy as np, wave, sys
SR = 44100
DUR = 18.5
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
BPM = 110; BEAT = 60 / BPM
GRID0 = 2.0  # upbeat groove starts here

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(pan, 0))
    R[i:i + len(s)] += s * (1 + min(pan, 0))

def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e

def midi(m): return 440 * 2 ** ((m - 69) / 12)

def marimba(f, dur=0.6, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2*np.pi*f*t) * np.exp(-t/0.22) + 0.35*bright*np.sin(2*np.pi*f*4*t) * np.exp(-t/0.05) + 0.12*np.sin(2*np.pi*f*10*t)*np.exp(-t/0.015)
    return s * np.minimum(1, t/0.002)

def pluck_bass(f, dur=0.35):
    n = int(dur*SR); t = np.arange(n)/SR
    s = np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*2*f*t)
    return s * np.exp(-t/0.16) * np.minimum(1, t/0.004)

def kick(g=1.0):
    n = int(0.35*SR); t = np.arange(n)/SR
    f = 50 + 110*np.exp(-t/0.04)
    ph = 2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t/0.13)*g

def clap():
    n = int(0.25*SR); t = np.arange(n)/SR
    nz = rng.standard_normal(n)
    e = np.exp(-t/0.06)
    for o in (0.0, 0.011, 0.022):
        e += (t >= o) * np.exp(-np.maximum(t-o, 0)/0.008) * 0.6
    s = nz * e
    s = np.convolve(s, np.array([1, -0.9]), 'same')  # crude highpass
    return s * 0.35

def hat(open_=False):
    n = int((0.18 if open_ else 0.05)*SR); t = np.arange(n)/SR
    s = rng.standard_normal(n); s = np.diff(np.concatenate([[0], s]))
    return s*np.exp(-t/(0.06 if open_ else 0.012))*0.18

def noise_sweep(dur, f0, f1, gain=0.3, rev=False):
    n = int(dur*SR); t = np.arange(n)/SR
    nz = rng.standard_normal(n)
    # simple resonant bandpass via sweeping one-pole pair
    fc = np.geomspace(f0, f1, n)
    out = np.zeros(n); y1 = y2 = 0.0
    r = 0.97
    for i in range(n):
        w = 2*np.pi*fc[i]/SR
        y = nz[i]*(1-r) + 2*r*np.cos(w)*y1 - r*r*y2
        out[i] = y; y2, y1 = y1, y
    e = np.sin(np.pi*np.linspace(0, 1, n))**1.5
    if rev: e = np.linspace(0, 1, n)**2
    out = out/ (np.abs(out).max()+1e-9)
    return out*e*gain

def paper_tear(dur=0.45, gain=0.5):
    n = int(dur*SR); t = np.arange(n)/SR
    nz = rng.standard_normal(n)
    crackle = (rng.random(n) < 0.02) * rng.standard_normal(n) * 3
    s = nz*0.4 + crackle
    s = np.convolve(s, np.ones(3)/3, 'same')
    e = np.minimum(1, t/0.02) * np.exp(-t/(dur*0.5)) * (0.6+0.4*np.sin(2*np.pi*23*t)**2)
    return s*e*gain

def pop(f=700, gain=0.5):
    n = int(0.12*SR); t = np.arange(n)/SR
    fr = f*np.exp(-t/0.03)+f*0.4
    return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/0.035)*gain

def click(gain=0.25):
    n = int(0.03*SR); t = np.arange(n)/SR
    s = rng.standard_normal(n)*np.exp(-t/0.003) + np.sin(2*np.pi*3200*t)*np.exp(-t/0.004)
    return s*gain

def shutter(gain=0.45):
    a = click(1.0)*0.6; b = click(1.0)
    n = int(0.12*SR); s = np.zeros(n); s[:len(a)] += a; s[int(0.06*SR):int(0.06*SR)+len(b)] += b
    return s*gain

def ding(f1=1318.5, f2=1760, gain=0.3):
    n = int(0.6*SR); t = np.arange(n)/SR
    s = np.sin(2*np.pi*f1*t)*np.exp(-t/0.25)
    h = int(0.09*SR); s2 = np.zeros(n); s2[h:] = np.sin(2*np.pi*f2*t[:n-h])*np.exp(-t[:n-h]/0.3)
    return (s+s2)*gain

def boom(gain=1.0):
    n = int(1.4*SR); t = np.arange(n)/SR
    f = 38 + 90*np.exp(-t/0.06)
    s = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.5)
    nz = rng.standard_normal(n); nz = np.diff(np.concatenate([[0], nz]))
    return (s + nz*np.exp(-t/0.35)*0.25)*gain

# ---------- music ----------
# intro "puzzled" 0-2s: slow descending marimba with gaps
for t, m in [(0.05, 72), (0.5, 71), (0.95, 68), (1.45, 67), (1.7, 66)]:
    add(marimba(midi(m), 0.9, 0.6), t, 0.32, -0.2)
add(pluck_bass(midi(43), 1.2), 0.05, 0.3)
add(pluck_bass(midi(42), 1.0), 0.95, 0.25)

# groove 2.0 -> 13.7 ; relaxed tail 13.7 -> end
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]  # C Am F G
bass = [36, 33, 29, 31]
step = BEAT/2
t = GRID0; k = 0
while t < 18.3:
    beat_i = k // 2; bar = int(beat_i // 4); ch = chords[bar % 4]
    tail = t >= 13.7
    lift = t >= 8.0
    if t < 11.5 or t >= 11.75:
        # marimba arpeggio in 8ths
        pat = [0, 1, 2, 1, 2, 0, 1, 2]
        note = ch[pat[k % 8]] + (12 if (lift and not tail and k % 4 == 3) else 0)
        add(marimba(midi(note + 12), 0.5), t, 0.16 if not tail else 0.12, 0.25 if k % 2 else -0.25)
        if k % 2 == 0:
            b = beat_i % 4
            if not tail or b in (0,):
                if b in (0, 2): add(kick(0.75 if not tail else 0.45), t, 1.0)
            if b in (1, 3) and not tail: add(clap(), t, 0.9, 0.1)
            if b in (0, 2.5, 3) or k % 4 == 0:
                add(pluck_bass(midi(bass[bar % 4] + 12)), t, 0.32 if not tail else 0.22)
        if lift and not tail:
            add(hat(), t, 1.0, 0.3)
            add(hat(), t + step/2, 0.6, -0.3)
        elif not tail:
            if k % 2 == 1: add(hat(), t, 0.8, 0.3)
    t += step; k += 1

# final resolving chord
for m in [60, 64, 67, 72]:
    add(marimba(midi(m + 12), 2.5, 0.5), 17.0, 0.12)
add(pluck_bass(midi(36), 2.0), 17.0, 0.3)

# riser into 8s and hit at 11.5
add(noise_sweep(1.0, 400, 6000, 0.22, rev=True), 7.0)
add(boom(0.9), 11.5)
add(noise_sweep(1.0, 6000, 300, 0.18), 11.5)

# ---------- sfx ----------
for tt in [3.6, 11.3, 13.7, 13.86]:
    add(paper_tear(0.5, 0.42), tt, 1.0, 0.2)
for tt in [0.12, 1.15, 3.95, 5.95, 8.0, 8.3, 11.55]:
    add(noise_sweep(0.35, 300, 2500, 0.28), tt, 1.0, -0.1)
for tt, f in [(0.5, 650), (0.85, 820), (4.15, 650), (4.42, 820), (8.45, 650), (8.8, 820), (11.85, 650), (12.15, 820), (14.4, 560), (15.0, 760), (15.5, 900), (16.0, 760)]:
    add(pop(f, 0.45), tt)
for a, b, s in [(4.75, 5.0, 'شقة'), (5.1, 5.4, 'إيجار'), (5.5, 5.85, 'الشاطئ'), (5.95, 5.99, '3')]:
    n = len(s)
    for i in range(n):
        add(click(0.28), a + (b - a) * (i + 1) / n - 0.01, 1.0, 0.15)
for tt in [6.15, 6.4, 6.65]:
    add(shutter(0.5), tt)
add(click(0.5), 7.0)
add(ding(1046.5, 1568, 0.26), 7.25)
for tt in [9.3, 9.85, 10.4]:
    add(noise_sweep(0.25, 800, 4000, 0.15), tt - 0.05, 1.0, 0.4)
    add(ding(1318.5, 1760, 0.22), tt + 0.12)
# sparkle at logo
for i, m in enumerate([84, 88, 91, 96]):
    add(marimba(midi(m), 0.4), 14.45 + i * 0.05, 0.08)

# ---------- master ----------
mix = np.stack([L, R], 1)
fade = int(1.2*SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix[:int(0.01*SR)] *= np.linspace(0, 1, int(0.01*SR))[:, None]
pk = np.abs(mix).max(); mix = np.tanh(mix / pk * 2.6) / np.tanh(2.6) * 0.89
out = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok', out.shape)
