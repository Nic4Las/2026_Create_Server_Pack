"""Tests for build.py. Run: python -I tools/quests/build.py --selftest

Each case breaks a small valid spec on purpose and checks that the validator reports it.
"""
import copy
import json
import re

import build


# ---------------------------------------------------------------- tiny SNBT reader (subset FTB Quests writes)

class SnbtReader:
    TOKEN = re.compile(r'\s*(?:(?P<str>"(?:[^"\\]|\\.)*")|(?P<punct>[{}\[\]:,])|(?P<word>[A-Za-z0-9_.+\-]+))')

    def __init__(self, text):
        self.tokens = []
        pos = 0
        text = text.rstrip()
        while pos < len(text):
            m = self.TOKEN.match(text, pos)
            if not m or m.end() == pos:
                raise ValueError(f'bad SNBT near: {text[pos:pos + 30]!r}')
            pos = m.end()
            for kind in ('str', 'punct', 'word'):
                if m.group(kind) is not None:
                    self.tokens.append((kind, m.group(kind)))
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def take(self, value=None):
        tok = self.peek()
        if value is not None and tok[1] != value:
            raise ValueError(f'expected {value}, got {tok}')
        self.i += 1
        return tok

    def value(self):
        kind, v = self.peek()
        if v == '{':
            self.take('{')
            out = {}
            while self.peek()[1] != '}':
                k = self.take()[1]
                k = json.loads(k) if k.startswith('"') else k
                self.take(':')
                out[k] = self.value()
                if self.peek()[1] == ',':
                    self.take(',')
            self.take('}')
            return out
        if v == '[':
            self.take('[')
            out = []
            while self.peek()[1] != ']':
                out.append(self.value())
                if self.peek()[1] == ',':
                    self.take(',')
            self.take(']')
            return out
        self.take()
        if kind == 'str':
            return json.loads(v)
        if v in ('true', 'false'):
            return v == 'true'
        m = re.fullmatch(r'(-?\d+(?:\.\d+)?)([dDlLfFbBsS]?)', v)
        if not m:
            raise ValueError(f'bad value {v}')
        num, suffix = m.groups()
        return float(num) if ('.' in num or suffix in 'dDfF' and suffix) else int(num)


def parse_snbt(text):
    r = SnbtReader(text)
    v = r.value()
    if r.i != len(r.tokens):
        raise ValueError('trailing tokens')
    return v


# ---------------------------------------------------------------- fixtures

def base_spec():
    return {
        'ages_file': {
            'book': {'title': 'Test', 'chapter': 'The Ages', 'icon': 'minecraft:clock'},
            'paths': [
                {'id': 'tech', 'title': 'Tech', 'icon': 'minecraft:stone'},
                {'id': 'farm', 'title': 'Farm', 'icon': 'minecraft:bread'},
                {'id': 'fight', 'title': 'Fight', 'icon': 'minecraft:bone'},
            ],
            'flight': {'stage': 'age_end', 'effects': ['minecraft:levitation']},
            'stages': [{'stage': 'age_end', 'name': 'End', 'icon': 'minecraft:elytra',
                        'locks': {'items': ['minecraft:elytra']}}],
            'ages': [
                {'n': 1, 'name': 'Age 1', 'icon': 'minecraft:stone', 'text': ['Hello', '', 'World']},
                {'n': 2, 'name': 'Age 2', 'icon': 'minecraft:iron_ingot', 'stage': 'age_2', 'points': 60,
                 'paths': 2, 'minPathPoints': 10, 'contributors': 1,
                 'donations': {'bread': {'item': 'minecraft:bread', 'goal': 8}},
                 'summary': 'Iron for all.', 'unlocks': {'tech': ['Iron'], 'farm': ['Hoes'], 'fight': ['Nether']},
                 'locks': {'items': [{'id': 'minecraft:iron_block', 'unlock_actions': ['pickup']}],
                           'mods': ['othermod'], 'mod_exceptions': ['othermod:free'],
                           'dimensions': ['minecraft:the_nether'],
                           'entities': {'attacklock': ['minecraft:blaze']}}},
            ],
        },
        'quest_files': {
            'tech': {'path': 'tech', 'quests': [
                q('tech.a', 1, [{'type': 'item', 'item': 'minecraft:stone', 'count': 4}], start=True, size='big'),
                q('tech.b', 1, [{'type': 'checkmark'}], deps=['tech.a']),
                q('tech.c', 1, [{'type': 'advancement', 'advancement': 'minecraft:story/root'}], deps=['tech.a']),
                q('tech.d', 2, [{'type': 'item', 'item': 'minecraft:iron_block'}]),
            ]},
            'farm': {'path': 'farm', 'quests': [
                q('farm.a', 1, [{'type': 'stat', 'stat': 'minecraft:jump', 'value': 10}], start=True),
                q('farm.b', 1, [{'type': 'biome', 'biome': '#minecraft:is_forest'}], deps=['farm.a']),
            ]},
            'fight': {'path': 'fight', 'quests': [
                q('fight.a', 1, [{'type': 'kill', 'entity': 'minecraft:zombie', 'count': 3}], start=True),
                q('fight.b', 1, [{'type': 'structure', 'structure': '#shared_ages:villages'}], deps=['fight.a'],
                  rewards=[{'type': 'item', 'item': 'minecraft:bread', 'count': 2}]),
                q('fight.c', 2, [{'type': 'dimension', 'dimension': 'minecraft:the_nether'},
                                 {'type': 'observation', 'observe': 'block', 'target': 'minecraft:stone', 'ticks': 20}],
                  deps=['fight.b']),
            ]},
        },
        'structure_tags': {'villages': ['#minecraft:village', 'minecraft:village_plains']},
    }


