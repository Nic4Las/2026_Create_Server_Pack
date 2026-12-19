#!/usr/bin/env python3
"""Deadlock checker: can every quest and hand-in be done with what the open Ages allow?

  python -I tools/quests/deadlock.py                      readable report, exit code 1 on a hard deadlock
  python -I tools/quests/deadlock.py --json out.json      the same as JSON ("-" = stdout)
  python -I tools/quests/deadlock.py --explain ID [--age N]  why an item is (not) obtainable
  python -I tools/quests/deadlock.py --leaves             raw materials the quests rest on, and their source

It reads recipes, loot tables, worldgen and advancements from the mod jars, and the locks from
tools/quests/out/plan.json. Hand-written facts are in deadlock_*.json next to this file:
  deadlock_stations.json      recipe type -> machines it needs
  deadlock_sources.json       raw materials and mechanics that no data file describes
  deadlock_advancements.json  what an advancement with a code trigger needs
  deadlock_allow.json         accepted findings, each with a reason
See docs/research/pass2/deadlocks.md for the model and its limits.
"""
import argparse
import collections
import fnmatch
import hashlib
import io
import itertools
import json
import os
import re
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE_VERSION = 3
OVERWORLD, NETHER, END = "minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"
KEEP = ("recipe", "loot_table", "loot_modifiers", "advancement", "worldgen", "enchanting_stats", "neoforge",
        "lithostitched", "crafterrecipes", "tier_augments")


# ---------------------------------------------------------------- reading the jars

def default_server():
    """build/test-server of this checkout, or of the main checkout when this is a work tree under build/."""
    d = ROOT
    while True:
        p = os.path.join(d, "build", "test-server")
        if os.path.isdir(os.path.join(p, "mods")):
            return p
        up = os.path.dirname(d)
        if up == d:
            return os.path.join(ROOT, "build", "test-server")
        d = up


def vanilla_jar(server):
    """The jar with data/minecraft/recipe. NeoForge keeps it as server-<version>-extra.jar."""
    base = os.path.join(server, "libraries", "net", "minecraft")
    found = []
    for d, _, files in os.walk(base):
        for f in files:
            if f.endswith(".jar"):
                p = os.path.join(d, f)
                with zipfile.ZipFile(p) as z:
                    if "data/minecraft/recipe/stick.json" in z.namelist():
                        found.append(p)
    if not found:
        sys.exit("error: no jar with the vanilla recipes under " + base)
    return sorted(found)[0]


def neoforge_jars(server):
    out = []
    for d, _, files in os.walk(os.path.join(server, "libraries", "net", "neoforged", "neoforge")):
        out += [os.path.join(d, f) for f in files if f.endswith(".jar")]
    return sorted(out)


def wanted(parts):
    if len(parts) < 4 or parts[0] != "data" or not parts[-1].endswith(".json"):
        return None
    k = parts[2]
    if k == "tags":
        return "tags" if parts[3] in ("item", "fluid", "block", "worldgen") else None
    return k if k in KEEP else None


def extract(server, extra_data):
    """All data files we need: list of [jar, kind, namespace, path without .json, JSON]."""
    files, mods, broken = [], {}, []

    def add(src, parts, raw):
        k = wanted(parts)
        try:
            j = json.loads(raw.decode("utf-8-sig"))
        except ValueError as e:
            broken.append([src, "/".join(parts), str(e)])
            return
        files.append([src, k, parts[1], "/".join(parts[3:])[:-5], j])

    def jar(z, name):
        for n in z.namelist():
            if n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                jar(zipfile.ZipFile(io.BytesIO(z.read(n))), name + "!" + n.split("/")[-1])
            elif n == "META-INF/neoforge.mods.toml":
                for b in z.read(n).decode("utf-8", "replace").split("[["):
                    m = b.startswith("mods]]") and re.search(r"^\s*modId\s*=\s*[\"']([^\"']+)", b, re.M)
                    if m:
                        mods.setdefault(m[1], name)
            elif wanted(n.split("/")):
                add(name, n.split("/"), z.read(n))

    for p in [vanilla_jar(server)] + neoforge_jars(server):
        with zipfile.ZipFile(p) as z:
            jar(z, os.path.basename(p))
    folder = os.path.join(server, "mods")
    for f in sorted(os.listdir(folder)):
        if f.endswith(".jar"):
            with zipfile.ZipFile(os.path.join(folder, f)) as z:
                jar(z, f)
    for base in extra_data:
        for d, _, fs in os.walk(base):
            for f in sorted(fs):
                p = os.path.join(d, f)
                rel = ["data"] + os.path.relpath(p, base).replace(os.sep, "/").split("/")
                if wanted(rel):
                    with open(p, "rb") as h:
                        add("datapack:" + base.replace(os.sep, "/"), rel, h.read())
    return {"files": files, "mods": mods, "broken": broken}


