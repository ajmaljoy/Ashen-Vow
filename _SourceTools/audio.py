"""Procedural chiptune music + SFX for Ashen Vow (all original)."""
import numpy as np, wave, random, subprocess, os, sys

SR = 32000


def save(path, x, ogg=False):
    x = np.clip(x, -1, 1)
    pcm = (x * 32000).astype(np.int16)
    wavp = path if not ogg else path.replace('.ogg', '.tmp.wav')
    with wave.open(wavp, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    if ogg:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wavp, '-c:a', 'libvorbis', '-q:a', '3', path], check=True)
        os.remove(wavp)


def t_(d):
    return np.arange(int(SR * d)) / SR


def osc(kind, f, d, duty=0.5):
    t = t_(d)
    if np.isscalar(f):
        ph = (f * t) % 1.0
    else:
        ph = np.cumsum(f) / SR % 1.0
    if kind == 'sq':
        return np.where(ph < duty, 1.0, -1.0)
    if kind == 'tri':
        return 4 * np.abs(ph - 0.5) - 1
    if kind == 'saw':
        return 2 * ph - 1
    if kind == 'sin':
        return np.sin(2 * np.pi * ph)
    if kind == 'noise':
        return np.random.uniform(-1, 1, len(t))


def env(n, a=0.005, dcy=0.1, s=0.6, r=0.05):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(dcy * SR), int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    D = min(D, n - A); e[A:A + D] = np.linspace(1, s, D)
    R = min(R, n)
    e[n - R:] *= np.linspace(1, 0, R)
    return e


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def note(kind, m, d, vol, duty=0.5, a=0.005, dcy=0.08, s=0.5, r=0.04, vib=0.0):
    n = int(SR * d)
    f = mtof(m)
    if vib:
        tt = np.arange(n) / SR
        f = f * (1 + vib * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt * 3, 0, 1))
    x = osc(kind, f, d, duty)[:n]
    return x * env(n, a, dcy, s, r) * vol


def drum(kind, vol):
    if kind == 'k':
        d = 0.18; t = t_(d)
        f = 120 * np.exp(-t * 25) + 45
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * vol
    if kind == 's':
        d = 0.16; t = t_(d)
        return (np.random.uniform(-1, 1, len(t)) * 0.8 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 22) * vol
    if kind == 'h':
        d = 0.05; t = t_(d)
        n = np.random.uniform(-1, 1, len(t)); n = np.diff(n, prepend=0)
        return n * np.exp(-t * 80) * vol * 0.6


SCALES = {'minor': [0, 2, 3, 5, 7, 8, 10], 'dorian': [0, 2, 3, 5, 7, 9, 10], 'phryg': [0, 1, 3, 5, 7, 8, 10],
          'major': [0, 2, 4, 5, 7, 9, 11], 'lydian': [0, 2, 4, 6, 7, 9, 11], 'harm': [0, 2, 3, 5, 7, 8, 11]}


