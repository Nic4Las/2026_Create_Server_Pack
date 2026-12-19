# Applying the second-pass reviews to the spec (2026-12-18)

Read `BRIEF.md` in this folder first (context, file locations). Its "do not edit the spec" rule
is lifted for you as follows.

## What you may edit

- Exactly one file: `WT\tools\quests\spec\quests\<your path>.json`.
- Nothing else. Not `ages.json`, not `structure_tags.json`, not `ids.json`, not `build.py`, no
  generated file, no KubeJS script. Three other agents edit the other path files at the same time.
- Changes you need in other files (a lock, a donation, a structure group, a recipe, a loot change)
  go into your final answer as an exact list. The lead applies them.

## Inputs, in order of weight

1. `WT\docs\research\pass2\<your path>.md`: the review of your path. Apply every "Must fix" and
   every "Should fix". Add its new quest proposals, core and optional.
2. `WT\docs\research\pass2\ideas-astra.md`: ideas of a second model. From the section of your
   path, the cross-path section and the ranked top 20, take the ideas that are memorable and that the
   game can prove (about 6 to 10 for your path, fewer if they do not hold up). Verify every id and
   recipe yourself in `WT\docs\registry\` and the jars: that report was not checked against recipes.
   Skip an idea that duplicates a quest from input 1.
3. `WT\docs\research\pass2\deadlocks.md` if it exists when you start (it may still be in work).

## Decisions already taken by the lead (do not reopen)

- The structure groups of `adventure.md` section 5.1 are already in `structure_tags.json`
  (`outposts`, `illager_camps`, `illager_bases`, `piglin_holds`, `monuments`, `tome_towers`,
  `nether_builds`, `wonders`, `idas_great` and the extended old groups). Use them.
- Tech: the Age 10 levitite hand-in becomes `create_dragons_plus:levitite_fragile_fluid_tank` (lead
  edits `ages.json`); a KubeJS recipe for the blaze upgrade smithing template will be added, so
  `tech.blaze_enchanter` and `tech.blaze_forger` stay, with the how-to naming both routes;
  `tech.rail_line` moves to Age 5; more than 11 tech quests in Age 1 are fine when the extra ones
  are optional or short.
- Adventure: Apotheosis side quests (gems, sockets, reforging, spawners) belong to `adventure`.
  Do not write quests that send players to `create_structures_arise:towerofochrum`,
  `crimsite_tower` or `obsidiantemple` for loot. Quests must also make sense in a Sky Archipelago
  world where possible: do not write "swim down" or "dig down" as the only way in a how-to when the
  review says the place may sit on an island.
- Magic: the Apotheosis Eterna cap per world tier will be removed by a datapack override, so the
  enchanting quests follow the review's fixed line (`eighty` moves to Age 8 optional, `two_dials`
  new in Age 7). `magic.permanence` is deleted. The flight affixes and loot warp scrolls will be
  removed by the lead. The Glyph of Exchange will be locked until Age 6: no quest before Age 6 may
  need it. 9 to 11 magic quests in Ages 1-8 are fine.
- Settlement: recipes for the Ancient Tome and Gilded Blackstone will be added as the review
  proposes. Raids, colony ranks and charter costs stay as they are.
- Rewards: quests keep paying Age Points only. Do not add item rewards.
- The lead retunes the Age point goals afterwards. Do not worry about the "share" warnings.

## Rules for the edit

- Follow `WT\tools\quests\README.md` (format) and "Rules for quest authors" in `WT\docs\quest-path.md`.
- Never rename a quest `key`. A deleted quest is simply removed. New keys: `<path>.<name>`.
- Players may have started quests: do not reorder or insert tasks in an existing quest. Append
  new tasks at the end; replacing the content of a task in place is fine.
- Points: 10, 20 or 40 (`size: "big"`). Combat is never required: fights are `optional: true`.
- A quest of Age N may need only what is free in Age N (locks in `ages.json`, Nether from Age 2,
  End from Age 8, personal flight and teleport from Age 9). Check recipes of new quest items in
  the jars: every ingredient, the machine and its heat level.
- Keep the book readable: each quest names at most 2 `deps`, and `deps` should be quests of the
  same Age or the Age before where possible. Chains of 2 to 5 quests per Age, plus a few quests
  without deps as entry points. Do not add a dependency just to order things.
- Texts: goal and a concrete how-to a beginner can follow; short, plain sentences; one line each.
- Validate with `python -I tools/quests/build.py --check` in WT (never without `--check`). Other
  agents edit their files at the same time: if the check fails in another path's file or on a
  half-written file, wait a little and run it again; fix every error and warning that names your
  path. Finish only when the check shows no error for your path.
- Do not commit. Do not start Minecraft. Do not start subagents.

## Final answer (at most 350 words)

Counts (fixed, deleted, added: core/optional per Age), which Astra ideas you took, anything you
did not apply and why, and the exact list of changes you need in shared files.
