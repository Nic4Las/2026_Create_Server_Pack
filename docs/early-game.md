# Early game concept: Age 1 on floating islands

Status: built, not yet playtested. "Today" and "now" in the tables below mean the quest path before
this change. It changes Age 1 of the full quest path for the Sky Islands world. The general design is in
[shared-ages.md](shared-ages.md).

## Summary

- **Start with a meet-up:** the whole group gathers at the first campfire, and everyone gets a
  glider there. Keep a cheap recipe for spares, and
  let the glide distance grow with server progress.
- **Make the first balloon trip the highlight of Age 1.** It is one quest today. It becomes four.
- **Add item rewards.** Today none of the 476 quests gives an item, only points.
- **Change the quests that assume an ocean or solid ground.** Some are hard to do on islands.

## What is wrong today

| Finding | Why it matters |
|---|---|
| No quest gives an item | Finishing a quest never helps with the next one |
| Rewards are claimed once per team, and the whole server is one team | A glider reward would go to the one player who clicks first |
| Belts, funnels and the spout need dried kelp | Kelp was in only 2% of the chunks checked. Five quests depend on it |
| "Ruins on the doorstep" needs ruins, a camp, a portal and a mineshaft | 1.8 km² held 3 ruins, 1 camp, 1 normal portal and 2 mineshafts, and structures are rarer now |
| "Torch trail" asks for a 100-block walk | It teaches nothing about islands, and pays as much as a Mechanical Press |
| Age 2 opens at 200 of 880 core points | Players can reach it without ever leaving the first island by air |

What already works: in the world checked, coal, copper, iron and zinc were common. Sheep were the
most common farm animal, and cows were scarce (about 15). The balloon needs no brass.

The numbers come from the last test world, before structures were made 2x rarer.

## How to use the glider

This assumes the Paraglider mod. Scores are 1 (poor) to 5 (best) and are a judgement, not a
measurement.

| Option | Fun at once | Feels earned | Together | Fair to late joiners | Stops bridge spam | Pacing | Total |
|---|---|---|---|---|---|---|---|
| A. Everyone starts with one | 5 | 1 | 1 | 5 | 5 | 2 | 19 |
| **B. Reward for the first shared campfire, plus a cheap recipe** | 5 | 3 | 4 | 5 | 5 | 4 | **26** |
| C. Cheap recipe only | 3 | 4 | 1 | 4 | 3 | 3 | 18 |
| D. Group hand-in (wool and sticks), then everyone gets one | 3 | 5 | 5 | 5 | 3 | 4 | 25 |
| E. Needs a Mechanical Press first | 1 | 5 | 3 | 2 | 1 | 4 | 16 |

- **A** is the simplest, but the first reward of the game has no moment.
- **B** arrives within minutes, before anyone starts a bridge, and the whole server gets it at once.
- **C** leaves beginners behind if they miss the recipe. The default recipe also needs 3 leather
  each, and cows are scarce.
- **D** is the best group moment, but it comes later. Bridges may already be standing.
- **E** comes too late: players would have bridged to the next island by then.

**Decided: B, with a meet-up.** Everyone online has to stand at the campfire together. That adds
much of D's group moment without the wait.

### The campfire meet-up

The quest has two steps: craft a campfire, then gather around it.

- Everyone online in the Overworld must be within 12 blocks of the same lit campfire for 5 seconds.
- The screen shows the count, for example "3 of 5 at the fire".
- Offline players never block it. Players who have not moved for 2 minutes are not counted.
- It works alone too: one player online needs one player at the fire.
- Anyone who joins later can claim their glider from the finished quest.

Detecting this needs a script. Everyone starts near the same spawn point, so the meet-up should
take minutes. If spawn turns out to spread players over several islands, the spawn radius has to
be made smaller.

### Glider rules