def compose(cfg, seed):
    rnd = random.Random(seed); np.random.seed(seed)
    bpm = cfg['bpm']; beat = 60 / bpm; step = beat / 4
    bars = cfg.get('bars', 16)
    total = int(SR * beat * 4 * bars) + SR
    out = np.zeros(total)
    root = cfg['root']; sc = SCALES[cfg['scale']]
    prog = cfg['prog']  # scale degrees per bar (cycled)

    def deg(d, octv=0):
        o, i = divmod(d, 7)
        return root + 12 * (o + octv) + sc[i]

    def put(x, at):
        i = int(at * SR)
        if i >= total:
            return
        e = min(total, i + len(x))
        out[i:e] += x[:e - i]
    # motif: 2-bar phrase repeated with variation
    motif = []
    pos = 0
    rh = cfg.get('rhythm', [2, 2, 1, 1, 2, 4, 2, 2, 4, 2, 1, 1, 4, 4])
    while pos < 32:
        l = rh[len(motif) % len(rh)]
        if pos + l > 32: l = 32 - pos
        motif.append((pos, l, rnd.choice([0, 2, 4, 4, 2, 1, 3, 5, 7, 6])))
        pos += l
    for bar in range(bars):
        t0 = bar * 4 * beat
        ch = prog[bar % len(prog)]
        # bass
        bpat = cfg.get('bass', [0, None, 0, None, 4, None, 0, 7])
        for i, b in enumerate(bpat):
            if b is None: continue
            m = deg(ch, -2) + (12 if b == 7 else (7 if b == 4 else 0))
            put(note(cfg.get('bass_w', 'tri'), m, beat / 2 * 0.95, cfg.get('bass_v', 0.32), r=0.02), t0 + i * beat / 2)
        # arpeggio
        if cfg.get('arp', True):
            arp = [0, 2, 4, 7]
            for i in range(16):
                m = deg(ch + arp[i % 4], 1)
                put(note('sq', m, step * 0.9, cfg.get('arp_v', 0.06), duty=0.25, dcy=0.03, s=0.3), t0 + i * step)
        # pad chord on sustained instrument
        if cfg.get('pad'):
            for k in (0, 2, 4):
                put(note(cfg['pad'], deg(ch + k, 0), beat * 4, 0.05, a=0.3, dcy=0.5, s=0.7, r=0.6), t0)
        # lead: phrase over 2 bars, transpose by chord
        if bar % 2 == 0 and (bar % 8) < 6 or cfg.get('lead_always'):
            var = rnd.choice([0, 0, 1, -1]) if bar >= 8 else 0
            for (p, l, d) in motif:
                if p >= 32: continue
                m = deg(d + ch + var, cfg.get('lead_oct', 1))
                put(note(cfg.get('lead_w', 'sq'), m, l * step * 0.92, cfg.get('lead_v', 0.11), duty=cfg.get('duty', 0.5),
                         dcy=0.1, s=0.55, r=0.05, vib=0.004), t0 + p * step)
                if cfg.get('echo'):
                    put(note(cfg.get('lead_w', 'sq'), m, l * step * 0.9, cfg.get('lead_v', 0.11) * 0.35, duty=cfg.get('duty', 0.5)), t0 + p * step + step * 3)
        # drums
        dp = cfg.get('drums', 'k...s...k.k.s...')
        if dp:
            for i, c in enumerate(dp):
                if c in 'ks':
                    put(drum(c, 0.5 if c == 'k' else 0.25), t0 + i * step)
                if c in 'ks.' and cfg.get('hats', True) and i % 2 == 0:
                    put(drum('h', 0.18), t0 + i * step)
    loop_len = int(SR * beat * 4 * bars)
    tail = out[loop_len:]
    out = out[:loop_len]
    out[:len(tail)] += tail  # wrap tail for seamless loop
    out = np.tanh(out * 1.6) * 0.8
    return out


TRACKS = {
    'menu': dict(bpm=92, root=50, scale='minor', prog=[0, 5, 3, 4], pad='tri', drums='k.......s.......', lead_w='tri', lead_v=0.16, echo=True, arp_v=0.04),
    'intro': dict(bpm=78, root=48, scale='dorian', prog=[0, 3, 5, 4], pad='sin', drums=None, arp=True, lead_w='sin', lead_v=0.18, echo=True, bars=8),
    'ember': dict(bpm=112, root=45, scale='phryg', prog=[0, 0, 1, 0, 5, 6, 1, 0], bass_w='saw', bass_v=0.18, duty=0.5),
    'root': dict(bpm=118, root=47, scale='dorian', prog=[0, 3, 0, 4, 5, 3, 1, 4], lead_w='tri', lead_v=0.17, duty=0.25, drums='k..k..s.k.k...s.'),
    'tide': dict(bpm=124, root=46, scale='minor', prog=[0, 5, 2, 6], lead_w='sin', lead_v=0.17, echo=True, pad='sin', drums='k...s..k..k.s...'),
    'stone': dict(bpm=130, root=43, scale='harm', prog=[0, 0, 5, 4], bass_w='sq', bass_v=0.14, duty=0.5, drums='k.k.s.k.k.k.s.ks'),
    'gale': dict(bpm=138, root=52, scale='lydian', prog=[0, 1, 4, 3], lead_w='sq', duty=0.125, arp_v=0.07, echo=True, drums='k...s...k..ks...'),
    'boss': dict(bpm=146, root=45, scale='harm', prog=[0, 0, 5, 4, 0, 1, 5, 4], bass_w='saw', bass_v=0.2, bass=[0, 0, 7, 0, 0, 7, 4, 0], drums='k.k.s.k.k.kks.ks', lead_always=True, rhythm=[1, 1, 2, 1, 1, 2, 4, 2, 2, 4]),
    'forge': dict(bpm=150, root=45, scale='phryg', prog=[0, 1, 5, 4, 0, 1, 6, 4], bass_w='saw', bass_v=0.2, pad='saw', bass=[0, 0, 7, 0, 4, 0, 7, 0], drums='kk..s.k.k.k.s.ks', lead_always=True, echo=True),
    'victory': dict(bpm=104, root=50, scale='major', prog=[0, 3, 4, 0, 5, 3, 4, 4], pad='tri', lead_w='sq', duty=0.25, echo=True, drums='k...s...k...s...'),
}


