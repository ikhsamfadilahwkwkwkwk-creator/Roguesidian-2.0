/* DOM menus: hub, SLOTS (inspect, filters, favourite-lock, salvage preview, forge, merge), Mythical ascension, recruit, pause, Fate Roll, result. */
window.OB = window.OB || {};
(function (OB) {
  const D = OB.D, U = OB.U, Save = OB.Save;
  const $ = (s) => document.querySelector(s);
  const UI = (OB.UI = { sel: { slot: 0, card: null }, fEl: 'all', fType: 'all', salv: false, marks: new Set(), decree: null });
  const STAR = '<svg viewBox="0 0 8 8" shape-rendering="crispEdges"><path d="M3 0h2v2h3v2H6v1h1v3H5V6H3v2H1V5h1V4H0V2h3z"/></svg>';
  const ELCOL = (e) => D.EL[e].c;
  /* soldier portraits come from the sprite sheet (row = unit index): pixel-exact CSS sprites, no per-card PNGs */
  const uimg = (card, cls) => { const c = D.parseCard(card); return '<i class="uimg ' + (cls || '') + '" style="background-position:0 ' + (c.row / 209 * 100) + '%"></i>'; };
  const nm = (c) => c.name;
  const ico = (e) => '<img class="eli" src="assets/ui/badges/badge_' + e + '_3x.png" alt="">';
  const salvVal = (h) => D.RSALV[D.parseCard(h.card).ri] * (1 + (h.lvl - 1) * 0.5);

  UI.init = (game) => {
    UI.game = game;
    document.addEventListener('click', (e) => {
      const b = e.target.closest('[data-act],button[id]'); if (!b) return;
      const act = b.dataset.act, id = b.id; OB.Audio.init();
      if (id === 'btn-start') game.startRun();
      else if (id === 'btn-slots') UI.openSlots();
      else if (id === 'btn-skills') UI.openSkills();
      else if (id === 'btn-recruit') UI.recruit();
      else if (id === 'btn-snd') { Save.data.opts.sound = !Save.data.opts.sound; OB.Audio.setOn(Save.data.opts.sound); Save.save(); UI.refreshPrep(); }
      else if (id === 'btn-rst') UI.resetSave();
      else if (id === 'btn-pause') game.pause();
      else if (act) UI.act(act, b);
    });
    $('#sl-grid').addEventListener('click', UI.gridClick);
    $('#sl-slots').addEventListener('click', (e) => { const s = e.target.closest('.slot'); if (!s) return; UI.sel.slot = +s.dataset.i; const hid = Save.data.slots[UI.sel.slot]; if (hid != null) UI.sel.card = hid; OB.Audio.ui(); UI.renderSlots(); });
    $('#sl-inspect').addEventListener('click', UI.inspectClick);
    $('#sl-filters').addEventListener('click', (e) => { const b = e.target.closest('[data-f]'); if (!b) return; if (b.dataset.k === 'el') UI.fEl = b.dataset.f; else UI.fType = b.dataset.f; UI.renderSlots(); });
    $('#stage-tabs').addEventListener('click', (e) => { const b = e.target.closest('[data-s]'); if (!b || b.classList.contains('lock')) return; Save.data.stage = +b.dataset.s; Save.save(); OB.Audio.ui(); game.rebuildPrep(); UI.refreshPrep(); });
    $('#elrow').addEventListener('click', (e) => { const c = e.target.closest('[data-el]'); if (!c) return; UI.showElTip(c.dataset.el); });
    $('#mt-list').addEventListener('click', (e) => { const b = e.target.closest('[data-asc]'); if (b) UI.ascend(+b.dataset.asc); });
    OB.Tree.init($('#tree'), $('#sk-detail'), () => { UI.syncSkillHdr(); UI.refreshPrep(); game.rebuildPrep(); });
  };
  UI.show = (id) => { const e = $(id); if (e) e.hidden = false; };
  UI.hide = (id) => { const e = $(id); if (e) e.hidden = true; };
  UI.hideAll = () => ['#prep', '#slots', '#skills', '#myth', '#recruit', '#pause', '#fate', '#result', '#btn-pause'].forEach(UI.hide);

  UI.act = (a, b) => {
    const game = UI.game;
    if (a === 'close') { const p = b.closest('.panel,.modal'); if (p) p.hidden = true; UI.salv = false; UI.marks.clear(); game.rebuildPrep(); UI.refreshPrep(); OB.Audio.ui(); }
    else if (a === 'center') OB.Tree.center();
    else if (a === 'salvmode') { UI.salv = !UI.salv; UI.marks.clear(); UI.renderSlots(); }
    else if (a === 'merge') UI.merge();
    else if (a === 'myth') UI.openMyth();
    else if (a === 'resume') game.resume();
    else if (a === 'snd') { Save.data.opts.sound = !Save.data.opts.sound; OB.Audio.setOn(Save.data.opts.sound); Save.save(); UI.refreshPause(); }
    else if (a === 'touch') { Save.data.opts.touch = Save.data.opts.touch === 'offset' ? 'direct' : 'offset'; Save.save(); UI.refreshPause(); }
    else if (a === 'retreat') { UI.hide('#pause'); game.mode = 'battle'; game.battle.retreat(); }
    else if (a === 'fate') { if (UI.decree) { UI.hide('#fate'); game.decreeAccepted(UI.decree); } }
    else if (a === 'again') { if (b.id === 'rc-again') UI.recruit(); else { UI.hide('#result'); game.startRun(); } }
    else if (a === 'menu') { UI.hide('#result'); game.toPrep(); }
  };

  /* ---------- hub ---------- */
  UI.refreshPrep = () => {
    const s = Save.data;
    $('#p-coins').textContent = U.fmt(s.coins); $('#p-shards').textContent = U.fmt(s.shards); $('#p-crowns').textContent = U.fmt(s.crowns);
    $('#p-sig').hidden = !s.mythUnlocked; $('#p-sigils').textContent = U.fmt(s.sigils);
    $('#btn-snd').textContent = s.opts.sound ? 'SND' : 'MUTE';
    $('#stage-tabs').innerHTML = D.STAGES.map((st, i) => '<button data-s="' + i + '" class="' + (i === s.stage ? 'on ' : '') + (i >= s.unlocked ? 'lock' : '') + '">' + st.roman + '</button>').join('');
    const cnt = s.heroes.length, eq = s.slots.filter((x) => x != null).length, st = D.STAGES[s.stage];
    /* stage header lives INSIDE the top bar so it can never collide with rooftop soldiers */
    $('#p-info').innerHTML = '<b>' + st.name + '</b><span> BEST ' + (s.best[s.stage] || 0) + '/' + st.waves + ' &middot; ' + (cnt === 0 ? 'NO SOLDIERS YET' : eq + '/7 DEPLOYED') + '</span>';
    $('#btn-slots').textContent = 'SLOTS'; $('#btn-myth').hidden = !s.mythUnlocked;
    const rc = UI.recruitCost(); $('#btn-recruit').textContent = 'RECRUIT ' + rc; $('#btn-recruit').disabled = false;
    const C = OB.Battle.counts(s);
    $('#elrow').innerHTML = D.ELEMENTS.map((e) => { const n = C.cnt[e], t = C.tier[e]; return '<button class="elchip' + (t ? ' act' : '') + '" data-el="' + e + '" style="--c:' + ELCOL(e) + '">' + ico(e) + '<b>' + n + '</b><span class="pips"><i class="' + (n >= 2 ? 'on' : '') + '"></i><i class="' + (n >= 3 ? 'on' : '') + '"></i><i class="' + (n >= 4 ? 'on' : '') + '"></i></span></button>'; }).join('');
  };
  UI.showElTip = (e) => { const el = D.EL[e], t = $('#eltip'); t.innerHTML = '<b style="color:' + el.c + '">' + el.name + ' - ' + el.fx + '</b><br>' + el.tip.join('<br>') + '<br><span style="color:#9a8aa0">THRESHOLDS 2 / 3 / 4</span>'; t.hidden = false; clearTimeout(UI.tipT); UI.tipT = setTimeout(() => (t.hidden = true), 4200); };
  UI.resetSave = () => { if (UI._rst) { Save.reset(); OB.Audio.setOn(true); UI._rst = 0; UI.game.rebuildPrep(); UI.refreshPrep(); $('#btn-rst').textContent = 'RST'; } else { UI._rst = 1; $('#btn-rst').textContent = 'SURE?'; setTimeout(() => { UI._rst = 0; $('#btn-rst').textContent = 'RST'; }, 3000); } };

  /* ---------- slots ---------- */
  UI.openSlots = () => { UI.show('#slots'); UI.salv = false; UI.marks.clear(); if (UI.sel.card == null || !Save.hero(UI.sel.card)) UI.sel.card = null; UI.renderSlots(); };
  UI.visible = () => Save.data.heroes.filter((h) => { const c = D.parseCard(h.card); return (UI.fEl === 'all' || c.element === UI.fEl) && (UI.fType === 'all' || c.type === UI.fType); }).sort((a, b) => D.parseCard(b.card).ri - D.parseCard(a.card).ri || b.lvl - a.lvl || a.id - b.id);
  UI.renderSlots = () => {
    const s = Save.data; $('#sl-title').textContent = 'SLOTS'; $('#sl-shards').textContent = U.fmt(s.shards); $('#sl-salv').classList.toggle('on', UI.salv);
    $('#sl-sig').hidden = !s.mythUnlocked; $('#sl-sigils').textContent = U.fmt(s.sigils); $('#btn-myth').hidden = !s.mythUnlocked;
    $('#sl-slots').innerHTML = s.slots.map((id, i) => { const h = id != null && Save.hero(id); return '<button class="slot' + (i === UI.sel.slot ? ' sel' : '') + '" data-i="' + i + '"><span class="n">' + (i + 1) + '</span>' + (h ? uimg(h.card, 'r' + D.parseCard(h.card).ri) : '') + '</button>'; }).join('');
    const fe = ['all'].concat(D.ELEMENTS), ft = ['all'].concat(D.TYPES);
    $('#sl-filters').innerHTML = '<div class="fr f6">' + fe.map((f) => '<button class="btn' + (UI.fEl === f ? ' on' : '') + '" data-k="el" data-f="' + f + '"' + (f !== 'all' ? ' style="--c:' + ELCOL(f) + '"' : '') + '>' + (f === 'all' ? 'ALL' : ico(f) + '<span>' + D.EL[f].name + '</span>') + '</button>').join('') + '</div><div class="fr f5">' + ft.map((f) => '<button class="btn' + (UI.fType === f ? ' on' : '') + '" data-k="ty" data-f="' + f + '">' + (f === 'all' ? 'ALL' : D.TYPE[f].name) + '</button>').join('') + '</div>';
    const list = UI.visible(), eqSlot = (id) => s.slots.indexOf(id);
    $('#sl-grid').innerHTML = list.length ? list.map((h) => { const c = D.parseCard(h.card), e = eqSlot(h.id); return '<div class="card r' + c.ri + (UI.sel.card === h.id ? ' sel' : '') + (e >= 0 ? ' eqd' : '') + (UI.marks.has(h.id) ? ' mark' : '') + '" data-id="' + h.id + '">' + uimg(h.card) + (e >= 0 ? '<span class="bd">' + (e + 1) + '</span>' : '') + '<span class="lv" style="color:' + D.RCOL[c.rarity] + '">L' + h.lvl + '</span><button class="lk' + (h.lock ? ' on' : '') + '" data-lock="' + h.id + '" aria-label="Favourite lock">' + STAR + '</button>' + (UI.salv && !h.lock && e < 0 ? '<span class="sv">+' + Math.round(salvVal(h)) + '</span>' : '') + '<span class="chk">X</span></div>'; }).join('') : '<div class="empty">' + (s.heroes.length ? 'NO SOLDIERS MATCH THIS FILTER' : 'NO SOLDIERS YET. FIGHT A RUN FOR DROPS OR PRESS RECRUIT.') + '</div>';
    UI.renderInspect(); UI.renderSalvBar();
  };
  UI.gridClick = (e) => {
    const lk = e.target.closest('[data-lock]');
    if (lk) { const h = Save.hero(+lk.dataset.lock); if (h) { h.lock = !h.lock; UI.marks.delete(h.id); Save.save(); OB.Audio.ui(); UI.renderSlots(); } return; }
    const c = e.target.closest('.card'); if (!c) return; const id = +c.dataset.id, h = Save.hero(id); if (!h) return;
    OB.Audio.ui();
    if (UI.salv) { if (h.lock || Save.data.slots.includes(id)) { OB.Render.toast(h.lock ? 'LOCKED FAVOURITE' : 'EQUIPPED', '#ff8a98'); UI.flash(h.lock ? 'LOCKED FAVOURITES ARE SAFE FROM SALVAGE' : 'EQUIPPED SOLDIERS ARE SAFE'); return; } if (UI.marks.has(id)) UI.marks.delete(id); else UI.marks.add(id); }
    else UI.sel.card = id;
    UI.renderSlots();
  };
  UI.flash = (t) => { const el = $('#sl-inspect'); el.insertAdjacentHTML('afterbegin', '<div class="warnmsg">' + t + '</div>'); };
  const ARW = (a, b, f, lowerBetter) => { if (b == null) return ''; const d = a - b; return Math.abs(d) < 0.005 ? '<em class="eq">=</em>' : (d > 0) !== !!lowerBetter ? '<em class="up">&#9650;' + f(Math.abs(d)) + '</em>' : '<em class="dn">&#9660;' + f(Math.abs(d)) + '</em>'; };
  UI.renderInspect = () => {
    const s = Save.data, el = $('#sl-inspect'), h = UI.sel.card != null && Save.hero(UI.sel.card);
    if (!h) { el.innerHTML = '<span class="hint">TAP A SOLDIER TO INSPECT IT. PICK A SLOT, THEN EQUIP.</span>'; return; }
    const c = D.parseCard(h.card), st = OB.Battle.heroStat(h, s.skills), curId = s.slots[UI.sel.slot], cur = curId != null ? Save.hero(curId) : null, cs = cur && cur.id !== h.id ? OB.Battle.heroStat(cur, s.skills) : null;
    const T = D.TYPE[c.type], f1 = (v) => (v >= 100 ? Math.round(v) : v.toFixed(1)), f2 = (v) => v.toFixed(2), f0 = (v) => Math.round(v);
    const eqAt = s.slots.indexOf(h.id), fc = D.forgeCost(h.lvl), rc = D.RCOL[c.rarity];
    /* every stat is its own cell (fixes the old "DMG HEAL 7.0" run-together) */
    const cells = [];
    if (c.type === 'healer') cells.push(['HEAL', f1(st.heal) + '/pulse', ARW(st.heal, cs && cs.type === 'healer' ? cs.heal : cs ? 0 : null, f1)]);
    else cells.push(['DMG', f1(st.dmg), ARW(st.dmg, cs ? cs.dmg : null, f1)]);
    cells.push(['SPD', f2(st.rate), ARW(st.rate, cs ? cs.rate : null, f2)]);
    if (c.type !== 'healer') cells.push(['RNG', f0(st.range), ARW(st.range, cs ? cs.range : null, f0)]);
    if (c.type === 'mage') cells.push(['AOE', st.aoe + 'px', ARW(st.aoe, cs ? cs.aoe : null, f0)]);
    if (c.type !== 'healer' && c.type !== 'mage') cells.push(['AOE', '-', '']);
    const my = c.ri === D.MYTHIC ? D.MYTH[c.element] : null;
    el.innerHTML = '<div class="ins"><div class="pic r' + c.ri + '">' + uimg(h.card) + '</div><div class="meta"><h3 style="color:' + rc + '">' + nm(c) + '</h3>' +
      '<div class="tags"><span style="color:' + rc + '">' + c.rarity.toUpperCase() + '</span><span>' + T.name + '</span><span style="color:' + ELCOL(c.element) + '">' + ico(c.element) + D.EL[c.element].name + '</span><span>LV ' + h.lvl + '/' + D.FORGE_MAX + '</span>' + (h.asc ? '<span style="color:#ff8aa0">ASC ' + h.asc + '</span>' : '') + '</div>' +
      '<div class="st">' + cells.map((x) => '<div><small>' + x[0] + '</small><b>' + x[1] + '</b>' + x[2] + '</div>').join('') + '</div></div></div>' +
      '<div class="sk"><b>' + T.name + ':</b> ' + T.skill + '<br><b style="color:' + ELCOL(c.element) + '">' + D.EL[c.element].name + ' ' + D.EL[c.element].fx + ':</b> ' + D.EL[c.element].tip[0].replace(/^2: /, 'with 2+ matching: ') + (my ? '<br><b style="color:#ff5a78">MYTHIC ' + my.name + ':</b> ' + my.desc : '') + '</div>' +
      '<div class="row"><button class="btn sm" data-ins="equip">' + (eqAt === UI.sel.slot ? 'EQUIPPED' : 'EQUIP SLOT ' + (UI.sel.slot + 1)) + '</button>' + (eqAt >= 0 ? '<button class="btn sm" data-ins="unequip">UNEQUIP</button>' : '') + '<button class="btn sm" data-ins="forge"' + (h.lvl >= D.FORGE_MAX || s.shards < fc ? ' disabled' : '') + '>' + (h.lvl >= D.FORGE_MAX ? 'MAX' : 'FORGE ' + fc + ' SHARD') + '</button><button class="btn sm' + (h.lock ? ' on' : '') + '" data-ins="lock">' + (h.lock ? '&#9733; LOCKED' : '&#9734; LOCK') + '</button></div>';
  };
  UI.inspectClick = (e) => {
    const b = e.target.closest('[data-ins]'); if (!b) return; const s = Save.data, h = Save.hero(UI.sel.card); if (!h) return; OB.Audio.ui();
    if (b.dataset.ins === 'equip') UI.equip(h.id, UI.sel.slot);
    else if (b.dataset.ins === 'unequip') { const i = s.slots.indexOf(h.id); if (i >= 0) s.slots[i] = null; Save.save(); }
    else if (b.dataset.ins === 'lock') { h.lock = !h.lock; UI.marks.delete(h.id); Save.save(); }
    else if (b.dataset.ins === 'forge') { const c = D.forgeCost(h.lvl); if (h.lvl < D.FORGE_MAX && s.shards >= c) { s.shards -= c; h.lvl++; OB.Audio.levelup(); Save.save(); } }
    UI.renderSlots();
  };
  UI.equip = (id, slot) => {
    const s = Save.data, from = s.slots.indexOf(id), disp = s.slots[slot];
    if (from === slot) return; if (from >= 0) s.slots[from] = disp != null ? disp : null;
    s.slots[slot] = id; Save.save();
  };
  /* salvage: per-rarity breakdown + exact shard total BEFORE confirming; locked favourites / equipped soldiers are never marked */
  UI.renderSalvBar = () => {
    const bar = $('#sl-salvbar'); bar.hidden = !UI.salv; if (!UI.salv) return;
    const hs = [...UI.marks].map((id) => Save.hero(id)).filter(Boolean); let total = 0; const by = {};
    hs.forEach((h) => { const c = D.parseCard(h.card), v = Math.round(salvVal(h)); total += v; by[c.rarity] = by[c.rarity] || { n: 0, v: 0 }; by[c.rarity].n++; by[c.rarity].v += v; });
    const lines = D.RARITIES.filter((r) => by[r]).map((r) => '<span style="color:' + D.RCOL[r] + '">' + by[r].n + ' ' + r.toUpperCase() + ' = +' + by[r].v + '</span>');
    const mythMarked = hs.some((h) => D.parseCard(h.card).ri === D.MYTHIC), locked = Save.data.heroes.filter((h) => h.lock).length;
    bar.innerHTML = '<b>SALVAGE PREVIEW: ' + hs.length + ' SOLDIERS = <span style="color:#6ab0ff">+' + total + ' SHARDS</span></b><div class="lst">' + (lines.length ? lines.join(' &middot; ') : 'TAP SOLDIERS TO MARK THEM. THE +N ON EACH CARD IS ITS SHARD VALUE. ' + locked + ' LOCKED FAVOURITES ARE SAFE.') + (mythMarked ? '<br><b style="color:#ff5a78">WARNING: A MYTHICAL IS MARKED</b>' : '') + '</div><div class="mrow" style="margin:0;justify-content:flex-start"><button class="btn go" data-sv="ok"' + (hs.length ? '' : ' disabled') + '>SALVAGE +' + total + '</button><button class="btn sm" data-sv="c0">MARK COMMON</button><button class="btn sm" data-sv="c1">MARK UNCOMMON</button><button class="btn sm" data-sv="no">CANCEL</button></div>';
    bar.onclick = (e) => {
      const b = e.target.closest('[data-sv]'); if (!b) return; const k = b.dataset.sv, S = Save.data;
      if (k === 'no') { UI.salv = false; UI.marks.clear(); }
      else if (k === 'c0' || k === 'c1') { S.heroes.forEach((h) => { if (!h.lock && !S.slots.includes(h.id) && D.parseCard(h.card).ri === +k[1]) UI.marks.add(h.id); }); }
      else { S.shards += total; const ids = new Set(UI.marks); S.heroes = S.heroes.filter((h) => !ids.has(h.id)); if (ids.has(UI.sel.card)) UI.sel.card = null; UI.marks.clear(); UI.salv = false; OB.Audio.coin(); OB.Render.toast('+' + total + ' SHARDS', '#6ab0ff'); Save.save(true); }
      UI.renderSlots();
    };
  };
  UI.merge = () => {
    const s = Save.data; let done = false;
    for (let ri = 0; ri < 4 && !done; ri++) {
      const pool = s.heroes.filter((h) => !h.lock && !s.slots.includes(h.id) && D.parseCard(h.card).ri === ri);
      if (pool.length < 3) continue; const cost = D.MERGE_COST[ri];
      if (s.shards < cost) { UI.mergeMsg('NEED ' + cost + ' SHARDS TO MERGE ' + D.RARITIES[ri].toUpperCase()); return; }
      pool.sort((a, b) => a.lvl - b.lvl).slice(0, 3).forEach((h) => s.heroes.splice(s.heroes.indexOf(h), 1)); s.shards -= cost;
      const odds = [0, 0, 0, 0, 0, 0]; odds[ri + 1] = 1; const card = D.randomCard(odds), nh = Save.addHero(card); Save.save(true); OB.Audio.drop(ri + 1); UI.sel.card = nh.id; UI.showCard(card, 'MERGED INTO ' + D.RARITIES[ri + 1].toUpperCase(), false); done = true;
    }
    if (!done) UI.mergeMsg('NEED 3 UNLOCKED, UNEQUIPPED SOLDIERS OF THE SAME RARITY (UP TO EPIC)');
    UI.renderSlots();
  };
  UI.mergeMsg = (t) => { const el = $('#sl-inspect'); el.insertAdjacentHTML('afterbegin', '<div class="warnmsg">' + t + '</div>'); };

  /* ---------- Mythical ascension: the whole menu is hidden until the first Mythical exists ---------- */
  UI.openMyth = () => { if (!Save.data.mythUnlocked) return; UI.show('#myth'); UI.renderMyth(); };
  UI.renderMyth = () => {
    const s = Save.data; $('#mt-sigils').textContent = U.fmt(s.sigils);
    const list = s.heroes.filter((h) => D.parseCard(h.card).ri === D.MYTHIC).sort((a, b) => b.asc - a.asc || b.lvl - a.lvl);
    $('#mt-list').innerHTML = list.length ? list.map((h) => {
      const c = D.parseCard(h.card), cost = D.ASC_COST[h.asc], my = D.MYTH[c.element], can = h.asc < D.ASC_MAX && s.sigils >= cost;
      return '<div class="mt"><div class="pic r5">' + uimg(h.card) + '</div><div class="tx"><b style="color:#ff5a78">' + nm(c) + '</b> <span>LV ' + h.lvl + ' &middot; ' + D.TYPE[c.type].name + '</span><div class="pips">' + [0, 1, 2, 3, 4].map((i) => '<i class="' + (i < h.asc ? 'on' : '') + '"></i>').join('') + '</div><span><b style="color:' + ELCOL(c.element) + '">' + my.name + ':</b> ' + my.desc + '</span><span>EACH ASCENSION: +20% DAMAGE, +20% SKILL POWER</span></div>' +
        '<button class="btn' + (can ? ' go' : '') + '" data-asc="' + h.id + '"' + (can ? '' : ' disabled') + '>' + (h.asc >= D.ASC_MAX ? 'MAX' : 'ASCEND ' + cost + ' SIGIL') + '</button></div>';
    }).join('') : '<div class="empty">NO MYTHICAL SOLDIERS IN YOUR COLLECTION.</div>';
  };
  UI.ascend = (id) => {
    const s = Save.data, h = Save.hero(id); if (!h) return; const cost = D.ASC_COST[h.asc];
    if (h.asc >= D.ASC_MAX || s.sigils < cost) return; s.sigils -= cost; h.asc++; Save.save(true); OB.Audio.levelup(); UI.renderMyth(); UI.refreshPrep();
  };

  /* ---------- recruit ---------- */
  UI.recruitCost = () => Math.max(20, Math.round(D.RECRUIT_COST * (1 - Math.min(0.5, Save.data.skills.D3 ? OB.D.skillStats(Save.data.skills).luck * 0.4 : 0))));
  UI.recruit = () => {
    const s = Save.data, cost = UI.recruitCost();
    if (s.coins < cost) { UI.show('#recruit'); $('#rc-card').className = ''; $('#rc-card').innerHTML = ''; $('#rc-info').innerHTML = 'NEED ' + cost + ' COINS<br><span style="color:#9a8aa0">FIGHT A RUN TO EARN MORE</span>'; $('#rc-again').hidden = false; $('#rc-again').textContent = 'RECRUIT ' + cost; $('#rc-again').disabled = true; return; }
    s.coins -= cost; const card = D.randomCard(D.rarityOdds(s.stage)), h = Save.addHero(card), slot = Save.firstEmptySlot(); let note = 'ADDED TO COLLECTION';
    if (slot >= 0) { s.slots[slot] = h.id; note = 'DEPLOYED TO SLOT ' + (slot + 1); }
    Save.save(true); OB.Audio.drop(D.parseCard(card).ri); UI.showCard(card, note, true);
  };
  UI.showCard = (card, note, canAgain) => {
    const c = D.parseCard(card), cost = UI.recruitCost();
    UI.show('#recruit'); $('#rc-card').className = 'r' + c.ri; $('#rc-card').innerHTML = uimg(card, 'big'); $('#rc-info').innerHTML = '<b style="color:' + D.RCOL[c.rarity] + '">' + c.rarity.toUpperCase() + ' ' + c.name + '</b><br><span style="color:' + ELCOL(c.element) + '">' + D.EL[c.element].name + '</span> ' + D.TYPE[c.type].name + '<br><span style="color:#9a8aa0">' + note + '</span>';
    $('#rc-again').hidden = !canAgain; $('#rc-again').textContent = 'RECRUIT ' + cost; $('#rc-again').disabled = Save.data.coins < cost; UI.refreshPrep(); if (!$('#slots').hidden) UI.renderSlots();
  };
  UI.openSkills = () => { UI.show('#skills'); $('#sk-coins').textContent = U.fmt(Save.data.coins); $('#sk-crowns').textContent = U.fmt(Save.data.crowns); OB.Tree.show(); };
  UI.syncSkillHdr = () => { $('#sk-coins').textContent = U.fmt(Save.data.coins); $('#sk-crowns').textContent = U.fmt(Save.data.crowns); };

  /* ---------- pause / fate roll / result ---------- */
  UI.refreshPause = () => { $('#pz-snd').textContent = 'SOUND: ' + (Save.data.opts.sound ? 'ON' : 'OFF'); $('#pz-touch').textContent = 'TOUCH: ' + (Save.data.opts.touch === 'offset' ? 'OFFSET DRAG' : 'DIRECT'); };
  UI.showPause = () => { UI.refreshPause(); UI.show('#pause'); };
  UI.showFate = (wave, shards) => {
    const B = UI.game.battle, d = B.rollDecree(), ban = $('#ft-banner'), go = $('#ft-go'); UI.decree = null;
    $('#ft-title').textContent = 'WAVE ' + wave + ' CLEARED - +' + shards + ' SHARD';
    ban.className = 'banner rolling'; $('#ft-kind').textContent = 'SIEGE DECREE - FATE ROLL'; $('#ft-desc').textContent = ''; $('#ft-reward').textContent = '';
    go.disabled = true; go.textContent = 'ROLLING...'; UI.show('#fate');
    let n = 0; clearInterval(UI.fateT);
    UI.fateT = setInterval(() => {
      n++; const r = D.DECREES[Math.floor(Math.random() * D.DECREES.length)]; $('#ft-name').textContent = r.name; OB.Audio.ui();
      if (n >= 14) {
        clearInterval(UI.fateT); UI.decree = d;
        ban.className = 'banner ' + d.kind; $('#ft-kind').textContent = d.kind === 'buff' ? 'ENEMY BUFF' : 'ENEMY NERF'; $('#ft-name').textContent = d.name; $('#ft-desc').textContent = d.desc;
        $('#ft-reward').textContent = 'REWARDS x' + d.reward.toFixed(2) + (d.reward >= 1 ? ' (RISK PAYS)' : ' (EASIER, LESS LOOT)');
        OB.Audio.fate(d.kind); go.disabled = false; go.textContent = 'BEGIN WAVE ' + (wave + 1);
      }
    }, 80);
  };
  UI.showResult = (r) => {
    $('#rs-title').textContent = r.kind === 'victory' ? 'VICTORY' : r.kind === 'retreat' ? 'RETREATED' : 'CITADEL FALLEN'; $('#rs-title').style.color = r.kind === 'victory' ? '#7dff9a' : r.kind === 'retreat' ? '#f2c14e' : '#ff6a7a';
    const cards = r.cards.map((c) => { const p = D.parseCard(c); return '<span style="color:' + D.RCOL[p.rarity] + '">' + p.name + '</span>'; }).join(', ');
    $('#rs-body').innerHTML = '<span class="k">WAVE</span> ' + r.wave + '/' + r.max + ' &nbsp; <span class="k">KILLS</span> ' + r.kills + '<br><span class="k">COINS KEPT</span> <b style="color:#ffd860">+' + U.fmt(r.coins) + '</b> &nbsp; <span class="k">SHARDS</span> <b style="color:#6ab0ff">+' + r.shards + '</b>' + (r.sigils ? ' &nbsp; <span class="k">SIGILS</span> <b style="color:#d890ff">+' + r.sigils + '</b>' : '') + (r.crown ? '<br><b style="color:#ffe9a0">+1 CROWN' + (r.unlock ? ' - MAP ' + r.unlock + ' UNLOCKED' : '') + '</b>' : '') + (cards ? '<br><span class="k">SOLDIERS</span> ' + cards : '') + '<br><span style="color:#9a8aa0">EVERYTHING YOU COLLECTED IS KEPT. SPEND IT AND RETURN STRONGER.</span>';
    UI.show('#result');
  };
})(window.OB);