def q(key, age, tasks, deps=None, points=20, **extra):
    out = {'key': key, 'age': age, 'title': key.title(), 'goal': 'do "it" \\ now.', 'howto': 'like so.',
           'points': points, 'icon': 'minecraft:stone', 'deps': deps or [], 'tasks': tasks}
    out.update(extra)
    return out


def fake_registry():
    reg = build.Registry(None)
    reg.items = {i: i.split(':')[1].replace('_', ' ').title() for i in [
        'minecraft:clock', 'minecraft:stone', 'minecraft:bread', 'minecraft:bone', 'minecraft:elytra',
        'minecraft:iron_ingot', 'minecraft:iron_block', 'othermod:gear', 'othermod:free']}
    reg.entities = {'minecraft:zombie', 'minecraft:blaze'}
    reg.dimensions = {'minecraft:overworld', 'minecraft:the_nether'}
    reg.structures = {'minecraft:village_plains': {'minecraft:village'}}
    reg.advancements = {'minecraft:story/root': ''}
    reg.biomes = {'minecraft:plains'}
    reg.blocks = {'minecraft:stone'}
    reg.mods = {'minecraft', 'othermod'}
    reg.item_tags = {'c:ingots/iron': {'minecraft:iron_ingot'}}
    return reg


def quest_of(spec, key):
    for f in spec['quest_files'].values():
        for x in f['quests']:
            if x['key'] == key:
                return x
    raise KeyError(key)


def mutate(fn):
    spec = base_spec()
    fn(spec)
    return spec


def age2(s):
    return s['ages_file']['ages'][1]


