# The Wayfarer — project file (read first)

Browser 3D adventure game by Tim Pearce, aiming for sale. Hero: **Corin Vale** (original character).
Story doc (source of truth for plot/lines): https://claude.ai/artifact/EDpEpTbRgWAE9uVaHDnF65
State (24 Dec 2026): Prologue plays dream → wakes in pyjamas, gets dressed → home → market → the Tearing → first fight → broken bridge → **Rebuild the Bridge** (playable) → Mission 1 (send-off, bridge walk, shore road, Rift Hound, shrine, memory). Menu has its own button for the bridge (`#mBr`, `startM1(true)`). Script: `PROLOGUE.md` (do not reword any line). Not built yet: boatyard crates, clock tower, inn, sparring; scripted bridge lines P060–P064 are unused and have no voice (Tim asked for tree-felling instead).

## Tim's rules
- British English. Terse. Challenge, don't flatter. Flag uncertainty. Do every step yourself; only hand back when truly stuck.
- **Every update ends with a one-tap Safari link, no sign-in:**
  `https://raw.githack.com/Obmitty/REVIEW-FACTORY/<commit-hash>/index.html` (use the full commit hash, not `main`).
- Tim's email is private — never put it anywhere external.
- Git: `user.name "Tim Pearce"`, `user.email noreply@anthropic.com`; end commit messages with the Co-Authored-By / session lines the session gives you.
- Look: NPCs stay **cartoony** (stylised toon), never realistic humans. No copying Zelda/Link, real people or copyrighted characters/music.
- Detail must be **real geometry**, not painted-on (grooves, stones, planks are actual shapes). Fake detail is acceptable only at distance (LOD).
- Must run on iPhone Safari. Phones start at quality level 1 (Medium), desktop 2.

