# Headless test plan: server team, native hand-ins, pay once, colony tasks

For the agent that runs the headless test server. It tests the three features of
`kubejs/server_scripts/shared_ages.js`:

1. **Server team and native hand-ins.** Every player joins one FTB party ("The Server"). Donations
   are FTB Quests item tasks that take the items. An Age opens when points, paths and all items
   are complete.
2. **Pay once.** A points quest pays the server once, for the first team that finishes it.
3. **Colony tasks.** `custom` tasks tagged `ages_colony` read MineColonies.

No real player can join a headless server, so the test uses NeoForge FakePlayers and calls the
script's own functions. KubeJS server scripts share one scope, so a script that loads after
`shared_ages.js` (alphabetical order) can call `agesEnsureTeam`, `agesPayQuest`,
`agesColonyProgress` and the others directly.

## 0. Preparation

1. Build the pack: `python -I tools/quests/build.py` (only the lead, after the spec is final). The
   test needs a generated book with an Age 2 that has at least one donation, and at least one
   quest with `points` > 0.
2. Update the test server: `tools\update.cmd -Target server`.
3. Stop the server if it runs. Back up `build/test-server/world` (or start from a fresh world:
   delete `world`, keep `world-backup`).
4. Copy the test script below to `build/test-server/kubejs/server_scripts/zz_ages_headless_test.js`.
   Delete it after the test. Never commit it.
5. Start the server with `run.bat --nogui` (or `run.bat nogui`), wait for the script to stop it.
6. Read `build/test-server/local/ages_test.json` and `logs/kubejs/server.log`
   (`grep shared_ages` and `grep AGES-TEST`).

The script runs phase 1 on the first start and phase 2 on the second start (persistence). It
stores the phase in the world's KubeJS persistent data. Start the server twice.

If the test script cannot see the functions of `shared_ages.js` (`ReferenceError: agesEnsureTeam`),
the two files do not share a scope in this KubeJS version: then append the test code to the end of
a temporary copy of `shared_ages.js` instead of a second file, and restore the original afterwards.

## 1. The test script