def load_raw(server, extra_data, cache, fresh):
    key = [CACHE_VERSION, server]
    for base in [os.path.join(server, "mods")] + extra_data:
        for d, _, fs in os.walk(base):
            for f in sorted(fs):
                st = os.stat(os.path.join(d, f))
                key.append([os.path.join(d, f), st.st_size, int(st.st_mtime)])
    h = hashlib.sha1(json.dumps(key).encode()).hexdigest()[:16]
    path = os.path.join(cache, "deadlock-" + h + ".json")
    if not fresh and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    raw = extract(server, extra_data)
    os.makedirs(cache, exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(raw, f)
    try:
        os.replace(tmp, path)
    except PermissionError:                         # another run reads the same cache file
        os.remove(tmp)
    return raw


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ns(s):
    return s if ":" in s else "minecraft:" + s


def as_list(x):
    return x if isinstance(x, list) else [x]


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


NOT_PLACED = re.compile(r"placement|target|.*predicate.*|.*replace.*|can_.*|cannot.*|.*valid.*|.*(place|grow|survive)_?on", re.I)


def placed_strings(o):
    """Like strings(), but without the blocks a feature only tests for or replaces."""
    if isinstance(o, dict):
        for k, v in o.items():
            if not NOT_PLACED.fullmatch(k):
                yield from placed_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from placed_strings(v)
    elif isinstance(o, str):
        yield o


def dicts(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from dicts(v)
    elif isinstance(o, list):
        for v in o:
            yield from dicts(v)


# ---------------------------------------------------------------- the model
# Everything is a "token": an item id, or prefix:id for things that are not items:
#   dim:<dimension>  fluid:<id>  block:<id> (stands in the world)  entity:<id>  bee:<type>  comb:<type>
#   loot:<table>  gate:<gateway>  affix:<rarity>  potion:<id>  ench:<eterna>/<quanta>/<arcana>/<the 3 maxima>
# A rule makes its results when every group has at least one obtainable option.

Rule = collections.namedtuple("Rule", "id type groups out tier")


class World:
    """All rules of the modpack, without locks."""

    def __init__(self, raw, registry, server):
        self.mods = set(raw["mods"]) | {"minecraft", "neoforge"}
        self.server, self.registry = server, registry
        self.items = self.lines("items.tsv")
        self.blocks = self.lines("blocks.txt")
        self.entities = self.lines("entities.txt")
        self.tags = {}
        with open(os.path.join(registry, "item_tags.tsv"), encoding="utf-8") as f:
            for line in f:
                t, _, m = line.rstrip("\n").partition("\t")
                self.tags[t] = m.split()
        self.stations = read_json(os.path.join(HERE, "deadlock_stations.json"))
        self.sources = read_json(os.path.join(HERE, "deadlock_sources.json"))
        self.rules, self.generic, self.skipped = [], collections.Counter(), collections.Counter()
        self.handled = collections.Counter()
        self.unknown_conditions, self.unknown_tiers = collections.Counter(), set()
        self.ench_tokens, self.unsure = set(), None
        self.split(raw)
        self.worldgen()
        self.loot()
        self.recipes()
        self.by_hand()
        self.index()

    def lines(self, name):
        with open(os.path.join(self.registry, name), encoding="utf-8") as f:
            return {x.rstrip("\n").split("\t")[0] for x in f if x.strip()}

    # ---- raw files

    def split(self, raw):
        own = collections.defaultdict(set)
        for m, j in raw["mods"].items():
            own[j].add(m)
        self.data = collections.defaultdict(dict)   # kind -> id -> (jar, json)
        rawtags = collections.defaultdict(list)
        for src, kind, n, path, j in raw["files"]:
            if kind == "tags":
                reg, _, p = path.partition("/")
                if reg == "worldgen":
                    sub, _, p = p.partition("/")
                    reg = "worldgen/" + sub
                rawtags[(reg, n + ":" + p)].append(j)
                continue
            i = n + ":" + path
            if kind == "loot_table":                # several versions: keep all, a drop of any counts
                self.data[kind].setdefault(i, []).append((src, j))
                continue
            old = self.data[kind].get(i)
            # Two jars, one id: the mod that does not own the namespace overrides the owner.
            if old and n in own[src] and n not in own[old[0]] and not old[0].startswith("server-"):
                continue
            self.data[kind][i] = (src, j)
        self.othertags = collections.defaultdict(dict)

        def expand(reg, t, seen):
            out = set()
            for j in rawtags.get((reg, t), []):
                if not self.cond(j.get("neoforge:conditions")):
                    continue
                for v in j.get("values", []):
                    if isinstance(v, dict):
                        if not self.cond(v.get("neoforge:conditions")):
                            continue
                        v = v.get("id", "")
                    if v.startswith("#"):
                        if ns(v[1:]) not in seen:
                            out |= expand(reg, ns(v[1:]), seen | {ns(v[1:])})
                    elif v:
                        out.add(ns(v))
            return out
        for reg, t in list(rawtags):
            if reg != "item":
                self.othertags[reg][t] = expand(reg, t, {t})

    def cond(self, c):
        if not c:
            return True
        if isinstance(c, list):
            return all(self.cond(x) for x in c)
        t = c.get("type", "")
        t = t.split(":")[-1] if t.startswith("neoforge:") else t
        if t == "mod_loaded":
            return c["modid"] in self.mods
        if t == "not":
            return not self.cond(c["value"])
        if t == "and":
            return all(self.cond(x) for x in c.get("values") or c.get("children") or [])
        if t == "or":
            return any(self.cond(x) for x in c.get("values") or c.get("children") or [])
        if t in ("true", "false"):
            return t == "true"
        if t == "item_exists":
            return ns(c["item"]) in self.items
        if t == "tag_empty":
            return not self.tags.get(ns(c["tag"]))
        for rule in self.stations["conditions"]:
            if rule["type"] == t and all(c.get(k) == v for k, v in rule.get("where", {}).items()):
                return rule["value"]
        self.unknown_conditions[t] += 1
        self.unsure = t + " " + json.dumps({k: v for k, v in c.items() if k != "type"}, sort_keys=True)
        return True

    # ---- where things are in the world

    def biome_list(self, b):
        """Biome ids of a biome field: id, #tag, list, or a biome holder set object."""
        if isinstance(b, str):
            if b.startswith("#"):
                return set(self.othertags["worldgen/biome"].get(ns(b[1:]), ()))
            return {ns(b)}
        if isinstance(b, list):
            return {y for x in b for y in self.biome_list(x)}
        if isinstance(b, dict):
            t = b.get("type", "").split(":")[-1]
            if t == "any":
                return set(self.dim_of)
            if t == "and":
                s = [self.biome_list(x) for x in b.get("values", [])]
                return set.intersection(*s) if s else set()
            if t == "not":
                return set(self.dim_of) - self.biome_list(b.get("value"))
            return self.biome_list(b.get("values", []))
        return set()

    def dims(self, biomes):
        return {d for b in biomes for d in self.dim_of.get(b, ())}

    def worldgen(self):
        wg = collections.defaultdict(dict)
        for i, (_, j) in self.data["worldgen"].items():
            n, p = i.split(":", 1)
            kind, _, rest = p.partition("/")
            wg[kind][n + ":" + rest] = j
        bt = self.othertags["worldgen/biome"]
        self.dim_of = collections.defaultdict(set)
        for b in set(wg["biome"]) | self.lines("biomes.txt"):
            for tag, d in (("minecraft:is_overworld", OVERWORLD), ("c:is_overworld", OVERWORLD),
                           ("minecraft:is_nether", NETHER), ("c:is_nether", NETHER),
                           ("minecraft:is_end", END), ("c:is_end", END)):
                if b in bt.get(tag, ()):
                    self.dim_of[b].add(d)
            for g, d in self.sources["biome_dimensions"].items():
                if fnmatch.fnmatchcase(b, g):
                    self.dim_of[b] = {d}
            if not self.dim_of[b]:
                self.dim_of[b] = {OVERWORLD}
        # features -> the dimensions they generate in
        where, queue = collections.defaultdict(set), []

        def put(f, ds):
            if isinstance(f, str):
                if f.startswith("#"):
                    for x in self.othertags["worldgen/placed_feature"].get(ns(f[1:]), ()):
                        put(x, ds)
                elif ds - where[ns(f)]:
                    where[ns(f)] |= ds
                    queue.append(ns(f))
            elif isinstance(f, list):
                for x in f:
                    put(x, ds)
        self.block_dims, self.entity_dims = collections.defaultdict(set), collections.defaultdict(set)

        def scan(o, ds):
            for s in placed_strings(o):
                if ":" in s and s in self.blocks:
                    self.block_dims[s] |= ds

        for b, j in wg["biome"].items():
            put(j.get("features", []), self.dim_of[b])
            for lst in j.get("spawners", {}).values():
                for s in lst if isinstance(lst, list) else []:
                    self.entity_dims[ns(s["type"])] |= self.dim_of[b]
        mods = [j for i, (_, j) in self.data["neoforge"].items() if i.split(":")[1].startswith("biome_modifier/")]
        mods += [j for _, j in self.data["lithostitched"].values()]
        for j in mods:
            if not isinstance(j, dict) or not self.cond(j.get("neoforge:conditions")):
                continue
            ds = self.dims(self.biome_list(j.get("biomes") or j.get("allowed_biomes") or []))
            if not ds:
                continue
            put(j.get("features", []), ds)
            for s in as_list(j.get("spawners") or j.get("spawner") or j.get("biome_spawns") or []):
                for d in dicts(s):
                    if isinstance(d.get("type"), str):
                        self.entity_dims[ns(d["type"])] |= ds
        feats, placed = wg["configured_feature"], wg["placed_feature"]
        while queue:
            f = queue.pop()
            for j in (placed.get(f), feats.get(f)):
                if j is None:
                    continue
                scan(j, where[f])
                for s in strings(j):
                    if ":" in s and (s in placed or s in feats):
                        put(s, where[f])
        for i, j in wg["noise_settings"].items():
            scan(j, {NETHER if "nether" in i else END if "end" in i.split(":")[1] else OVERWORLD})
        # structures -> dimensions, and the mobs they spawn
        self.structure_dims = {}
        for s, j in wg["structure"].items():
            ds = self.dims(self.biome_list(j.get("biomes", [])))
            self.structure_dims[s] = ds
            for o in j.get("spawn_overrides", {}).values():
                for sp in o.get("spawns", []):
                    self.entity_dims[ns(sp["type"])] |= ds

    # ---- loot

    def loot(self):
        tables = self.data["loot_table"]
        add = collections.defaultdict(list)
        for _, j in self.data["loot_modifiers"].values():
            if not isinstance(j, dict) or "conditions" not in j or not self.cond(j.get("neoforge:conditions")):
                continue
            body = {k: v for k, v in j.items() if k not in ("conditions", "neoforge:conditions")}
            for d in dicts(j["conditions"]):
                c = d.get("condition")
                if d.get("loot_table_id"):
                    add[ns(d["loot_table_id"])].append(body)
                if c == "minecraft:block_state_property" and isinstance(d.get("block"), str):
                    n, p = ns(d["block"]).split(":")
                    add[n + ":blocks/" + p].append(body)
                if c == "minecraft:entity_properties" and d.get("entity") == "this":
                    e = (d.get("predicate") or {}).get("type")
                    if isinstance(e, str) and not e.startswith("#"):
                        n, p = ns(e).split(":")
                        add[n + ":entities/" + p].append(body)
        memo = {}

        def drops(t, seen=()):
            if t in memo:
                return memo[t]
            if t in seen:
                return set()
            out = set()
            parts = [j.get("pools", []) for _, j in tables.get(t, []) if self.cond(j.get("neoforge:conditions"))]
            for d in dicts(parts + add.get(t, [])):
                if "function" in d or "condition" in d:
                    continue
                ty = str(d.get("type", "")).split(":")[-1]
                n = d.get("name") or d.get("value")
                if ty == "loot_table":
                    if isinstance(n, str):
                        out |= drops(ns(n), seen + (t,))
                elif ty == "tag" and isinstance(n, str):
                    out |= set(self.tags.get(ns(n), ()))
                elif isinstance(n, str) and ns(n) in self.items:
                    out.add(ns(n))
                for k in ("table", "loot_table"):
                    if isinstance(d.get(k), str):
                        out |= drops(ns(d[k]), seen + (t,))
                for k in ("item", "id", "addition"):
                    v = d.get(k)
                    if isinstance(v, dict):
                        v = v.get("id") or v.get("item")
                    if isinstance(v, str) and ns(v) in self.items:
                        out.add(ns(v))
            if not seen:
                memo[t] = out
            return out

        for t in sorted(set(tables) | set(add)):
            n, p = t.split(":", 1)
            kind = p.split("/")[0]
            got = drops(t)
            if kind == "blocks":
                b = n + ":" + p[7:]
                if b in self.blocks:
                    tier = 1 if b in self.sources["loot_blocks"] else 0
                    if tier and b in got:
                        self.rule("mine " + b, "@mine", [["block:" + b]], [b])
                        got = got - {b}
                    self.rule("mine " + b, "@loot" if tier else "@mine", [["block:" + b]], got, tier)
            elif kind == "entities":
                e = "minecraft:sheep" if p.startswith("entities/sheep/") else n + ":" + p[9:]
                if e in self.entities:
                    self.rule("kill " + e, "@mob", [["entity:" + e]], got)
            else:
                self.rule("loot " + t, "@loot", [[self.table_dim(t)]], list(got) + ["loot:" + t], tier=1)
        # blocks: natural, or placed by a player
        for b in sorted(self.blocks):
            for d in sorted(self.block_dims.get(b, ())):
                self.rule("worldgen " + b, "@world", [["dim:" + d]], ["block:" + b])
            if b in self.items:
                self.rule("place " + b, "@place", [[b]], ["block:" + b])
        for e, ds in sorted(self.entity_dims.items()):
            for d in sorted(ds):
                self.rule("spawns " + e, "@spawn", [["dim:" + d]], ["entity:" + e])

    def table_dim(self, t):
        for g, d in self.sources["loot_tables"].items():
            if fnmatch.fnmatchcase(t, g):
                return "dim:" + d
        return "dim:" + OVERWORLD

    # ---- recipes

    def rule(self, i, t, groups, out, tier=0):
        out = sorted(set(out))
        if out:
            self.rules.append(Rule(i, t, [sorted(set(g)) for g in groups], out, tier))

    def ing(self, x):
        """Options (tokens) of one ingredient. None: not an ingredient."""
        if x is None:
            return None
        if isinstance(x, str):
            if x.startswith("#"):
                return list(self.tags.get(ns(x[1:]), ())) or ["tag:" + ns(x[1:])]
            return [ns(x)]
        if isinstance(x, list):
            return [o for y in x for o in (self.ing(y) or [])]
        t = str(x.get("type", "")).split(":")[-1]
        if "fluid" in x or "fluids" in x or "fluid_tag" in x:
            f = x.get("fluid") or x.get("fluids")
            return self.fluid({"tag": x["fluid_tag"]} if "fluid_tag" in x else
                              f if isinstance(f, (dict, list)) else x)
        if "amount" in x and t in ("tag", "single", "fluid_stack", "fluid_tag", "components"):
            return self.fluid(x)
        c = x.get("components") or {}
        if isinstance(c, dict):
            if "productivebees:bee_type" in c:
                return ["comb:" + c["productivebees:bee_type"]]
            if "gateways:gateway" in c:
                return ["gate:" + ns(c["gateways:gateway"])]
            e = c.get("minecraft:entity_data")
            if isinstance(e, dict) and e.get("type"):
                return ["bee:" + e["type"]]
            p = c.get("minecraft:potion_contents") or c.get("potion_contents")
            if p:
                p = p.get("potion") if isinstance(p, dict) else p
                if p and ns(p) != "minecraft:water":
                    return ["potion:" + ns(p)]
        if t == "compound":
            return self.ing(x.get("children") or x.get("ingredients") or [])
        if t == "difference":
            sub = set(self.ing(x.get("subtracted")) or [])
            return [o for o in self.ing(x.get("base")) or [] if o not in sub]
        if t == "intersection":
            s = [set(self.ing(y) or []) for y in x.get("children", [])]
            return sorted(set.intersection(*s)) if s else []
        for k in ("tag", "item", "items", "ingredient", "id", "base", "stack"):
            if k in x:
                return self.ing("#" + x[k].lstrip("#") if k == "tag" else x[k])
        return None

    def fluid(self, x):
        if isinstance(x, list):
            return [o for y in x for o in self.fluid(y)]
        if isinstance(x, str):
            x = {"tag": x[1:]} if x.startswith("#") else {"id": x}
        tag = x.get("tag") or x.get("fluid_tag")
        if tag:
            got = self.othertags["fluid"].get(ns(tag), set())
            return ["fluid:" + f for f in sorted(got) if ":flowing_" not in f] or ["fluid:#" + ns(tag)]
        f = x.get("fluid") or x.get("id") or x.get("fluids")
        if not isinstance(f, str):
            return self.fluid(f) if f else []
        c = x.get("components")
        p = c.get("minecraft:potion_contents") if isinstance(c, dict) else None
        if p:
            return ["potionfluid:" + ns(p.get("potion", "any") if isinstance(p, dict) else p)]
        return self.fluid(f) if f.startswith("#") else ["fluid:" + ns(f)]

    def result(self, x):
        if isinstance(x, str):
            return [ns(x)]
        if isinstance(x, list):
            return [o for y in x for o in self.result(y)]
        if not isinstance(x, dict):
            return []
        if "amount" in x and "count" not in x and ns(str(x.get("id", ""))) not in self.items:
            return self.fluid(x)
        return self.ing(x) or []

    def options(self, g):
        """Station and hand-table groups: ids, #tags and tokens."""
        out = []
        for o in as_list(g):
            out += self.ing(o) if o.startswith("#") else [o]
            if o.startswith("ench:"):
                self.ench_tokens.add(o)
        return out

    def station(self, t, j):
        groups = list((self.stations["types"].get(t) or {}).get("needs", []))
        if groups == [["minecraft:crafting_table"]]:
            p = j.get("pattern")                    # up to 2x2 fits in the inventory grid
            if (len(p) <= 2 and max(map(len, p)) <= 2) if p else len(j.get("ingredients", [])) <= 4:
                groups = []
        heat = j.get("heat_requirement") or j.get("heatRequirement")
        if heat and heat != "none":
            groups += self.stations["heat"][heat]
        return [self.options(g) for g in groups]

    def recipes(self):
        # A condition we cannot read: the registry dump of the running game tells whether the recipe was loaded,
        # because the advancement that unlocks a recipe has the same condition.
        loaded, unlocks = self.lines("advancements.tsv"), collections.defaultdict(list)
        for a, (_, j) in self.data["advancement"].items():
            for x in (j.get("rewards") or {}).get("recipes", []) if isinstance(j, dict) else []:
                unlocks[ns(x)].append(a)
        self.assumed, self.off, self.off_out = {}, {}, {}   # recipe id -> condition; result -> recipe id
        for i, (_, j) in self.data["recipe"].items():
            self.unsure = None
            if not isinstance(j, dict) or not self.cond(j.get("neoforge:conditions")):
                continue
            if self.unsure:
                if not unlocks[i]:
                    self.assumed[i] = self.unsure
                elif not loaded & set(unlocks[i]):
                    self.off[i] = self.unsure
                    for o in self.result(j.get("result") or j.get("results") or []):
                        self.off_out[o] = i
                    continue
            t = ns(j.get("type", "?"))
            e = self.stations["types"].get(t)
            if t.split(":")[0] not in self.mods or e and e.get("skip"):
                self.skipped[t] += 1
                continue
            if not e:
                self.generic[t] += 1
            self.handled[t] += 1
            for groups, out in self.parse(t, j, (e or {}).get("parser")):
                out = [o for o in out if o in self.items or o.count(":") > 1]
                self.rule(i, t, self.station(t, j) + [g for g in groups if g is not None], out,
                          tier=(e or {}).get("tier", 0))
        for i, (_, j) in self.data["crafterrecipes"].items():       # MineColonies workers
            worker, _, how = j.get("crafter", "").partition("_")
            hut = self.stations["workers"].get(worker)
            groups = [[hut]] + [self.ing(x) for x in j.get("inputs", [])]
            if hut and j.get("result"):
                self.rule("crafterrecipes/" + i, "minecolonies:" + j["crafter"], groups, self.result(j["result"]))
            elif hut:                                               # sifter: a list of chances
                self.rule("crafterrecipes/" + i, "minecolonies:" + j["crafter"], groups,
                          self.result(j.get("additional-output", [])), tier=2)

    def biome_field(self, b):
        """Vein biome lists give a tag without #."""
        b = b or "minecraft:is_overworld"
        return sorted("dim:" + d for d in self.dims(self.biome_list(
            "#" + b if isinstance(b, str) and not b.startswith("#") else b)) or {OVERWORLD})

    def parse(self, t, j, h):
        """Yields (ingredient groups, results) for one recipe file. h: the parser named in the station table."""
        if h == "sequenced":
            trans = {x for s in j["sequence"] for x in self.result(s.get("results", []))}
            trans |= set(self.result(j.get("transitional_item") or []))
            groups = [self.ing(j["ingredient"])]
            for s in j["sequence"]:
                groups += self.station(ns(s["type"]), s)
                for x in s.get("ingredients", []):
                    g = self.ing(x)
                    if g and not set(g) <= trans:
                        groups.append(g)
            yield groups, self.result(j["results"][:1])     # the others are failed-assembly scrap
        elif h == "glyph":
            out = self.result(j["output"])
            yield [self.stations["spell_books"][str(self.glyph_tier(out[0]))]] + [self.ing(x) for x in j["inputs"]], out
        elif h == "infusion":
            r, m = j["requirements"], j.get("max_requirements", {})
            k = ("eterna", "quanta", "arcana")
            tok = "ench:" + "/".join(str(float(v)) for v in [r.get(x, 0) for x in k] + [m.get(x, -1) for x in k])
            self.ench_tokens.add(tok)
            yield [[tok], self.ing(j["input"])], self.result(j["result"])
        elif h == "bee_produce":
            for r in j["results"]:
                yield [["bee:" + j["ingredient"]]], self.ing(r["item"]) or []
        elif h == "bee_breeding":
            yield ([["bee:" + j["parent1"]], ["bee:" + j["parent2"]]],
                   ["bee:" + o for o in as_list(j["offspring"]) if isinstance(o, str)])
        elif h == "bee_conversion":
            yield [["bee:" + j["source"]], self.ing(j["item"])], ["bee:" + j["result"]]
        elif h == "bee_spawning":
            yield ([self.ing(j["ingredient"]), self.biome_field(j["biomes"])],
                   ["bee:" + r for r in j["results"] if isinstance(r, str)])
        elif h == "bee_fishing":
            yield [self.biome_field(j["biomes"])], ["bee:" + j["bee"]]
        elif h == "item_conversion":
            yield [["bee:" + b for b in j["bees"]], self.ing(j["ingredients"])], self.result(j["result"])
        elif h == "centrifuge":
            for o in j["outputs"]:
                yield [self.ing(j["ingredient"])], self.ing(o["item"]) or []
            if "fluid" in j:
                yield [self.ing(j["ingredient"])], self.fluid(j["fluid"])
        elif h == "workbench":
            for x in j["ingredients"]:
                g = [o for o in self.ing(x) if not o.startswith("tag:")]
                if g:
                    yield [g], g
        elif h == "extruding":
            b = j["blockIngredients"]
            groups = [[o for s in as_list(x["blocks"]) for o in (
                ["fluid:" + s] if s in ("minecraft:lava", "minecraft:water") else self.ing(s))]
                for x in (b["first"], b["second"], j.get("catalyst")) if x]
            if j.get("advanced"):
                groups.append(["create_mechanical_extruder:mechanical_brass_extruder"])
            yield groups, self.result(j["result"])
        elif h == "gate":
            yield [self.ing(v) for v in j["key"].values()], ["gate:" + j["gateway"], "gateways:gate_pearl"]
        elif h == "salvaging":
            x = j["input"]
            yield ([["affix:" + x["rarity"]] if "rarity" in x else self.ing(x)],
                   self.result([o["stack"] for o in j["outputs"]]))
        elif h == "drilling":
            v = self.data["recipe"].get(j["veinId"])
            yield ([self.ing(j["drill"]), self.biome_field(v and v[1].get("biomeWhitelist"))]
                   + ([self.fluid(j["fluid"])] if "fluid" in j else []), self.result(j["output"]))
        elif h == "crush":
            yield [self.ing(j["input"])], self.result([o["stack"] for o in j["output"]])
        elif h == "cutting_board":
            tool = self.ing([x for x in as_list(j["tool"]) if "action" not in x])
            yield [self.ing(j["ingredients"]), tool or None], self.result([o["item"] for o in j["result"]])
        elif h == "head_cut":
            yield [["entity:" + j["mob"]]], self.result(j["output"])
        elif h == "frame":
            yield [self.ing(a["ingredient"]) for a in j.get("additives", [])], self.result(j["result"])
        elif h == "cutter":
            yield [], [j["block"]]
        elif h == "safe":
            yield [self.ing(j["shulker"]), self.ing(j["ingot"])], ["supplementaries:safe"]
        else:
            yield self.plain(j)

    def plain(self, j):
        groups = []
        if isinstance(j.get("key"), dict):
            used = set("".join(p for p in j.get("pattern", []) if isinstance(p, str)))
            groups += [self.ing(v) for k, v in j["key"].items() if k in used or not used]
        for k in ("ingredients", "pedestalItems", "inputs", "additives", "left", "right"):
            v = j.get(k)
            groups += [self.ing(x) for x in v] if isinstance(v, list) else [self.ing(v)]
        for k in ("ingredient", "input", "base", "addition", "template", "reagent", "item", "fluid", "block", "tool",
                  "catalyst"):
            if isinstance(j.get(k), (str, dict, list)):
                groups.append(self.ing(j[k]))
        out = [o for k in ("result", "results", "output", "outputs") if k in j for o in self.result(j[k])]
        return [g for g in groups if g], out

    def glyph_tier(self, glyph):
        n, p = glyph.split(":")
        if glyph in self.stations["glyph_tiers"]:
            return self.stations["glyph_tiers"][glyph]
        if not hasattr(self, "_tiers"):
            self._tiers = {}
            base = os.path.join(self.server, "config")
            for d in sorted(os.listdir(base)):
                d = os.path.join(base, d)
                for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                    if f.endswith(".toml"):
                        with open(os.path.join(d, f), encoding="utf-8", errors="replace") as h:
                            m = re.search(r"^\s*glyph_tier\s*=\s*(\d+)", h.read(), re.M)
                        if m:
                            self._tiers[(os.path.basename(d), f[:-5])] = int(m[1])
        t = self._tiers.get((n, p)) or self._tiers.get((n, p.replace("glyph_", "")))
        if not t:
            self.unknown_tiers.add(glyph)
        return min(t or 1, 3)

    # ---- hand-written rules

    def by_hand(self):
        items = self.sources["items"]
        # A source marked "only" replaces what the data files say.
        only = {k for k, e in items.items() if e.get("only")}
        if only:
            self.rules = [r._replace(out=[o for o in r.out if o not in only]) for r in self.rules]
        for k, e in items.items():
            for o in e["from"]:
                self.rule("by hand: " + e["why"], "@hand", [self.options(x) for x in as_list(o)], [k], e.get("tier", 0))
        fluids = {t for r in self.rules for g in r.groups + [r.out] for t in g if t.startswith("fluid:")}
        for f in sorted(fluids):
            b = f[6:] + "_bucket"
            if b in self.items:
                self.rule("fill bucket " + f[6:], "@bucket", [["minecraft:bucket"], [f]], [b])
                self.rule("empty bucket " + f[6:], "@bucket", [[b]], [f])
        for t in sorted({o for r in self.rules for o in r.out if o.startswith("bee:")}):
            if t[4:] in self.entities:              # a bee with an entity of its own
                self.rule("bee " + t[4:], "@spawn", [[t]], ["entity:" + t[4:]])
        for d in (OVERWORLD, NETHER, END):
            self.rule("travel", "@dimension", [], ["dim:" + d])

    def index(self):
        self.makers, self.users = collections.defaultdict(list), collections.defaultdict(list)
        self.rules = [r for r in self.rules if r.out]
        for n, r in enumerate(self.rules):
            for o in r.out:
                self.makers[o].append(n)
            for t in {t for g in r.groups for t in g}:
                self.users[t].append(n)
        self.shelves = {}
        for _, j in self.data["enchanting_stats"].values():
            s = j.get("stats", {})
            e = s.get("eterna", 0)
            v = (s.get("maxEterna", 30 if e > 0 else 0), e, s.get("quanta", 0), s.get("arcana", 0))
            bs = [j["block"]] if "block" in j else j.get("blocks", [])
            for b in bs or self.othertags["block"].get(ns(j.get("tag", "x")), ()):
                self.shelves[ns(b)] = v
        self.shelves.setdefault("minecraft:bookshelf", (30, 2, 0, 0))
        self.shelves = {b: [v] for b, v in self.shelves.items()}
        # Apotheosis lowers the player's Eterna by world tier; a tier opens when its tokens are obtainable.
        self.caps = []
        for tier, needs in self.sources["world_tiers"].items():
            aug = self.data["tier_augments"].get(f"apotheosis:{tier}/max_eterna", (0, {"modifier": {"value": 0}}))[1]
            self.caps.append((100 + aug["modifier"]["value"], set(needs)))
        for b, vs in self.sources["shelves"].items():               # stats that are set in code
            self.shelves[b] = [tuple(v) for v in vs]


# ---------------------------------------------------------------- closing the set for one Age

class Locks:
    """What is locked while Ages 1..n are open."""

    def __init__(self, plan, world, n):
        self.items, self.recipes, self.dims, self.structures = {}, {}, {}, {}
        for s in plan["stages"]:
            if s.get("opensInAge") is not None and s["opensInAge"] <= n:
                continue
            name = (s["stage"], s.get("opensInAge"))
            L = {k: [x["id"] if isinstance(x, dict) else x for x in v] for k, v in s.get("locks", {}).items()
                 if isinstance(v, list)}
            for x in L.get("items", []):
                self.items[x] = name
            for x in L.get("tags", []):
                for i in world.tags.get(x.lstrip("#"), ()):
                    self.items[i] = name
            for i in world.items if L.get("mods") else ():
                if i.split(":")[0] in L["mods"] and i not in L.get("mod_exceptions", []):
                    self.items[i] = name
            for k, to in (("recipes", self.recipes), ("dimensions", self.dims), ("structures", self.structures)):
                for x in L.get(k, []):
                    to[x] = name

    def token(self, t):
        """(stage, Age) that locks this token, or None."""
        if t.startswith("dim:"):
            return self.dims.get(t[4:])
        return self.items.get(t[6:] if t.startswith("block:") else t)


def ench_ok(need, have):
    """Can these shelves (up to 32, a mix of at most 3 kinds) reach an infusion's stats?
    The table itself gives 15 quanta; a better item adds arcana, which is not counted."""
    e, q, a, me, mq, ma = need
    have = sorted(have, reverse=True)
    top = [v for v in have if v[0] >= e and v[1] > 0]
    if e > 0 and not top:
        return False

    def fits(mix):
        et = 0.0
        for v, c in sorted(mix):
            if v[1] < 0:
                et += v[1] * c
            elif et < v[0]:
                et = min(v[0], et + v[1] * c)
        qu = min(100, max(0, 15 + sum(v[2] * c for v, c in mix)))
        ar = min(100, max(0, sum(v[3] * c for v, c in mix)))
        return (et >= e and qu >= q and ar >= a and (me < 0 or et <= me) and (mq < 0 or qu <= mq)
                and (ma < 0 or ar <= ma))
    for t in top or have[:1]:
        for c1 in range(1, 33):
            if fits([(t, c1)]) or any(fits([(t, c1), (x, c2)]) for x in have for c2 in range(1, 33 - c1)):
                return True
    for t in top or have[:1]:
        for c1 in range(1, 21):
            for x, y in itertools.combinations(have, 2):
                for c2 in range(1, 32 - c1):
                    for c3 in range(1, 33 - c1 - c2):
                        if fits([(t, c1), (x, c2), (y, c3)]):
                            return True
    return False


_ench_memo = {}


class Closure:
    """Least fixed point: everything obtainable in an Age. step[t] orders the proof, by[t] is the rule used."""

    def __init__(self, world, locks, enabled, without=()):
        self.locks, self.step, self.by = locks, {}, {}
        rules, users = world.rules, world.users
        left = [len(r.groups) for r in rules]
        done = [set() for _ in rules]
        pending = set(world.ench_tokens)
        queue = collections.deque()

        def got(t, n):
            self.step[t], self.by[t] = len(self.step), n
            queue.append(t)

        def fire(n):
            r = rules[n]
            if r.id not in locks.recipes:
                for o in r.out:
                    if o not in self.step and o not in without and not locks.token(o) and enabled(r, o):
                        got(o, n)
        for n, r in enumerate(rules):
            if not r.groups:
                fire(n)
        while True:
            while queue:
                t = queue.popleft()
                for n in users.get(t, ()):
                    for k, g in enumerate(rules[n].groups):
                        if k not in done[n] and t in g:
                            done[n].add(k)
                            left[n] -= 1
                            if left[n] == 0:
                                fire(n)
            if "minecraft:enchanting_table" not in self.step:
                return
            have = frozenset(v for b, vs in world.shelves.items() if b in self.step for v in vs if any(v))
            cap = max(c for c, needs in world.caps if needs <= self.step.keys())
            for t in sorted(pending):
                need = [float(x) for x in t[5:].split("/")]
                if (t, have) not in _ench_memo:
                    _ench_memo[(t, have)] = ench_ok(need, have)
                if _ench_memo[(t, have)] and need[0] <= cap:
                    pending.discard(t)
                    got(t, None)
            if not queue:
                return

    def __contains__(self, t):
        return t in self.step


class Checker:
    def __init__(self, world, plan):
        self.w, self.plan = world, plan
        self.ages = [a["n"] for a in plan["ages"]]
        self.last = max(self.ages)
        # Tier 0: recipes, mining, mobs. Tier 1: chest loot. Tier 2: bees, trades, luck.
        # A higher tier only counts for tokens that have no lower source even with everything open.
        none = Locks({"stages": []}, world, 99)
        self.tier_of = {t: 0 for t in Closure(world, none, lambda r, o: r.tier == 0).step}
        for tier in (1, 2):
            cur = Closure(world, none, lambda r, o: r.tier <= tier and self.tier_of.get(o, tier) >= r.tier)
            for t in cur.step:
                self.tier_of.setdefault(t, tier)
        world.rules = [x for r in world.rules for x in self.by_tier(r)]
        world.index()
        self.memo = {}

    def by_tier(self, r):
        """Split a rule by the tier of its results. A result only counts ingredients of its own tier or lower:
        netherite from salvaged loot armor does not open what needs ancient debris."""
        outs = collections.defaultdict(list)
        for o in r.out:
            outs[self.tier_of.get(o)].append(o)
        for t, out in outs.items():
            if t is None:
                yield r._replace(out=out)
            elif t >= r.tier:
                groups = [[o for o in g if self.tier_of.get(o, 9) <= t] for g in r.groups]
                if all(groups):
                    yield r._replace(out=out, groups=groups)

    def enabled(self, r, o):
        return self.tier_of.get(o, 0) >= r.tier

    def at(self, n, without=()):
        k = (n, tuple(without))
        if k not in self.memo:
            self.memo[k] = Closure(self.w, Locks(self.plan, self.w, n), self.enabled, set(without))
        return self.memo[k]

    def sure(self, n):
        """The closure without recipes whose condition could not be checked."""
        if ("sure", n) not in self.memo:
            self.memo["sure", n] = Closure(self.w, Locks(self.plan, self.w, n), lambda r, o: r.id not in self.w.assumed)
        return self.memo["sure", n]

    def known(self, t):
        return t in self.tier_of

    def missing(self, t):
        """Unknown tokens under an unknown token that nothing makes, or that only make each other."""
        seen, todo, leaves = set(), [t], {}
        while todo:
            x = todo.pop()
            if x in seen:
                continue
            seen.add(x)
            subs = [[o for o in g if o not in seen] for m in self.w.makers.get(x, ()) for g in self.w.rules[m].groups
                    if not any(self.known(o) for o in g)]
            if not subs:
                leaves[x] = 1
            for g in subs:
                todo += g
        return sorted(leaves)

    def first_age(self, t):
        return next((n for n in self.ages if t in self.at(n)), None)

    # ---- explaining

    def name(self, t):
        if t.startswith("dim:"):
            return {OVERWORLD: "the Overworld", NETHER: "the Nether", END: "the End"}.get(t[4:], t[4:])
        if t.startswith("ench:"):
            e, q, a, *_ = t[5:].split("/")
            return f"an enchanting table with {e} eterna, {q} quanta, {a} arcana"
        return t

    def lock_text(self, t, n):
        k = self.at(n).locks.token(t)
        return k and f"{self.name(t)} is locked until Age {k[1]} ({k[0]})"

    def blocking(self, t, n, seen=()):
        """Reason chain on the route that opens first. The last line is the lock or the missing source."""
        c = self.at(n)
        lock = self.lock_text(t, n)
        if lock:
            return [lock]
        if t in seen:
            return None
        if not self.known(t):
            return [f"{self.name(t)} has no known source"]
        late = self.first_age(t) or 99
        if t.startswith("ench:"):
            return [f"{self.name(t)} needs shelves, or an Apotheosis world tier (Eterna cap), that open in Age {late}"]
        best = None
        for m in self.w.makers.get(t, ()):
            r = self.w.rules[m]
            if not self.enabled(r, t):
                continue
            if r.id in c.locks.recipes:
                k = c.locks.recipes[r.id]
                cand = [f"{self.name(t)}: recipe {r.id} is locked until Age {k[1]} ({k[0]})"]
                best = cand if best is None else min(best, cand, key=len)
                continue
            # the group that opens last decides this recipe
            bad, age = None, 0
            for g in r.groups:
                a, o = min(((self.first_age(o) or 99, o) for o in g if self.known(o)), default=(100, None))
                if a > max(n, age):
                    bad, age = (g, o), a
            if bad is None or age > late:
                continue
            sub = self.blocking(bad[1], n, seen + (t,))
            if sub:
                more = f" (or {len(bad[0]) - 1} others)" if len(bad[0]) > 1 else ""
                cand = [f"{self.name(t)} needs {self.name(bad[1])}{more} [{r.id}]"] + sub
                best = cand if best is None else min(best, cand, key=len)
        return best

    def pick(self, g, c):
        return min((x for x in g if x in c), key=lambda x: c.step[x])

    def proof(self, t, n, depth=0, seen=None):
        c, seen = self.at(n), seen if seen is not None else set()
        r = c.by[t]
        r = self.w.rules[r] if r is not None else None
        head = "  " * depth + self.name(t)
        if r is None:
            return [head + "   <- shelves"]
        if t in seen:
            return [head + "   (see above)"]
        seen.add(t)
        out = [head + f"   <- {r.id} ({r.type})"]
        for g in r.groups if depth < 9 else []:
            o = self.pick(g, c)
            if not o.startswith("dim:"):
                out += self.proof(o, n, depth + 1, seen)
        return out

    def support(self, t, n):
        """Every token in the proof of t."""
        c, seen, todo = self.at(n), set(), [t]
        while todo:
            x = todo.pop()
            if x not in seen and x in c:
                seen.add(x)
                if c.by[x] is not None:
                    todo += [self.pick(g, c) for g in self.w.rules[c.by[x]].groups]
        return seen


# ---------------------------------------------------------------- tasks

class Report:
    def __init__(self, chk, allow):
        self.c, self.allow = chk, allow
        self.found = {"hard": [], "soft": [], "unknown": [], "promise": [], "accepted": []}
        self.targets = []                       # (where, age, token)
        self.used = set()

    def add(self, level, where, age, what, chain, first=None, optional=False):
        f = {"level": level, "where": where, "age": age, "what": what, "chain": chain,
             "possibleFrom": first, "optional": optional}
        for k, a in enumerate(self.allow):
            if (a["level"] == level and fnmatch.fnmatchcase(where, a["where"]) and fnmatch.fnmatchcase(what, a["what"])):
                self.used.add(k)
                f["accepted"], level = a["reason"], "accepted"
                break
        if f not in self.found[level]:
            self.found[level].append(f)

    def need(self, where, age, groups, optional=False, label=None):
        """Every group needs one obtainable option in this Age."""
        c = self.c.at(age)
        for g in groups:
            good = [o for o in g if o in c]
            if good:
                t = min(good, key=lambda o: (self.c.tier_of[o], c.step[o]))
                self.targets.append((where, age, t))
                if not any(o in self.c.sure(age) for o in g):
                    on = sorted({self.c.w.assumed[r.id] for x in self.c.support(t, age) if c.by[x] is not None
                                 for r in [self.c.w.rules[c.by[x]]] if r.id in self.c.w.assumed})
                    self.add("soft", where, age, t, ["rests on a recipe condition that was not checked: " + "; ".join(on)],
                             optional=optional)
                self.softer(where, age, t, g, optional)
                continue
            what = label or g[0]
            known = [(self.c.first_age(o) or 99, o) for o in g if self.c.known(o)]
            off = [o for o in g if o in self.c.w.off_out]
            if not known and off:
                i = self.c.w.off_out[off[0]]
                self.add("hard", where, age, what, [f"{off[0]}: its only recipe {i} is switched off: {self.c.w.off[i]}"],
                         optional=optional)
                continue
            if not known:
                self.add("unknown", where, age, what, ["no known source: " + ", ".join(g[:4])] + (
                    ["missing under it: " + ", ".join(self.c.missing(g[0])[:12])]), optional=optional)
                continue
            first, o = min(known)
            chain = self.c.blocking(o, age) or [f"{o}: no route found"]
            self.add("hard", where, age, what, chain, first if first < 99 else None, optional)

    def softer(self, where, age, t, group, optional):
        W, tier = self.c.w, self.c.tier_of[t]
        if t.startswith(("dim:", "loot:", "any:")):
            return
        makers = [W.rules[m] for m in W.makers[t]]
        if tier == 1:
            src = sorted({r.id.split(" ", 1)[1] for r in makers if r.type == "@loot"})
            if all(r.type in ("@loot", "@place", "@mine") for r in makers):
                why = "only from loot: " + ", ".join(src[:4]) + (f" and {len(src) - 4} more" if len(src) > 4 else "")
            elif any(r.type == "@hand" for r in makers) and all(r.type.startswith("@") for r in makers):
                why = "only from loot or a structure: " + makers[0].id
            else:
                c = self.c.at(age)
                base = [x for x in self.c.support(t, age) if c.by[x] is not None and self.c.tier_of[x] == 1
                        and W.rules[c.by[x]].type in ("@loot", "@hand") and x != t]
                why = ("its recipe needs something that only comes from loot: " + ", ".join(sorted(base)[:6]) if base else
                       "only from loot, or from a recipe that needs other loot: " + ", ".join(src[:4]))
            self.add("soft", where, age, t, [why], optional=optional)
        elif tier == 2:
            self.add("soft", where, age, t, ["only through bees, trades or luck"], optional=optional)
        elif not t.startswith("entity:"):
            kinds = {r.type for r in makers} - {"@loot", "@place", "@mine"}
            if kinds == {"@mob"} and not any(r.type == "@mine" and r.groups != [["block:" + t]] for r in makers):
                mobs = sorted({r.id[5:] for r in makers if r.type == "@mob"})
                self.add("soft", where, age, t, ["only a mob drop: " + ", ".join(mobs[:6])], optional=optional)
        if not optional:
            for b, why in W.sources["bosses"].items():
                if not any(o in self.c.at(age, (b,)) for o in group):
                    self.add("soft", where, age, t, [f"in this Age it needs a boss fight: {why}"], optional=optional)


def structure_ids(w, s, plan):
    """Structure ids behind an id or #tag."""
    if not s.startswith("#"):
        return [ns(s)]
    if s.startswith("#shared_ages:"):
        return [y for x in plan["structureTags"].get(s[13:], []) for y in structure_ids(w, x, plan)]
    return sorted(w.othertags["worldgen/structure"].get(ns(s[1:]), ()))


def dim_options(ids, dims_of):
    return sorted({"dim:" + d for i in ids for d in dims_of.get(i, ())})


def advancement_groups(w, plan, i, adv, problems):
    """Groups of tokens an advancement needs; hand table first, then the criteria in its JSON."""
    if i in adv:
        return [w.options(g) for g in adv[i]["needs"]]
    if i not in w.data["advancement"]:
        problems.append(i + ": not in any jar")
        return []
    j = w.data["advancement"][i][1]
    crit = {}
    for k, c in j["criteria"].items():
        t, cond, g = ns(c["trigger"]), c.get("conditions") or {}, []
        for d in dicts(cond):
            if "structures" in d:
                g.append(dim_options([y for x in as_list(d["structures"]) for y in structure_ids(w, x, plan)],
                                     w.structure_dims))
            if "biomes" in d:
                g.append(dim_options(w.biome_list(d["biomes"]), w.dim_of))
            if isinstance(d.get("dimension"), str):
                g.append(["dim:" + ns(d["dimension"])])
        s = t.split(":")[1]
        if s in ("inventory_changed", "consume_item", "filled_bucket", "using_item", "item_durability_changed",
                 "item_used_on_block", "player_interacted_with_entity"):
            for x in as_list(cond.get("items") or cond.get("item") or []):
                g.append(w.ing(x.get("items")))
            for d in dicts(cond.get("location", [])):
                if d.get("condition") == "minecraft:match_tool":
                    g.append(w.ing(d["predicate"].get("items")))
            for d in dicts([cond.get("player"), cond.get("entity")]):
                if isinstance(d.get("type"), str) and ns(d["type"]) in w.entities:
                    g.append(["entity:" + ns(d["type"])])
        elif s == "placed_block":
            g += [[ns(d["block"]) if ns(d["block"]) in w.items else "block:" + ns(d["block"])]
                  for d in dicts(cond) if isinstance(d.get("block"), str)]
        elif s == "recipe_crafted":
            for r in w.rules:
                if r.id == ns(cond["recipe_id"]):
                    g += [[o] for o in r.out[:1]] + r.groups
        elif s == "changed_dimension":
            g.append(["dim:" + ns(cond["to"])])
        elif s == "player_generates_container_loot":
            g.append(["loot:" + ns(cond["loot_table"])])
        elif s == "player_killed_entity":
            g.append(["entity:" + ns(d["type"]) for d in dicts(cond)
                      if isinstance(d.get("type"), str) and ns(d["type"]) in w.entities])
        elif s != "location" or not g:
            problems.append(f"{i}: trigger {t} is not understood, add it to deadlock_advancements.json")
        crit[k] = [x for x in g if x]
    out = []
    for r in j.get("requirements") or [[k] for k in crit]:
        if len(r) == 1:
            out += crit[r[0]]
        elif all(crit[k] for k in r):
            tok = "any:" + i + "#" + r[0]
            for k in r:                             # one synthetic token, made by any of the criteria
                w.rule(f"criterion {k} of {i}", "@criterion", crit[k], [tok])
            out.append([tok])
    return out


def materials(chk):
    """Raw materials of a locked dimension: from which Age, and the route when it is not the dimension itself."""
    out = []
    for d, lst in chk.w.sources["dimension_materials"].items():
        opens = chk.first_age("dim:" + d) or 99
        for x in lst:
            n = chk.first_age(x)
            r = n and n < opens and chk.w.rules[chk.at(n).by[x]]
            out.append({"item": x, "dimension": d, "dimensionOpens": opens, "from": n, "onlyLoot": chk.tier_of.get(x) == 1,
                        "earlyRoute": r and r.id + ": " + " + ".join(chk.pick(g, chk.at(n)) for g in r.groups)})
    return out


def check(w, chk, plan, adv, allow, groups_of):
    rep = Report(chk, allow)
    age_of = {q["key"]: q["age"] for q in plan["quests"]}
    for q in plan["quests"]:
        n, k, opt = q["age"], q["key"], q.get("optional", False)

        def place(what, ids, dims_of):
            g = dim_options(ids, dims_of)
            if g:
                rep.need(k, n, [g], opt, label=what)
            else:
                rep.add("unknown", k, n, what, ["its dimension is not known"], optional=opt)
        for dep in q.get("deps", []):
            if age_of.get(dep, 0) > n:
                rep.add("hard", k, n, "dependency " + dep, [f"{dep} is a quest of Age {age_of[dep]}"], age_of[dep], opt)
        for t in q["tasks"]:
            y = t["type"]
            if y == "item":
                rep.need(k, n, [[t["item"]]], opt)
            elif y == "advancement":
                rep.need(k, n, groups_of[t["advancement"]], opt, label="advancement " + t["advancement"])
            elif y == "dimension":
                rep.need(k, n, [["dim:" + t["dimension"]]], opt)
            elif y == "structure":
                ids = structure_ids(w, t["structure"], plan)
                place("structure " + t["structure"], ids, w.structure_dims)
                if ids and all(i in chk.at(n).locks.structures for i in ids):
                    rep.add("hard", k, n, "structure " + t["structure"], ["all its structures are locked"], optional=opt)
            elif y == "biome":
                place("biome " + t["biome"], w.biome_list(t["biome"]), w.dim_of)
            elif y == "kill" and not t["entity"].startswith("#"):
                rep.need(k, n, [["entity:" + t["entity"]]], opt)
            elif y == "observation" and t.get("observe") in ("block", "entity_type"):
                x = t["target"]
                rep.need(k, n, [["block:" + x if t["observe"] == "block" else "entity:" + x]], opt)
        for r in q.get("rewards", []):
            if r.get("item") and chk.at(n).locks.token(r["item"]):
                rep.add("hard", k, n, "reward " + r["item"], [chk.lock_text(r["item"], n)])
    for a in plan["ages"]:
        for d, e in (a.get("donations") or {}).items():
            rep.need(f"age.{a['n']}#donate:{d}", a["n"] - 1, [[e["item"]]], label=f"{e['goal']} {e['item']}")
    # unlock promises: free from Age N on, but not obtainable until later
    for s in plan["stages"]:
        n = s.get("opensInAge")
        for i in sorted(Locks({"stages": [dict(s, opensInAge=None)]}, w, 0).items) if n else []:
            if i in chk.at(n) or i not in w.items or chk.at(n).locks.token(i) or not chk.known(i):
                continue
            rep.add("promise", "stage " + s["stage"], n, i, chk.blocking(i, n) or ["no route found"], chk.first_age(i))
    return rep


# ---------------------------------------------------------------- main

def script_recipes(folders):
    """Files of KubeJS that touch recipes, tags or loot. They are named in the report, not run."""
    out = []
    for base in folders:
        for d, _, fs in os.walk(base):
            for f in fs:
                if f.endswith((".js", ".ts")):
                    p = os.path.join(d, f)
                    with open(p, encoding="utf-8", errors="replace") as h:
                        if re.search(r"ServerEvents\.(recipes|afterRecipes|tags)|LootJS", h.read()):
                            out.append(p.replace(os.sep, "/"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", default=os.path.join(HERE, "out", "plan.json"))
    ap.add_argument("--registry", default=os.path.join(ROOT, "docs", "registry"))
    ap.add_argument("--server", default=default_server(), help="folder with mods/, config/ and libraries/")
    ap.add_argument("--data", action="append", metavar="DIR",
                    help="datapack data folder; repeatable, the last one wins (default: kubejs/data of the server and of the repo)")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "quest-deadlock"))
    ap.add_argument("--fresh", action="store_true", help="read the jars again")
    ap.add_argument("--json", metavar="FILE", help="write the findings as JSON, - for stdout")
    ap.add_argument("--explain", metavar="ITEM", help="an item id or another token, such as fluid:minecraft:lava")
    ap.add_argument("--age", type=int, help="with --explain: only this Age")
    ap.add_argument("--leaves", action="store_true", help="raw materials under all quest tasks, with their source")
    ap.add_argument("--types", action="store_true", help="list the recipe types and what they need")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    plan = read_json(a.plan)
    spec = os.path.join(HERE, "spec")
    newer = [os.path.relpath(os.path.join(d, f), HERE) for d, _, fs in os.walk(spec) for f in fs
             if os.path.getmtime(os.path.join(d, f)) > os.path.getmtime(a.plan)]
    extra = [p for p in a.data or (os.path.join(a.server, "kubejs", "data"), os.path.join(ROOT, "kubejs", "data"))
             if os.path.isdir(p)]
    raw = load_raw(a.server, extra, a.cache, a.fresh)
    w = World(raw, a.registry, a.server)
    adv = read_json(os.path.join(HERE, "deadlock_advancements.json"))
    problems = []
    groups_of = {i: advancement_groups(w, plan, i, adv, problems) for i in sorted(
        {t["advancement"] for q in plan["quests"] for t in q["tasks"] if t["type"] == "advancement"})}
    w.index()
    chk = Checker(w, plan)

    if a.explain:
        t = a.explain
        for n in [a.age] if a.age else chk.ages:
            if t in chk.at(n):
                print(f"Age {n}: {t} is obtainable")
                print("\n".join("  " + x for x in chk.proof(t, n)))
                break
            print(f"Age {n}: {t} is NOT obtainable")
            for x in chk.blocking(t, n) or ["no route found"]:
                print("  " + x)
        return 0
    if a.types:
        for t, n in w.handled.most_common():
            e = w.stations["types"].get(t)
            print(f"{n:6} {t}\t" + ("generic" if not e else json.dumps(e.get("needs", []))))
        return 0

    rep = check(w, chk, plan, adv, read_json(os.path.join(HERE, "deadlock_allow.json"))["accepted"], groups_of)
    if a.leaves:
        leaf = collections.defaultdict(set)
        for where, n, t in rep.targets:
            for x in chk.support(t, n):
                r = chk.at(n).by[x]
                if r is not None and w.rules[r].type in ("@mine", "@mob", "@loot", "@world", "@spawn", "@hand"):
                    leaf[(x, w.rules[r].id, " ".join(g[0] for g in w.rules[r].groups))].add(where)
        for k, ws in sorted(leaf.items()):
            print("\t".join(k) + f"\t{len(ws)}\t{sorted(ws)[0]}")
        return 0

    F = rep.found
    mats = materials(chk)
    data = {"findings": F, "problems": problems, "specNewerThanPlan": newer, "dimensionMaterials": mats,
            "unusedAllow": [x for k, x in enumerate(rep.allow) if k not in rep.used],
            "genericTypes": dict(w.generic), "skippedTypes": dict(w.skipped),
            "assumedTrueConditions": dict(w.unknown_conditions), "glyphsWithUnknownTier": sorted(w.unknown_tiers), "recipesOffInTheGame": w.off,
            "scriptsThatChangeRecipes": script_recipes([os.path.join(ROOT, "kubejs"), os.path.join(a.server, "kubejs")]),
            "brokenFiles": raw["broken"],
            "counts": {"recipes": len(w.data["recipe"]), "quests": len(plan["quests"]),
                       "obtainable": {n: sum(1 for t in chk.at(n).step if t in w.items) for n in chk.ages}}}
    if a.json:
        s = json.dumps(data, indent=1, ensure_ascii=False)
        if a.json == "-":
            print(s)
            return 1 if F["hard"] else 0
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(s + "\n")
    c = data["counts"]
    print(f"{c['recipes']} recipes, {c['quests']} quests. Obtainable items per Age: "
          + ", ".join(f"{n}: {v}" for n, v in c["obtainable"].items()))
    for title, lst in (("HARD DEADLOCKS", F["hard"]),
                       ("UNKNOWN (no source found, add it to deadlock_sources.json)", F["unknown"]),
                       ("UNLOCKED BEFORE IT CAN BE MADE", F["promise"]), ("SOFT WARNINGS", F["soft"])):
        print(f"\n== {title}: {len(lst)}")
        for f in lst:
            print(f"- {f['where']} (Age {f['age']}{', optional' if f['optional'] else ''}): {f['what']}"
                  + (f"  -> possible from Age {f['possibleFrom']}" if f["possibleFrom"] else ""))
            for x in f["chain"]:
                print("    " + x)
    print("\n== NETHER AND END MATERIALS THAT OPEN BEFORE THEIR DIMENSION")
    for m in mats:
        if m["earlyRoute"]:
            print(f"- {m['item']}: Age {m['from']}, {chk.name('dim:' + m['dimension'])} opens in Age {m['dimensionOpens']}"
                  f"{' (loot)' if m['onlyLoot'] else ''} [{m['earlyRoute']}]")
    print(f"\n== ACCEPTED (deadlock_allow.json): {len(F['accepted'])}")
    for f in F["accepted"]:
        print(f"- {f['where']}: {f['what']}: {f['accepted']}")
    for title, v in (("WARNING: these spec files are newer than the plan, run build.py first", newer), ("Problems", problems), ("Unused allow entries", data["unusedAllow"]),
                     ("Recipe types read generically", data["genericTypes"]),
                     ("Glyphs with unknown tier (tier 1 assumed)", data["glyphsWithUnknownTier"]),
                     ("Conditions that are not read", data["assumedTrueConditions"]),
                     ("Recipes left out because the running game did not load them", [len(w.off)]),
                     ("KubeJS scripts that change recipes, tags or loot", data["scriptsThatChangeRecipes"])):
        if v:
            print(f"\n{title}: " + (", ".join(f"{k} ({n})" for k, n in v.items()) if isinstance(v, dict)
                                    else "; ".join(str(x) for x in v)))
    return 1 if F["hard"] else 0


if __name__ == "__main__":
    sys.exit(main())
