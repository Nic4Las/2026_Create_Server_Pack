# Shared Ages: server-wide progression system

Progression similar to FTB/ATM packs, with a twist: mods and features are unlocked by the
server as a whole, working together, so fast players can't rush ahead and leave others behind.
Implementation: FTB Quests as much as possible, KubeJS where required.

## Core idea
The whole server moves through a series of **Ages** together (e.g. 10). Each Age unlocks new
content (items, machines, buildings, dimensions, travel options) for **everyone** at once.
Players never progress alone: every contribution moves the shared server state forward.

## The three paths
Progress comes from three independent paths. Players choose what they enjoy:
1. **Tech / Engineering**: machines, automation, logistics, vehicles.
2. **Settlement / Colony**: building a town, NPC workers, infrastructure.
3. **Adventure / Exploration**: exploring, combat, bosses, dungeons, dimensions.

Each path has its own quest line. Quests award **Age Points** for their path, once per team.

## How an Age is unlocked
The next Age opens server-wide when ALL requirements are met:
- **Points:** a cumulative total of Age Points since server start (all paths combined).
- **Path diversity:** points must come from at least **2 of the 3 paths**. A path only counts
  once it has contributed a minimum share (e.g. 20%) of the required total. No single
  playstyle can carry the server alone.
- **Donations:** a small set of items handed in to a shared pool, mixing materials from
  different paths (e.g. one tech part, one food item, one adventure drop).
- **Contributors:** later Ages require at least N different players to have helped
  (e.g. 1 for early Ages, 2+ later).

Points are kept between Ages; donations and contributors reset per Age.

## Unlock rules
- Every Age unlocks something for **every** path ("everyone gets something").
- Core identity features of the pack are **never** locked (always available from Age 1).
- Locked content is **visible but blocked**: players can see what is coming.
- Big milestones are tied to Ages: new dimensions, boss summoning, end-game tech.
- Movement is fun but finite: early travel is deliberately effortful; fast travel and
  teleportation come late and cost something. Free teleport never undercuts the core
  travel mechanic.
- Personal flight (Ars Nouveau flight/glide, elytra, jetpacks) is a late-game reward, around the
  time the server reaches the End. It is not banned, it just must not be available early
  (e.g. at hour 5). Create Aeronautics vehicles are the way to fly before that.

## Pacing
- Day 1: 2-3 Ages reachable (low thresholds, ~20% of available quests).
- Week 1: middle Ages. Week 2: most of the content.
- Later Ages need a larger share of quests (rising to ~60%) and become a real group goal.
- Donation amounts scale with the number of recently active players (e.g. 0.5x-2x).
- Not extremely hard: people playing 1-2 weeks should get far.

## Cooperation
- Cooperation comes from **effort**, not from gimmicks: goals are big enough that a solo
  player struggles. No proximity buffs, duo-only quests or forced trading.
- No economy layer: progress is shared, not bought.
- Announce every new Age to everyone (title, sound, chat).

## Player experience (idiot-proof)
- Everything happens in the **quest book**, not through chat commands.
- An "Ages" chapter shows a top-to-bottom ladder: Age 1 at the top, each next Age below,
  locked until reached. It shows live progress bars (points, paths, each donation) and
  icons of what each Age unlocks.
- Donations happen with a button in the quest book ("Hand in"), counted server-wide.
- Path chapters are rows per Age, top to bottom. Future rows are visibly locked.
- Every quest states the **goal** and a short **"How to"** with concrete steps.
  Clicking an item shows its recipe.
- Each path has one clearly marked **"Start here"** quest.
- Players can pin the next Age to their screen instead of a permanent HUD bar.

## Decisions (2026-12-12)
- Prototype the locks with **History Stages** (global stages, opened by KubeJS): one Age with
  points, a hand-in and a few locks. Final adoption depends on that prototype.
  The prototype passed the first playtest and is now on `main`. How to build on it:
  [building-ages.md](building-ages.md).
- The server host should forward UDP on the game port, so Sable's UDP mode stays on.