| Rule | Proposal | Reason |
|---|---|---|
| Recipe | 3 wool and 5 sticks instead of leather | Sheep are common. Leather stays free for the Age 2 shipment |
| Starting stamina | 600 instead of 1000 | About 10 s of gliding: roughly 55 blocks forward, 10 down |
| Growth | +200 for everyone at the first balloon, Age 2 and Age 3 | The whole server feels each step |
| Other stamina sources | Off at first | Otherwise one dungeon player gets far ahead |
| Going up | Lit campfires and fires lift you about 10 blocks | A campfire on the edge is a launch pad |
| Upward boost for hunger | Later, if playtests need it | It needs a custom script and weakens the balloon |

In the last test world the nearest neighbour island was 3 to 114 blocks away, about half of them
under 30. So the glider opens the close islands, a campfire the middle ones, and the far ones wait
for the balloon. The distances are calculated from the mod's code and need a test flight.

A glider only goes down without a fire. It does not break the rule that real personal flight comes
late.

## The first session

Times are targets for a group of 3-5 players, to be checked in a playtest.

| Time | Beat | What players do together |
|---|---|---|
| 0-10 min | **Home fire** | Wood, tools, one campfire. Everyone meets there and claims a glider |
| 10-25 min | **First leap** | Glide to the next island. Learn the campfire launch pad |
| 25-60 min | **Pick a job** | Wheat and colony, andesite and press, first spells, or scouting |
| 60-120 min | **Balloon build** | One farms wool, one makes the burner, one builds the deck |
| about 2 h | **Maiden voyage** | Fly to an island the gliders cannot reach |
| 2-3 h | **Red Horizon** | Hand in the shipment. Age 2 and the Nether open, with or without a balloon |

## New quests

| # | Quest | Path | Goal | Points | Reward | Detection |
|---|---|---|---|---|---|---|
| 1 | **Home fire** (was "Mark home") | Settlement | Craft a campfire and gather everyone around it | 20 | Everyone: Paraglider | Script for the gathering |
| 2 | **First leap** (was "Torch trail") | Adventure | Glide 30 blocks | 20 | Everyone: 8 torches | Script |
| 3 | **Launch pad** | Adventure | Rise on the air above a lit campfire | 10 | Everyone: 4 coal | Script |
| 4 | **Island hopper** | Adventure | The server reaches three new places 150+ blocks from spawn | 20 | Everyone: 4 bread | Script |
| 5 | **Sewing circle** | Tech | Have 32 Envelopes (16 wool, 16 sticks) | 10 | Shared: 2 blocks of coal | Works today |
| 6 | **Light the burner** | Tech | Craft a Physics Assembler and a Hot Air Burner | 20 | Shared: 16 Envelopes | Works today |
| 7 | **Head in the Clouds** (existing) | Tech | Fill the envelope with hot air | 20 | Everyone: +200 stamina | Works today |
| 8 | **Maiden voyage** | Adventure | Travel 200 blocks on an airship | 40 | Everyone: 4 golden carrots. Shared: 4 blocks of coal | Script, needs a test with Aeronautics |
| 9 | **Worth a bridge** (optional) | Settlement | Place two Rope Connectors to link two islands | 10 | Shared: 16 rails | Item check only |

Order: 1 → 2 → 3 → 4, and 5 → 6 → 7 → 8. The balloon chain is open from the start, so builders do
not wait for scouts. Quest 9 says the message out loud: fly first, then connect what is worth it.

**Balloon help:** quest 6 should show one small, tested example ship with a full block list. It
is the hardest build of Age 1 and the likeliest place for a group to get stuck.

### Falling into the void

Death stays death, but the items are safe. The pack's grave mod (GraveStone) keeps them in a grave.
On its own it would put the grave at the bottom of the world, out of reach. The script
`kubejs/server_scripts/void_graves.js` moves it to the last solid ground the player stood on.
A patch mod keeps graves on the deck when someone dies on an airship.

## Rules for rewards

1. **Points are for the server, items are for the next step.**
2. **A reward covers a quarter to a half of the next goal.** It never hands over the machine itself.
3. **"Everyone" rewards are small personal things:** glider, food, torches, stamina.
4. **"Shared" rewards are building material,** claimed once for the group chest.
5. **Finding a structure gives points only.** Its chests are the reward.
6. **Optional quests give points only.** Nobody should feel forced to do them.