# (name, mutation, expected error substring)
CASES = [
    ('duplicate key', lambda s: s['quest_files']['tech']['quests'].append(copy.deepcopy(quest_of(s, 'tech.b'))), 'duplicate key'),
    ('missing dep', lambda s: quest_of(s, 'tech.b')['deps'].append('tech.zzz'), 'unknown quest "tech.zzz"'),
    ('dep in later Age', lambda s: quest_of(s, 'tech.b')['deps'].append('tech.d'), 'later than this quest'),
    ('cycle', lambda s: quest_of(s, 'tech.a')['deps'].append('tech.b'), 'dependency cycle'),
    ('unknown path file', lambda s: s['quest_files'].update(magic={'path': 'magic', 'quests': []}), 'unknown path "magic"'),
    ('key prefix', lambda s: quest_of(s, 'tech.b').update(key='farm.zz'), 'must start with "tech."'),
    ('bad task type', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'fluid'}), '"type" must be one of'),
    ('unknown task field', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'item', 'item': 'minecraft:stone', 'amount': 3}), 'unknown field "amount"'),
    ('missing task field', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'kill', 'entity': 'minecraft:zombie'}), 'missing field "count"'),
    ('item tag task', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'item', 'item': '#minecraft:logs'}), 'FTB Filter System'),
    ('unknown quest field', lambda s: quest_of(s, 'tech.b').update(reward=5), 'unknown field "reward"'),
    ('bad id in ids.json', None, 'bad id'),
    ('unknown item', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'item', 'item': 'minecraft:stonee'}), 'did you mean "minecraft:stone"'),
    ('unknown entity', lambda s: quest_of(s, 'fight.a')['tasks'][0].update(entity='minecraft:zombi'), 'unknown entity'),
    ('unknown dimension', lambda s: quest_of(s, 'fight.c')['tasks'][0].update(dimension='minecraft:moon'), 'unknown dimension'),
    ('unknown structure tag', lambda s: quest_of(s, 'fight.b')['tasks'][0].update(structure='#minecraft:nope'), 'unknown structure tag'),
    ('unknown advancement', lambda s: quest_of(s, 'tech.c')['tasks'][0].update(advancement='minecraft:story/nope'), 'unknown advancement'),
    ('unknown biome', lambda s: quest_of(s, 'farm.b')['tasks'][0].update(biome='minecraft:moon'), 'unknown biome'),
    ('locked item early', lambda s: quest_of(s, 'tech.d').update(age=1), 'stays locked until Age 2'),
    ('locked mod early', lambda s: quest_of(s, 'tech.b')['tasks'].append({'type': 'item', 'item': 'othermod:gear'}), 'mod othermod'),
    ('locked forever', lambda s: quest_of(s, 'tech.d')['tasks'].append({'type': 'item', 'item': 'minecraft:elytra'}), 'never opened'),
    ('locked reward', lambda s: quest_of(s, 'fight.b')['rewards'][0].update(item='minecraft:iron_block'), 'reward item'),
    ('locked dimension', lambda s: quest_of(s, 'fight.c').update(age=1, deps=['fight.a']), 'dimension "minecraft:the_nether"'),
    ('locked entity', lambda s: quest_of(s, 'fight.a')['tasks'][0].update(entity='minecraft:blaze'), 'entity "minecraft:blaze"'),
    ('locked tag', lambda s: (age2(s)['locks'].update(tags=['c:ingots/iron']),
                              quest_of(s, 'tech.b')['tasks'].append({'type': 'item', 'item': 'minecraft:iron_ingot'})), 'tag c:ingots/iron'),
    ('locked donation', lambda s: age2(s)['donations'].update(blk={'item': 'minecraft:iron_block', 'goal': 1}), 'cannot be handed in'),
    ('points unreachable', lambda s: age2(s).update(points=500), 'quests of earlier Ages give only'),
    ('path minimum unreachable', lambda s: age2(s).update(minPathPoints=50), 'paths can reach that'),
    ('too many paths', lambda s: age2(s).update(paths=4), 'more than the 3 paths'),
    ('points not rising', lambda s: s['ages_file']['ages'].append(dict(copy.deepcopy(age2(s)), n=3, stage='age_3', locks={})), 'must be higher than Age 2'),
    ('age gap', lambda s: age2(s).update(n=3), '"n" must be 2'),
    ('quest in missing Age', lambda s: quest_of(s, 'tech.d').update(age=7), 'Age 7 does not exist'),
    ('bad donation key', lambda s: age2(s)['donations'].update({'Big Bread': {'item': 'minecraft:bread', 'goal': 1}}), 'the key must use only'),
    ('unknown alsoOpens', lambda s: age2(s).update(alsoOpens=['nope']), 'unknown stage "nope"'),
    ('bad flight stage', lambda s: s['ages_file']['flight'].update(stage='nope'), 'flight.stage'),
    ('duplicate stage', lambda s: age2(s).update(stage='age_end'), 'already used'),
    ('unlocks unknown path', lambda s: age2(s)['unlocks'].update(magic=['x']), 'unknown path "magic"'),
    ('newline in text', lambda s: quest_of(s, 'tech.b').update(howto='a\nb'), 'no line breaks'),
    ('json-like text', lambda s: quest_of(s, 'tech.b').update(howto='{"text":"x"}'), 'must not start with'),
    ('x without y', lambda s: quest_of(s, 'tech.b').update(x=3), 'give both "x" and "y"'),
    ('overlap', lambda s: (quest_of(s, 'tech.b').update(x=10, y=10), quest_of(s, 'tech.c').update(x=10.5, y=10)), 'overlap'),
    ('bad unlock action', lambda s: age2(s)['locks']['items'][0].update(unlock_actions=['fly']), 'unlock_actions'),
    ('lock unknown mod', lambda s: age2(s)['locks']['mods'].append('nomod'), 'unknown mod'),
]


def run_case(spec, ids=None, reg=None):
    return build.run_spec(spec, ids or {}, reg or fake_registry())


