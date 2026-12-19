#!/usr/bin/env python3
"""Draws the quest book of out/plan.json as it looks in the game: one SVG per chapter.

    python -I tools/quests/preview.py [plan.json] [-o out/preview.html] [--path tech]

FTB Quests draws a dependency as a straight line between the centres of two quests that are in
the same chapter (a link to an Age quest counts). This view draws the same lines, so a line that
runs behind another quest here does so in the game too. It also counts those cases.
"""
import argparse
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PX = 30          # pixels per grid unit
PAD = 2.5        # grid units around the chapter
AGE_COLORS = ['#c9a227', '#c0392b', '#2e86c1', '#16a085', '#8e44ad', '#d35400', '#27ae60', '#7f8c8d',
              '#2c3e50', '#b03a6b']


def seg_hits_box(p, q, c, half):
    """True when the segment p-q passes through the square with centre c and half-size half."""
    (x1, y1), (x2, y2) = p, q
    t0, t1 = 0.0, 1.0
    for d, lo, hi, s in ((x2 - x1, c[0] - half, c[0] + half, x1), (y2 - y1, c[1] - half, c[1] + half, y1)):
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


def segs_cross(a, b, c, d):
    def o(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    if len({a, b, c, d}) < 4:
        return False
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def chapter_nodes(plan, pid):
    """Returns (nodes, edges). A node: dict(id, x, y, size, kind, age, label, quest)."""
    nodes = {}
    for b in plan['layout'][pid]:
        age = plan['ages'][b['age'] - 1]
        nodes[age['id']] = {'id': age['id'], 'x': b.get('linkX', -3.0), 'y': b.get('linkY', b['y']), 'size': 1.5,
                            'kind': 'link', 'age': b['age'], 'label': age['name'], 'band': b}
    for q in plan['quests']:
        if q['path'] != pid:
            continue
        nodes[q['id']] = {'id': q['id'], 'x': q['x'], 'y': q['y'], 'size': 1.5 if q['size'] == 'big' else 1.0,
                          'kind': 'big' if q['size'] == 'big' else 'quest', 'age': q['age'],
                          'label': q['title'].replace('&6Start here:&r ', '* '), 'quest': q}
    edges = []
    for q in plan['quests']:
        if q['path'] != pid:
            continue
        for d in q['dependencyIds']:
            if d in nodes and d not in q.get('hiddenLines', []):
                edges.append((d, q['id']))
    return nodes, edges


def measure(nodes, edges):
    """Counts what makes a chapter hard to read."""
    behind = 0
    cross = 0
    length = 0.0
    pts = {k: (n['x'], n['y']) for k, n in nodes.items()}
    for a, b in edges:
        length += ((pts[a][0] - pts[b][0]) ** 2 + (pts[a][1] - pts[b][1]) ** 2) ** 0.5
        for k, n in nodes.items():
            if k not in (a, b) and seg_hits_box(pts[a], pts[b], pts[k], n['size'] / 2 * 0.9):
                behind += 1
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            if segs_cross(pts[edges[i][0]], pts[edges[i][1]], pts[edges[j][0]], pts[edges[j][1]]):
                cross += 1
    return {'quests': sum(1 for n in nodes.values() if n['kind'] != 'link'), 'lines': len(edges),
            'linesBehindQuests': behind, 'crossings': cross, 'lineLength': round(length, 1)}


def chapter_svg(plan, pid, labels=True):
    nodes, edges = chapter_nodes(plan, pid)
    xs = [n['x'] for n in nodes.values()]
    ys = [n['y'] for n in nodes.values()]
    x0, y0 = min(xs) - PAD, min(ys) - PAD
    w, h = (max(xs) - x0 + PAD) * PX, (max(ys) - y0 + PAD) * PX

    def P(x, y):
        return (x - x0) * PX, (y - y0) * PX
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" '
           f'font-family="Segoe UI, Arial, sans-serif">', f'<rect width="{w:.0f}" height="{h:.0f}" fill="#1b1d22"/>']
    for a, b in edges:
        (x1, y1), (x2, y2) = P(nodes[a]['x'], nodes[a]['y']), P(nodes[b]['x'], nodes[b]['y'])
        col = AGE_COLORS[(nodes[b]['age'] - 1) % len(AGE_COLORS)]
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="2.2" opacity="0.85"/>')
    for n in nodes.values():
        cx, cy = P(n['x'], n['y'])
        r = n['size'] * PX / 2
        col = AGE_COLORS[(n['age'] - 1) % len(AGE_COLORS)]
        if n['kind'] == 'link':
            pts = ' '.join(f'{cx + r * c:.1f},{cy + r * s:.1f}' for c, s in
                           ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)))
            out.append(f'<polygon points="{pts}" fill="{col}" stroke="#fff" stroke-width="1.5"/>')
            out.append(f'<text x="{cx:.1f}" y="{cy + 4:.1f}" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">{n["age"]}</text>')
        else:
            q = n['quest']
            dash = ' stroke-dasharray="3 2"' if q['optional'] else ''
            sw = 3 if n['kind'] == 'big' else 1.5
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#2b2f38" stroke="{col}" stroke-width="{sw}"{dash}/>')
            if labels:
                text = n['label']
                text = text if len(text) <= 16 else text[:15] + '…'
                out.append(f'<text x="{cx:.1f}" y="{cy + r + 9:.1f}" font-size="8" fill="#cfd3da" text-anchor="middle">{html.escape(text)}</text>')
                out.append(f'<text x="{cx:.1f}" y="{cy + 3:.1f}" font-size="8" fill="#8b93a1" text-anchor="middle">{q["points"]}</text>')
    out.append('</svg>')
    return '\n'.join(out), measure(nodes, edges)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('plan', nargs='?', default=str(HERE / 'out' / 'plan.json'))
    ap.add_argument('-o', '--out', default=str(HERE / 'out' / 'preview.html'))
    ap.add_argument('--path', help='only this path chapter')
    ap.add_argument('--svg', action='store_true', help='write one .svg per chapter next to the html instead')
    ap.add_argument('--no-labels', action='store_true')
    args = ap.parse_args(argv)
    plan = json.loads(Path(args.plan).read_text(encoding='utf-8'))
    parts = ['<!doctype html><meta charset="utf-8"><title>Quest book preview</title>',
             '<body style="background:#111;color:#ddd;font-family:Segoe UI,Arial,sans-serif;margin:16px">']
    total = {}
    for p in plan['paths']:
        if args.path and p['id'] != args.path:
            continue
        svg, m = chapter_svg(plan, p['id'], labels=not args.no_labels)
        total[p['id']] = m
        print(f'{p["id"]:<11} quests {m["quests"]:>3}  lines {m["lines"]:>3}  behind quests {m["linesBehindQuests"]:>3}  '
              f'crossings {m["crossings"]:>3}  line length {m["lineLength"]:>7}')
        if args.svg:
            Path(args.out).with_name(f'preview-{p["id"]}.svg').write_text(svg, encoding='utf-8')
        parts.append(f'<h2>{html.escape(p["title"])}</h2><p>{m}</p>{svg}')
    if not args.svg:
        Path(args.out).write_text('\n'.join(parts), encoding='utf-8')
        print('wrote', args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
