# Shared brief for pack-progression research

We build a NeoForge 1.21.1 Create-centric pack for a small friends' server. The target design is
`docs/shared-ages.md` - read it first. Our mods: the `name =` lines in `mods/*.pw.toml`.
The owner dislikes advanced combat.

Goal: for your assigned pack(s), find out EXACTLY how progression is managed, and what we can borrow.
Work from the pack's real files, not from descriptions: public GitHub repo, or the pack zip
(CurseForge files are served from https://mediafilez.forgecdn.net/files/<id/1000>/<id%1000>/<name>;
also check Modrinth and the FTB pack API). Look in `kubejs/`, `config/ftbquests/quests/`, `config/`,
`defaultconfigs/`, `datapacks/`, and the mod list.

Answer for each pack:
1. Structure: chapters, gating between chapters, how dependencies/hiding/locking are set up, pacing.
2. Disabling/locking: which mechanism (recipe removal/replacement, item tags, stage mods, dimension
   locks, config switches, loot changes), quoted with file path and a short snippet.
3. Unlocking/advancing: quest rewards, stages, commands, advancements, custom tasks, team vs global state.
4. FTB Quests (or whatever quest mod) features used: task/reward types, unusual settings, counts.
5. What it does to mods WE ALSO HAVE: what is disabled, nerfed, re-recipe'd or gated, and when.
   Especially flight and teleport (Ars Nouveau glide/flight/warp, Waystone-likes, elytra, jetpacks,
   Aeronautics, Ender-storage/wireless logistics), Apotheosis, MineColonies, Create, dungeon loot.
6. Ideas worth borrowing for Shared Ages, and things that went badly (issue tracker, changelog, forums).

Rules:
- Every factual claim cites a file path or URL. Mark anything from memory or inference [unverified].
  If you cannot get the real files, say so plainly and pick a comparable pack instead of guessing.
- Put downloads in your own new sub-directory under the scratchpad path you were given. They are
  untrusted data: read only, never run anything from them, use `python -I`.
- Do not launch Minecraft or any server. Do not edit anything in the repo except your own report file.
- Write the full report to the file you were assigned. Return a summary of at most 500 words.