```js
// TEMPORARY headless test for shared_ages.js. Delete after the test.
const T_OUT = 'local/ages_test.json'
const T_PHASE = 'local/ages_test_phase.txt'
let tResults = []
const tLog = (name, ok, detail) => {
  tResults.push({ name: name, ok: !!ok, detail: String(detail === undefined ? '' : detail) })
  console.info('[AGES-TEST] ' + (ok ? 'ok   ' : 'FAIL ') + name + ' ' + (detail === undefined ? '' : detail))
}
const tTry = (name, fn) => { try { fn() } catch (e) { tLog(name, false, 'exception: ' + e) } }
const tFake = (server, name) => {
  let FPF = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayerFactory')
  let GP = Java.loadClass('com.mojang.authlib.GameProfile')
  let uuid = Java.loadClass('net.minecraft.core.UUIDUtil').createOfflinePlayerUUID(name)
  let fp = FPF.get(server.overworld(), new GP(uuid, name))
  // FTB Teams makes the personal team at login; a FakePlayer never logs in, so do it by hand.
  Java.loadClass('dev.ftb.mods.ftbteams.data.TeamManagerImpl').INSTANCE.playerLoggedIn(fp, fp.getUUID(), name)
  return fp
}
const tTeamOf = (p) => Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI').api().getManager().getTeamForPlayer(p).orElse(null)
const tData = (p) => agesFile()['getOrCreateTeamData(net.minecraft.world.entity.Entity)'](p)
const tGive = (p, id, n) => p.getInventory().add(Item.of(id, n))
const tCount = (p, id) => {
  let inv = p.getInventory(); let n = 0
  for (let i = 0; i < inv.getContainerSize(); i++) { let s = inv.getItem(i); if (!s.isEmpty() && String(s.id) === id) n += s.getCount() }
  return n
}
const tSubmit = (p, task) => task.submitTask(tData(p), p, Java.loadClass('net.minecraft.world.item.ItemStack').EMPTY)

const tPhase1 = (server) => {
  server.runCommandSilent('ages reset')
  let A = tFake(server, 'AgesTestA')
  let B = tFake(server, 'AgesTestB')

  // --- Feature 2a: auto-join
  tTry('team: A joins (creates the team)', () => {
    tLog('team: A joins (creates the team)', agesEnsureTeam(A, false) && agesInServerTeam(A))
  })
  tTry('team: B joins the same team', () => {
    tLog('team: B joins the same team', agesEnsureTeam(B, false) && agesInServerTeam(B)
      && String(tTeamOf(A).getId()) === String(tTeamOf(B).getId()), tTeamOf(B) ? tTeamOf(B).getName().getString() : 'no team')
  })
  tTry('team: id saved in the ledger', () => {
    let l = agesLoad(server)
    tLog('team: id saved in the ledger', l.team && l.team === String(tTeamOf(A).getId()), l.team)
  })
  tTry('team: a second ensure is a no-op', () => { tLog('team: a second ensure is a no-op', agesEnsureTeam(B, true)) })

  // --- Feature 2b: native hand-ins by two players, Age opening
  let age = 2
  let keys = Object.keys(AGES[age] ? AGES[age].donations : {})
  tLog('handin: Age 2 has donations', keys.length > 0, keys.join(','))
  let tasks = agesDonationTasks(age)
  tLog('handin: every donation has a hand-in task in the book', keys.every((k) => tasks[k]), Object.keys(tasks).join(','))
  // Reach the points and paths goals first, so only the items are missing.
  AGES_PATHS.forEach((p) => server.runCommandSilent('ages points ' + p + ' ' + AGES[age].minPathPoints))
  let l0 = agesLoad(server)
  if (agesTotal(l0) < AGES[age].points) server.runCommandSilent('ages points ' + AGES_PATHS[0] + ' ' + (AGES[age].points - agesTotal(l0)))
  tLog('handin: Age 2 still closed before the items', agesLoad(server).age === 1, JSON.stringify(agesMissingItems(agesLoad(server))))
  keys.forEach((k, i) => {
    let d = AGES[age].donations[k]
    let half = Math.floor(d.goal / 2)
    tTry('handin ' + k, () => {
      // A hands in half, B the rest (plus 3 extra that must stay in B's inventory).
      tGive(A, d.item, half)
      tSubmit(A, tasks[k])
      let afterA = agesDonated(age, k, tasks)
      tLog('handin ' + k + ': A gave ' + half, afterA === half && tCount(A, d.item) === 0, afterA + '/' + d.goal)
      if (i === keys.length - 1) tLog('handin: Age 2 still closed while items are missing', agesLoad(server).age === 1)
      tGive(B, d.item, d.goal - half + 3)
      tSubmit(B, tasks[k])
      tLog('handin ' + k + ': B filled it and kept the extra', agesDonated(age, k, tasks) === d.goal && tCount(B, d.item) === 3,
        agesDonated(age, k, tasks) + '/' + d.goal + ', B keeps ' + tCount(B, d.item))
    })
  })
  let opened = agesLoad(server).age === 2
  tLog('handin: Age 2 opened by the last hand-in (completed event)', opened, 'age=' + agesLoad(server).age)
  if (!opened) {
    agesCheckNext(server)
    tLog('handin: Age 2 opens on agesCheckNext (fallback)', agesLoad(server).age === 2, 'age=' + agesLoad(server).age)
  }
  tLog('handin: stage of Age 2 unlocked', HistoryStages.isUnlocked(AGES[2].stage))

  // --- Feature 1: pay once
  tTry('pay once', () => {
    let quest = null
    agesFile().getAllObjects().forEach((o) => { if (!quest && o.getTags().contains('ages_points')) quest = o })
    let path = agesTag(quest, 'path=')
    let pts = parseInt(agesTag(quest, 'points='))
    let before = agesLoad(server).points[path]
    let first = agesPayQuest(server, quest, 'Team A', [A])
    let mid = agesLoad(server).points[path]
    let second = agesPayQuest(server, quest, 'Team B', [B])
    let after = agesLoad(server)
    tLog('pay once: first team pays', first && mid === before + pts, before + ' -> ' + mid)
    tLog('pay once: second team pays nothing', !second && after.points[path] === mid, mid + ' -> ' + after.points[path])
    tLog('pay once: first payer recorded', after.paid[String(quest)].by === 'Team A', JSON.stringify(after.paid[String(quest)]))
    // Old saves: a list of uuids counts as paid.
    let quest2 = null
    agesFile().getAllObjects().forEach((o) => { if (o.getTags().contains('ages_points') && o !== quest && !after.paid[String(o)]) quest2 = o })
    let l = agesLoad(server); l.paid[String(quest2)] = ['00000000-0000-0000-0000-000000000001']; agesSave(server, l)
    tLog('pay once: legacy list entry counts as paid', !agesPayQuest(server, quest2, 'Team B', [B]))
  })

  // --- Feature 3: colony metric
  tTry('colony', () => {
    let api = agesColonyClasses()
    tLog('colony: no colony gives 0', agesColonyProgress(A, 'citizens', '', 25) === 0)
    let pos = Java.loadClass('net.minecraft.core.BlockPos')['new'](2000, 80, 2000)
    let colony = api.manager.getInstance().createColony(server.overworld(), pos, A, 'Test Colony', 'medievaloak')
    tLog('colony: created', colony !== null, colony ? colony.getID() : 'null')
    let cm = colony.getCitizenManager()
    let start = Number(cm.getCurrentCitizenCount())
    for (let i = 0; i < 3; i++) cm.createAndRegisterCivilianData()
    let n = Number(cm.getCurrentCitizenCount())
    tLog('colony: citizens counted', agesColonyProgress(A, 'citizens', '', 25) === Math.min(n, 25), 'start ' + start + ', now ' + n)
    tLog('colony: citizens capped at max', agesColonyProgress(A, 'citizens', '', 2) === 2)
    tLog('colony: non-member B gets 0', agesColonyProgress(B, 'citizens', '', 25) === 0)
    let perms = colony.getPermissions()
    perms['addPlayer(com.mojang.authlib.GameProfile,com.minecolonies.api.colony.permissions.Rank)'](B.getGameProfile(), perms.getRankFriend())
    tLog('colony: friend B counts', agesColonyProgress(B, 'citizens', '', 25) === Math.min(n, 25))
    tLog('colony: no town hall gives level 0', agesColonyProgress(A, 'building', 'minecolonies:townhall', 3) === 0)
    tLog('colony: research not done gives 0', agesColonyProgress(A, 'research', 'minecolonies:civilian/keen', 1) === 0)
    colony.getResearchManager().getResearchTree().finishResearch(api.rl.parse('minecolonies:civilian/keen'))
    tLog('colony: finished research gives 1', agesColonyProgress(A, 'research', 'minecolonies:civilian/keen', 1) === 1)
    // The custom task itself: attached with the right maximum?
    let ct = agesTasksTagged('ages_colony')
    tLog('colony: colony tasks in the book are attached', ct.every((t) => Number(t.getMaxProgress()) === (parseInt(agesTag(t, 'value=')) || 1)), ct.length + ' tasks')
  })

  JsonIO.write(T_OUT, { phase: 1, results: tResults, ledger: agesLoad(server) })
  server.persistentData.putString('ages_test_phase', '2')
}

const tPhase2 = (server) => {
  // Persistence after a restart.
  let l = agesLoad(server)
  tLog('restart: Age 2 still open', l.age === 2, 'age=' + l.age)
  tLog('restart: stage still unlocked', HistoryStages.isUnlocked(AGES[2].stage))
  tLog('restart: paid entries kept', Object.keys(l.paid).length >= 2, Object.keys(l.paid).length)
  let A = tFake(server, 'AgesTestA')
  let B = tFake(server, 'AgesTestB')
  tLog('restart: A still in the server team', agesInServerTeam(A))
  tLog('restart: B still in the server team', agesInServerTeam(B))
  let tasks = agesDonationTasks(2)
  Object.keys(AGES[2].donations).forEach((k) => {
    tLog('restart: donation ' + k + ' still full', agesDonated(2, k, tasks) === AGES[2].donations[k].goal)
  })
  JsonIO.write(T_OUT.replace('.json', '_phase2.json'), { phase: 2, results: tResults, ledger: l })
  server.persistentData.putString('ages_test_phase', 'done')
}

ServerEvents.loaded((event) => {
  let server = event.server
  let phase = String(server.persistentData.getString('ages_test_phase') || '1')
  server.scheduleInTicks(100, () => {
    try {
      if (phase === '1') tPhase1(server)
      else if (phase === '2') tPhase2(server)
      else console.info('[AGES-TEST] already done; delete the script')
    } catch (e) {
      console.error('[AGES-TEST] crashed: ' + e)
    }
    server.scheduleInTicks(40, () => server.runCommandSilent('stop'))
  })
})
```