def sfx(o):
    S = {}
    def sweep(f0, f1, d, kind='sq', vol=0.5, duty=0.5, dec=8):
        t = t_(d); f = f0 * (f1 / f0) ** (t / d)
        return osc(kind, f, d, duty) * np.exp(-t * dec) * vol
    S['jump'] = sweep(300, 700, 0.14, 'sq', 0.35, 0.25, 10)
    S['double_jump'] = sweep(500, 1100, 0.16, 'sq', 0.3, 0.125, 9)
    S['land'] = drum('k', 0.5)[:2000] * 0.8
    n = osc('noise', 0, 0.16); t = t_(0.16)
    S['swing'] = np.convolve(n, np.ones(6) / 6, 'same') * np.sin(np.pi * t / 0.16) * 0.5
    S['hit'] = np.concatenate([sweep(900, 200, 0.08, 'sq', 0.5, 0.5, 20), drum('s', 0.5)[:2000]])
    S['enemy_die'] = np.concatenate([sweep(600, 80, 0.3, 'saw', 0.4, dec=6), osc('noise', 0, 0.15) * np.exp(-t_(0.15) * 20) * 0.3])
    S['hurt'] = sweep(400, 120, 0.25, 'sq', 0.45, 0.5, 6)
    n = osc('noise', 0, 0.25); t = t_(0.25)
    S['dash'] = np.convolve(n, np.ones(3) / 3, 'same') * np.sin(np.pi * t / 0.25) ** 2 * 0.45 + sweep(200, 600, 0.25, 'tri', 0.15, dec=3)
    S['fire_strike'] = sweep(180, 60, 0.4, 'saw', 0.35, dec=5) + osc('noise', 0, 0.4) * np.exp(-t_(0.4) * 8) * 0.25
    S['spark'] = np.concatenate([note('sq', 88, 0.05, 0.3, 0.25), note('sq', 95, 0.12, 0.3, 0.25, r=0.08)])
    S['heart'] = np.concatenate([note('tri', 76, 0.08, 0.4), note('tri', 81, 0.08, 0.4), note('tri', 88, 0.2, 0.4, r=0.1)])
    fan = np.zeros(int(SR * 1.6))
    for i, m in enumerate([72, 76, 79, 84, 88]):
        x = note('sq', m, 0.6 if i == 4 else 0.14, 0.25, 0.25, r=0.3 if i == 4 else 0.03)
        fan[int(i * 0.12 * SR):int(i * 0.12 * SR) + len(x)] += x
        x2 = note('tri', m - 12, 0.6, 0.2); fan[int(i * 0.12 * SR):int(i * 0.12 * SR) + len(x2)] += x2
    S['shard'] = fan
    S['checkpoint'] = np.concatenate([sweep(200, 400, 0.1, 'tri', 0.4, dec=2), note('sq', 79, 0.1, 0.25, 0.25), note('sq', 86, 0.25, 0.25, 0.25, r=0.15)])
    t = t_(1.0)
    S['portal'] = (osc('sin', 200 + 400 * t, 1.0) * 0.3 + osc('sin', 203 + 400 * t, 1.0) * 0.3) * np.sin(np.pi * t)
    t = t_(1.2)
    S['boss_roar'] = (osc('saw', 70 + 20 * np.sin(t * 30), 1.2) * 0.4 + osc('noise', 0, 1.2) * 0.25) * np.minimum(1, t * 8) * np.exp(-t * 1.5)
    S['boss_slam'] = drum('k', 1.0) * 1.2 + np.pad(osc('noise', 0, 0.3) * np.exp(-t_(0.3) * 10) * 0.5, (0, max(0, len(drum('k', 1)) - int(0.3 * SR))))[:len(drum('k', 1))]
    bd = np.zeros(int(SR * 2.0))
    for i in range(8):
        x = drum('k', 0.6) + np.pad(osc('noise', 0, 0.12) * 0.3, (0, len(drum('k', 1)) - int(0.12 * SR)))
        bd[int(i * 0.18 * SR):int(i * 0.18 * SR) + len(x)] += x
    bd[:int(SR * 1.5)] += sweep(400, 40, 1.5, 'saw', 0.3, dec=1.5)
    S['boss_die'] = bd
    S['ui_move'] = note('sq', 84, 0.04, 0.2, 0.25, r=0.02)
    S['ui_select'] = np.concatenate([note('sq', 79, 0.05, 0.25, 0.25), note('sq', 91, 0.1, 0.25, 0.25, r=0.06)])
    S['ui_back'] = np.concatenate([note('sq', 84, 0.05, 0.2, 0.25), note('sq', 77, 0.08, 0.2, 0.25)])
    S['break'] = np.concatenate([drum('s', 0.8), osc('noise', 0, 0.3) * np.exp(-t_(0.3) * 12) * 0.4])
    n = osc('noise', 0, 0.35); t = t_(0.35)
    S['splash'] = np.convolve(n, np.ones(10) / 10, 'same') * np.exp(-t * 9) * 0.9
    n = osc('noise', 0, 0.8); t = t_(0.8)
    S['wind'] = np.convolve(n, np.ones(25) / 25, 'same') * np.sin(np.pi * t / 0.8) * 2.5
    ach = np.zeros(int(SR * 1.0))
    for i, m in enumerate([79, 83, 86, 91]):
        x = note('sq', m, 0.4 if i == 3 else 0.09, 0.22, 0.125, r=0.2 if i == 3 else 0.02)
        ach[int(i * 0.09 * SR):int(i * 0.09 * SR) + len(x)] += x
    S['achievement'] = ach
    S['blip'] = note('sq', 72, 0.03, 0.12, 0.5, r=0.01)
    go = np.zeros(int(SR * 2.4))
    for i, m in enumerate([67, 63, 60, 55]):
        x = note('tri', m, 0.5 if i < 3 else 1.0, 0.35, r=0.2)
        go[int(i * 0.35 * SR):int(i * 0.35 * SR) + len(x)] += x
    S['game_over'] = go
    vic = np.zeros(int(SR * 2.2))
    for i, (m, d) in enumerate([(72, .15), (72, .15), (72, .15), (79, .5), (77, .15), (79, .15), (84, .9)]):
        at = sum([.15, .15, .15, .5, .15, .15][:i])
        x = note('sq', m, d, 0.25, 0.25, r=0.1) + note('tri', m - 12, d, 0.25, r=0.1)
        vic[int(at * SR):int(at * SR) + len(x)] += x
    S['victory'] = vic
    S['shoot'] = sweep(800, 300, 0.15, 'sq', 0.3, 0.25, 12)
    S['shield_block'] = np.concatenate([note('sq', 96, 0.03, 0.3, 0.5), note('tri', 60, 0.1, 0.3)])
    for k, v in S.items():
        v = v / max(1e-6, np.max(np.abs(v))) * 0.85
        save(f'{o}/{k}.wav', v)


if __name__ == '__main__':
    o = sys.argv[1]
    os.makedirs(o + '/music', exist_ok=True); os.makedirs(o + '/sfx', exist_ok=True)
    sfx(o + '/sfx')
    for i, (k, cfg) in enumerate(TRACKS.items()):
        x = compose(cfg, 100 + i * 7)
        save(f'{o}/music/{k}.ogg', x, ogg=True)
        print(k, round(len(x) / SR, 1), 's')