## Credit-saving rules (Tim's explicit instruction)
- `index.html` is ~4.6 MB, one file. **Never read it whole.** Locate code with `grep -n`/`grep -o` on short anchors, edit with targeted Python `str.replace` (assert exactly one match).
- Batch changes; test once per batch. Screenshots only for visual changes, small (≤1000 px), one combined image.
- Short replies: what changed, the link, open issues. No recaps.
- Prefer free assets (Poly Haven, ambientCG — via Tim's Chrome) before Meshy (paid credits; draft before final; ask a budget).

## Architecture (single file `index.html`)
- Three.js **r128** + GLTFLoader + SkeletonUtils from jsdelivr CDN. No build step any more (old part-file build was lost) — edit `index.html` directly.
- Menu: Main character / World map / Asset library. World map → chooser (main island / Undervault / In-Between) → Explore or Add-on.
- Key globals/systems (search these names): `mapScene`, `mapCam`, `mapCtl`, `play`, `PL` (player), `G(x,z)` terrain height, `GM(x,z)` rendered-mesh height (use for ground-hugging detail), `VIL` villages, `vplan`/`vPlanBuild`/`vDecor`/`vRibbon`/`cobbleDisc`, `bakeGroup` (merges village meshes; set `userData.nobake=1` to keep a mesh's own material), `grainMat`, `WFLIB` (asset library; `WFLIB.geo` stone/plank builders), `WFHERO` / `make(o)` (NPCs from hero), `hairStyle`, `toon()`, `HW` wind uniforms, `ENV` (time `ENV.t`, `ENV.day`), `W2` weather, `PERF` (quality levels, auto-tuning, `PL_CFG`), `POST` (post-processing; comp shader has FXAA, AO `kAO`, bloom, god rays), `VMUS` (village music) / `FMUS` (overworld music, Minecraft-style gaps), `AMB` audio, `BOSS`/`dkPlay` (Dark Knight boss in the In-Between), `realmEnter(k,addon)`, `RED` (realm add-on editor, localStorage `wfRealmAdd_<key>`).
- **Opening / cutscenes** (inside `PRO`): `run` → `tearing` → `firstFight` → `brokenBridge` → `startM1` → `bridgeJob` → `sendOff` → `m1Run` → `houndFight` → `theTest` → `vision` → `waking` (`bridgeJob` comes before `sendOff`; `houndFight` is inside `m1Run`). `say(ids,{with,cam,keepShot})` cuts to each speaker by itself (`frameSpeaker`/`shotFor`); `cam:'hold'` keeps a set shot. `dolly`, `snap`, `card`, `cine` (skippable), `anim`, `sleep`. `P.freeze` = cutscene (bars on, controls and minimap hidden). `stageOn('field')` = clear stage 260 m up for the memory of Seren and Morvane. `BW(u,lat)` = point on the bridge; `bridgeBroken(on)`; `skyScar()`.
- **Gotcha:** people are cloned from Corin (`WFHERO.make` drops hidden parts). Build them through `castAny(id).fn()`, never while `hero.visible` is false, or they come out invisible (this was the invisible-Seren bug).
- **The wall** (`inBetween()`, code from `WALLT` to `inBetween`): plays in the real In-Between scene (`RLM.scenes.inb`) at the left wall (x = -1800). While `P.altR` is set, `frame()` draws that scene with `mapCam` instead of the map. `wallBuild` = breakable part of the wall (each piece its own mesh; the endless wall is cut away behind it with the `cut` uniform, both share `WALLK`), `wallClip(name,end,events)` plays an arm clip with timed events, `wallHit` = freeze, kick, cracks from that blow (`WS.gT[i]`), `wallOut` = pieces leave. Set frame: `wL(x,y,z)` = along, up, out. **His face and body must never show here:** `glb/knight_arms.glb` holds only forearms, gauntlets and sword, made by `tools/knight_arms.py` (bpy). Contact times live in both `MARKS` (Python) and `WALLT` (JS).
- **Rifts are broken glass:** `fracture()` builds a forking crack pattern (new seed each time) and how far a crack travels to reach each point; `tearMesh(w,h,seed)` turns it into glass, rim, view inside, arcs, embers. Uniforms: `grow` 0–1.06 cracks, `bulge`, `leak` light, `open` (0.2 or more = shattered), `gone[]` snapped rim pieces. `crackAt(J,t)` = the 4–6 jumps. Loose shards: `shard()`, one instanced mesh `SHD`, limits 56/100/170/230 by quality level. Sounds: `GS`. Sky over the lake: `skyCrack`, `skyBurst`, `skyScar`.
- **Gripping:** `GRIP[kind]` lists limbs, holding times and reach; `gripPose` picks real rim points (`r.grabs`) and `reachTo` bends the limb to them; `rimSnap` breaks a piece off. `CRAWL` heights are measured from the bottom lip unless `abs`.
- **Combat:** `riftOpen(x,y,z,{kinds,n,hold,h})`; states crack → hush → tear → spawn → fight → close. Monsters in `MK` (gnarl, skitter, hollow, snaplet, grumbold, needlewing): `mk*` sculpts, `monPose` animates, `monTick` thinks, `atk` lists the moves; `TIERS` holds HP/damage multipliers (only tier 0 so far). `hurtP(n,dx,dz,heavy)` = the only way to hurt Corin; nothing lands while `PL.stunT>0`. `SWORD` = 6 steel, 3 wood.
- **Animation:** Corin's clips live in `A={…}`; `raw:1|2` = sharper smoothing. Walk/run legs are foot paths + two-bone IK (`GAIT`, `footPath`, `legIK`, `gaitLegs`), stride driven by distance covered, so change speed freely and feet still grip. `ATKP` = three linked cuts (`atk1–3`, hit at 0.16/0.2 s). Extra clips: skid, land, step, guard, talk, bed. `trailTick` = sword trail everywhere. `dust`, `STRK`, sprint camera in `fxTick`.
- **NPC acting:** `act(r,f)` runs a one-off whole-body performance (`pipFlop`, `knockBack`, `getUp`) with `bodyPose`; `walkAnim` shares Corin's foot paths.
- **Baked people:** `bakeTpl(key,fn)` welds a library person (~200 meshes, ~125k triangles) into one skinned mesh + outline with two levels of detail; `bakedPerson(t,{dye,noprop})` returns the usual `{g,n,head}`, so `walkAnim`, `poseTo`, `act` work on it. `lodSet(r,dist)`. Use these for any crowd.
- **Village life** (`LIFE`, `lifeCast`, `lifeTick`, only `lake` so far): each villager has a looping list of steps, `g` = go to, `d` = do a `POSE` for t seconds, `fn` = e.g. `give(r,'sack')`. Field with pickable, regrowing crops (`LP.crop`), props in `lifeProps`, hens, two children playing tag. Count by quality: 9/14/20/22. Guards only at night. `window.__noGrass` / `__roadClear` keep grass off field, deck, floors and road.
- **Walkable map:** `NV` (1 m cells round Mirrorholm), `navPath(ax,az,bx,bz)`, `nvNear`, `nvFree`. New solid village scenery must block `navCell`.
- **Fear:** `scare(r,{keep,hold,brave,to})` → startle, run to `hideSpot` (far side of a house), cower, peek, come back; `calm(r)` ends it. Runs by itself for villagers near monsters/rifts; cast via `castTick`. `holdPose(r,'scared')`. Guards stand (`brave`).
- **Gold trail:** `trailShow` puts arrows on the ground along the walkable path to `goal()`, plus a light beam. Every objective needs a `goal()` position.
- **Rebuild the Bridge** (`BJ`, `bridgeJob`): axe in the stump → 4 trees with a red band, 3 blows each (`chopTree`, `treeSplit` cuts the real mesh into stump and top) → 2 logs a trip to the pile → haulers and carpenters (`manTick`) build it; `brSort`/`brShow(u)` reveal the real bridge as far as u metres.
- **Corin's hands:** `handSet('wood'|'oak'|'axe'|null)`; `carrySet(n)` logs on the shoulder; `P.pose` one-off body overlay, `bend()`. In the story he never has steel: a stick, then Garrick's oak training sword (same damage as steel, `SWORD`). No spear on his back anywhere. `pjOn(true)` = pyjamas. Anything added to his body must go in `window.__HX`, or people cloned from him wear it.
- **Rift Hound:** fought on the shore road (`houndFight`, arena `HD.ar`); knocks Elin down first. The shrine has no monster and no broken wall any more; M1-036/037 are cut from the script list (audio files kept).
- **Monster animation:** `CRAWL[kind](k,r,q)` = path out of the rift (own one each, 3.7–5.2 s in `CRT`), `DIE[kind](k)` = death, limbs in `monPose`. Monsters can be hit once 40% out. The Rift Hound boss is posed by `monPose` too.
- **Morvane:** clips are re-authored by `tools/morvane_clips.py` (Blender/bpy; adds `walk` and three cloak bones). Paths inside point at the old workspace.
- **Bag:** `ITEMS`, `BAG`, `bagAdd`, `bagEat`, `dropItem`; saved in localStorage `wfBag`. Health no longer refills by itself beyond 4 hearts, so food matters.
- **Battle music:** `BMUS`, `music/battle.mp3` (original piece; loop 0.5 s → 51.03 s). See `CREDITS.md`.
- **Voices:** every script line (P001–P077, M1-001–M1-064) has `audio/<ID>.mp3`; Corin's reply buttons are `audio/<ID>r.mp3`. New lines play by themselves once the file exists (`NOVOX` = opt out). Fetched a few lines ahead (`voiceAhead`), dropped once spoken. Speko, `gemini-3.8-flash-tts`, en-GB, written acting direction per scene: Pip Leda, Corin Puck, Elsie Sulafat, Nell Kore, Wilf Algenib, Garrick Alnilam, Hollis Rasalgethi, Elin Erinome, Maud Gacrux, Eldest Oathwright Enceladus, Seren Orus, Morvane Charon (pitched down). Record a scene per call with `[long pause]` between lines, transcribe with word timings, cut with `tools/voice_cut.py`. Voice licence for a sold game not yet checked.
- **Music bus:** all music goes through `musBus()`; `musIndoors()` closes the low-pass (~600 Hz) in houses and caves; ducks under speech.
- **Play camera:** `CAMR`/`camRig` (drag = look, pinch/scroll = distance, double-tap or Z = behind Corin). `camSolid(x,y,z,pad)` = is this point inside anything (terrain, houses' real meshes, village scenery, props, trees, boulders, bushes); `camReach` shortens the arm. OrbitControls is off while playing. Cutscenes: `snap`/`dolly`/`cut` run `shotFix`, which moves a shot if its path or sight line is blocked; `shotGuard` catches scripted moves. New solid scenery must be reachable by `camSolid`.
- `TOONK` = character exposure on the map (stops faces burning out in daylight).
- Debug hooks: `window.__wfc` (combat/bag), `window.__wf` (VIL, G, ctl, cam…), `__ms()` map scene, `__GM`, `__FM`, `__VM`, `__AC()`.
- Assets: `glb/dark_knight.glb` (rigged: idle/rise/slam/sweep/stagger/death), `music/<village>.mp3`, `music/field_*.mp3` (d=day, n=night, a=ambient). All music except `battle.mp3` from Epidemic Sound — **licence for a sold game not yet checked**.
- Mac: Blender sources in `~/Documents/Wayfarer/` (dark_knight*.blend, export/).

## Testing (headless, keep it cheap)
Playwright Chromium with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`, serve the repo with `python3 -m http.server` (fetch of music needs http).
Enter the map: click `#mMap` → `#mapChoose >> text=The main island` → `#mapChoose >> text=Explore`, then wait for `window.__w2t`. Capture `pageerror` and console shader errors. Swiftshader is ~1 fps: use wall-clock logic, not frame counts. Much faster: replace `performance.now`, timers and `requestAnimationFrame` with a stepped clock and draw only the frames you want to see (a full story run then takes about 5 minutes).

## Publishing
1. Commit + push to `main` (use `git -c push.negotiate=true push`). 2. Give the githack link above.
3. Optional: republish the Claude artifact "The Wayfarer Prototype" (slug `456f53f8-c55e-42b9-b897-b908d60a58b9`, link claude.ai/artifact/9aJKcBjCXZFXmW7cNEENmN) with `publish_files` (index.html; music files; GLBs served as base64 `glb/*.txt` because .glb isn't a served type — loader falls back to .txt).

## Open items (priority order)
1. Rest of the Prologue: boatyard, clock tower, inn, sparring (Mirrorholm = village `lake`). Give the other villages life with `lifeCast`.
2. Performance without quality loss: frustum-cull instanced trees/props (currently `frustumCulled=false`), static shadow caching, bake AO into village vertex colours, LOD for distant NPCs/houses, terrain rebuild in a worker. Profile on Tim's iPhone first.
3. Sound effects (Epidemic Sound connector has SFX): surface-aware footsteps, wind, birds, water, combat.
4. Assets: Meshy (installed; ask budget) for houses/trees kits; Mixamo for NPC animations (check licence).
5. Remaining detail: Kingsfall castle walls are plain boxes, tree bark smooth, shingle walls flat.
6. Tim's open question: target steady 30 fps or 60 that dips on phones — not yet answered.
