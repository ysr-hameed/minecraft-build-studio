"""Measured teaching inserts for the daily landscape edit. All positions are in guide space."""
from collections import Counter, defaultdict
from math import ceil

FPS = 25
EFFECTS = {'water_bucket':'Water pours', 'lava_bucket':'Lava pours', 'flint_and_steel':'Fire lights'}


def name(item):
    return EFFECTS.get(item, item.replace('_', ' ').title())


def inventory(plan, blocks):
    return Counter(plan['materials'][b[3]] for b in blocks)


def bounds(blocks):
    return [(min(axis), max(axis)) for axis in list(zip(*blocks))[:3]]


def dimensions(blocks):
    (x, w), (y, h), (z, d) = bounds(blocks)
    return f'{w-x+1} wide × {d-z+1} deep × {h-y+1} high'


def coordinates(block):
    x, y, z = block[:3]
    return f'X {x}    Z {z}    Layer {y}'


def sheet(kind, n, title, note, seconds, **data):
    return dict(key=kind, n=n, title=title, note=note, frames=round(seconds*FPS),
                page=True, badge='', **data)


def shopping(plan, n=0):
    rows = plan['shots']
    row = rows[n-1] if n else None
    blocks = row['blocks'] if row else [b for r in rows for b in r['blocks']]
    # Step lists follow the actual order of first use. Combine variants of
    # one item (e.g. standing and hanging lanterns) before pagination.
    if row:
        order = [blocks[i-1] for g in row['work']['groups'] for i in g]
        items = list(inventory(plan, order).items())
        first = order[0]
        title = row['title']
        note = row['note']
    else:
        items = inventory(plan, blocks).most_common()
        first = None
        title = 'Materials for the whole build'
        note = 'Pause to collect these items. Quantities cover all steps.'
    per_page = 10
    for i in range(0, len(items), per_page):
        part = items[i:i+per_page]
        yield sheet('prepare' if n else 'materials', n, title, note,
                    (2.55+.2*len(part) if n else 5+.35*len(part)),
                    items=part, number=i//per_page+1, pages=ceil(len(items)/per_page),
                    size=dimensions(blocks), total=len(blocks),
                    start_at=coordinates(first) if first else '')


def setup(plan):
    blocks = [b for r in plan['shots'] for b in r['blocks']]
    (x, right), (y, top), (z, back) = bounds(blocks)
    return sheet('plot', 0, 'Mark out the build area',
                 f'Use the front left corner as X {x}, Z {z}. Count right for X and toward the back for Z.',
                 5.5, size=dimensions(blocks), extent=[x, right, z, back, y, top])


def layers(plan, n):
    """One reproducible top view per distinct layer. Never flatten different heights."""
    row = plan['shots'][n-1]
    levels = defaultdict(list)
    for x,y,z,m,p in row['blocks']:
        levels[y].append((x,z,plan['materials'][m],p))
    # Combine only identical, consecutive levels, including orientation.
    spans = []
    for y in sorted(levels):
        cells = sorted(levels[y])
        if spans and y == spans[-1][1]+1 and cells == spans[-1][2]:
            spans[-1][1] = y
        else:
            spans.append([y,y,cells])
    for lo, hi, cells in spans:
        items = Counter(c[2] for c in cells).most_common()
        heading = f'Layer {lo}' if lo == hi else f'Layers {lo} to {hi}'
        # Split a dense palette without obscuring the plan with tiny type.
        for start in range(0,len(items),8):
            chosen = items[start:start+8]
            count = sum(v for _,v in chosen)
            note = f'{count:,} positions' + (' per layer' if hi>lo else '') + '. Front at the bottom.'
            yield sheet('layer', n, heading, note, min(4,1.68+.18*len(chosen)+count/240),
                        lo=lo, hi=hi, items=chosen, number=start//8+1, pages=ceil(len(items)/8))


def cues(plan, n, hits):
    """Map real contact times to active item, batch size, and cumulative step quantity."""
    row = plan['shots'][n-1]
    blocks = row['blocks']
    groups = row['work']['groups']
    if len(hits) != len(groups):
        raise ValueError('Tutorial cues require every recorded contact')
    totals = inventory(plan, blocks)
    used = Counter()
    result = []
    for i, (g, hit) in enumerate(zip(groups, hits)):
        first = blocks[g[0]-1]
        item = plan['materials'][first[3]]
        used[item] += len(g)
        # Change the prompt mid-stride, before the next group lands.
        frame = round((hits[i-1]+hit)*FPS/2) if i else 0
        result.append({'frame':frame, 'item':item, 'quantity':len(g), 'through':used[item],
                       'total':totals[item], 'at':coordinates(first), 'layer':first[1]})
    if used != totals:
        raise ValueError('Tutorial quantities disagree with plan')
    return result


def sum_cues(cues):
    totals = Counter()
    for cue in cues:
        totals[cue['item']] += cue['quantity']
    return totals


def checklist_rows(table, cut, elapsed, shown):
    m,s = divmod(elapsed//FPS,60)
    for item,qty in cut['items']:
        shown[item] += qty
        table.writerow([f'{m:02}:{s:02}',cut['n'],cut['title'],name(item),'minecraft:'+item,
                        qty,'uses' if item in EFFECTS else 'blocks or items'])


def checklist(path, plan, cuts):
    """Write totals and a pick list indexed to the final movie. Fail on missing pages."""
    import csv
    expected = {0: inventory(plan, [b for r in plan['shots'] for b in r['blocks']])}
    expected.update({i: inventory(plan,r['blocks']) for i,r in enumerate(plan['shots'],1)})
    shown = defaultdict(Counter)
    live = defaultdict(Counter)
    layers_shown = defaultdict(Counter)
    elapsed = 0
    with path.open('w', encoding='utf-8', newline='') as out:
        table = csv.writer(out)
        table.writerow(['Time','Step','Section','Item','Minecraft ID','Quantity','Unit'])
        for cut in cuts:
            n = cut['n']
            if cut['key'] in ('materials','prepare'):
                checklist_rows(table,cut,elapsed,shown[n])
            elif cut['key']=='layer':
                layers_shown[n].update({item:qty*(cut['hi']-cut['lo']+1) for item,qty in cut['items']})
            if cut.get('cues'):
                live[n].update(sum_cues(cut['cues']))
            elapsed += cut['frames']
    if shown != expected:
        raise ValueError('Material pages do not match the build')
    del expected[0]
    if layers_shown != expected or live != expected:
        raise ValueError('Layer maps or placement prompts do not match the build')
