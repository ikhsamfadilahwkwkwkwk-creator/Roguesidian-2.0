/* localStorage persistence (roguesidian.save.v1). Fresh save = 0 heroes, 7 empty slots, nothing unlocked. */
window.OB = window.OB || {};
(function (OB) {
  const KEY = 'roguesidian.save.v1', OLD = 'obsidian.save.v1';
  const S = (OB.Save = { data: null, nextId: 1 });
  S.defaults = () => ({
    v: 2, coins: 0, shards: 0, crowns: 0, sigils: 0, mythUnlocked: false,
    heroes: [], slots: [null, null, null, null, null, null, null],
    skills: {}, unlocked: 1, stage: 0, best: {}, runs: 0, kills: 0,
    opts: { sound: true, touch: 'offset' }, seenTip: false
  });
  S.sanitize = (d) => {
    const def = S.defaults();
    const o = Object.assign(def, d && typeof d === 'object' ? d : {});
    o.opts = Object.assign(def.opts, o.opts || {});
    ['coins', 'shards', 'crowns', 'sigils', 'unlocked', 'stage', 'runs', 'kills'].forEach((k) => { o[k] = Math.max(0, +o[k] || 0); });
    o.unlocked = OB.U.clamp(o.unlocked || 1, 1, OB.D.STAGES.length);
    o.stage = OB.U.clamp(o.stage || 0, 0, o.unlocked - 1);
    o.heroes = (Array.isArray(o.heroes) ? o.heroes : []).map((h) => { if (!h) return null; const c = OB.D.canon(h.card); return c ? Object.assign(h, { card: c }) : null; }).filter(Boolean);
    o.heroes.forEach((h) => { h.lvl = OB.U.clamp(h.lvl | 0 || 1, 1, OB.D.FORGE_MAX); h.lock = !!h.lock; h.asc = OB.U.clamp(h.asc | 0, 0, OB.D.ASC_MAX); });
    const ids = new Set(o.heroes.map((h) => h.id));
    if (!Array.isArray(o.slots)) o.slots = [];
    o.slots = Array.from({ length: 7 }, (_, i) => (ids.has(o.slots[i]) ? o.slots[i] : null));
    if (!o.skills || typeof o.skills !== 'object') o.skills = {};
    Object.keys(o.skills).forEach((k) => { if (!OB.D.NODE[k]) delete o.skills[k]; });
    if (o.heroes.some((h) => OB.D.parseCard(h.card).ri === OB.D.MYTHIC)) o.mythUnlocked = true;
    S.nextId = o.heroes.reduce((m, h) => Math.max(m, h.id || 0), 0) + 1;
    return o;
  };
  S.load = () => {
    let raw = null;
    try { raw = JSON.parse(localStorage.getItem(KEY)); if (!raw) { raw = JSON.parse(localStorage.getItem(OLD)); if (raw) raw.skills = Object.assign({}, raw.skills); } } catch (e) { raw = null; }
    S.data = S.sanitize(raw);
    return S.data;
  };
  let timer = 0;
  S.write = () => { try { localStorage.setItem(KEY, JSON.stringify(S.data)); } catch (e) { /* storage unavailable */ } };
  S.save = (now) => {
    if (now) { clearTimeout(timer); S.write(); return; }
    clearTimeout(timer); timer = setTimeout(S.write, 400);
  };
  S.reset = () => { try { localStorage.removeItem(KEY); } catch (e) {} S.data = S.sanitize(null); };
  /* returns the new hero; the first MYTHICAL ever obtained flips mythUnlocked right here (menu appears that second) */
  S.addHero = (card, lvl) => {
    const h = { id: S.nextId++, card: OB.D.canon(card), lvl: OB.U.clamp(lvl | 0 || 1, 1, OB.D.FORGE_MAX), lock: false, asc: 0 };
    S.data.heroes.push(h);
    if (OB.D.parseCard(h.card).ri === OB.D.MYTHIC && !S.data.mythUnlocked) { S.data.mythUnlocked = true; S.justUnlockedMyth = true; }
    return h;
  };
  S.hero = (id) => S.data.heroes.find((h) => h.id === id) || null;
  S.firstEmptySlot = () => S.data.slots.findIndex((s) => s == null);
})(window.OB);