The phase marker lives in `server.persistentData` (saved with the world), so a fresh world starts
again at phase 1. If `JsonIO.write` cannot write `local/`, read the `[AGES-TEST]` lines in the log.

## 2. Expected results

Phase 1 (first start):

| Check | Expected |
|---|---|
| `team: A joins (creates the team)` | ok. Log: `created the server team "The Server" with AgesTestA` |
| `team: B joins the same team` | ok. Log: `AgesTestB joined the server team "The Server"` |
| `team: id saved in the ledger` | ok |
| `handin: Age 2 has donations`, `every donation has a hand-in task` | ok |
| `handin: Age 2 still closed before the items` | ok |
| `handin <key>: A gave <half>` | ok, A's items are gone |
| `handin <key>: B filled it and kept the extra` | ok, B keeps 3 |
| `handin: Age 2 opened by the last hand-in (completed event)` | ok. If FAIL, the `completed('#ages_donation')` event does not fire for tasks: then the fallback line must be ok and the lead decides (the Age would then open on the next points or the next server start) |
| `handin: stage of Age 2 unlocked` | ok |
| `pay once: first team pays` / `second team pays nothing` / `first payer recorded` / `legacy list entry counts as paid` | ok |
| `colony: no colony gives 0` | ok |
| `colony: created` | ok. If `createColony` fails with the style name, try `"wooden"` or read the style list from the jar (`blueprints/minecolonies/`) |
| `colony: citizens counted`, `capped at max`, `non-member B gets 0`, `friend B counts` | ok |
| `colony: no town hall gives level 0` | ok |
| `colony: research not done gives 0`, `finished research gives 1` | ok |
| `colony: colony tasks in the book are attached` | ok (vacuous with 0 tasks if no quest uses a colony task yet) |

Phase 2 (second start): every `restart:` line ok.

Also check in `logs/kubejs/server.log`:
- No `colony tasks: could not read MineColonies` warning. If there is one, it names the failing call.
- `attached N ledger and colony tasks` with N > 0.
- No KubeJS errors in `shared_ages.js` at load.

## 3. What this test does not cover

Test these with a real client later:
- The FTB Quests screen: clicking the hand-in task with items, and the Submit button.
- `FTBQuestsEvents.completed('#ages_points')` from a real quest completion, and the "Already
  counted for the server by ..." message to a stray team.
- A real player who is in another party at login (moved out, or ownership handed over).
- Colony building levels: they need a built Town Hall. In a client world: place a colony, build
  the Town Hall to level 1, check that a `building` colony task shows 1/3.
- Task Screens fed by a Create belt.
