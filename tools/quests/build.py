"""Shared Ages quest generator.

Reads the spec in tools/quests/spec/ and writes the quest book, the History Stages locks, the
structure tags and the Age rules for the KubeJS script. The spec reference is README.md next to
this file.

    python -I tools/quests/build.py              validate, then write all files and refresh packwiz
    python -I tools/quests/build.py --check      validate and compare with the files on disk, write nothing
    python -I tools/quests/build.py --selftest   run the validator tests
    python -I tools/quests/build.py --no-refresh write, but do not run packwiz refresh

Standard library only. Output is deterministic: the same spec, ids.json and registry give
byte-identical files.
"""
import argparse
import copy
import difflib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

ID_RE = re.compile(r'^06E[0-9A-F]{13}$')
RL_RE = re.compile(r'^[a-z0-9_.-]+:[a-z0-9_./-]+$')
NAME_RE = re.compile(r'^[a-z0-9_]+$')
QUEST_KEY_RE = re.compile(r'^([a-z0-9_]+)\.([a-z0-9_]+)$')
FILE_ID = '0000000000000001'
INF = 10 ** 9

# Layout, in quest-book grid units.
X_STEP = 2.0
Y_STEP = 2.0
BAND_GAP = 2.0          # extra room between two Age blocks
LINK_GAP = 2.5          # the Age link stands this far above the first row
LADDER_STEP = 3.0
LINE_MAX_AGES = 1       # a dependency line may reach this many Ages back; longer ones are hidden
LAYOUT_ROWS = 6         # rows of a path chapter
LAYOUT_PASSES = 30
LAYOUT_W_BEHIND = 40.0  # a line that runs behind another quest
LAYOUT_W_CROSS = 14.0   # two lines that cross
LAYOUT_W_LENGTH = 2.0   # per grid unit a line leaves its row
LAYOUT_W_CENTRE = 0.3   # per row away from the middle
SIZES = {'normal': 1.0, 'big': 1.5}

LOCK_LIST_FIELDS = ['items', 'tags', 'mods', 'mod_exceptions', 'recipes', 'dimensions', 'structures']
ENTITY_LOCKS = ['attacklock', 'interactionlock', 'spawnlock']
UNLOCK_ACTIONS = {'equip', 'attack', 'place', 'break', 'pickup', 'trade', 'use', 'loot', 'recipe', 'gui', 'icon'}
OBSERVE_TYPES = ['block', 'block_tag', 'block_state', 'block_entity', 'block_entity_type', 'entity_type', 'entity_type_tag']
NUMBER_WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}

TASK_FIELDS = {
    'item': ({'item'}, {'count'}),
    'kill': ({'entity', 'count'}, set()),
    'structure': ({'structure'}, set()),
    'dimension': ({'dimension'}, set()),
    'advancement': ({'advancement'}, {'criterion'}),
    'biome': ({'biome'}, set()),
    'stat': ({'stat', 'value'}, set()),
    'checkmark': (set(), set()),
    'observation': ({'observe', 'target'}, {'ticks'}),
    'colony': ({'metric'}, {'value', 'building', 'research'}),
    'script': ({'check', 'title', 'icon'}, {'value'}),
}
# Script task: what shared_ages.js measures by itself, and the default value.
SCRIPT_CHECKS = {'gather': 1, 'glide': 30, 'updraft': 5, 'places': 3, 'voyage': 200}
# Colony task: fields per metric (required, allowed). The script reads the tags, see render_task.
COLONY_METRICS = {
    'citizens': ({'value'}, set()),
    'building': ({'building', 'value'}, set()),
    'research': ({'research'}, set()),
}
COLONY_MAX_LEVEL = 5
COLONY_MAX_CITIZENS = 250  # MineColonies default maxcitizenpercolony
TASK_COMMON = {'type', 'title', 'icon', 'key'}
QUEST_REQUIRED = {'key', 'age', 'title', 'goal', 'howto', 'points', 'icon', 'deps', 'tasks'}
QUEST_OPTIONAL = {'note', 'subtitle', 'size', 'optional', 'start', 'x', 'y', 'rewards'}
AGE1_FIELDS = ({'n', 'name', 'icon', 'text'}, {'subtitle', 'summary', 'unlocks', 'rewards'})
AGE_FIELDS = ({'n', 'name', 'icon', 'stage', 'points', 'paths', 'minPathPoints',
               'donations', 'summary', 'unlocks', 'locks'}, {'subtitle', 'text', 'alsoOpens', 'contributors', 'rewards'})
TEAM_DEFAULT = {'name': 'The Server', 'color': '#FFAA00'}
COLOR_RE = re.compile(r'^#[0-9A-Fa-f]{6}$')


class SpecError(Exception):
    pass


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        if msg not in self.warnings:
            self.warnings.append(msg)


# ---------------------------------------------------------------- registry

class Registry:
    """Ids from docs/registry. A kind whose file is missing is None and is not checked."""

    def __init__(self, folder, colony=None):
        self.folder = Path(folder) if folder else None
        self.items = self.entities = self.dimensions = self.structures = None
        self.advancements = self.biomes = self.blocks = self.mods = self.item_tags = None
        # From tools/quests/colony.json: building name -> {id, title}, research id -> title.
        self.colony_buildings = self.colony_research = None
        if colony and Path(colony).is_file():
            data = read_json(colony)
            self.colony_buildings = data.get('buildings')
            self.colony_research = data.get('research')
        if not self.folder or not self.folder.is_dir():
            return
        self.items = self._tsv('items.tsv', lambda v: v)
        self.entities = self._set('entities.txt')
        self.dimensions = self._set('dimensions.txt')
        self.structures = self._tsv('structures.tsv', lambda v: set(v.split()))
        self.advancements = self._tsv('advancements.tsv', lambda v: v)
        self.biomes = self._set('biomes.txt')
        self.blocks = self._set('blocks.txt')
        mods = self._tsv('mods.txt', lambda v: v)
        self.mods = set(mods) if mods is not None else None
        self.item_tags = self._tsv('item_tags.tsv', lambda v: set(v.split()))

    def _lines(self, name):
        path = self.folder / name
        if not path.is_file():
            return None
        return [line for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]

    def _set(self, name):
        lines = self._lines(name)
        return None if lines is None else {line.strip() for line in lines}

    def _tsv(self, name, conv):
        lines = self._lines(name)
        if lines is None:
            return None
        out = {}
        for line in lines:
            key, _, value = line.partition('\t')
            out[key.strip()] = conv(value.strip())
        return out

    @property
    def present(self):
        return self.items is not None

    def structure_tags(self):
        if self.structures is None:
            return None
        tags = set()
        for t in self.structures.values():
            tags |= t
        return tags


# ---------------------------------------------------------------- spec loading

def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except json.JSONDecodeError as e:
        raise SpecError(f'{path}: not valid JSON: {e}')


def load_spec(spec_dir):
    spec_dir = Path(spec_dir)
    if not (spec_dir / 'ages.json').is_file():
        raise SpecError(f'{spec_dir / "ages.json"} not found')
    spec = {'ages_file': read_json(spec_dir / 'ages.json'), 'quest_files': {}, 'structure_tags': {}}
    qdir = spec_dir / 'quests'
    if qdir.is_dir():
        for f in sorted(qdir.glob('*.json')):
            spec['quest_files'][f.stem] = read_json(f)
    tags = spec_dir / 'structure_tags.json'
    if tags.is_file():
        spec['structure_tags'] = read_json(tags)
    return spec


def load_ids(path):
    path = Path(path)
    return read_json(path) if path.is_file() else {}


# ---------------------------------------------------------------- validation helpers

def check_fields(obj, required, optional, where, rep):
    if not isinstance(obj, dict):
        rep.error(f'{where}: must be an object')
        return False
    for f in sorted(required - obj.keys()):
        rep.error(f'{where}: missing field "{f}"')
    for f in sorted(obj.keys() - required - optional):
        hint = difflib.get_close_matches(f, sorted(required | optional), 1)
        rep.error(f'{where}: unknown field "{f}"' + (f' (did you mean "{hint[0]}"?)' if hint else ''))
    return not (required - obj.keys())


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_int(v, where, rep, minimum=0):
    if not is_int(v) or v < minimum:
        rep.error(f'{where}: must be a whole number >= {minimum}, got {json.dumps(v)}')
        return False
    return True


def check_text(v, where, rep, allow_empty=False):
    if not isinstance(v, str) or (not allow_empty and not v.strip()):
        rep.error(f'{where}: must be a non-empty string')
        return False
    if '\n' in v or '\r' in v or '\t' in v:
        rep.error(f'{where}: no line breaks or tabs allowed (use a list of lines where the field allows it)')
        return False
    if v.lstrip().startswith(('{', '[')):
        rep.error(f'{where}: must not start with "{{" or "[" (FTB Quests reads that as JSON text)')
        return False
    return True


def check_rl(v, where, rep, tag_ok=False):
    if not isinstance(v, str):
        rep.error(f'{where}: must be a string id like "minecraft:stone"')
        return False
    body = v[1:] if tag_ok and v.startswith('#') else v
    if not RL_RE.match(body):
        rep.error(f'{where}: "{v}" is not a valid id' + (' or #tag' if tag_ok else '') + ' (lower case namespace:path)')
        return False
    return True