Points keep the values 10, 20 and 40. Start quests keep 20 as a welcome bonus.

## Check of every Age 1 quest

Effort is an estimate for a beginner: S = up to 10 min, M = 10-30 min, L = more than 30 min.
"E" = everyone can claim it, "S" = shared, one claim.

### Tech

| Quest | Effort | Points now → new | Verdict | Item reward |
|---|---|---|---|---|
| Andesite Alloy | S | 20 → 20 | Fine as the start quest | S: 4 iron ingots |
| Water Wheel | S | 10 → 10 | Fits | S: 4 Andesite Alloy |
| Mechanical Press | M | 20 → 20 | Fits | **S: 12 dried kelp (two belts)** |
| Belt and fan | M | 20 → 20 | Blocked without kelp. Fixed by the reward before it | S: 4 dried kelp |
| Moving contraption | M | 20 → 20 | Fits | S: 1 Super Glue |
| Copper and Spout | M | 20 → 20 | Fits, needs 1 dried kelp | S: 8 copper ingots |
| Mixer and cardboard | M | 20 → 20 | Sugar cane is rare here: name saplings first in the text | S: 8 cardboard |
| Packages | L | 20 → **40** | Underpaid: several machines and a chain line | S: 16 cardboard |
| First balloon | L | 40 → **split, 90 in total** | Too much in one step. See quests 5-8 | See above |
| Portable Engine | M | 10 → **20** | Underpaid: needs a chain of cutting and pressing | S: 1 block of coal |
| Ship controls | M | 20 → 20 | Fits | None |
| Computer and Turtle | M | 20 → 20 | Fits | None |
| Submarine parts | M | 10 → optional | No sea to use it in. Better in Age 4, the sea Age | None |
| Goggles and Wrench | S | 10 → 10 | Fits | None |
| Cogwheels and stress | S | 20 → **10** | Overpaid: two small crafts | None |
| Funnel and Chute | S | 10 → 10 | Fits, needs 1 dried kelp | None |
| Pump and pipes | M | 20 → 20 | Fits | None |
| Windmill | M | 20 → 20 | Fits, and suits the islands | S: 8 white wool |
| Optional: Millstone, Hose Pulley, storage interface, ropes, toolbox, remote control, post basket | S-M | 10 each | Fits. Hose Pulley needs a pool | None |
| Optional: Schematicannon, package shop | M | 20 each | Fits | None |

### Settlement

| Quest | Effort | Points now → new | Verdict | Item reward |
|---|---|---|---|---|
| Mark home → **Home fire** | S | 20 → 20 | Becomes the glider moment | **E: Paraglider** |
| 16 Bread | M | 20 → 20 | Fits, and helps the shipment | S: 8 bone meal |
| Kitchen | M | 20 → 20 | Wild cabbage was in 1 chunk of 3,537. Use a simpler dish or say villages sell the crops | E: 1 Vegetable Soup |
| Supply Camp | S | 20 → **10** | Overpaid: one craft | S: 16 torches |
| Found the Town Hall | S | 20 → 20 | A milestone for the group. Tell players to pick a large island first | S: 32 planks |
| Builder's Hut | M | 20 → 20 | Fits | S: 32 cobblestone |
| Town Hall level 1 | M | 20 → 20 | Fits | S: 8 bread |
| Tavern | M | 20 → 20 | Fits | S: 8 bread |
| 10 citizens | L | 40 → 40 | Fits: the group goal of this path | E: 4 golden carrots |
| Optional: Farm | M | 20 | Fits. The Field costs leather | None |
| Optional: Forester and Fisher | M | 20 | The Fisher needs a lake: ask for the Forester only | None |
| Optional: knife and straw, drawers, citizen request | S | 10 each | Fits | None |

### Adventure

