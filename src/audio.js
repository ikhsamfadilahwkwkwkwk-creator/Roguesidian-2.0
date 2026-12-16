/* Procedural Web Audio: looping dark chiptune crypt track (bass + arp + lead through a dark echo, per-map key),
   combo-pitched hit SFX, stereo stingers, rising-pitch coin chimes. No audio files. */
window.OB = window.OB || {};
(function (OB) {
  const A = (OB.Audio = { ctx: null, on: true, master: null, mus: null, sfxg: null, delay: null, playing: false, step: 0, next: 0, timer: 0, lastHit: 0, coinN: 0, coinT: 0, map: 0, intense: 0 });
  const NOTE = (n) => 440 * Math.pow(2, (n - 69) / 12);
  const ROOTS = [38, 41, 36, 34, 40, 43];                 // per-map key centre (D, F, C, Bb, E, G)
  const PROG = [[0, 0, -4, -2], [0, -2, -4, -5]];         // i - VI - III - VII style crypt loops (semitones from root)
  const MIN = [0, 2, 3, 5, 7, 8, 10], PENT = [0, 3, 5, 7, 10];
  A.init = () => {
    if (A.ctx) { if (A.ctx.state === 'suspended') A.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try {
      A.ctx = new AC();
      A.master = A.ctx.createGain(); A.master.gain.value = A.on ? 0.8 : 0; A.master.connect(A.ctx.destination);
      A.mus = A.ctx.createGain(); A.mus.gain.value = 0.2; A.mus.connect(A.master);
      A.sfxg = A.ctx.createGain(); A.sfxg.gain.value = 0.6; A.sfxg.connect(A.master);
      A.delay = A.ctx.createDelay(1); A.delay.delayTime.value = 0.375; const fb = A.ctx.createGain(); fb.gain.value = 0.38; const lp = A.ctx.createBiquadFilter();
      lp.type = 'lowpass'; lp.frequency.value = 1800; A.delay.connect(lp); lp.connect(fb); fb.connect(A.delay); lp.connect(A.mus);
      if (A.ctx.state === 'suspended') A.ctx.resume();
      A.startMusic();
    } catch (e) { A.ctx = null; }
  };
  A.setOn = (v) => { A.on = !!v; if (A.master) A.master.gain.setTargetAtTime(A.on ? 0.8 : 0, A.ctx.currentTime, 0.05); };
  A.setMap = (m) => { A.map = m | 0; };
  const pan = (p) => { if (A.ctx.createStereoPanner) { const s = A.ctx.createStereoPanner(); s.pan.value = Math.max(-1, Math.min(1, p || 0)); s.connect(A.sfxg); return s; } return A.sfxg; };
  const tone = (dest, type, f, t0, dur, vol, f2, atk) => {
    const o = A.ctx.createOscillator(), g = A.ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t0);
    if (f2) o.frequency.exponentialRampToValueAtTime(Math.max(20, f2), t0 + dur);
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(vol, t0 + (atk || 0.008)); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(dest); o.start(t0); o.stop(t0 + dur + 0.02);
  };
  const noise = (dest, t0, dur, vol, hp, lpf) => {
    const n = Math.floor(A.ctx.sampleRate * dur), b = A.ctx.createBuffer(1, n, A.ctx.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
    const s = A.ctx.createBufferSource(), g = A.ctx.createGain(), f = A.ctx.createBiquadFilter();
    f.type = lpf ? 'lowpass' : 'highpass'; f.frequency.value = lpf || hp || 800; g.gain.value = vol; s.buffer = b; s.connect(f); f.connect(g); g.connect(dest); s.start(t0);
  };
  /* 16-step bars, 8-bar loop: sub-bass pulse, minor arpeggio, sparse lead into the echo, ticking hats, tom hits on 1 and 3 */
  A.startMusic = () => {
    if (A.playing || !A.ctx) return;
    A.playing = true; A.next = A.ctx.currentTime + 0.15; A.step = 0;
    const sched = () => {
      if (!A.ctx) return;
      while (A.next < A.ctx.currentTime + 0.5) {
        const s = A.step, bar = Math.floor(s / 16) % 8, st = s % 16, t = A.next, root = ROOTS[A.map % 6] + PROG[(bar >> 2) & 1][bar & 3];
        const pa = A.ctx.createStereoPanner ? A.ctx.createStereoPanner() : null; if (pa) { pa.pan.value = Math.sin(s * 0.9) * 0.55; pa.connect(A.mus); }
        if (st === 0) { tone(A.mus, 'sawtooth', NOTE(root + 12), t, 3.2, 0.05, null, 0.4); tone(A.mus, 'triangle', NOTE(root), t, 3.2, 0.2, null, 0.1); }
        if (st % 4 === 0 || st === 10) tone(A.mus, 'square', NOTE(root), t, 0.17, 0.11 + (st === 0 ? 0.04 : 0), NOTE(root) * 0.97);   // bass pulse
        if (st % 2 === 0 && (bar % 4 !== 3 || st < 8)) tone(pa || A.mus, 'square', NOTE(root + 24 + MIN[[0, 2, 4, 2, 5, 4, 2, 1][(st / 2 + bar) % 8]]), t, 0.12, 0.04);   // arpeggio
        if ((st === 0 || st === 6 || st === 11) && bar % 2 === 1) { const nn = root + 36 + MIN[(bar * 3 + st) % 7]; const g = A.ctx.createGain(); g.gain.value = 0.55; g.connect(A.mus); g.connect(A.delay); tone(g, 'triangle', NOTE(nn), t, 0.9, 0.09, null, 0.03); }
        if (st % 2 === 1) noise(A.mus, t, 0.025, 0.035 + (st % 4 === 3 ? 0.02 : 0), 7000);
        if (st === 0 || st === 8) { tone(A.mus, 'sine', 90, t, 0.3, 0.28, 38); noise(A.mus, t, 0.12, 0.05, null, 900); }
        A.next += 0.18; A.step++;
      }
    };
    A.timer = setInterval(sched, 110); sched();
  };
  /* SFX ---------------------------------------------------- */
  A.hit = (combo, crit, p) => {
    if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; if (t - A.lastHit < 0.03) return; A.lastHit = t;
    const c = Math.min(combo || 0, 63), deg = PENT[c % 5], oct = Math.min(3, Math.floor(c / 5));
    const f = NOTE(52 + deg + oct * 12 + (crit ? 12 : 0)) * (1 + (Math.random() - 0.5) * 0.01), d = pan(p);
    tone(d, crit ? 'sawtooth' : 'square', f, t, crit ? 0.14 : 0.08, crit ? 0.2 : 0.11, f * 0.6);
    noise(d, t, 0.035, crit ? 0.1 : 0.05, 2400); if (crit) tone(d, 'sine', f * 2, t, 0.2, 0.08);
  };
  A.coin = () => {
    if (!A.ctx || !A.on) return; const t = A.ctx.currentTime;
    if (t - A.coinT > 0.45) A.coinN = 0; A.coinT = t; A.coinN = Math.min(A.coinN + 1, 20);
    const n = A.coinN, f = NOTE(76 + [0, 2, 4, 7, 9][n % 5] + 12 * Math.floor(n / 5) * 0.5 + Math.floor(n / 5) * 6), d = pan((Math.random() - 0.5) * 0.5);
    tone(d, 'triangle', f, t, 0.13, 0.1); tone(d, 'sine', f * 2.01, t + 0.025, 0.22, 0.06);
  };
  A.burst = () => {   // stereo stinger: L/R detuned risers collapse into a wide impact
    if (!A.ctx || !A.on) return; const t = A.ctx.currentTime;
    tone(pan(-0.8), 'sawtooth', 120, t, 0.35, 0.2, 700); tone(pan(0.8), 'sawtooth', 123, t, 0.35, 0.2, 710);
    tone(pan(-0.5), 'square', NOTE(55), t + 0.3, 0.5, 0.2, NOTE(31)); tone(pan(0.5), 'square', NOTE(62), t + 0.3, 0.5, 0.16, NOTE(38));
    noise(pan(-0.6), t + 0.3, 0.45, 0.16, null, 2400); noise(pan(0.6), t + 0.31, 0.45, 0.16, null, 1800); tone(pan(0), 'sine', 140, t + 0.3, 0.5, 0.35, 28);
  };
  A.circle = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; tone(pan(-0.6), 'triangle', 200, t, 0.5, 0.2, 900); tone(pan(0.6), 'triangle', 205, t, 0.5, 0.2, 920); noise(A.sfxg, t + 0.1, 0.35, 0.1, 1400); tone(pan(0), 'sine', 110, t + 0.35, 0.4, 0.3, 40); };
  A.levelup = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; [0, 4, 7, 12, 16].forEach((n, i) => tone(pan(i % 2 ? 0.5 : -0.5), 'square', NOTE(72 + n), t + i * 0.07, 0.22, 0.13)); };
  A.pick = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; tone(pan(0), 'triangle', NOTE(76), t, 0.12, 0.16); tone(pan(0), 'triangle', NOTE(83), t + 0.07, 0.2, 0.16); };
  A.drop = (r) => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; const n = [0, 4, 7, 11, 14, 19, 24].slice(0, 2 + (r || 0) + (r >= 5 ? 1 : 0)); n.forEach((x, i) => { tone(pan(0.45 * (i % 2 ? 1 : -1)), 'square', NOTE(76 + x), t + i * 0.085, 0.3, 0.12); tone(pan(0), 'sine', NOTE(64 + x), t + i * 0.085, 0.4, 0.1); }); if (r >= 5) { noise(pan(0), t, 0.6, 0.12, 5000); tone(pan(0), 'sine', 70, t, 0.8, 0.35, 30); } };
  A.hurt = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; tone(pan(0), 'sawtooth', 190, t, 0.16, 0.16, 70); noise(A.sfxg, t, 0.1, 0.1, null, 1200); };
  A.ui = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; tone(pan(0), 'square', 620, t, 0.045, 0.07, 760); };
  A.kill = (big) => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; noise(pan((Math.random() - .5)), t, big ? 0.3 : 0.06, big ? 0.2 : 0.07, big ? null : 3500, big ? 1400 : 0); };
  A.boom = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; noise(A.sfxg, t, 0.6, 0.28, null, 1100); tone(pan(0), 'sine', 150, t, 0.55, 0.32, 32); tone(pan(-0.4), 'sawtooth', 90, t, 0.4, 0.12, 36); tone(pan(0.4), 'sawtooth', 94, t, 0.4, 0.12, 38); };
  A.bell = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; [1, 2.76, 5.4].forEach((m, i) => tone(pan(0), 'sine', 196 * m, t, 1.6 / (i + 1), 0.2 / (i + 1))); };
  A.lose = () => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; [0, -3, -7, -12].forEach((n, i) => tone(pan(0), 'sawtooth', NOTE(60 + n), t + i * 0.2, 0.5, 0.14)); };
  A.fate = (k) => { if (!A.ctx || !A.on) return; const t = A.ctx.currentTime; for (let i = 0; i < 6; i++) tone(pan((i % 2) - 0.5), 'square', NOTE(60 + i * 2), t + i * 0.06, 0.08, 0.08); tone(pan(0), k === 'buff' ? 'sawtooth' : 'triangle', NOTE(k === 'buff' ? 43 : 67), t + 0.4, 0.5, 0.2, k === 'buff' ? NOTE(36) : NOTE(79)); };
})(window.OB);