class IdChecker:
    def __init__(self, reg, rep):
        self.reg = reg
        self.rep = rep

    def check(self, kind, value, where, known):
        if known is None:
            self.rep.warn(f'registry list for {kind} not found, {kind} ids unchecked')
            return
        if value not in known:
            hint = difflib.get_close_matches(value, list(known), 1, 0.75)
            self.rep.error(f'{where}: unknown {kind} "{value}"' + (f' (did you mean "{hint[0]}"?)' if hint else ''))

    def item(self, v, where):
        self.check('item', v, where, self.reg.items)

    def entity(self, v, where):
        self.check('entity', v, where, self.reg.entities)

    def dimension(self, v, where):
        self.check('dimension', v, where, self.reg.dimensions)

    def block(self, v, where):
        self.check('block', v, where, self.reg.blocks)

    def advancement(self, v, where):
        self.check('advancement', v, where, self.reg.advancements)

    def biome(self, v, where):
        if v.startswith('#'):
            return  # no biome tag list in the dump
        self.check('biome', v, where, self.reg.biomes)

    def structure(self, v, where, custom_tags):
        if v.startswith('#'):
            tag = v[1:]
            if tag in custom_tags:
                return
            self.check('structure tag', tag, where, self.reg.structure_tags())
        else:
            self.check('structure', v, where, None if self.reg.structures is None else set(self.reg.structures))


# ---------------------------------------------------------------- model

def build_model(spec, reg, rep):
    """Validates the spec and returns a normalised model, or None after a fatal error."""
    ids_check = IdChecker(reg, rep)
    af = spec['ages_file']
    if not check_fields(af, {'book', 'paths', 'ages'}, {'flight', 'stages'}, 'ages.json', rep):
        return None
    book = af['book']
    team = dict(TEAM_DEFAULT)
    if check_fields(book, {'title', 'chapter', 'icon'}, {'team'}, 'ages.json book', rep):
        check_text(book['title'], 'ages.json book.title', rep)
        check_text(book['chapter'], 'ages.json book.chapter', rep)
        if check_rl(book['icon'], 'ages.json book.icon', rep):
            ids_check.item(book['icon'], 'ages.json book.icon')
        if 'team' in book and check_fields(book['team'], set(), {'name', 'color'}, 'ages.json book.team', rep):
            if 'name' in book['team'] and check_text(book['team']['name'], 'ages.json book.team.name', rep):
                team['name'] = book['team']['name']
            if 'color' in book['team']:
                if not isinstance(book['team']['color'], str) or not COLOR_RE.match(book['team']['color']):
                    rep.error('ages.json book.team.color: a colour like "#FFAA00"')
                else:
                    team['color'] = book['team']['color']

    # paths
    paths = []
    if not isinstance(af['paths'], list) or not af['paths']:
        rep.error('ages.json paths: must be a non-empty list')
        return None
    for i, p in enumerate(af['paths']):
        where = f'ages.json paths[{i}]'
        if not check_fields(p, {'id', 'title', 'icon'}, set(), where, rep):
            continue
        if not isinstance(p['id'], str) or not NAME_RE.match(p['id']):
            rep.error(f'{where}: id must use only a-z, 0-9 and _')
            continue
        if p['id'] in ('ages',):
            rep.error(f'{where}: "ages" is reserved for the Ages chapter')
        if any(q['id'] == p['id'] for q in paths):
            rep.error(f'{where}: duplicate path id "{p["id"]}"')
            continue
        check_text(p['title'], where + '.title', rep)
        if check_rl(p['icon'], where + '.icon', rep):
            ids_check.item(p['icon'], where + '.icon')
        paths.append(p)
    if len(paths) not in (3, 4):
        rep.warn(f'ages.json: {len(paths)} paths; the design expects 3 or 4')
    path_ids = [p['id'] for p in paths]

    # stages: own stages of the Ages plus standalone ones
    stages = {}

    def check_locks(locks, where):
        if not isinstance(locks, dict):
            rep.error(f'{where}: must be an object')
            return {}
        check_fields(locks, set(), set(LOCK_LIST_FIELDS) | {'entities'}, where, rep)
        for f in LOCK_LIST_FIELDS:
            vals = locks.get(f, [])
            if not isinstance(vals, list):
                rep.error(f'{where}.{f}: must be a list')
                continue
            for j, v in enumerate(vals):
                w = f'{where}.{f}[{j}]'
                if f == 'items':
                    if isinstance(v, dict):
                        if check_fields(v, {'id'}, {'unlock_actions'}, w, rep):
                            if check_rl(v['id'], w + '.id', rep):
                                ids_check.item(v['id'], w)
                            ua = v.get('unlock_actions', [])
                            if not isinstance(ua, list) or any(a not in UNLOCK_ACTIONS for a in ua):
                                rep.error(f'{w}.unlock_actions: allowed values are {", ".join(sorted(UNLOCK_ACTIONS))}')
                    elif check_rl(v, w, rep):
                        ids_check.item(v, w)
                elif f == 'mods':
                    if not isinstance(v, str) or not NAME_RE.match(v):
                        rep.error(f'{w}: a mod is a namespace like "create"')
                    else:
                        ids_check.check('mod', v, w, reg.mods)
                elif f == 'tags':
                    if check_rl(v, w, rep):
                        ids_check.check('item tag', v, w, None if reg.item_tags is None else set(reg.item_tags))
                elif f == 'mod_exceptions':
                    if check_rl(v, w, rep):
                        ids_check.item(v, w)
                elif f == 'dimensions':
                    if check_rl(v, w, rep):
                        ids_check.dimension(v, w)
                elif f == 'structures':
                    if check_rl(v, w, rep, tag_ok=True):
                        ids_check.structure(v, w, set(spec['structure_tags']))
                elif f == 'recipes':
                    check_rl(v, w, rep)
        ent = locks.get('entities', {})
        if not isinstance(ent, dict):
            rep.error(f'{where}.entities: must be an object with {", ".join(ENTITY_LOCKS)}')
        else:
            check_fields(ent, set(), set(ENTITY_LOCKS), where + '.entities', rep)
            for k in ENTITY_LOCKS:
                for j, v in enumerate(ent.get(k, []) if isinstance(ent.get(k, []), list) else []):
                    if check_rl(v, f'{where}.entities.{k}[{j}]', rep):
                        ids_check.entity(v, f'{where}.entities.{k}[{j}]')
        return locks

    for i, s in enumerate(af.get('stages', [])):
        where = f'ages.json stages[{i}]'
        if not check_fields(s, {'stage', 'name', 'icon', 'locks'}, set(), where, rep):
            continue
        if not isinstance(s['stage'], str) or not NAME_RE.match(s['stage']):
            rep.error(f'{where}.stage: use only a-z, 0-9 and _')
            continue
        if s['stage'] in stages:
            rep.error(f'{where}: duplicate stage "{s["stage"]}"')
        check_text(s['name'], where + '.name', rep)
        if check_rl(s['icon'], where + '.icon', rep):
            ids_check.item(s['icon'], where + '.icon')
        stages[s['stage']] = {'stage': s['stage'], 'name': s['name'], 'icon': s['icon'],
                              'locks': check_locks(s['locks'], where + '.locks'), 'age': None}

    # ages
    ages = []
    raw_ages = af['ages']
    if not isinstance(raw_ages, list) or not raw_ages:
        rep.error('ages.json ages: must be a non-empty list')
        return None
    for i, a in enumerate(raw_ages):
        where = f'ages.json ages[{i}]'
        n = a.get('n') if isinstance(a, dict) else None
        if n != i + 1:
            rep.error(f'{where}: "n" must be {i + 1} (Ages are numbered 1, 2, 3 ... without gaps, in order)')
        first = i == 0
        req, opt = AGE1_FIELDS if first else AGE_FIELDS
        if not check_fields(a, req, opt, f'{where} (Age {i + 1})', rep):
            continue
        where = f'Age {i + 1}'
        check_text(a['name'], where + '.name', rep)
        if check_rl(a['icon'], where + '.icon', rep):
            ids_check.item(a['icon'], where + '.icon')
        for f in ('subtitle', 'summary'):
            if f in a:
                check_text(a[f], f'{where}.{f}', rep)
        if 'text' in a:
            if not isinstance(a['text'], list):
                rep.error(f'{where}.text: must be a list of lines ("" = empty line)')
            else:
                for j, line in enumerate(a['text']):
                    check_text(line, f'{where}.text[{j}]', rep, allow_empty=True)
        unlocks = a.get('unlocks', {})
        if not isinstance(unlocks, dict):
            rep.error(f'{where}.unlocks: must be an object path -> list of strings')
            unlocks = {}
        for p, lst in unlocks.items():
            if p not in path_ids:
                rep.error(f'{where}.unlocks: unknown path "{p}" (paths: {", ".join(path_ids)})')
            if not isinstance(lst, list):
                rep.error(f'{where}.unlocks.{p}: must be a list of strings')
                continue
            for j, s in enumerate(lst):
                check_text(s, f'{where}.unlocks.{p}[{j}]', rep)
        age = {'n': i + 1, 'name': a['name'], 'icon': a['icon'], 'subtitle': a.get('subtitle'),
               'summary': a.get('summary', ''), 'text': a.get('text', []), 'unlocks': unlocks,
               'rewards': check_rewards(a, where, rep, ids_check)}
        if not first:
            for p in path_ids:
                if not unlocks.get(p):
                    rep.warn(f'{where}: unlocks nothing listed for path "{p}" (every Age should give every path something)')
            st = a['stage']
            if not isinstance(st, str) or not NAME_RE.match(st):
                rep.error(f'{where}.stage: use only a-z, 0-9 and _')
            elif st in stages:
                rep.error(f'{where}.stage: stage "{st}" is already used')
            else:
                stages[st] = {'stage': st, 'name': a['name'], 'icon': a['icon'],
                              'locks': check_locks(a['locks'], where + '.locks'), 'age': i + 1}
            for f in ('points', 'minPathPoints'):
                check_int(a[f], f'{where}.{f}', rep, 1)
            if 'contributors' in a:
                rep.warn(f'{where}.contributors: ignored; everyone is in one server team now, so there is no donor rule')
            if check_int(a['paths'], f'{where}.paths', rep, 1) and a['paths'] > len(path_ids):
                rep.error(f'{where}.paths: {a["paths"]} is more than the {len(path_ids)} paths that exist')
            don = a['donations']
            if not isinstance(don, dict):
                rep.error(f'{where}.donations: must be an object key -> {{item, goal}}')
                don = {}
            for k, d in don.items():
                w = f'{where}.donations.{k}'
                if not NAME_RE.match(k):
                    rep.error(f'{w}: the key must use only a-z, 0-9 and _ (players may type it in /ages donate)')
                if check_fields(d, {'item', 'goal'}, {'name'}, w, rep):
                    if check_rl(d['item'], w + '.item', rep):
                        ids_check.item(d['item'], w + '.item')
                    check_int(d['goal'], w + '.goal', rep, 1)
                    if 'name' in d:
                        check_text(d['name'], w + '.name', rep)
            also = a.get('alsoOpens', [])
            if not isinstance(also, list):
                rep.error(f'{where}.alsoOpens: must be a list of stage names')
                also = []
            age.update({'stage': a['stage'], 'points': a['points'], 'paths': a['paths'],
                        'minPathPoints': a['minPathPoints'],
                        'donations': don, 'alsoOpens': also})
        ages.append(age)
    if rep.errors:
        return None

    # standalone stages opened by an Age
    for age in ages[1:]:
        for s in age['alsoOpens']:
            if s not in stages:
                rep.error(f'Age {age["n"]}.alsoOpens: unknown stage "{s}" (define it in "stages")')
            elif stages[s]['age'] is not None and stages[s]['age'] != age['n']:
                if stages[s]['age'] < age['n']:
                    rep.error(f'Age {age["n"]}.alsoOpens: stage "{s}" is already opened by Age {stages[s]["age"]}')
            else:
                stages[s]['age'] = age['n']
    for s in stages.values():
        if s['age'] is None:
            s['age'] = INF
            rep.info.append(f'stage "{s["stage"]}" is not opened by any Age (open it with /history global unlock {s["stage"]})')

    # flight
    flight = af.get('flight', {'stage': '', 'effects': []})
    if check_fields(flight, {'stage', 'effects'}, set(), 'ages.json flight', rep):
        if flight['stage'] not in stages:
            rep.error(f'ages.json flight.stage: unknown stage "{flight["stage"]}"')
        if not isinstance(flight['effects'], list):
            rep.error('ages.json flight.effects: must be a list of effect ids')
        else:
            for j, e in enumerate(flight['effects']):
                check_rl(e, f'ages.json flight.effects[{j}]', rep)

    # structure tags
    stags = spec['structure_tags']
    if not isinstance(stags, dict):
        rep.error('structure_tags.json: must be an object name -> list of structure ids')
        stags = {}
    for name, members in stags.items():
        if not NAME_RE.match(name):
            rep.error(f'structure_tags.json "{name}": the name must use only a-z, 0-9 and _')
        if not isinstance(members, list) or not members:
            rep.error(f'structure_tags.json "{name}": must be a non-empty list')
            continue
        for v in members:
            if check_rl(v, f'structure_tags.json {name}', rep, tag_ok=True):
                if v.startswith('#'):
                    ids_check.check('structure tag', v[1:], f'structure_tags.json {name}', reg.structure_tags())
                elif reg.structures is not None and v not in reg.structures:
                    rep.warn(f'structure_tags.json {name}: "{v}" is not in the registry (kept as optional)')
    custom_tags = {f'shared_ages:{n}' for n in stags}

    # quests
    quests = []
    seen_keys = {}
    max_age = len(ages)
    for fname, qf in spec['quest_files'].items():
        where = f'quests/{fname}.json'
        if not check_fields(qf, {'path', 'quests'}, set(), where, rep):
            continue
        if qf['path'] != fname:
            rep.error(f'{where}: "path" is "{qf["path"]}" but the file name says "{fname}"')
        if qf['path'] not in path_ids:
            rep.error(f'{where}: unknown path "{qf["path"]}" (paths: {", ".join(path_ids)})')
            continue
        if not isinstance(qf['quests'], list):
            rep.error(f'{where}: "quests" must be a list')
            continue
        for i, q in enumerate(qf['quests']):
            qw = f'{where} quest {i + 1}'
            if isinstance(q, dict) and isinstance(q.get('key'), str):
                qw = f'{q["key"]}'
            if not check_fields(q, QUEST_REQUIRED, QUEST_OPTIONAL, qw, rep):
                continue
            key = q['key']
            m = QUEST_KEY_RE.match(key) if isinstance(key, str) else None
            if not m:
                rep.error(f'{where} quest {i + 1}: key "{key}" must look like "<path>.<name>" (a-z, 0-9, _)')
                continue
            if m.group(1) != qf['path']:
                rep.error(f'{qw}: key must start with "{qf["path"]}."')
            if key in seen_keys:
                rep.error(f'{qw}: duplicate key (also in {seen_keys[key]})')
                continue
            seen_keys[key] = where
            if check_int(q['age'], qw + '.age', rep, 1) and q['age'] > max_age:
                rep.error(f'{qw}.age: Age {q["age"]} does not exist (last Age is {max_age})')
            for f in ('title', 'goal', 'howto'):
                check_text(q[f], f'{qw}.{f}', rep)
            for f in ('note', 'subtitle'):
                if f in q:
                    check_text(q[f], f'{qw}.{f}', rep)
            if isinstance(q.get('goal'), str) and not q['goal'].rstrip().endswith(('.', '!', '?')):
                rep.warn(f'{qw}.goal: end the sentence with a full stop')
            check_int(q['points'], qw + '.points', rep, 0)
            if check_rl(q['icon'], qw + '.icon', rep):
                ids_check.item(q['icon'], qw + '.icon')
            if q.get('size', 'normal') not in SIZES:
                rep.error(f'{qw}.size: must be "normal" or "big"')
            for f in ('optional', 'start'):
                if f in q and not isinstance(q[f], bool):
                    rep.error(f'{qw}.{f}: must be true or false')
            if ('x' in q) != ('y' in q):
                rep.error(f'{qw}: give both "x" and "y", or neither')
            for f in ('x', 'y'):
                if f in q and (not isinstance(q[f], (int, float)) or isinstance(q[f], bool)):
                    rep.error(f'{qw}.{f}: must be a number')
            if not isinstance(q['deps'], list) or not all(isinstance(d, str) for d in q['deps']):
                rep.error(f'{qw}.deps: must be a list of quest keys')
                q = dict(q, deps=[])
            if len(set(q['deps'])) != len(q['deps']):
                rep.error(f'{qw}.deps: a key is listed twice')
            tasks = check_tasks(q, qw, rep, ids_check, custom_tags)
            rewards = check_rewards(q, qw, rep, ids_check)
            quests.append({
                'key': key, 'path': qf['path'], 'age': q['age'], 'title': q['title'], 'goal': q['goal'],
                'howto': q['howto'], 'note': q.get('note'), 'subtitle': q.get('subtitle'),
                'points': q['points'], 'icon': q['icon'], 'deps': list(q['deps']), 'tasks': tasks,
                'rewards': rewards, 'size': q.get('size', 'normal'), 'optional': q.get('optional', False),
                'start': q.get('start', False), 'x': q.get('x'), 'y': q.get('y'), 'file': where,
            })
    if rep.errors:
        return None

    model = {'book': book, 'team': team, 'paths': paths, 'ages': ages, 'stages': stages, 'flight': flight,
             'quests': quests, 'structure_tags': stags}
    check_graph(model, rep)
    if rep.errors:
        return None
    check_locks_safety(model, reg, rep)
    check_balance(model, rep)
    for p in path_ids:
        starts = [q for q in quests if q['path'] == p and q['start']]
        if len(starts) != 1 and any(q['path'] == p for q in quests):
            rep.warn(f'path "{p}": {len(starts)} quests have "start": true; there should be exactly one')
        for q in starts:
            if q['age'] != 1:
                rep.warn(f'{q["key"]}: a "start" quest should be in Age 1')
    return model


