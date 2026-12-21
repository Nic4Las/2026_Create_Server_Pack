# Server auto-update

The hosted server starts with `autoupdate-server.jar`. At every start it looks up the newest commit of
`main` on GitHub, installs the server side of the pack with packwiz-installer, and then runs the host's
own `server.jar`. So an update is: commit, push, restart.

Files on the server:

| File | Purpose |
|---|---|
| `autoupdate-server.jar` | the start jar picked in the panel |
| `server.jar` | the host's NeoForge starter, still needed |
| `auto-update/config.properties` | repo, branch, and `enabled=false` to switch updates off |
| `auto-update/packwiz-installer*.jar` | the installer |
| `auto-update/previous/` | `config` and `kubejs` from before the last update |
| `packwiz.json` | what the installer put there; needed to remove mods that leave the pack |

- **Pack files changed on the server are overwritten** when the pack's version changes. Make such
  changes in the repo. Files that are not in the pack, and the world, are never touched.
- GitHub not reachable: the server starts with the files it has.
- An update that breaks off: the server does **not** start, because missing mods can remove blocks
  from the world. Restart to try again.
- Nine CurseForge mods cannot be downloaded automatically. When one of them changes, upload its new
  jar to `mods/` before the restart, otherwise the update breaks off.
- A new NeoForge version has to be installed in the panel first; until then the update is skipped.

Build: `sh tools/server-autoupdate/build.sh` (needs a JDK, 21 or newer).