| Quest | Effort | Points now → new | Verdict | Item reward |
|---|---|---|---|---|
| Torch trail → **First leap** | S | 20 → 20 | Replaced, see quest 2 | E: 8 torches |
| Village | M | 20 → 20 | Fits. Change "follow a river" to "look from a high island" | E: 2 emeralds |
| Trade | S | 10 → 10 | Fits | None |
| Nature's Compass | S | 10 → 10 | Fits, and is more useful here than on land | None |
| Tavern | M | 10 → **20** | Underpaid: needs a real trip | None |
| Small landmark | S-M | 10 → 10 | Fits | None |
| Lost Create site | M | 20 → 20 | Fits | None |
| Shipwreck | M | 10 → 10 | Works, but the text says to take a boat along the coast. Rewrite it | None |
| Ruins on the doorstep | L | 40 → **4 × 10** | One rare camp can block all 40 points. Split it into four quests | None |
| Optional: 16 Bones, 16 Rotten Flesh | S | 10 each | Fits | None |

### Magic

| Quest | Effort | Points now → new | Verdict | Item reward |
|---|---|---|---|---|
| Imbuement and 4 Source Gems | M | 20 → 20 | Fits. Archwood is on few islands, so it sends players out | S: 4 lapis lazuli |
| Novice Spell Book | M | 20 → 20 | Fits | None |
| Source Jars | S | 10 → 10 | Fits | None |
| Scribe's Table and Light | M | 20 → 20 | Fits | S: 4 gold nuggets |
| Enchanting Apparatus | M | 20 → 20 | Fits, needs a diamond | S: 2 Source Gems |
| Five essences | L | 20 → **40** | Underpaid: 10,000 source and many items. Water Essence needs kelp | None |
| Source works | L | 40 → 40 | Fits: the group goal of this path | E: 2 Source Berry Rolls |
| Level 30 enchant | L | 20 → **40** | Underpaid: diamonds, obsidian, many books and 30 levels | None |
| Sourceberries | S | 10 → 10 | Fits | None |
| Harvest and Pickup glyphs | S | 20 → **10** | Overpaid once the essences are done | None |
| Optional: Source Relay | M | 20 | Fits | None |

## Opening Age 2

| | Now | Proposal |
|---|---|---|
| Core points in Age 1 | 880 | 1,000 |
| Points needed | 200 (23%) | 240 (24%) |
| Minimum in each of two paths | 30 | 40 |
| Shipment | 32 alloy, 16 bread, 8 leather, 8 Source Gems | The same |

Core points by path: Tech 350, Settlement 190, Adventure 230, Magic 230.

The share stays the same, so this does not slow the server down much. The Maiden voyage is **not**
required for Age 2, because a balloon is expensive. It stays the biggest single reward of Age 1.

**Working together:** points and shipments already count for everyone. The new parts are the shared
reward chest, the three balloon jobs and stamina that grows for all. The meet-up scales
with who is online, so small groups are not blocked.

## Kelp

The 12 dried kelp from the Press quest only cover the first belts. Kelp is needed all game, so it
needs a source that does not run out. Proposal: the same quest also gives 2 fresh kelp to plant in
a pool. Say so in the text: kelp grows in any deep water source.

## Biomes

Terralith replaces Oh The Biomes We've Gone and Biomes O' Plenty. Its biomes and structures appear on
the islands. The kelp, animal and structure numbers above are from before this change and need a new
check.

## Building it

Done: all mods and settings, the void grave script, the quests, rewards and points above, rewards
for every player, and the script that measures quests 1-4 and 8 (`ages_script` tasks in
`kubejs/server_scripts/shared_ages.js`, spec in `tools/quests/README.md`). The measuring was tested
on a server without real players.

Different from the plan:

- The stamina reward is a Stamina Vessel that each player uses. It adds 200. Age 2 and Age 3 give one too.
- The Kitchen quest asks for a Bone Broth (a bone and a mushroom).
- The Submarine quest stays in Age 1, but is optional.

Still open:

1. Design and test the example balloon for "Light the burner". The quest only has general advice.
2. Test in the game: gliding, the campfire launch pad, gliding from and onto an airship, the Maiden
   voyage with a real balloon, and claiming a reward with two players.
3. Playtest the first two hours with the group, then tune stamina, points and times.

Age 2 gets the same check once Age 1 has been playtested.
