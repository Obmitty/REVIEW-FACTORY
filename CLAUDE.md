# The Wayfarer — project file (read first)

Browser 3D adventure game by Tim Pearce, aiming for sale. Hero: **Corin Vale** (original character).
Story doc (source of truth for plot/lines): https://claude.ai/artifact/EDpEpTbRgWAE9uVaHDnF65
Next job: build the Prologue — full spec in `PROLOGUE.md` (do not reword any script line).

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
- Debug hooks: `window.__wf` (VIL, G, ctl, cam…), `__ms()` map scene, `__GM`, `__FM`, `__VM`, `__AC()`.
- Assets: `glb/dark_knight.glb` (rigged: idle/rise/slam/sweep/stagger/death), `music/<village>.mp3`, `music/field_*.mp3` (d=day, n=night, a=ambient). All music from Epidemic Sound — **licence for a sold game not yet checked**.
- Mac: Blender sources in `~/Documents/Wayfarer/` (dark_knight*.blend, export/).

## Testing (headless, keep it cheap)
Playwright Chromium with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`, serve the repo with `python3 -m http.server` (fetch of music needs http).
Enter the map: click `#mMap` → `#mapChoose >> text=The main island` → `#mapChoose >> text=Explore`, then wait for `window.__w2t`. Capture `pageerror` and console shader errors. Swiftshader is ~1 fps: use wall-clock logic, not frame counts.

## Publishing
1. Commit + push to `main` (use `git -c push.negotiate=true push`). 2. Give the githack link above.
3. Optional: republish the Claude artifact "The Wayfarer Prototype" (slug `456f53f8-c55e-42b9-b897-b908d60a58b9`, link claude.ai/artifact/9aJKcBjCXZFXmW7cNEENmN) with `publish_files` (index.html; music files; GLBs served as base64 `glb/*.txt` because .glb isn't a served type — loader falls back to .txt).

## Open items (priority order)
1. Prologue mission (`PROLOGUE.md`). Confirm which existing village is Mirrorholm from the story doc before building.
2. Performance without quality loss: frustum-cull instanced trees/props (currently `frustumCulled=false`), static shadow caching, bake AO into village vertex colours, LOD for distant NPCs/houses, terrain rebuild in a worker. Profile on Tim's iPhone first.
3. Sound effects (Epidemic Sound connector has SFX): surface-aware footsteps, wind, birds, water, combat.
4. Assets: Meshy (installed; ask budget) for houses/trees kits; Mixamo for NPC animations (check licence).
5. Remaining detail: Kingsfall castle walls are plain boxes, tree bark smooth, shingle walls flat.
6. Tim's open question: target steady 30 fps or 60 that dips on phones — not yet answered.
