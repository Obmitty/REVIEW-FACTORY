Read the story doc first, especially "Prologue — The Broken Bridge":
https://claude.ai/artifact/EDpEpTbRgWAE9uVaHDnF65

Build the Prologue as the game's first playable mission, in Mirrorholm. Everything below should be in it.

=== SYSTEMS ===
1. Dialogue system: bottom-of-screen box, speaker name, text typing in quickly (tap to finish / tap to continue), skippable. Every line has an ID (P001 etc.) and an optional audio slot (/audio/P001.mp3) — play the file if it exists, otherwise text only. No voices yet.
2. Reply choices: in some villager chats Corin gets 2–3 short replies (marked [CHOICE] below). They change only the next line, not the story.
3. Quest tracker (top-left): current objective in one short line.
4. Tutorial prompts: small on-screen hints the first time each control is needed (move, run, talk, carry, climb, draw sword, attack, block, dodge, swim). Show once, then never again.
5. Time of day: locked to morning at the start, moving to sunset for the cutscene, night for the bridge scene, back to morning for the send-off.
6. Enemy: "Rift-spawn" — small twisted, shadowy creatures with a faint ring of light. Weak. Spawn from rifts.
7. Rift visuals: void-black swirl with a bright ring. After the cutscene, a smouldering rift-scar stays hanging over Mirror Lake for the rest of the game.
8. Keep everything performant on iPhone Safari.

=== WORLD SET-UP ===
- Corin spawns in his own bed, in his family's house in Mirrorholm (move the spawn point).
- His late father's courier satchel hangs by the front door. Its strap is scorched and half-melted.
- At the edge of the island: an empty, overgrown cottage (Seren's — don't say so). Ivy, broken shutters, an empty window.
- Named NPCs: Elsie (Corin's mum), Pip (little sister, about 8), Hollis (old elder, white beard), Garrick (village guard, gruff), Nell (market baker-woman), Wilf (old fisher, Nell's husband), Fen (boatwright), a Traveller at the inn.

=== SEQUENCE AND SCRIPT ===

[BLACK SCREEN — DREAM]
Corin falling slowly through a black void full of dying stars. No words, just breathing. Wake with a jolt.

P001 PIP: Corin. Corin. Mum says if you're not up she's giving your breakfast to the goat.
P002 CORIN: We haven't got a goat.
P003 PIP: She says she'll get one.
P004 PIP: You were doing the noise again.
P005 CORIN: What noise?
P006 PIP: Like you're falling. Like this— (she flops onto the bed)
P007 CORIN: Go away, Pip.

[KITCHEN]
P008 ELSIE: There he is. Bread's on the side. Nell wants it at the market before the bell, not after.
P009 CORIN: The bell's been going off on its own all week.
P010 ELSIE: Then get there before it does.
(If the player looks at the satchel by the door:)
P011 CORIN: Why d'you keep this? The strap's half melted.
P012 ELSIE: Because it was his. Go on.
OBJECTIVE: Take the bread to the market hall.

[MARKET HALL — tutorial: walk, run, talk]
P013 NELL: You're late.
P014 CORIN: I'm early. The bell's late.
P015 NELL: Don't be clever at me, I've been up since four.
P016 WILF: Lights under the lake again last night. Green ones. Right down deep.
P017 NELL: Wilf, you were seeing lights under the lake after three pints when we were courting.
P018 WILF: And I was right then and all.
[CHOICE] a) "What kind of lights?"  b) "I'll keep an eye out."  c) "Maybe lay off the pints."
P019a WILF: The kind that move against the current.
P019b WILF: Good lad.
P019c WILF: Cheek. Your dad'd have believed me.
OBJECTIVE: Help Fen at the boatyard.

[BOATYARD — tutorial: pick up and carry]
P020 FEN: Grab them crates, lad. They won't walk themselves.
(after 3 crates)
P021 FEN: Shore boats haven't come three days running. No traders, no post, nothing.
P022 CORIN: Weather, maybe.
P023 FEN: Weather's fine. That's what I don't like about it.
OBJECTIVE: Find Pip.

[CLOCK TOWER — tutorial: climb]
P024 PIP: It's stuck. Up there. Don't tell Mum.
(Corin climbs; from the top he can see faint smoke over the far hills)
P025 CORIN: Pip... was there smoke over the hills yesterday?
P026 PIP: Just get the kite!
(back down)
P027 PIP: It blew all the way from the haunted house. I'm not going near there.
P028 CORIN: It's not haunted. It's just old.
P029 PIP: Then why does nobody live in it?
P030 CORIN: ...Here's your kite.

[INN — optional talk]
P031 TRAVELLER: Holes. In the sky. I'm telling you. Saw one open over the Kingsfall road like someone'd put a knife through it.
P032 TRAVELLER: Things came out. I didn't stay to count them.

[SPARRING — tutorial: draw, attack, block, dodge, using the wooden sword]
P033 GARRICK: Feet. Watch my feet, not my sword. Swords lie. Feet don't.
(after the drill)
P034 GARRICK: Not bad. You'd last about four seconds in a real fight. That's three more than most.
P035 CORIN: Is that a compliment?
P036 GARRICK: From me? That's a parade.

