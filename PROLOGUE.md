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
P006 PIP: Like you're falling. Like this— (she turns away from the bed, arms out, and falls flat on the floor; Tim, 27 Dec 2026)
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

[THE LETTER AND THE GOODBYE — changed 26 Dec 2026, see the end of this file: Hollis alone gives him the bag and the letter; the village says goodbye after Maud's quest]
P065 ELSIE: Here.
P066 CORIN: That's Dad's.
P067 ELSIE: It was. Now it's a courier's bag, and you're the courier. So.
P068 ELSIE: Bring it back in one piece. And yourself.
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

=== ADDED 25 DEC 2026: THE LANTERN'S LINES, THE ROAD, MISSION 2 ===
The lantern (LA) speaks only to Corin. Do not reword.

[MISSION 1 — THE VISION]
LA-001 THE LANTERN: Easy. It only feels like falling.
LA-002 THE LANTERN: That's Morvane. Before he was anyone's nightmare, he was Seren's student.
LA-003 THE LANTERN: The best he ever had. He ate at his table.
LA-004 THE LANTERN: Then one day he broke the sky. There was a reason. There always is.
LA-005 THE LANTERN: Every banner in the Reach came out to stop him.
LA-006 THE LANTERN: That was the morning. This is noon.
LA-007 THE LANTERN: Five promises. Five places still waiting on his word.
LA-008 THE LANTERN: He never went back to keep them. And a promise pulls hardest while somebody's still waiting.
LA-009 THE LANTERN: It held. That's the part they sing about.
LA-010 THE LANTERN: This is the part they don't.

[THE POWER MOMENT, BEFORE WAYFARER'S STEP]
LA-011 THE LANTERN: You said you'd bring a letter, and you brought it. That's what this is.
LA-012 THE LANTERN: Quicker feet. A longer jump. A stronger arm. And you'll take more knocking down.

[AFTER MAUD: "START WHEREVER YOU LIKE"]
LA-013 THE LANTERN: The bell first. Saltmarsh.
M1-069 CORIN: Did you hear that?
M1-070 ELIN: Hear what?
LA-014 THE LANTERN: Just you, I'm afraid.
LA-015 THE LANTERN: Somebody there was promised something. They've waited longest.

[THE ROAD TO SALTMARSH — spoken while walking]
M1-071 CORIN: Why me?
LA-017 THE LANTERN: You were passing, and you kept your word. Don't make it grander than that.
M1-072 ELIN: Why you what?
M1-073 CORIN: Nothing. Talking to myself.
LA-016 THE LANTERN: Seren left the best of himself in five promises, and never went back for it. Keep one, and I can carry it for you.
(at the first cliff)
M1-074 CORIN: Who are you, anyway?
LA-018 THE LANTERN: Mind the edge.
LA-019 THE LANTERN: It's all right. Jump. Then take hold of me, and hang on.
M1-075 CORIN: Hang on to you?
LA-020 THE LANTERN: I've held heavier.
(after the first glide)
LA-021 THE LANTERN: There. Nobody died.
M1-076 ELIN: You just floated off a cliff.
M1-077 CORIN: I know. I was there.
(further on)
M1-078 ELIN: Is it warm?
M1-079 CORIN: The lantern? A bit.
M1-080 ELIN: I thought it would be.
M1-081 CORIN: You've gone quiet.
LA-022 THE LANTERN: Have I?
(after the first rift on the road)
LA-023 THE LANTERN: Poor things.
(only if he wanders off)
LA-024 THE LANTERN: Saltmarsh is the other way. No rush. Well. Some rush.
(at the coast, then in the boat)
LA-025 THE LANTERN: See the tear, over the water? That's where we're going.
LA-026 THE LANTERN: There's the tower. I remember it taller.
M1-082 ELIN: You keep tilting your head. Like somebody's talking.
M1-083 CORIN: It's the wind.
M1-084 ELIN: There isn't any wind.

[MISSION 2]
(first echo)
LA-030 THE LANTERN: Watch. This one's old.
LA-031 THE LANTERN: No. He didn't.
(the first dive, for the breath-pods; moved from the tower dive, words unchanged)
LA-032 THE LANTERN: Breathe where you can. That part I can't do for you.
(the power moment)
LA-034 THE LANTERN: There. That one's kept. It comes to you now.
LA-035 THE LANTERN: The tide will come when you call it. And you're stronger than you were this morning.
LA-036 THE LANTERN: So is whatever's left out there.
(after the Herald)
LA-037 THE LANTERN: He was, wasn't he.
(changed)
M2-006 MOLL: Bell fell in before anybody's gran was born. Never rung since. These days nobody goes near it. Them that do don't come back.
(cut: M2-007, M2-008, M2-009a to c, M2-021, M2-026)

[MISSION 2, THE ERRAND AND THE TOWER — added 25 Dec 2026]
Order: echoes, Moll's errand, sea dive, mask, bell tower, three rooms, last lock, Bellwether, ring the bell.
(straight after M2-018)
M2-034 MOLL: You'll not do it on one breath, though. Nobody could.
M2-035 CORIN: How do you do it, then?
M2-036 MOLL: With a mask. Fetch me three breath-pods off the kelp. The ones that glow.
(M2-019 ELIN "I'll wait here. I'm not getting in that." now comes here, before the first dive; words unchanged)
(Moll fits the mask)
M2-037 MOLL: Hold still. It pinches.
M2-038 CORIN: It smells like fish.
M2-039 MOLL: When the pods go dim, find air. It's not magic.
M2-040 ELIN: You look ridiculous. Don't take it off.
(hints: the first after 60 seconds without progress, the second after 120)
Room 1, the Sluice
LA-038 THE LANTERN: The water does the lifting here. You only turn the wheel.
LA-039 THE LANTERN: Ride the raft up. Fill the bucket. Then let the water drop.
Room 2, the Currents
LA-040 THE LANTERN: Swimming harder won't help. I've watched people try.
LA-041 THE LANTERN: Shut the one that pushes back. Open the one that pushes on.
Room 3, the Small Bells
LA-042 THE LANTERN: It won't answer to being hit on the head. Few do.
LA-043 THE LANTERN: Wait till the mouth lifts, then strike underneath. Shortest pipe first.
The last lock
LA-044 THE LANTERN: Water, current, bell. You've met them all.
LA-045 THE LANTERN: Raise the water. Open the shutter. When the bell tips, strike underneath.

=== ADDED 26 DEC 2026: HOME AGAIN, THE GOODBYE, THE JOURNEY TALKS ===
Order: Hollis alone (P088, P089, P073–P077) → shrine → home, sunset (M1-085–105) → next morning, goodbye (P065–P072, M1-106–108).

[HOLLIS, THE LETTER]
P088 HOLLIS: Your mum sent this down for you.
P089 HOLLIS: She knows whose it is. Put it on.

[CHANGED ON THE ROAD]
M1-022 CORIN: After all that running? I'm starving.
M1-023 ELIN: Are you? ...I'm fine.

[HOME, AND THE GOODBYE]
M1-085 CORIN: I've got to go home first. I can't just not turn up.
M1-086 ELIN: Is it far?
M1-087 CORIN: Just over the bridge.
M1-088 PIP: He's back! Corin's back!
M1-089 HOLLIS: Did she get it?
M1-090 CORIN: She got it. And I got this.
M1-091 HOLLIS: That's never come off its hook. Not in my lifetime.
M1-092 CORIN: Seren made five promises. He never got to keep them. Maud says it has to be me.
M1-093 NELL: Where?
M1-094 CORIN: Saltmarsh first. Then the quarries, the forest and the mountain.
M1-095 WILF: That's not a delivery. That's the whole Reach.
M1-096 GARRICK: And that shuts that thing, does it?
M1-097 CORIN: I don't know. Maud's got a guess. She wouldn't tell me what.
M1-098 PIP: Who's she?
M1-099 ELIN: Elin. I'm going with him.
M1-100 CORIN: I didn't ask her to.
M1-101 ELSIE: Have you eaten, love?
M1-102 ELIN: I'm fine. Thank you.
M1-103 ELSIE: How long will you be gone?
M1-104 CORIN: I don't know, Mum.
M1-105 ELSIE: Then give me that bag. That strap won't last the week.
M1-106 CORIN: You mended it. ...It's still Dad's, though.
M1-107 HOLLIS: All I gave you was a letter.
M1-108 CORIN: Next time, send Wilf.

[EVERYBODY HEARS THE LANTERN — end of Mission 2, before M2-033]
LA-046 THE LANTERN: Well done, both of you.
M2-041 ELIN: ...Corin. Your lantern just said well done.
M2-042 CORIN: You heard that?
M2-043 MOLL: I heard it. I'd as soon not have.
LA-047 THE LANTERN: Ah. That's new. Good evening.
M2-044 ELIN: How long has it been talking?
M2-045 CORIN: Since the shrine.
M2-046 ELIN: You said it was the wind.
M2-047 CORIN: It was a bit windy.
LA-048 THE LANTERN: It was not.
M2-048 ELIN: Why can we hear you now?
LA-049 THE LANTERN: One promise kept. There's a little more of me to go round.

[PEOPLE MEET THE LANTERN — once each, after the bell]
LA-101 THE LANTERN: You must be Pip.
LA-102 PIP: It talks!
LA-103 CORIN: It does.
LA-104 PIP: Does it know any monsters?
LA-105 THE LANTERN: Only socially.
LA-106 THE LANTERN: Good evening, Mrs Vale.
LA-107 ELSIE: ...Is he wearing his scarf?
LA-108 THE LANTERN: He is.
LA-109 ELSIE: Then we'll get on.
LA-110 HOLLIS: In all the stories, it never said a word.
LA-111 THE LANTERN: Nobody asked.
LA-112 WILF: I'm not talking to a lamp.
LA-113 THE LANTERN: Very wise.
LA-114 WILF: ...Evening.
LA-115 GARRICK: Does it give orders?
LA-116 THE LANTERN: Suggestions.
LA-117 CORIN: Orders.
LA-118 NELL: How much for the lantern?
LA-119 THE LANTERN: I beg your pardon?
LA-120 CORIN: Not for sale.
LA-121 MAUD: You can talk.
LA-122 THE LANTERN: For some time now.
LA-123 MAUD: Thirty years I've dusted you.
LA-124 THE LANTERN: With the wrong cloth.
LA-125 MAUD: And everything I said to you at night?
LA-126 THE LANTERN: Safe with me.

[JOURNEY TALKS — in this order, each heard once; TK-054 and TK-056 no longer exist]

TK-001 ELIN: So you just hang it on your belt? Seren's lantern?
TK-002 CORIN: Where else would I put it?
TK-003 ELIN: I don't know. A cushion.
TK-004 THE LANTERN: I'd have liked a cushion.

TK-005 CORIN: Do you always sit on fences?
TK-006 ELIN: Only the good ones.
TK-007 CORIN: What makes a good fence?
TK-008 ELIN: You can see who's coming.
TK-009 THE LANTERN: That was a good fence.
TK-010 CORIN: Not you as well.
TK-011 ELIN: Not me as well what?

TK-012 ELIN: What was he like? Your dad.
TK-013 CORIN: Don't know. I was a baby. He went out on a delivery and he didn't come back.
TK-014 ELIN: And the strap?
TK-015 CORIN: It came back like that. Mum won't say how. I stopped asking.
TK-016 ELIN: You could ask again.
TK-017 CORIN: I could. Then I'd know.

TK-027 THE LANTERN: What does bread taste of?
TK-028 CORIN: Bread.
TK-029 THE LANTERN: Helpful.
TK-030 CORIN: Sort of warm. A bit salty. Nell always burns the bottoms.
TK-031 THE LANTERN: I'd forgotten burnt bottoms.
TK-032 ELIN: Are you describing bread to your lantern?

TK-120 ELIN: I always saw them, you know. The old things, when your lantern showed you. I just never heard it talk.
TK-121 THE LANTERN: Light goes where it likes. It falls on whoever's standing near.
TK-122 ELIN: And the talking?
TK-123 THE LANTERN: That only reached him. Until the bell.
TK-124 CORIN: I thought I was going mad.
TK-125 THE LANTERN: You took it very well.

TK-022 ELIN: When it gets dark, look for three stars in a row. I've named them.
TK-023 CORIN: They've already got names.
TK-024 ELIN: Not good ones. That's Gerald, Big Gerald, and the one that follows them about.
TK-025 CORIN: What's that one called?
TK-026 ELIN: Corin.

TK-033 CORIN: Does anyone know you're out here?
TK-034 ELIN: My dad's away. He said he'd be home by summer.
TK-035 CORIN: Which summer?
TK-036 ELIN: He's not very good with dates.
TK-037 CORIN: You could leave him a note.
TK-038 ELIN: I used to wait by the door. Then one day I went for a walk instead.
TK-039 THE LANTERN: Keep walking, lad.

TK-126 ELIN: What do I call you?
TK-127 THE LANTERN: What do people usually call a lantern?
TK-128 ELIN: Lantern.
TK-129 THE LANTERN: There we are, then.
TK-130 ELIN: I might call you Gerald.
TK-131 THE LANTERN: You've two of those already.

TK-040 ELIN: Does anyone pay you for this?
TK-041 CORIN: For saving the Reach?
TK-042 ELIN: For carrying things.
TK-043 CORIN: Two shards a parcel. Three if it's alive.
TK-044 ELIN: What was alive?
TK-045 CORIN: A goose. I should have asked for ten.

TK-046 CORIN: You said Morvane was Seren's student. What was he like, before?
TK-047 THE LANTERN: Funny, if you'd believe it. He did voices.
TK-048 CORIN: Morvane did voices?
TK-049 THE LANTERN: He'd do the whole council, one after another. Seren had to leave the room once.
TK-050 CORIN: So what happened?
TK-051 THE LANTERN: One day he stopped doing the voices.

TK-132 ELIN: Does it hurt when he runs? You bang on his leg the whole way.
TK-133 THE LANTERN: Nobody's ever asked me that.
TK-134 CORIN: I ask you things.
TK-135 THE LANTERN: You ask me where things are.

TK-052 ELIN: I keep humming that bell. I don't think I've got it right.
TK-053 THE LANTERN: You've got it right.
TK-055 ELIN: How would you know?
TK-057 THE LANTERN: I was there the last time it rang.

TK-155 THE LANTERN: Have you ever lost a sheep?
TK-156 ELIN: One. He came back by himself three days later. He was very smug about it.
TK-157 THE LANTERN: They are.
TK-158 ELIN: I'd left the gate open. Just in case.

TK-058 CORIN: That last one waited before it went for me. Did you see?
TK-059 ELIN: Maybe it was tired.
TK-060 CORIN: Monsters don't get tired.
TK-061 THE LANTERN: Everything gets tired.
TK-062 CORIN: What are they, really?
TK-063 THE LANTERN: Ask me by a fire some time. When you're sitting down.

TK-064 ELIN: Your sister asked me if I was a princess.
TK-065 CORIN: What did you say?
TK-066 ELIN: I said no. She looked relieved.
TK-067 CORIN: She doesn't trust them. She thinks they never carry anything.

TK-136 THE LANTERN: Who taught you about fences?
TK-137 ELIN: My dad. He said pick one where you can see who's coming.
TK-138 THE LANTERN: Did he.
TK-139 CORIN: You've gone quiet again.
TK-140 THE LANTERN: Have I?

TK-068 ELIN: Are you scared?
TK-069 CORIN: Of the big ones? A bit.
TK-070 ELIN: Of any of it.
TK-071 CORIN: I'm scared of somebody knocking on Mum's door with his hat in his hands. She's done that once.
TK-072 ELIN: Then go home after.
TK-073 CORIN: I will. I said I would.
TK-074 THE LANTERN: So did he.
TK-075 CORIN: Who did?
TK-076 THE LANTERN: Mind the roots.

TK-151 CORIN: Where's the worst place anyone's ever hung you?
TK-152 THE LANTERN: A privy. Four days.
TK-153 ELIN: Who hangs a holy lantern in a privy?
TK-154 THE LANTERN: Somebody who needed to see.

TK-077 CORIN: When you pull me up in the air like that, what are you holding on to?
TK-078 THE LANTERN: I try not to think about it.
TK-079 CORIN: That's not funny.
TK-080 THE LANTERN: No.

TK-081 ELIN: My brother could whistle through his nose.
TK-082 CORIN: Could he do a tune?
TK-083 ELIN: One. Badly. Every single morning.
TK-084 CORIN: Where's he now?
TK-085 ELIN: Grown up, I expect.
TK-086 CORIN: You expect?
TK-087 ELIN: It's been a while.

TK-159 ELIN: What do you miss?
TK-160 THE LANTERN: Knees.
TK-161 CORIN: You had knees?
TK-162 THE LANTERN: Mind the step.

TK-088 ELIN: Have you really never broken one? A promise?
TK-089 CORIN: I told Pip I'd get her a goat.
TK-090 ELIN: And did you?
TK-091 CORIN: I'm still looking. It's not broken if you're still looking.
TK-092 THE LANTERN: No. I suppose it isn't.

TK-093 CORIN: How long have you known Maud?
TK-094 THE LANTERN: Thirty years. She uses the wrong cloth.
TK-095 CORIN: Is she always like that?
TK-096 THE LANTERN: She talks to me at night, when she thinks I'm just a lamp.
TK-097 CORIN: What does she say?
TK-098 THE LANTERN: That's hers.

TK-099 CORIN: How does a promise hold a person in place?
TK-100 THE LANTERN: Promise somebody something. You'll feel it pull until it's done.
TK-101 CORIN: I thought that was just guilt.
TK-102 THE LANTERN: Same rope.
TK-103 CORIN: And if it never gets done?
TK-104 THE LANTERN: Then somebody's left standing there, holding the other end.

TK-141 ELIN: Does he snore?
TK-142 THE LANTERN: Like a gate.
TK-143 CORIN: I'm right here.
TK-144 THE LANTERN: So is the gate, usually.

TK-145 ELIN: Did Seren have a family?
TK-146 THE LANTERN: He did.
TK-147 ELIN: Did they know he wasn't coming back?
TK-148 THE LANTERN: No. He never sent word. Of everything he did, that was the worst.
TK-149 ELIN: I would have wanted to know.
TK-150 THE LANTERN: Yes. I expect they did.

TK-105 CORIN: If you could do anything, what would you be?
TK-106 ELIN: A cook.
TK-107 CORIN: You don't eat.
TK-108 ELIN: That's why I'd be good at it. Nothing would go missing.

TK-109 CORIN: You flicker when she walks next to me.
TK-110 THE LANTERN: It's a draught.
TK-111 CORIN: There isn't a draught.
TK-112 THE LANTERN: Then I'm old.
TK-113 ELIN: I can hear you both, you know.
TK-114 THE LANTERN: I know you can.

TK-018 CORIN: Do you sleep?
TK-019 THE LANTERN: I go out. It's not the same.
TK-020 CORIN: Does it hurt?
TK-021 THE LANTERN: Only when people blow on me.

TK-115 ELIN: When this is over, I want...
TK-116 CORIN: What?
TK-117 ELIN: Nothing. There was a bird.
TK-118 CORIN: I didn't see a bird.
TK-119 ELIN: It was very quick.

=== ADDED 27 DEC 2026 (evening): HOW CORIN AND ELIN MEET, SECOND VERSION ===
Replaces M1-001 to M1-012 (the recordings are kept). Tim is trying it out: he may want another version. Text only so far.
M1-111 ELIN: Forty-two.
M1-112 CORIN: Forty-two what?
M1-113 ELIN: Planks. You said forty-one. You were counting out loud.
M1-114 CORIN: I built it. I know how many there are.
M1-115 ELIN: You stepped over one. The one that creaks.
M1-116 CORIN: ...It doesn't creak. (far off, it creaks)
M1-117 ELIN: It does a bit.
M1-118 ELIN: Nobody's come over that water since the sky broke. Where are you off to?
[CHOICE] a) "The shrine. I've got a letter."  b) "Were you waiting for somebody?"  c) "Do you always count people's planks?"
M1-119a ELIN: The shrine's that way. I know you know. I just like pointing.
M1-119b ELIN: Not you. But you'll do.
M1-119c ELIN: There's not much else on, out here.
M1-120 ELIN: Elin.
M1-121 CORIN: Corin.
M1-122 ELIN: It says Vale on your strap.
M1-123 CORIN: That's my dad's name. It's his bag.
M1-124 ELIN: Then it knows the road better than you do. Come on.
=== 1 JAN 2027: HOW CORIN AND ELIN MEET, FOURTH VERSION (Tim's words) ===
Replaces M1-111 to M1-119c and the letter in the wind (M1-160 to M1-170). She sits on the fence, he walks up. No reply buttons. M1-120 to M1-124 follow as before.
M1-171 ELIN: You came over the bridge.
M1-172 CORIN: It's open. We've only just finished it.
M1-173 ELIN: I heard you. You were talking to somebody.
M1-174 CORIN: Myself. I was practising.
M1-175 ELIN: Go on, then. Let's hear it.
M1-176 CORIN: "Good morning. I've got a letter for the shrine." ...It sounded better on the bridge.
M1-177 ELIN: It was good. You forgot to say who it's from.
M1-178 CORIN: ...That's a good point.
M1-179 ELIN: First one?
M1-180 CORIN: First proper one. My hands are sweating.
M1-181 ELIN: It's a long way to go on your own. I've been meaning to get there for ages. I'll come with you.
M1-182 CORIN: You don't even know me.
M1-183 ELIN: You practise being polite to people on bridges. I think I'll be all right.

(The words of the story cottages and of Noon stand in `index.html`, in `HM` and `NL`; text only.)


## Added 27 Dec 2026, evening (text only): visions and the Burning Road
M1-130 CORIN: What you showed us. The field. The two of them. Was that real?
LA-211 THE LANTERN: All of it. That was Seren, the Wayfarer. The one in black had been his pupil.
LA-212 THE LANTERN: The sky came open, and Seren shut it with the only thing he had left. Five promises he hadn't kept yet.
LA-213 THE LANTERN: They've been holding it shut ever since. Not very well, lately.
M1-131 CORIN: There's more, though. There has to be. I want to know what happened to him.
M1-132 ELIN: So do I. ...I don't know why. I just do.
LA-214 THE LANTERN: Then carry me where he's been. Places remember. I only hold up the light.
LA-220 THE LANTERN: Here. He stood just here. Hold me up.
M2-050 CORIN: Elin. Look at your hands.
M2-051 ELIN: I can see the floor through them. Corin, can they see us?
LA-221 THE LANTERN: No. They were here. You weren't.
M2-052 CORIN: I don't think so. I think we're the ghosts.
LA-222 THE LANTERN: The night the bell fell. Stand close. It's loud.
LA-223 THE LANTERN: One more. This one found a way in. Go and look, you can't get wet.
LA-226 THE LANTERN: This ground remembers him too. Shall I?
M3-050 CORIN: Show us.
LA-227 THE LANTERN: He meant it. That was always the trouble with him.
M3-052 CORIN: Every time we see him, he's giving somebody his word.
LA-228 THE LANTERN: Hold me up. I'd rather not. But you should see it.
LA-229 THE LANTERN: You kept one for him. So here's something he never told anybody. Hold me up.
LA-230 THE LANTERN: This one's harder. Stay near each other.
M3-060 CORIN: That boy. That was him. That was the man in black.
M3-061 ELIN: He was cold and he was hungry, and somebody stopped for him. How do you get from that to the other thing?
LA-231 THE LANTERN: Slowly. Then all at once. There's more of him yet.
M3-062 CORIN: Three new graves. That's who he promised to bring back.
M3-063 ELIN: And Seren just let him walk off.
LA-232 THE LANTERN: He thought there'd be time.
M3-040 ELIN: It's throwing rocks. Is it throwing them at us?
M3-041 CORIN: It's aiming where we're going. Keep turning!
M3-042 ELIN: Jump it! Don't go round!
M3-043 CORIN: There's fire in that crack. Wait for it. Then go.
M3-044 ELIN: You're on fire. Corin. You're on FIRE.
M3-045 CORIN: Rolling rocks! Up the road!
M3-046 ELIN: Corin... that's behind us.
M3-047 CORIN: Run. Don't look at it. Run!
LA-310 THE LANTERN: Faster would be good.
M3-049 ELIN: We're alive. ...Your sleeve's still smoking.
M3-053 CORIN: Leave it. It's keeping me warm.

## Meeting Hilde (27 Dec 2026, text only; M3-004 comes after M3-078, M3-081 replaces M3-005)
M3-070 CORIN: How the hell did you get up here?
M3-071 HILDE: Walked.
M3-072 CORIN: Walked? Up THAT? With the boulders? And the fire? And the lava that runs AFTER you?
M3-073 HILDE: ...You came up the road?
M3-074 CORIN: There's something that isn't the road?
M3-075 HILDE: There's steps. Round the back. There's a handrail.
M3-076 CORIN: And you! You were right behind me. There's not a mark on you!
M3-077 ELIN: I went round them.
M3-078 CORIN: You went ROUND them.
M3-079 CORIN: No. Sorry. Go back. A HANDRAIL?
M3-080 HILDE: Are you finished?
M3-081 CORIN: ...Yes. Sorry. What happened?


=== ADDED 1 JAN 2027 (122828): HIS DAD'S STORY, THE ORDINARY DAY, THE IRON SWORD ===
Built now: P020-P036 (boatyard, kite, traveller, sparring). New lines, not from Tim's script; words in tools/extra_lines.json.
OP-001-022: Corin at seven and his dad. PD-001-012: Ivo on the roof of the moot hall. PD-020-022: Garrick during the lesson. PD-030-041: home, and Pip asks for the lake. GS-001-007: Garrick's iron sword. GS-010-014: Ivo's empty map.
TK-013 changed: "He did voices. I was nine. He went out on a delivery and he didn't come back." (was: a baby)
