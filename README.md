# Roguesidian

Obsidian siege roguelite. Drag the golden circle, hold the citadel, recruit from **210 soldiers**, survive **6 cursed maps**.
Offline-first web game wrapped with Capacitor for Android. Author: Ikhsan Fadilah. App id `com.ikhsanfadilah.roguesidian`.

## Run in a browser
```
npm start            # http://localhost:8080  (serves roguesidian.html)
```

## Layout
| Path | What |
|---|---|
| `roguesidian.html`, `app.webmanifest`, `sw.js` | page, PWA manifest, offline service worker |
| `src/` | game code (plain scripts, no bundler). `roster_data.js`, `castle_data.js`, `assetlist.js` are **generated** |
| `assets/rs/` | generated pixel art (soldiers sheet, enemies, 6 bosses, props, VFX, castle tiers, UI frames, loading art) |
| `assets/ui`, `assets/skill_tree` | original hand-made currency / badge / skill-tree icons (kept) |
| `assets/icons/`, `resources/android/` | app icon: favicon, apple-touch-icon, PWA, maskable, Android launcher + adaptive |
| `tools/gen/*.py`, `tools/gen_assets.py` | procedural asset generators. `npm run assets` rebuilds everything above |
| `tools/patch-android.js` | native shell patch (edge-to-edge, display cutout, icons, MainActivity insets bridge) |
| `tools/sim.js`, `stress.js`, `verify.py` | balance bot, rare-path stress test, headless-browser end-to-end check |

## Build the APK
CI file: `build-apk.yml` (put it in `.github/workflows/`). Locally:
```
npm ci && npm run prepare:www
npx cap add android && npx cap sync android
node tools/patch-android.js            # cutout / edge-to-edge / icons / MainActivity
cd android && ./gradlew assembleDebug  # app/build/outputs/apk/debug/app-debug.apk
```
`android/` is generated and git-ignored; `patch-android.js` is idempotent, run it after every `cap sync`.

## Tests
```
node tools/stress.js     # all 5 elements x 6 maps with a maxed mythical squad + roster/save invariants
node tools/sim.js 5 0    # balance bot (LEVEL=4 node tools/sim.js 3 1  for a mid-game account)
python3 tools/verify.py  # browser E2E (HUD, camera, locks, mythic reveal, fate roll, all maps)
```

## Design notes
* **Roster**: 4 classes (Melee, Ranged, Healer, Mage - rarest, AoE) x 5 elements x 6 rarities. Each rarity x element has exactly 7 units whose classes are rolled with a fixed seed (asserted in `units.py` and `stress.js`). Card id = `<rarity>_<element>_<1..7>`.
* **Maps**: Chapel Crypt (corpses revive once unless burned/consecrated), Bell Belfry (tolls enrage foes), Sunken Ossuary (water drags the circle), Ashen Nave (ash shrouds distant foes from ranged units), Iron Reliquary (pillars cut ranged dmg 70% until cracked), Gilded Throne Vault (mimics siphon gold per bite).
* **Siege Decree**: after each wave a Fate Roll applies a random ENEMY BUFF or NERF with a matching reward multiplier.
* **Bursts**: BURST TOWER (cyan arc) and BURST CIRCLE (golden arc) are locked until nodes `A5` / `E5` are bought.
* **Mythical**: 5 rule-breaking skills (one per element), a Mythic Sigil material, and an Ascension menu that stays hidden until the first Mythical is owned.
* **Save**: key `roguesidian.save.v1`. A v1 save under the old key is imported once (coins, skills, soldiers re-mapped onto the new roster).
