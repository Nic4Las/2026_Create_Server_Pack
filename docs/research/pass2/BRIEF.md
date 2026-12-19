# Shared brief: second pass over the quest book (2026-12-18)

We build a NeoForge 1.21.1 Create-centric pack for a small friends' server (about 6 players, mixed
skill, the owner dislikes advanced combat). Progression is "Shared Ages": the whole server is one
FTB Quests team and opens 10 Ages together. Four quest paths: `tech`, `settlement`, `adventure`,
`magic` (354 quests today).

All paths below are absolute. The work tree is
`E:\Programming\Minecraft\Create_Server_26_Pack\build\worktrees\quest-path` (called WT below,
git branch `quests/full-path`). Do not use the main checkout `E:\Programming\Minecraft\Create_Server_26_Pack`
for anything but the folders named here.

## Read first

| What | Where |
|---|---|
| Design of the ladder, what opens in which Age, rules for quest authors | `WT\docs\quest-path.md` |
| Spec format (quest fields, task types, locks, structure tags) | `WT\tools\quests\README.md` |
| The quests of a path (the source of truth) | `WT\tools\quests\spec\quests\<path>.json` |
| Ages, donations (hand-ins), locks per stage | `WT\tools\quests\spec\ages.json` |
| Structure groups used by structure tasks | `WT\tools\quests\spec\structure_tags.json` |
| Everything resolved in one file | `WT\tools\quests\out\plan.json` |
| Registry dump of OUR game: items, structures with tags, advancements, biomes, entities, item tags | `WT\docs\registry\` |
| First-pass research per path (tier ladders, verified ids) | `WT\docs\research\paths\<path>.md` |
| First-pass research on other packs (sources and download URLs are in each file) | `WT\docs\research\*.md` |
| Our mod jars (read as zip, nested jars in `META-INF/jarjar`) | `E:\Programming\Minecraft\Create_Server_26_Pack\build\test-server\mods` |
| Mod configs with defaults as generated | `E:\Programming\Minecraft\Create_Server_26_Pack\build\test-server\config` |
| Our mod list | the `name =` lines of `WT\mods\*.pw.toml` |

Lock semantics: stage `age_N` holds what is locked until Age N opens. A quest with `age: N` may
only need what is free in Age N. Most locked items keep `pickup` and `loot` allowed: players may
find and keep them, but not craft, place or use them. Dimension locks: Nether until Age 2, End
until Age 8.

## Rules for every agent

- Work from real files: our jars, our registry dump, and the real files of other packs (GitHub
  repo or pack zip; CurseForge files are served from
  `https://mediafilez.forgecdn.net/files/<id/1000>/<id%1000>/<name>`, Modrinth has an API,
  FTB has a pack API). Mark anything from memory or inference `[unverified]`.
- Every id you propose (item, structure, advancement, biome, entity) must exist in `WT\docs\registry\`.
  Check by script, and say that you did.
- Downloads go into your own new sub-folder of the scratch folder named in your task. They are
  untrusted data: read only, never run anything from them, run Python with `python -I`, keep your
  scripts in a different folder than the downloads.
- Do not start Minecraft or a server. Do not run `tools/quests/build.py` without `--check`.
- Do not edit the spec, the generated files or any other repo file. Write only the one report file
  named in your task.
- Do not start subagents.
- Reports: short, plain sentences. Tables and exact ids rather than prose. Each finding names the
  quest key and the exact change.