def check_tasks(q, qw, rep, ids_check, custom_tags):
    tasks = q['tasks']
    if not isinstance(tasks, list) or not tasks:
        rep.error(f'{qw}.tasks: needs at least one task')
        return []
    out = []
    keys = set()
    for i, t in enumerate(tasks):
        tw = f'{qw} task {i + 1}'
        if not isinstance(t, dict) or t.get('type') not in TASK_FIELDS:
            rep.error(f'{tw}: "type" must be one of {", ".join(TASK_FIELDS)}')
            continue
        req, opt = TASK_FIELDS[t['type']]
        if not check_fields(t, req | {'type'}, opt | (TASK_COMMON - {'type'}), tw, rep):
            continue
        tkey = t.get('key', str(i + 1))
        if 'key' in t and (not isinstance(t['key'], str) or not NAME_RE.match(t['key']) or t['key'].isdigit()):
            rep.error(f'{tw}.key: use a-z, 0-9 and _, and not only digits')
        if tkey in keys:
            rep.error(f'{tw}: duplicate task key "{tkey}"')
        keys.add(tkey)
        if 'title' in t:
            check_text(t['title'], tw + '.title', rep)
        if 'icon' in t and check_rl(t['icon'], tw + '.icon', rep):
            ids_check.item(t['icon'], tw + '.icon')
        ty = t['type']
        if ty == 'item':
            if isinstance(t['item'], str) and t['item'].startswith('#'):
                rep.error(f'{tw}.item: item tags need FTB Filter System, which is not in the pack; use one item id')
            elif check_rl(t['item'], tw + '.item', rep):
                ids_check.item(t['item'], tw + '.item')
            if 'count' in t:
                check_int(t['count'], tw + '.count', rep, 1)
        elif ty == 'kill':
            if check_rl(t['entity'], tw + '.entity', rep, tag_ok=True) and not t['entity'].startswith('#'):
                ids_check.entity(t['entity'], tw + '.entity')
            check_int(t['count'], tw + '.count', rep, 1)
        elif ty == 'structure':
            if check_rl(t['structure'], tw + '.structure', rep, tag_ok=True):
                ids_check.structure(t['structure'], tw + '.structure', custom_tags)
        elif ty == 'dimension':
            if check_rl(t['dimension'], tw + '.dimension', rep):
                ids_check.dimension(t['dimension'], tw + '.dimension')
        elif ty == 'advancement':
            if check_rl(t['advancement'], tw + '.advancement', rep):
                ids_check.advancement(t['advancement'], tw + '.advancement')
            if 'criterion' in t:
                check_text(t['criterion'], tw + '.criterion', rep)
        elif ty == 'biome':
            if check_rl(t['biome'], tw + '.biome', rep, tag_ok=True):
                ids_check.biome(t['biome'], tw + '.biome')
        elif ty == 'stat':
            check_rl(t['stat'], tw + '.stat', rep)
            check_int(t['value'], tw + '.value', rep, 1)
        elif ty == 'observation':
            if t['observe'] not in OBSERVE_TYPES:
                rep.error(f'{tw}.observe: must be one of {", ".join(OBSERVE_TYPES)}')
            elif check_rl(t['target'], tw + '.target', rep):
                if t['observe'] == 'block':
                    ids_check.block(t['target'], tw + '.target')
                elif t['observe'] == 'entity_type':
                    ids_check.entity(t['target'], tw + '.target')
            if 'ticks' in t:
                check_int(t['ticks'], tw + '.ticks', rep, 0)
        elif ty == 'colony':
            t = check_colony_task(t, tw, rep, ids_check.reg)
            if t is None:
                continue
        elif ty == 'script':
            if t['check'] not in SCRIPT_CHECKS:
                rep.error(f'{tw}.check: must be one of {", ".join(SCRIPT_CHECKS)}')
                continue
            value = t.get('value', SCRIPT_CHECKS[t['check']])
            if not check_int(value, tw + '.value', rep, 1):
                continue
            t = dict(t, _tags=['ages_script', f'check={t["check"]}', f'value={value}'], _title=t['title'], _max=value)
        out.append(dict(t, key=tkey))
    return out