[CUTSCENE: THE TEARING — sunset]
P037 PIP: Corin... what's that?
The sky over the lake cracks. The chapel bell starts ringing wildly by itself. Camera drops through the crack into the In-Between: black void, dying stars, black holes, drifting chunks of a burning underworld. A knight in black armour hammers a glowing barrier; twisted souls swirl around him. Cracks run down (fire and ash pour up), then up into the world. Quick cuts: rifts tearing open over mountains, desert, jungle, then right above Mirror Lake. Shockwave smashes Mirrorholm's long bridge. Rift-spawn drop into the village.

[FIRST FIGHT — Corin has only the wooden sword]
P038 CORIN: Pip, get behind me. Stay behind me!
P039 PIP: You've got a stick!
P040 CORIN: It's a sword!
P041 PIP: It's a STICK!
(25 Dec 2026: the sword throw, P042, is cut. Soldiers fight other rift-spawn elsewhere in the village; Corin clears his own wave. The rift over the lake shrinks to a smouldering scar; the one over the village stays.)
P043 GARRICK: You all right? Both of you?
P044 PIP: I want Mum.
P045 CORIN: I know. Come on.

[THE VILLAGE LOOKS UP — added 25 Dec 2026]
P078 NELL: Why's that one not closing?
P079 GARRICK: The others shut once we'd finished with them. That one hasn't moved.
P080 WILF: I told you there were lights.
P081 NELL: Not now, Wilf.
P082 CORIN: What is it?
P083 GARRICK: Couldn't tell you. I've fought wolves, lad. Wolves don't come out of the sky.
P084 ELSIE: Is it just us?
P085 GARRICK: No boats for three days. I don't think it's just us.

[NIGHT — THE BROKEN BRIDGE]
Corin at the snapped end of the bridge. New rifts glow along the far shore.
P046 CORIN (thinking): It won't stop at the shore. Whatever that was.
P047 CORIN (thinking): It'll come here. To Mum. To Pip.
P048 CORIN (thinking): I'm not waiting for it.
P049 HOLLIS: Couldn't sleep either?
P050 CORIN: Bridge is gone.
P051 HOLLIS: I'd noticed. I'm old, not blind.
P052 HOLLIS: When I was smaller than Pip, my gran told me about a man called Seren. Beat something like that, once. Long time ago.
P053 CORIN: Everyone knows about Seren.
P054 HOLLIS: Everyone knows he won. Nobody remembers how.
P086 CORIN: So why's it back?
P087 HOLLIS: If I knew that, I'd be asleep.
P055 HOLLIS: There's a shrine on the far shore. Half fallen down. Keeper's called Maud: sharp woman, sharper tongue. Story goes Seren's lantern still hangs in there.
P056 CORIN: A lantern.
P057 HOLLIS: I know how it sounds.
P058 CORIN: It sounds like a lantern.
P059 HOLLIS: Then it'll be easy to carry. But you're not carrying anything anywhere without a bridge.
OBJECTIVE: Rebuild the bridge.

[BRIDGE JOBS — next morning]
1. TIMBER (boatyard, small combat)
P060 FEN: Timber's in the yard. Problem is, so's something else.
Clear 4–5 rift-spawn from the boatyard, then carry 3 plank bundles to the bridge.
2. ROPE (market)
P061 NELL: Rope? I've got rope. I haven't got it free.
P062 NELL: Fetch Wilf's nets off the jetty before they float off, and it's yours.
Fetch the nets, get the rope.
3. SUPPORTS (swimming tutorial)
P063 WILF: Posts went down in the shallows. Cold as a landlord's heart down there.
Swim down to 3 fallen posts and raise each one.
4. REPAIR (final combat test)
P064 GARRICK: Hammer, lad. I'll keep them off you. Mostly.
Hammer planks at 3 points while a small rift opens on the bridge and spawns a wave. Clear the wave, finish the bridge.

[SEND-OFF — whole village gathers at the bridge]
P065 ELSIE: Here.
P066 CORIN: That's Dad's.
P067 ELSIE: It was. Now it's a courier's bag, and you're the courier. So.
P068 ELSIE: Bring it back in one piece. Both of you.
P069 CORIN: That's the plan.
P070 PIP: If you see a monster, hit it with the stick.
P071 CORIN: It's a sword now.
P072 PIP: Still looks like a stick.
P073 HOLLIS: For Maud. Sealed. Don't read it.
P074 CORIN: I'm a courier, Hollis. We don't read the post.
P075 HOLLIS: Your father read everything.
P076 HOLLIS: Get it to her. Promise me.
P077 CORIN: I promise.
Corin equips the scorched satchel (visible on his model from now on) and walks across the bridge. Fade out. Title card: "The Wayfarer". OBJECTIVE: Deliver Hollis's letter to the shrine on the far shore. (Mission 1 starts here — don't build it yet.)

=== NOTES ===
- Do not change the wording of the lines. If a line won't fit the box, split it across two boxes.
- Don't add extra exposition, narration or tutorial text beyond the hints.
- When done, give me the usual one-tap Safari link with no sign-in.