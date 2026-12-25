# Registry lists

Ground-truth ids from the pack, for checking quest items, entities, dimensions, structures and advancements.

Made on 2026-12-12: the headless test server (`build/test-server`, NeoForge 1.21.1) was started once with a temporary KubeJS server script. The script read the server registries 100 ticks after load, wrote them as JSON and stopped the server. A Python script then converted the JSON to these files. Missing item names were looked up in the `en_us.json` lang files of the mod jars.

All files are UTF-8 and sorted, one entry per line. Two-column files are tab-separated.

| File | Content |
|---|---|
| `items.tsv` | item id, English name |
| `blocks.txt` | block id |
| `entities.txt` | entity type id |
| `effects.txt` | mob effect id |
| `dimensions.txt` | level keys present on the server |
| `structures.tsv` | structure id, its structure tags (space-separated) |
| `biomes.txt` | biome id |
| `advancements.tsv` | advancement id, title (empty for recipe and hidden advancements without a display) |
| `item_tags.tsv` | item tag id, member item ids (space-separated) |
| `mods.txt` | namespace, number of items |

Notes:

- Every Compat (`everycomp:`) and some Supplementaries items show a raw translation key instead of a name. Their names are generated at runtime on the client and are not in any jar.
- These advancements failed to load on the server and are therefore missing: `minecraft:wander_add_map`, `dungeons_arise:find_thornborn_towers`, `dungeons_arise:find_fishing_hut`, `minecraft:give_quest_trader_trade`.
- Edited on 2026-12-19 without a new dump: ids of Oh The Biomes We've Gone, Biomes O' Plenty and Create O' Plenty removed, biomes and structures of Terralith added from its jar. Items of the mods added that day (such as Paragliders) are still missing.
- Added on 2026-12-25 from a dump on a separate test server, without a full new dump: items and blocks of Aeronautics: Simulated Copycats, CC: Material Checklist Peripheral, Create Cobblestone, Aeroworks, Tweaked Controllers, Bits 'n' Bobs (with Azimuth and Struts), Diesel Generators and Transmission & Linkage.
- Run the dump again after mods are added, removed or updated.