def check_colony_task(t, tw, rep, reg):
    """Checks a colony task and returns it with the resolved fields the renderer needs
    (_tags, _title, _max), or None after an error."""
    metric = t['metric']
    if metric not in COLONY_METRICS:
        rep.error(f'{tw}.metric: must be one of {", ".join(COLONY_METRICS)}')
        return None
    req, opt = COLONY_METRICS[metric]
    ok = True
    for f in sorted(req - t.keys()):
        rep.error(f'{tw}: metric "{metric}" needs the field "{f}"')
        ok = False
    for f in sorted(({'value', 'building', 'research'} - req - opt) & t.keys()):
        rep.error(f'{tw}: field "{f}" does not belong to metric "{metric}"')
        ok = False
    if not ok:
        return None
    if 'icon' not in t:
        rep.warn(f'{tw}: give a colony task an "icon" (for example the hut item)')
    tags = ['ages_colony', f'metric={metric}']
    if metric == 'citizens':
        if not check_int(t['value'], tw + '.value', rep, 1):
            return None
        if t['value'] > COLONY_MAX_CITIZENS:
            rep.warn(f'{tw}.value: {t["value"]} citizens is more than MineColonies allows by default ({COLONY_MAX_CITIZENS})')
        title = f'Colony: {t["value"]} citizens'
        maximum = t['value']
    elif metric == 'building':
        b = t['building']
        level = t['value']
        if not is_int(level) or not 1 <= level <= COLONY_MAX_LEVEL:
            rep.error(f'{tw}.value: a building level is a whole number from 1 to {COLONY_MAX_LEVEL}, got {json.dumps(level)}')
            return None
        if not isinstance(b, str) or not NAME_RE.match(b):
            rep.error(f'{tw}.building: the MineColonies building name without namespace, like "townhall", got {json.dumps(b)}')
            return None
        known = reg.colony_buildings
        if known is None:
            rep.warn('tools/quests/colony.json not found, colony building and research names unchecked')
            bid, bname = f'minecolonies:{b}', ' '.join(w.capitalize() for w in b.split('_'))
        elif b not in known:
            hint = difflib.get_close_matches(b, list(known), 1, 0.6)
            rep.error(f'{tw}.building: unknown colony building "{b}"' + (f' (did you mean "{hint[0]}"?)' if hint else '') +
                      '; the names are in tools/quests/colony.json')
            return None
        else:
            bid, bname = known[b]['id'], known[b]['title']
        tags += [f'building={bid}', f'value={level}']
        title = f'{bname} level {level}'
        maximum = level
    else:
        r = t['research']
        if not check_rl(r, tw + '.research', rep):
            return None
        known = reg.colony_research
        if known is None:
            rep.warn('tools/quests/colony.json not found, colony building and research names unchecked')
            rname = r.split('/')[-1].replace('_', ' ').capitalize()
        elif r not in known:
            hint = difflib.get_close_matches(r, list(known), 1, 0.6)
            rep.error(f'{tw}.research: unknown research "{r}"' + (f' (did you mean "{hint[0]}"?)' if hint else '') +
                      '; research ids look like "minecolonies:civilian/keen" and are in tools/quests/colony.json')
            return None
        else:
            rname = known[r]
        tags += [f'research={r}', 'value=1']
        title = f'Research: {rname}'
        maximum = 1
    if metric == 'citizens':
        tags.append(f'value={t["value"]}')
    return dict(t, _tags=tags, _title=title, _max=maximum)


def check_rewards(q, qw, rep, ids_check):
    rewards = q.get('rewards', [])
    if not isinstance(rewards, list):
        rep.error(f'{qw}.rewards: must be a list')
        return []
    out = []
    for i, r in enumerate(rewards):
        rw = f'{qw} reward {i + 1}'
        if not check_fields(r, {'type', 'item'}, {'count', 'for'}, rw, rep):
            continue
        if r['type'] != 'item':
            rep.error(f'{rw}.type: only "item" rewards are supported')
            continue
        if check_rl(r['item'], rw + '.item', rep):
            ids_check.item(r['item'], rw + '.item')
        if 'count' in r:
            check_int(r['count'], rw + '.count', rep, 1)
        if r.get('for', 'server') not in ('server', 'everyone'):
            rep.error(f'{rw}.for: must be "server" (one claim, for the group) or "everyone" (one claim per player)')
        out.append(dict(r, key=f'r{i + 1}'))
    return out


def reward_lines(rewards, reg):
    """The item rewards as lines of the quest text."""
    lines = []
    for who, label in (('everyone', '&aFor every player'), ('server', '&aFor the shared chest (one claim)')):
        items = [f'{r.get("count", 1)} {item_name(r["item"], reg)}' for r in rewards if r.get('for', 'server') == who]
        if items:
            lines.append(f'{label}: {", ".join(items)}')
    return lines


def render_rewards(rewards, key, ids):
    out = []
    for r in rewards:
        rr = {'id': ids.get(f'{key}#{r["key"]}'), 'item': {'count': 1, 'id': r['item']}}
        if r.get('count', 1) > 1:
            rr['count'] = r['count']
        # Rewards are claimed once per team by default (data.snbt), and the server is one team.
        if r.get('for') == 'everyone':
            rr['team_reward'] = False
        rr['type'] = 'item'
        out.append(rr)
    return out


def check_graph(model, rep):
    by_key = {q['key']: q for q in model['quests']}
    for q in model['quests']:
        for d in q['deps']:
            if d not in by_key:
                hint = difflib.get_close_matches(d, list(by_key), 1)
                rep.error(f'{q["key"]}.deps: unknown quest "{d}"' + (f' (did you mean "{hint[0]}"?)' if hint else ''))
            elif by_key[d]['age'] > q['age']:
                rep.error(f'{q["key"]}.deps: "{d}" is in Age {by_key[d]["age"]}, later than this quest (Age {q["age"]})')
            elif d == q['key']:
                rep.error(f'{q["key"]}.deps: a quest cannot depend on itself')
    if rep.errors:
        return
    state = {}

    def visit(k, stack):
        state[k] = 1
        stack.append(k)
        for d in by_key[k]['deps']:
            if state.get(d) == 1:
                cyc = stack[stack.index(d):] + [d]
                rep.error('dependency cycle: ' + ' -> '.join(cyc))
            elif d not in state:
                visit(d, stack)
        stack.pop()
        state[k] = 2

    for k in by_key:
        if k not in state:
            visit(k, [])


# ---------------------------------------------------------------- lock safety

class Locks:
    """When things become available: the Age whose stages unlock them (1 = never locked)."""

    def __init__(self, model, reg):
        self.items = {}       # item id -> list of (age, stage)
        self.tags = []        # (tag, age, stage, members or None)
        self.mods = []        # (namespace, exceptions, age, stage)
        self.dimensions = {}
        self.structures = {}
        self.entities = {}
        for s in model['stages'].values():
            age, name, lk = s['age'], s['stage'], s['locks']
            for v in lk.get('items', []):
                iid = v['id'] if isinstance(v, dict) else v
                self.items.setdefault(iid, []).append((age, name))
            for t in lk.get('tags', []):
                members = reg.item_tags.get(t) if reg.item_tags is not None else None
                self.tags.append((t, age, name, members))
            exc = set(lk.get('mod_exceptions', []))
            for m in lk.get('mods', []):
                self.mods.append((m, exc, age, name))
            for d in lk.get('dimensions', []):
                self.dimensions.setdefault(d, []).append((age, name))
            for st in lk.get('structures', []):
                self.structures.setdefault(st, []).append((age, name))
            ent = lk.get('entities', {})
            for kind in ('attacklock', 'spawnlock'):
                for e in ent.get(kind, []):
                    self.entities.setdefault(e, []).append((age, name))
        self.unresolved_tags = [t for t, _, _, m in self.tags if m is None]

    @staticmethod
    def _worst(found):
        return max(found) if found else (1, None)

    def item(self, iid):
        found = list(self.items.get(iid, []))
        for t, age, name, members in self.tags:
            if members and iid in members:
                found.append((age, f'{name} (tag {t})'))
        ns = iid.split(':', 1)[0]
        for m, exc, age, name in self.mods:
            if ns == m and iid not in exc:
                found.append((age, f'{name} (mod {m})'))
        return self._worst(found)