def main():
    failures = 0

    def check(name, ok, detail=''):
        nonlocal failures
        print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else f'\n      {detail}'))
        if not ok:
            failures += 1

    # 1. the base spec is valid and renders
    rep, files, ids, model = run_case(base_spec())
    check('base spec is valid', not rep.errors, rep.errors)
    if rep.errors:
        return 1

    # 2. every generated SNBT file parses, and the generated texts escape quotes and backslashes
    for rel, text in files.items():
        if rel.endswith('.snbt'):
            try:
                data = parse_snbt(text)
                check(f'parses: {rel}', True)
            except ValueError as e:
                check(f'parses: {rel}', False, e)
    lang = parse_snbt(files['config/ftbquests/quests/lang/en_us.snbt'])
    qa = ids.table['tech.a']
    check('escaping round-trips', lang[f'quest.{qa}.quest_desc'][0] == '&lGoal:&r do "it" \\ now.',
          lang[f'quest.{qa}.quest_desc'][0])
    check('start prefix', lang[f'quest.{qa}.title'].startswith('&6Start here:&r '))

    # 3. tags, auto Age dependency, ledger tasks
    tech = parse_snbt(files['config/ftbquests/quests/chapters/tech.snbt'])
    by_id = {x['id']: x for x in tech['quests']}
    check('points tags', by_id[qa]['tags'] == ['ages_points', 'path=tech', 'points=20'])
    check('root quest depends on Age 1', by_id[qa]['dependencies'] == [ids.table['age.1']])
    check('Age 2 quest depends on Age 2', by_id[ids.table['tech.d']]['dependencies'] == [ids.table['age.2']])
    fight = parse_snbt(files['config/ftbquests/quests/chapters/fight.snbt'])
    fc = {x['id']: x for x in fight['quests']}[ids.table['fight.c']]
    check('later-Age quest with earlier deps also depends on its Age',
          fc['dependencies'] == [ids.table['age.2'], ids.table['fight.b']], fc['dependencies'])
    obs = fc['tasks'][1]
    check('observation task fields', obs.get('observation_type') == 'block' and obs.get('to_observe') == 'minecraft:stone'
          and obs.get('timer') == 20, obs)
    ages = parse_snbt(files['config/ftbquests/quests/chapters/ages.snbt'])
    kinds = [t['tags'][2] for t in ages['quests'][1]['tasks']]
    check('ledger tasks', kinds == ['kind=points', 'kind=paths', 'kind=donate:bread', 'kind=contributors'], kinds)
    rules = json.loads(files['kubejs/config/shared_ages.json'])
    check('script rules', rules['paths'] == ['tech', 'farm', 'fight'] and rules['ages']['2']['quest'] == ids.table['age.2'])

    # 4. no overlaps in automatic layout
    for rel, text in files.items():
        if '/chapters/' in rel:
            qs = parse_snbt(text)['quests']
            boxes = [(x['x'], x['y'], x.get('size', 1.0)) for x in qs]
            clash = [(a, b) for i, a in enumerate(boxes) for b in boxes[i + 1:] if build.boxes_overlap(a, b)]
            check(f'no overlap: {rel}', not clash, clash)

    # 5. determinism and stable ids
    rep2, files2, ids2, _ = run_case(base_spec(), ids.table)
    check('deterministic output', files == files2)
    check('no new ids on second run', not ids2.new, ids2.new)
    grown = base_spec()
    grown['quest_files']['tech']['quests'].insert(0, q('tech.new', 1, [{'type': 'checkmark'}]))
    _, _, ids3, _ = run_case(grown, ids.table)
    check('existing ids kept when a quest is added', all(ids3.table[k] == v for k, v in ids.table.items()))
    top = max(int(v, 16) for v in ids.table.values())
    check('new quest gets the next free id', ids3.table['tech.new'] == f'{top + 1:016X}', ids3.table['tech.new'])
    removed = base_spec()
    removed['quest_files']['tech']['quests'].pop()
    _, _, ids4, _ = run_case(removed, ids.table)
    check('ids of removed quests are kept (never reused)', ids4.table == ids.table)

    # 6. registry missing: warn, do not fail
    rep5, _, _, _ = run_case(base_spec(), reg=build.Registry(None))
    check('works without registry', not rep5.errors and any('registry not found' in w for w in rep5.warnings), rep5.errors)

    # 7. four paths work
    four = base_spec()
    four['ages_file']['paths'].append({'id': 'magic', 'title': 'Magic', 'icon': 'minecraft:stone'})
    four['ages_file']['ages'][1]['unlocks']['magic'] = ['Wands']
    four['quest_files']['magic'] = {'path': 'magic', 'quests': [q('magic.a', 1, [{'type': 'checkmark'}], start=True)]}
    rep6, files6, _, _ = run_case(four)
    check('four paths', not rep6.errors and 'config/ftbquests/quests/chapters/magic.snbt' in files6, rep6.errors)

    # 8. broken specs
    for name, fn, expect in CASES:
        if fn is None:
            rep, _, _, _ = run_case(base_spec(), {'tech.a': '06E12345'})
        else:
            rep, _, _, _ = run_case(mutate(fn))
        hit = any(expect in e for e in rep.errors)
        check(f'rejects: {name}', hit, f'expected "{expect}", got {rep.errors or "no errors"}')

    # 9. balance warnings
    low = base_spec()
    age2(low)['points'] = 15
    age2(low)['minPathPoints'] = 5
    rep, _, _, _ = run_case(low)
    check('warns about a low share', any('aim for 15%-85%' in w for w in rep.warnings), rep.warnings)

    print(f'\n{"all tests passed" if not failures else f"{failures} test(s) failed"}')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