def age_label(age):
    return 'no Age (never opened)' if age >= INF else f'Age {age}'


def check_locks_safety(model, reg, rep):
    lk = Locks(model, reg)
    for t in lk.unresolved_tags:
        rep.warn(f'lock tag "{t}" cannot be resolved without docs/registry/item_tags.tsv; quests are not checked against it')
    for q in model['quests']:
        n = q['age']

        def bad(what, when):
            age, stage = when
            if age > n:
                rep.error(f'{q["key"]} (Age {n}): {what} stays locked until {age_label(age)} by stage "{stage}"')
        for t in q['tasks']:
            ty = t['type']
            if ty == 'item':
                bad(f'task item "{t["item"]}"', lk.item(t['item']))
            elif ty == 'dimension':
                bad(f'dimension "{t["dimension"]}"', lk._worst(lk.dimensions.get(t['dimension'], [])))
            elif ty == 'structure':
                bad(f'structure "{t["structure"]}"', lk._worst(lk.structures.get(t['structure'], [])))
            elif ty == 'kill':
                bad(f'entity "{t["entity"]}"', lk._worst(lk.entities.get(t['entity'], [])))
        for r in q['rewards']:
            bad(f'reward item "{r["item"]}"', lk.item(r['item']))
    for age in model['ages'][1:]:
        for r in age['rewards']:
            when, stage = lk.item(r['item'])
            if when > age['n']:
                rep.error(f'Age {age["n"]}: reward item "{r["item"]}" is locked until {age_label(when)} (stage "{stage}")')
        for k, d in age['donations'].items():
            when, stage = lk.item(d['item'])
            if when >= age['n']:
                rep.error(f'Age {age["n"]} donation "{k}": "{d["item"]}" stays locked until {age_label(when)} '
                          f'by stage "{stage}", so it cannot be handed in before Age {age["n"]} opens')


# ---------------------------------------------------------------- balance

def age_stats(model):
    path_ids = [p['id'] for p in model['paths']]
    out = []
    for age in model['ages']:
        n = age['n']
        before = [q for q in model['quests'] if q['age'] < n]
        per_path = {p: sum(q['points'] for q in before if q['path'] == p) for p in path_ids}
        counts = {p: sum(1 for q in before if q['path'] == p) for p in path_ids}
        total = sum(per_path.values())
        st = {'age': n, 'questsBefore': counts, 'pointsBefore': per_path, 'pointsBeforeTotal': total,
              'questsIn': {p: sum(1 for q in model['quests'] if q['age'] == n and q['path'] == p) for p in path_ids},
              'pointsIn': {p: sum(q['points'] for q in model['quests'] if q['age'] == n and q['path'] == p) for p in path_ids}}
        if n > 1:
            st['pointsDemanded'] = age['points']
            st['share'] = round(age['points'] / total, 4) if total else None
            st['pathsReachingMin'] = sum(1 for p in path_ids if per_path[p] >= age['minPathPoints'])
        out.append(st)
    return out


def check_balance(model, rep):
    stats = age_stats(model)
    prev = None
    for age, st in zip(model['ages'], stats):
        if age['n'] == 1:
            continue
        w = f'Age {age["n"]}'
        total = st['pointsBeforeTotal']
        if total < age['points']:
            rep.error(f'{w}: needs {age["points"]} points, but quests of earlier Ages give only {total}')
        elif st['share'] < 0.15 or st['share'] > 0.85:
            rep.warn(f'{w}: demands {st["share"]:.0%} of the {total} points available before it (aim for 15%-85%)')
        if st['pathsReachingMin'] < age['paths']:
            rep.error(f'{w}: needs {age["paths"]} paths with {age["minPathPoints"]}+ points, but only '
                      f'{st["pathsReachingMin"]} paths can reach that before {w} '
                      f'(available: {", ".join(f"{p} {v}" for p, v in st["pointsBefore"].items())})')
        if age['minPathPoints'] * age['paths'] > age['points']:
            rep.warn(f'{w}: paths x minPathPoints ({age["paths"]} x {age["minPathPoints"]}) is more than the points goal')
        if prev is not None:
            if age['points'] <= prev['points']:
                rep.error(f'{w}: points ({age["points"]}) must be higher than Age {prev["n"]} ({prev["points"]}); points never reset')
            if age['minPathPoints'] < prev['minPathPoints']:
                rep.warn(f'{w}: minPathPoints is lower than in Age {prev["n"]}')
        prev = age


def summary_table(model):
    stats = age_stats(model)
    path_ids = [p['id'] for p in model['paths']]
    head = ['Age', 'goal', 'avail', 'share', 'paths'] + [f'{p[:10]}' for p in path_ids] + ['quests', 'donations']
    rows = []
    for age, st in zip(model['ages'], stats):
        quests_in = sum(st['questsIn'].values())
        if age['n'] == 1:
            rows.append([1, '-', '-', '-', '-'] + ['-'] * len(path_ids) + [quests_in, '-'])
            continue
        share = f'{st["share"]:.0%}' if st['share'] is not None else '-'
        don = ', '.join(f'{d["goal"]} {d["item"].split(":")[1]}' for d in age['donations'].values())
        rows.append([age['n'], age['points'], st['pointsBeforeTotal'], share,
                     f'{age["paths"]}x{age["minPathPoints"]}'] +
                    [f'{st["pointsBefore"][p]}/{sum(1 for q in model["quests"] if q["age"] < age["n"] and q["path"] == p)}q'
                     for p in path_ids] + [quests_in, don])
    table = [head] + [[str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in table) for i in range(len(head))]
    lines = ['  '.join(c.ljust(w) for c, w in zip(r, widths)).rstrip() for r in table]
    lines.insert(1, '  '.join('-' * w for w in widths))
    lines.append('avail = points from quests of earlier Ages; per path: points/quests available before the Age; '
                 'quests = quests that open in the Age')
    return '\n'.join(lines)


# ---------------------------------------------------------------- ids

class Ids:
    def __init__(self, table, rep):
        self.table = dict(table)
        self.new = []
        seen = {}
        for k, v in self.table.items():
            if not isinstance(v, str) or not ID_RE.match(v):
                rep.error(f'ids.json: "{k}" has a bad id "{v}" (16 hex digits starting with 06E, upper case)')
            elif v in seen:
                rep.error(f'ids.json: "{k}" and "{seen[v]}" share the id {v}')
            else:
                seen[v] = k
        self.used = set(seen)

    def get(self, key):
        if key not in self.table:
            nums = [int(v, 16) for v in self.table.values() if isinstance(v, str) and ID_RE.match(v)]
            nxt = max(nums + [0x06E1000000000100]) + 1
            new = f'{nxt:016X}'
            self.table[key] = new
            self.new.append(key)
        return self.table[key]

    def dump(self):
        items = sorted(self.table.items(), key=lambda kv: (kv[1], kv[0]))
        return '{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in items) + '\n}\n'


# ---------------------------------------------------------------- SNBT

class D(float):
    pass


class L(int):
    pass


def snbt_str(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def snbt_scalar(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, D):
        return (f'{float(v):.1f}' if float(v).is_integer() else repr(float(v))) + 'd'
    if isinstance(v, L):
        return f'{int(v)}L'
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return snbt_str(v)
    raise TypeError(v)


def is_inline(v):
    if isinstance(v, dict):
        return all(is_inline(x) for x in v.values())
    if isinstance(v, list):
        return all(not isinstance(x, (dict, list)) for x in v)
    return True


def snbt(v, indent=0):
    tabs = '\t' * indent
    if isinstance(v, dict):
        if is_inline(v) and indent > 0:
            return '{ ' + ', '.join(f'{k}: {snbt(x, indent)}' for k, x in v.items()) + ' }'
        lines = [f'{tabs}\t{k}: {snbt(v[k], indent + 1)}' for k in sorted(v)]
        return '{\n' + '\n'.join(lines) + f'\n{tabs}}}'
    if isinstance(v, list):
        if not v:
            return '[ ]'
        if is_inline(v):
            return '[' + ' '.join(snbt_scalar(x) for x in v) + ']'
        return '[\n' + '\n'.join(f'{tabs}\t{snbt(x, indent + 1)}' for x in v) + f'\n{tabs}]'
    return snbt_scalar(v)


def lang_snbt(entries):
    out = ['{']
    for k in sorted(entries):
        v = entries[k]
        if isinstance(v, list):
            out.append(f'\t{k}: [')
            out += [f'\t\t{snbt_str(line)}' for line in v]
            out.append('\t]')
        else:
            out.append(f'\t{k}: {snbt_str(v)}')
    out.append('}')
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- layout

def boxes_overlap(a, b):
    ax, ay, asz = a
    bx, by, bsz = b
    gap = (asz + bsz) / 2
    return abs(ax - bx) < gap and abs(ay - by) < gap


def _seg_hits_box(p, q, c, half):
    """True when the segment p-q passes through the square with centre c and half-size half."""
    t0, t1 = 0.0, 1.0
    for d, s, lo, hi in ((q[0] - p[0], p[0], c[0] - half, c[0] + half), (q[1] - p[1], p[1], c[1] - half, c[1] + half)):
        if abs(d) < 1e-9:
            if s <= lo or s >= hi:
                return False
            continue
        a, b = (lo - s) / d, (hi - s) / d
        if a > b:
            a, b = b, a
        t0, t1 = max(t0, a), min(t1, b)
        if t0 >= t1:
            return False
    return True


def _segs_cross(a, b, c, d):
    def side(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    if a == c or a == d or b == c or b == d:
        return False
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def drawn_deps(model):
    """{quest key: [deps whose line is drawn]}. A line is drawn between two quests of the same
    chapter, unless another dependency already implies it (A -> B -> C makes A -> C redundant) or it
    would span more than LINE_MAX_AGES Ages. Hidden lines still show while the mouse is on the quest."""
    by_key = {q['key']: q for q in model['quests']}
    memo = {}

    def ancestors(k):
        if k not in memo:
            memo[k] = set()
            for d in by_key[k]['deps']:
                memo[k] |= {d} | ancestors(d)
        return memo[k]
    out = {}
    for q in model['quests']:
        keep = []
        for d in q['deps']:
            dq = by_key[d]
            if dq['path'] != q['path']:
                continue
            if any(d in ancestors(o) for o in q['deps'] if o != d):
                continue
            if q['age'] - dq['age'] > LINE_MAX_AGES:
                continue
            keep.append(d)
        out[q['key']] = keep
    return out


def layout_path(path_id, model):
    """Places the quests of one path chapter. Returns ({key: (x, y)}, [band dicts]).

    The chapter reads from left to right: one block of columns per Age. In a block a quest stands
    right of the quests it depends on. Only dependencies between quests are drawn (the line to the
    Age quest is hidden), so the rows are chosen to keep those lines short, free of crossings and
    never behind another quest.
    """
    quests = [q for q in model['quests'] if q['path'] == path_id]
    by_key = {q['key']: q for q in quests}
    order_of = {q['key']: i for i, q in enumerate(quests)}
    size_of = {q['key']: SIZES[q['size']] for q in quests}
    pos = {}
    manual = []
    for q in quests:
        if q['x'] is not None:
            pos[q['key']] = (float(q['x']), float(q['y']))
            manual.append((float(q['x']), float(q['y']), SIZES[q['size']]))
    drawn = drawn_deps(model)
    edges = [(d, q['key']) for q in quests for d in drawn[q['key']]]
    parents = {q['key']: [d for d in q['deps'] if d in by_key] for q in quests}
    children = {q['key']: [] for q in quests}
    for a, b in edges:
        children[a].append(b)

    # --- columns: each Age is a block; a quest is right of its parents of the same Age
    bands = []
    cell = {}      # key -> (band index, column in band, row)
    taken = {}     # (band index, column, row) -> key
    x0 = 0.0
    centre = (LAYOUT_ROWS - 1) / 2
    for age in model['ages']:
        band = [q for q in quests if q['age'] == age['n'] and q['x'] is None]
        if not band and not any(q['age'] == age['n'] for q in quests):
            continue
        bi = len(bands)
        in_band = {q['key'] for q in band}
        fill = {}
        col_of = {}
        blocked = set()   # cells under a manual quest, filled in once the band's x is known

        def room(c):
            return fill.get(c, 0) < LAYOUT_ROWS

        def topo(k, seen):
            if k in seen:
                return
            seen[k] = True
            for d in parents[k]:
                if d in in_band:
                    topo(d, seen)
            chain = any(d in in_band for d in parents[k]) or any(c in in_band for c in children[k])
            if not chain:
                return
            c = max((col_of[d] + 1 for d in parents[k] if d in in_band), default=0)
            while not room(c):
                c += 1
            col_of[k] = c
            fill[c] = fill.get(c, 0) + 1
        seen = {}
        for q in band:
            topo(q['key'], seen)
        loose = [q['key'] for q in band if q['key'] not in col_of]
        ncols = max(max(col_of.values(), default=-1) + 1, -(-len(band) // LAYOUT_ROWS), 1)
        for k in loose:
            # a quest that follows one of an earlier Age stands in the first column, the others fill up
            cands = sorted(range(ncols), key=lambda c: (fill.get(c, 0) if not parents[k] else c, c))
            c = next((c for c in cands if room(c)), None)
            if c is None:
                c = ncols
                ncols += 1
            col_of[k] = c
            fill[c] = fill.get(c, 0) + 1

        def xy(c, r, x0=x0):
            return (x0 + c * X_STEP, r * Y_STEP)
        for c in range(ncols):
            for r in range(LAYOUT_ROWS):
                if any(boxes_overlap(xy(c, r) + (1.5,), m) for m in manual):
                    blocked.add((c, r))
        # first rows: near the parents, else near the middle
        for k in sorted(col_of, key=lambda k: (col_of[k], order_of[k])):
            c = col_of[k]
            ps = [pos[d][1] / Y_STEP for d in parents[k] if d in pos]
            want = sum(ps) / len(ps) if ps else centre
            rows = [r for r in range(LAYOUT_ROWS) if (bi, c, r) not in taken and (c, r) not in blocked]
            if not rows:   # a manual quest took the room: open a new column
                c = ncols
                ncols += 1
                col_of[k] = c
                rows = list(range(LAYOUT_ROWS))
            r = min(rows, key=lambda r: (abs(r - want), r))
            taken[(bi, c, r)] = k
            cell[k] = (bi, c, r)
            pos[k] = xy(c, r)
        bands.append({'age': age['n'], 'x': x0, 'y': 0.0, 'columns': ncols, 'loose': set(loose), 'blocked': blocked,
                      'linkX': x0 + (ncols - 1) * X_STEP / 2, 'linkY': -LINK_GAP})
        x0 += ncols * X_STEP + BAND_GAP

    # --- rows: move and swap quests while that makes the lines better
    keys = list(cell)
    half = {k: size_of[k] / 2 + 0.15 for k in pos}

    def local_cost(moved):
        inc = [e for e in edges if e[0] in moved or e[1] in moved]
        inc_set = set(inc)
        cost = 0.0
        for i, (a, b) in enumerate(inc):
            pa, pb = pos[a], pos[b]
            cost += abs(pa[0] - pb[0]) * 0.15 + abs(pa[1] - pb[1]) * LAYOUT_W_LENGTH
            for k in pos:
                if k != a and k != b and _seg_hits_box(pa, pb, pos[k], half[k]):
                    cost += LAYOUT_W_BEHIND
            for e in edges:
                if e in inc_set:
                    continue
                if _segs_cross(pa, pb, pos[e[0]], pos[e[1]]):
                    cost += LAYOUT_W_CROSS
            for e in inc[i + 1:]:
                if _segs_cross(pa, pb, pos[e[0]], pos[e[1]]):
                    cost += LAYOUT_W_CROSS
        for k in moved:
            cost += abs(cell[k][2] - centre) * LAYOUT_W_CENTRE
            for e in edges:
                if e not in inc_set and _seg_hits_box(pos[e[0]], pos[e[1]], pos[k], half[k]):
                    cost += LAYOUT_W_BEHIND
        return cost

    def put(k, target):
        bi, c, r = target
        cell[k] = target
        taken[target] = k
        pos[k] = (bands[bi]['x'] + c * X_STEP, r * Y_STEP)

    def try_move(k, target, accept):
        """Moves k to the cell (swapping with a quest that is there). accept(delta) decides."""
        here = cell[k]
        b = bands[here[0]]
        if target == here or (target[1], target[2]) in b['blocked']:
            return None
        other = taken.get(target)
        if other is not None and target[1] != here[1] and (other not in b['loose'] or k not in b['loose']):
            return None
        moved = {k} if other is None else {k, other}
        before = local_cost(moved)
        del taken[here]
        put(k, target)
        if other is not None:
            put(other, here)
        delta = local_cost(moved) - before
        if accept(delta):
            return delta
        if other is None:
            del taken[target]
        put(k, here)
        if other is not None:
            put(other, target)
        return None

    def cells_for(k):
        bi, c, r = cell[k]
        cols = range(bands[bi]['columns']) if k in bands[bi]['loose'] else [c]
        return [(bi, c2, r2) for c2 in cols for r2 in range(LAYOUT_ROWS)]

    for _ in range(LAYOUT_PASSES):
        improved = False
        for k in keys:
            for target in cells_for(k):
                if try_move(k, target, lambda delta: delta < -1e-6) is not None:
                    improved = True
        # swap two whole rows of an Age block: untangles what single moves cannot
        for bi, b in enumerate(bands):
            if b['blocked']:
                continue
            for r1 in range(LAYOUT_ROWS):
                for r2 in range(r1 + 1, LAYOUT_ROWS):
                    row1 = [(c, taken[(bi, c, r1)]) for c in range(b['columns']) if (bi, c, r1) in taken]
                    row2 = [(c, taken[(bi, c, r2)]) for c in range(b['columns']) if (bi, c, r2) in taken]
                    moved = {k for _, k in row1 + row2}
                    if not moved:
                        continue

                    def swap(a, ra, c_, rb):
                        for c, k in a:
                            del taken[(bi, c, ra)]
                        for c, k in c_:
                            del taken[(bi, c, rb)]
                        for c, k in a:
                            put(k, (bi, c, rb))
                        for c, k in c_:
                            put(k, (bi, c, ra))
                    before = local_cost(moved)
                    swap(row1, r1, row2, r2)
                    if local_cost(moved) < before - 1e-6:
                        improved = True
                    else:
                        swap(row2, r1, row1, r2)
        if not improved:
            break
    for b in bands:
        del b['loose'], b['blocked']
    return pos, bands


# ---------------------------------------------------------------- rendering

def item_name(item, reg, override=None):
    if override:
        return override
    if reg.items and reg.items.get(item):
        return reg.items[item]
    return ' '.join(w.capitalize() for w in item.split(':', 1)[1].split('/')[-1].split('_'))


def ledger_kinds(age):
    return ['points', 'paths'] + [f'donate:{k}' for k in age['donations']]


def age_desc(age, paths):
    if age['n'] == 1:
        return list(age['text'])
    lines = []
    if age['summary']:
        lines += [age['summary'], '']
    word = NUMBER_WORDS.get(age['paths'], str(age['paths']))
    lines += ['&lGoal:&r fill every bar below, together with the whole server.', '', '&lHow to:&r']
    step = 1
    if age['paths'] > 1:
        lines.append(f'{step}. Finish quests in at least {word} different paths. A path counts once it has given {age["minPathPoints"]} points.')
    else:
        lines.append(f'{step}. Finish quests in any path. A path counts once it has given {age["minPathPoints"]} points.')
    step += 1
    if age['donations']:
        lines.append(f'{step}. Hand in the items: carry them, open the item below and press Submit, or just click it. '
                     f'The items are taken from your inventory. Everyone hands in for the whole server.')
        step += 1
    if age['text']:
        lines += [''] + list(age['text'])
    if any(age['unlocks'].get(p['id']) for p in paths):
        lines += ['', '&lUnlocks:&r']
        for p in paths:
            if age['unlocks'].get(p['id']):
                lines.append(f'- {p["title"]}: {", ".join(age["unlocks"][p["id"]])}')
    return lines


def quest_desc(q, reg):
    lines = [f'&lGoal:&r {q["goal"]}', '', f'&lHow to:&r {q["howto"]}']
    if q['note']:
        lines += ['', q['note']]
    footer = []
    if q['points'] > 0:
        footer.append(f'&bReward: {q["points"]} Age Points for the server')
    footer += reward_lines(q['rewards'], reg)
    if q['age'] > 1:
        footer.append(f'&7Opens in Age {q["age"]}.')
    if footer:
        lines += [''] + footer
    return lines


def render_task(t, tid):
    out = {'id': tid}
    ty = t['type']
    if 'icon' in t:
        out['icon'] = {'id': t['icon']}
    if ty == 'item':
        out['item'] = {'count': 1, 'id': t['item']}
        if t.get('count', 1) > 1:
            out['count'] = L(t['count'])
    elif ty == 'kill':
        if t['entity'].startswith('#'):
            out['entity'] = 'minecraft:zombie'  # ignored while entityTypeTag is set
            out['entityTypeTag'] = t['entity'][1:]
        else:
            out['entity'] = t['entity']
        out['value'] = L(t['count'])
    elif ty == 'structure':
        out['structure'] = t['structure']
    elif ty == 'dimension':
        out['dimension'] = t['dimension']
    elif ty == 'advancement':
        out['advancement'] = t['advancement']
        out['criterion'] = t.get('criterion', '')
    elif ty == 'biome':
        out['biome'] = t['biome']
    elif ty == 'stat':
        out['stat'] = t['stat']
        out['value'] = t['value']
    elif ty == 'observation':
        out['observation_type'] = t['observe']
        out['timer'] = L(t.get('ticks', 0))
        out['to_observe'] = t['target']
    elif ty in ('colony', 'script'):
        # A custom task: shared_ages.js finds it by the "ages_colony" or "ages_script" tag and sets its maximum and
        # check. FTB Quests loads tags as plain strings; only its editor limits them to a-z0-9_.
        out['tags'] = list(t['_tags'])
        out['type'] = 'custom'
        return out
    out['type'] = ty
    return out


def render(model, reg, ids):
    """Returns ({relative path: text}, plan)."""
    files = {}
    lang = {}
    paths = model['paths']
    path_ids = [p['id'] for p in paths]
    book = model['book']
    age_qid = {a['n']: ids.get(f'age.{a["n"]}') for a in model['ages']}
    qid = {q['key']: ids.get(q['key']) for q in model['quests']}
    lang[f'file.{FILE_ID}.title'] = book['title']

    # --- ages chapter
    cid = ids.get('chapter.ages')
    lang[f'chapter.{cid}.title'] = book['chapter']
    ladder = []
    for a in model['ages']:
        n = a['n']
        quest = {'icon': {'id': a['icon']}, 'id': age_qid[n], 'shape': 'hexagon', 'size': D(2), 'tasks': [],
                 'x': D((n - 1) * LADDER_STEP), 'y': D(0), 'hide_dependent_lines': True}
        if n > 1:
            quest['dependencies'] = [age_qid[n - 1]]
            quest['tags'] = ['ages_age', f'age={n}']
        if n == 1:
            tid = ids.get('age.1#start')
            quest['tasks'].append({'id': tid, 'icon': {'id': a['icon']}, 'tags': ['ages_task', 'age=1', 'kind=start'], 'type': 'custom'})
            lang[f'task.{tid}.title'] = f'{a["name"]} has begun'
        else:
            for kind in ledger_kinds(a):
                tid = ids.get(f'age.{n}#{kind}')
                if kind == 'points':
                    icon, title = 'minecraft:experience_bottle', 'Server-wide Age Points'
                elif kind == 'paths':
                    icon, title = 'minecraft:compass', f'Paths that contributed {a["minPathPoints"]}+ points'
                else:
                    # A native item task that takes the items. The whole server is one FTB team, so
                    # its progress is shared. The script finds it by its tags.
                    key = kind[7:]
                    d = a['donations'][key]
                    quest['tasks'].append({'consume_items': True, 'count': L(d['goal']), 'id': tid,
                                           'item': {'count': 1, 'id': d['item']},
                                           'tags': ['ages_donation', f'age={n}', f'key={key}'], 'type': 'item'})
                    lang[f'task.{tid}.title'] = f'Hand in {item_name(d["item"], reg, d.get("name"))}'
                    continue
                quest['tasks'].append({'id': tid, 'icon': {'id': icon}, 'tags': ['ages_task', f'age={n}', f'kind={kind}'], 'type': 'custom'})
                lang[f'task.{tid}.title'] = title
        if a['rewards']:
            quest['rewards'] = render_rewards(a['rewards'], f'age.{n}', ids)
        ladder.append(quest)
        lang[f'quest.{age_qid[n]}.title'] = a['name']
        lang[f'quest.{age_qid[n]}.quest_subtitle'] = a['subtitle'] or (
            'The journey starts here' if n == 1 else 'Pin this quest to follow it on your screen')
        lang[f'quest.{age_qid[n]}.quest_desc'] = age_desc(a, paths) + ([''] + reward_lines(a['rewards'], reg) if a['rewards'] else [])
    files['config/ftbquests/quests/chapters/ages.snbt'] = chapter_snbt(cid, 'ages', book['icon'], 0, ladder, [])

    # --- path chapters
    plan_quests = []
    layouts = {}
    by_key = {q['key']: q for q in model['quests']}
    drawn = drawn_deps(model)
    for idx, p in enumerate(paths):
        pid = p['id']
        cid = ids.get(f'chapter.{pid}')
        lang[f'chapter.{cid}.title'] = p['title']
        pos, bands = layout_path(pid, model)
        layouts[pid] = bands
        out = []
        links = []
        for b in bands:
            lid = ids.get(f'link.{pid}.{b["age"]}')
            links.append({'id': lid, 'linked_quest': age_qid[b['age']], 'shape': 'hexagon', 'size': D(1.5),
                          'x': D(b['linkX']), 'y': D(b['linkY'])})
        quests = sorted((q for q in model['quests'] if q['path'] == pid), key=lambda q: q['age'])
        for q in quests:
            deps = [qid[d] for d in q['deps']]
            dep_ages = [by_key[d]['age'] for d in q['deps']]
            auto_age_dep = not q['deps'] or max(dep_ages) < q['age']
            if auto_age_dep:
                deps = [age_qid[q['age']]] + deps
            x, y = pos[q['key']]
            entry = {'icon': {'id': q['icon']}, 'id': qid[q['key']], 'tasks': [], 'x': D(x), 'y': D(y)}
            if deps:
                entry['dependencies'] = deps
            # The Age is shown by the block the quest stands in; its line would only add clutter.
            hidden = ([age_qid[q['age']]] if auto_age_dep else []) + [
                qid[d] for d in q['deps'] if by_key[d]['path'] == pid and d not in drawn[q['key']]]
            if hidden:
                entry['dep_line_visibility'] = {h: False for h in hidden}
            if q['size'] == 'big':
                entry['shape'] = 'gear'
                entry['size'] = D(SIZES['big'])
            if q['optional']:
                entry['optional'] = True
            if q['points'] > 0:
                entry['tags'] = ['ages_points', f'path={pid}', f'points={q["points"]}']
            task_ids = []
            for t in q['tasks']:
                tid = ids.get(f'{q["key"]}#{t["key"]}')
                task_ids.append(tid)
                entry['tasks'].append(render_task(t, tid))
                if 'title' in t:
                    lang[f'task.{tid}.title'] = t['title']
                elif t['type'] == 'colony':
                    lang[f'task.{tid}.title'] = t['_title']
            if q['rewards']:
                entry['rewards'] = render_rewards(q['rewards'], q['key'], ids)
            out.append(entry)
            title = ('&6Start here:&r ' if q['start'] else '') + q['title']
            lang[f'quest.{qid[q["key"]]}.title'] = title
            lang[f'quest.{qid[q["key"]]}.quest_desc'] = quest_desc(q, reg)
            if q['subtitle']:
                lang[f'quest.{qid[q["key"]]}.quest_subtitle'] = q['subtitle']
            plan_quests.append({
                'key': q['key'], 'id': qid[q['key']], 'path': pid, 'age': q['age'], 'title': title,
                'goal': q['goal'], 'howto': q['howto'], 'note': q['note'], 'points': q['points'], 'icon': q['icon'],
                'size': q['size'], 'optional': q['optional'], 'start': q['start'],
                'deps': q['deps'], 'dependencyIds': deps, 'dependsOnAge': q['age'] if auto_age_dep else None,
                'hiddenLines': hidden,
                'tasks': [dict({k: v for k, v in t.items() if k != 'key' and not k.startswith('_')}, id=tid,
                               **({'tags': t['_tags'], 'maxProgress': t['_max'], 'defaultTitle': t['_title']}
                                  if t['type'] in ('colony', 'script') else {}))
                          for t, tid in zip(q['tasks'], task_ids)],
                'rewards': [{k: v for k, v in r.items() if k != 'key'} for r in q['rewards']],
                'x': x, 'y': y, 'manualPosition': q['x'] is not None,
            })
        check_overlaps(pid, out, model)
        files[f'config/ftbquests/quests/chapters/{pid}.snbt'] = chapter_snbt(cid, pid, p['icon'], idx + 1, out, links)
    files['config/ftbquests/quests/lang/en_us.snbt'] = lang_snbt(lang)

    # --- History Stages
    for s in sorted(model['stages'].values(), key=lambda s: s['stage']):
        files[f'config/historystages/global/{s["stage"]}.json'] = stage_json(s)

    # --- structure tags
    for name in sorted(model['structure_tags']):
        values = [v if v.startswith('#') else {'id': v, 'required': False} for v in model['structure_tags'][name]]
        files[f'kubejs/data/shared_ages/tags/worldgen/structure/{name}.json'] = (
            '{\n  "values": [\n' + ',\n'.join('    ' + json_inline(v) for v in values) + '\n  ]\n}\n')

    # --- script rules
    rules = {'_comment': 'Generated by tools/quests/build.py from tools/quests/spec. Do not edit.',
             'paths': path_ids, 'team': dict(model['team']), 'ages': {},
             'flight': {'stage': model['flight']['stage'], 'effects': model['flight']['effects']}}
    for a in model['ages'][1:]:
        rules['ages'][str(a['n'])] = {
            'stage': a['stage'], 'stages': [a['stage']] + list(a['alsoOpens']), 'name': a['name'],
            'quest': age_qid[a['n']], 'points': a['points'], 'paths': a['paths'],
            'minPathPoints': a['minPathPoints'],
            'donations': {k: {'item': d['item'], 'goal': d['goal']} for k, d in a['donations'].items()}}
    files['kubejs/config/shared_ages.json'] = json.dumps(rules, indent=2) + '\n'

    # --- plan
    stats = age_stats(model)
    plan = {
        '_comment': 'Generated by tools/quests/build.py. Everything the quest book contains, in one file.',
        'book': book, 'team': model['team'], 'paths': paths, 'flight': model['flight'],
        'ages': [], 'stages': [], 'structureTags': model['structure_tags'], 'quests': plan_quests,
        'layout': layouts,
    }
    for a, st in zip(model['ages'], stats):
        entry = {k: v for k, v in a.items() if k not in ('text',)}
        entry['id'] = age_qid[a['n']]
        entry['description'] = age_desc(a, paths)
        entry['stats'] = st
        plan['ages'].append(entry)
    for s in sorted(model['stages'].values(), key=lambda s: s['stage']):
        plan['stages'].append({'stage': s['stage'], 'name': s['name'], 'icon': s['icon'],
                               'opensInAge': None if s['age'] >= INF else s['age'], 'locks': s['locks']})
    files['tools/quests/out/plan.json'] = json.dumps(plan, indent=2, ensure_ascii=False) + '\n'
    return files


def check_overlaps(pid, entries, model):
    boxes = [(e['id'], float(e['x']), float(e['y']), float(e.get('size', 1.0))) for e in entries]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if boxes_overlap(a[1:], b[1:]):
                raise SpecError(f'chapter {pid}: quests {a[0]} and {b[0]} overlap at ({a[1]}, {a[2]}) and ({b[1]}, {b[2]}); '
                                f'change a manual "x"/"y"')


def chapter_snbt(cid, filename, icon, order, quests, links):
    chapter = {'default_hide_dependency_lines': False, 'default_quest_shape': '', 'filename': filename,
               'group': '', 'icon': {'id': icon}, 'id': cid, 'order_index': order,
               'quest_links': links, 'quests': quests}
    # quests are multi-line objects; keep tasks/rewards inside them one per line
    text = snbt(chapter)
    return text + '\n'


def json_inline(v):
    """One-line JSON in the style of the hand-written files: { "id": "x", "list": ["a", "b"] }."""
    if isinstance(v, dict):
        return '{ ' + ', '.join(f'{json.dumps(k)}: {json_inline(x)}' for k, x in v.items()) + ' }'
    if isinstance(v, list):
        return '[' + ', '.join(json_inline(x) for x in v) + ']'
    return json.dumps(v)


def stage_json(s):
    lk = s['locks']
    head = [('display_name', s['name']), ('icon', s['icon']), ('mode', 'external'), ('notify', False)]
    lines = [f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in head]
    for f in LOCK_LIST_FIELDS:
        vals = lk.get(f, [])
        if vals:
            body = ',\n'.join('    ' + json_inline(v) for v in vals)
            lines.append(f'  {json.dumps(f)}: [\n{body}\n  ]')
    ent = {k: v for k, v in lk.get('entities', {}).items() if v}
    if ent:
        lines.append('  "entities": ' + json.dumps(ent, indent=2).replace('\n', '\n  '))
    return '{\n' + ',\n'.join(lines) + '\n}\n'


# ---------------------------------------------------------------- driver

OWNED = [('config/ftbquests/quests/chapters', '*.snbt'), ('config/historystages/global', '*.json'),
         ('kubejs/data/shared_ages/tags/worldgen/structure', '*.json')]


def run(spec_dir, ids_path, reg_dir):
    """Load from disk, validate and render. Returns (report, files, ids, model)."""
    reg = Registry(reg_dir, HERE / 'colony.json')
    try:
        spec = load_spec(spec_dir)
        table = load_ids(ids_path)
    except SpecError as e:
        rep = Report()
        rep.error(str(e))
        return rep, None, None, None
    return run_spec(spec, table, reg)


def run_spec(spec, id_table, reg):
    """Validate and render an in-memory spec. Returns (report, files, ids, model)."""
    rep = Report()
    if not reg.present:
        rep.warn('registry not found, ids unchecked (expected docs/registry/items.tsv)')
    ids = Ids(id_table, rep)
    model = build_model(copy.deepcopy(spec), reg, rep)
    if model is None or rep.errors:
        return rep, None, ids, model
    try:
        files = render(model, reg, ids)
    except SpecError as e:
        rep.error(str(e))
        return rep, None, ids, model
    files_ids = ids.dump()
    return rep, dict(files, **{'__ids__': files_ids}), ids, model


def find_packwiz():
    found = shutil.which('packwiz')
    if found:
        return found
    default = Path(r'E:\Programms\Portable\packwiz\packwiz.exe')
    return str(default) if default.is_file() else None


def main(argv=None):
    ap = argparse.ArgumentParser(description='Generate the Shared Ages quest book from tools/quests/spec.')
    ap.add_argument('--check', action='store_true', help='validate and compare with the files on disk; write nothing')
    ap.add_argument('--selftest', action='store_true', help='run the validator tests')
    ap.add_argument('--no-refresh', action='store_true', help='do not run packwiz refresh after writing')
    args = ap.parse_args(argv)
    if args.selftest:
        import selftest  # tools/quests/selftest.py
        return selftest.main()

    rep, files, ids, model = run(HERE / 'spec', HERE / 'ids.json', ROOT / 'docs' / 'registry')
    for w in rep.warnings:
        print(f'warning: {w}')
    for i in rep.info:
        print(f'note: {i}')
    if rep.errors:
        for e in rep.errors:
            print(f'ERROR: {e}')
        print(f'\n{len(rep.errors)} error(s). Nothing was written.')
        return 1
    print()
    print(summary_table(model))
    print()

    ids_text = files.pop('__ids__')
    stale = []
    for rel, text in files.items():
        p = ROOT / rel
        if not p.is_file() or p.read_bytes() != text.encode('utf-8'):
            stale.append(rel)
    extra = []
    for folder, pattern in OWNED:
        d = ROOT / folder
        if d.is_dir():
            for f in sorted(d.glob(pattern)):
                rel = f.relative_to(ROOT).as_posix()
                if rel not in files and not f.name.startswith('_'):
                    extra.append(rel)
    ids_changed = (HERE / 'ids.json').read_text(encoding='utf-8') != ids_text if (HERE / 'ids.json').is_file() else True

    if args.check:
        if ids.new:
            print(f'{len(ids.new)} new id(s) would be assigned: {", ".join(ids.new[:8])}{" ..." if len(ids.new) > 8 else ""}')
        if stale or extra or ids_changed:
            for rel in stale:
                print(f'out of date: {rel}')
            for rel in extra:
                print(f'would be deleted: {rel}')
            print('The spec is valid. Run build.py without --check to write the files.')
        else:
            print('The spec is valid and all generated files are up to date.')
        return 0

    for rel in stale:
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(files[rel].encode('utf-8'))
        print(f'wrote {rel}')
    for rel in extra:
        (ROOT / rel).unlink()
        print(f'deleted {rel} (no longer in the spec)')
    if ids_changed:
        (HERE / 'ids.json').write_bytes(ids_text.encode('utf-8'))
        print(f'wrote tools/quests/ids.json ({len(ids.new)} new id(s))')
    if not stale and not extra and not ids_changed:
        print('Nothing changed.')
        return 0
    if args.no_refresh:
        print('Skipped packwiz refresh: run "packwiz refresh" in the repo root before you commit.')
        return 0
    pw = find_packwiz()
    if not pw:
        print('packwiz not found: run "packwiz refresh" in the repo root before you commit, '
              'or index.toml misses the new files.')
        return 0
    res = subprocess.run([pw, 'refresh'], cwd=ROOT)
    if res.returncode != 0:
        print('packwiz refresh failed')
        return 1
    print('packwiz index refreshed')
    return 0


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    sys.exit(main())
