"""Permanent, fail-closed daily build history. No viewer data or credentials."""
import base64
import copy
import hashlib
import json
import os
from series_trigger import series_event, release_slot
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler

from originality import cells, views

ROOT = Path(__file__).resolve().parent
REPO = 'ysr-hameed/minecraft-build-studio'
URL = f'https://api.github.com/repos/{REPO}/contents/luanti/history.json'
# Studio rules, not YouTube/Meta approval thresholds.
GEOMETRY_LIMIT = .80
LESSON_LIMIT = .85


class Repeated(ValueError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def signature(doc):
    # Compare the construction separately from planting/water/landscape.
    shots = doc.get('shots', [])
    excluded = {s['chapter'] for s in shots if s.get('phase') in ('landscape', 'water')}
    solid = dict(doc, clicks=[c for c in doc['clicks'] if c.get('chapter') not in excluded])
    points = sorted(next(views(cells(solid))))
    lessons = sorted(set(' '.join(re.findall(r'[a-z]+', s.get('guide', '').lower()))
                         for s in shots if s.get('guide')))
    data = dict(kind=doc['daily']['kind'], cells=points, lessons=lessons)
    if 'composition' in doc['daily']:
        data.update(composition=doc['daily']['composition'], headline=doc['daily']['headline'])
    data['fingerprint'] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return data


def validate(data):
    if not isinstance(data, dict) or data.get('version') != 1 or not isinstance(data.get('builds'), list):
        raise ValueError('Missing or invalid permanent build history')
    seen = set()
    for row in data['builds']:
        if (not isinstance(row, dict) or not re.fullmatch(r'[0-9]+', row.get('run_id', ''))
            or row['run_id'] in seen or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', row.get('date', ''))
            or not re.fullmatch(r'[a-z]+', row.get('kind', ''))
            or row.get('slot','daily') not in ('daily','extra')
            or row.get('status') not in ('planned', 'ready', 'published')
            or not re.fullmatch('[0-9a-f]{64}', row.get('fingerprint', ''))
            or not isinstance(row.get('lessons'), list) or not row['lessons']
            or not isinstance(row.get('cells'), list) or not row['cells']):
            raise ValueError('Invalid permanent build record')
        if 'composition' in row:
            if (not re.fullmatch(r'[a-z]+(?:[+][a-z]+){2,5}', row['composition'])
                    or row['kind'] not in row['composition'].split('+')
                    or not isinstance(row.get('headline'), str) or not row['headline']):
                raise ValueError('Invalid site composition')
        for p in row['cells']:
            if len(p) != 3 or any(type(n) is not int or abs(n) > 10000 for n in p):
                raise ValueError('Invalid saved geometry')
        if not all(isinstance(s, str) and len(s) < 1000 for s in row['lessons']):
            raise ValueError('Invalid saved lessons')
        fields = ['kind','cells','lessons']
        if 'composition' in row:
            members = row['composition'].split('+')
            if members != sorted(set(members)):
                raise ValueError('Invalid composition order')
            fields += ['composition','headline']
        raw = json.dumps({k:row[k] for k in fields},sort_keys=True).encode()
        if hashlib.sha256(raw).hexdigest() != row['fingerprint']:
            raise ValueError('History fingerprint mismatch')
        seen.add(row['run_id'])
    return data


def request(token, payload=None, *, url=URL):
    req = Request(url + ('?ref=main' if payload is None else ''),
                  data=None if payload is None else json.dumps(payload).encode(),
                  method='GET' if payload is None else 'PUT',
                  headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                           'Content-Type': 'application/json', 'User-Agent': 'BlockSaaz'})
    with build_opener(NoRedirect).open(req, timeout=30) as reply:
        return json.loads(reply.read(2000000))


# Keep every Contents API read below its inline file limit. Write immutable,
# content-addressed pages first, then CAS only the small history index. Unlinked
# pages from an interrupted or conflicting transaction never become history.
PAGE_BYTES = 700_000


def encode(data):
    return (json.dumps(data, separators=(',', ':'))+'\n').encode()


def page_url(key):
    if not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('Invalid history page key')
    return URL.removesuffix('.json')+'/'+key+'.json'


def read_page(key, token):
    url = page_url(key)
    if token:
        raw = base64.b64decode(request(token, url=url)['content'])
    else:
        raw = (ROOT/'history'/(key+'.json')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != key:
        raise ValueError('History page mismatch')
    rows = json.loads(raw)
    if not isinstance(rows, list) or not rows:
        raise ValueError('Empty history page')
    return rows


def history(token=None):
    if token:
        reply = request(token)
        data = json.loads(base64.b64decode(reply['content']))
        sha = reply['sha']
    else:
        if series_event():
            raise ValueError('Scheduled runs require live permanent history')
        data, sha = json.loads((ROOT/'history.json').read_text()), None
    validate(data)
    if 'pages' in data:
        if not isinstance(data['pages'], list) or not data['pages']:
            raise ValueError('Missing history pages')
        prior = [r for key in data['pages'] for r in read_page(key, token)]
        if len(prior) != data['archived']:
            raise ValueError('Incomplete history')
        data['builds'] = prior + data['builds']
    elif 'archived' in data:
        raise ValueError('Missing history index')
    return validate(data), sha


def pack(data, token):
    known = set(data.get('pages', []))
    pages, chunk, size, archived = [], [], 2, 0
    for row in data['builds']:
        length = len(encode(row))
        if length + 2 > PAGE_BYTES:
            raise ValueError('Oversized history entry')
        if size + length > PAGE_BYTES:
            raw = encode(chunk)
            key = hashlib.sha256(raw).hexdigest()
            if key not in known:
                payload = dict(message='Archive daily designs [setup-only]', branch='main',
                               content=base64.b64encode(raw).decode())
                try:
                    request(token, payload, url=page_url(key))
                except HTTPError as error:
                    if error.code not in (409, 422):
                        raise
                    # Another writer (or a previous interrupted save) may
                    # already have created exactly this immutable page.
                    read_page(key, token)
            pages.append(key)
            archived += len(chunk)
            chunk, size = [], 2
        chunk.append(row)
        size += length
    result = dict(version=1, builds=chunk)
    if pages:
        result.update(pages=pages, archived=archived)
    return encode(result)


def centered(points):
    axes = list(zip(*points))
    mid = [sorted(v)[len(v)//2] for v in axes]
    return {(x-mid[0], y-mid[1], z-mid[2]) for x,y,z in points}


def orientations(points):
    return [centered(shape) for shape in views(set(map(tuple, points)))]


def similarity(shapes, other):
    shared = max(len(s & other) for s in shapes)
    return shared / (len(shapes[0]) + len(other) - shared)


def overlap(a, b):
    return similarity(orientations(a), centered(b))


def silhouette(cells):
    """Project normalized occupied cells, so resizing or recolouring a build
    won't create an easy new subject. All three axes share the same scale."""
    scale=max(max(axis) for axis in zip(*cells)) or 1
    bins={v:round(31*v/scale) for row in cells for v in row}
    planes=[set(),set(),set()]
    for a,b,c in cells:
        x,y,z=bins[a],bins[b],bins[c]
        planes[0].add(32*x+y)
        planes[1].add(32*z+y)
        planes[2].add(32*x+z)
    return planes


def outline_match(first,second):
    return min(len(a & b)/len(a | b) for a,b in zip(first,second))


def check(candidate, data):
    best = 0.0
    shapes = orientations(candidate['cells'])
    title = candidate.get('headline','').strip().casefold()
    size = len(candidate['cells'])
    profile = None
    a = set(candidate['lessons'])
    for old in data['builds']:
        if candidate.get('composition') and candidate['composition'] == old.get('composition'):
            raise Repeated('This combination of structures has already been used')
        if candidate['kind'] == old['kind'] and not candidate.get('composition'):
            raise Repeated('This building topic has already been reserved')
        if title and title==old.get('headline','').strip().casefold():
            raise Repeated('This build title has already been used')
        # Geometry can never exceed the ratio of the two set sizes.
        count=len(old['cells'])
        geometry = (similarity(shapes, centered(old['cells']))
                    if min(count,size)>=GEOMETRY_LIMIT*max(count,size) else 0.0)
        if title and candidate['kind']==old['kind'] and geometry<GEOMETRY_LIMIT:
            profile=profile or silhouette(candidate['cells'])
            if outline_match(profile,silhouette(old['cells']))>=.88:
                raise Repeated('The normalized front, side and plan views repeat a build')
        best = max(best, geometry)
        b = set(old['lessons'])
        lesson = len(a & b) / max(1, len(a | b))
        if geometry >= GEOMETRY_LIMIT or lesson >= LESSON_LIMIT:
            raise Repeated('Structure or tutorial lessons are too similar to an earlier episode')
    return dict(compared=len(data['builds']), closest_geometry=round(best, 4))


def save(token, change):
    # Optimistic writes merge unrelated changes; never overwrite history on conflict.
    for attempt in range(3):
        data, sha = history(token)
        updated = change(copy.deepcopy(data))
        validate(updated)
        if updated == data:
            return data
        payload = dict(message='Remember daily build progress [setup-only]', branch='main', sha=sha,
                       content=base64.b64encode(pack(updated, token)).decode())
        try:
            request(token, payload)
            return updated
        except HTTPError as error:
            if error.code not in (409, 422) or attempt == 2:
                raise ValueError('Could not save permanent history; publishing is blocked') from None
    raise ValueError('Permanent history write failed')


def require_published_daily(data, day):
    base = [b for b in data['builds'] if b['date']==day and b.get('slot','daily')=='daily']
    if len(base)!=1 or base[0]['status']!='published':
        raise ValueError('Extra episode requires a published daily recording')


def reserve(doc, token):
    entry = dict(signature(doc), run_id=os.environ['GITHUB_RUN_ID'], date=doc['daily']['date'], status='planned')
    slot = doc['daily'].get('slot','daily')
    if slot != 'daily':
        if slot != 'extra' or release_slot() != 'extra':
            raise ValueError('Missing extra release request')
        entry['slot'] = slot
    def change(data):
        if slot == 'extra':
            require_published_daily(data, entry['date'])
        existing = next((b for b in data['builds'] if b['run_id'] == entry['run_id']), None)
        if existing:
            if (existing['fingerprint'] != entry['fingerprint'] or existing['date'] != entry['date']
                    or existing.get('slot','daily') != slot):
                raise Repeated('This run already reserved a different build')
            return data
        if any(b['date'] == entry['date'] and b.get('slot','daily') == slot for b in data['builds']):
            raise Repeated('An episode was already reserved for this date')
        check(entry, data)
        data['builds'].append(entry)
        return data
    save(token, change)


def files(root):
    result = {}
    for name in ('Short.mp4', 'Tutorial.mp4', 'Thumbnail.jpg'):
        with (root/name).open('rb') as source:
            result[name] = hashlib.file_digest(source, 'sha256').hexdigest()
    return result


def ready(root, token):
    from delivery import validate_files
    doc, _ = validate_files(lambda name: (root/name).read_bytes(), os.environ['GITHUB_RUN_ID'],
                            os.environ['GITHUB_SHA'])
    sig = signature(doc)
    hashes = files(root)
    receipt = json.loads((root/'Recording.json').read_text())
    def change(data):
        row = next((b for b in data['builds'] if b['run_id'] == os.environ['GITHUB_RUN_ID']), None)
        if not row or row['fingerprint'] != sig['fingerprint'] or row.get('slot','daily') != doc['daily'].get('slot','daily'):
            raise ValueError('Build does not match its permanent reservation')
        others = dict(version=1, builds=[b for b in data['builds'] if b is not row])
        check(sig, others)
        for old in others['builds']:
            if any(hashes[n] == old.get('files', {}).get(n) for n in ('Short.mp4', 'Tutorial.mp4')):
                raise Repeated('A video file has already been used')
            if set(receipt['visuals'].values()) & set(old.get('visuals', {}).values()):
                raise Repeated('Decoded video content has already been used')
        if row.get('files') and row['files'] != hashes:
            raise ValueError('A reserved export changed; do not retry publishing')
        row.update(status='ready', files=hashes, visuals=receipt['visuals'])
        return data
    save(token, change)
    (root/'Novelty.json').write_text(json.dumps(dict(run_id=os.environ['GITHUB_RUN_ID'],
        fingerprint=sig['fingerprint'], files=hashes, status='ready'), indent=2)+'\n')


def verify(root, doc, token):
    if not token:
        raise ValueError('Live history is required before publishing')
    report = json.loads((root/'Novelty.json').read_text())
    data, _ = history(token)
    row = next((b for b in data['builds'] if b['run_id'] == os.environ['GITHUB_RUN_ID']), None)
    if (not row or row['status'] not in ('ready', 'published') or report.get('status') != 'ready'
        or row.get('slot','daily') != doc['daily'].get('slot','daily')
        or report.get('run_id') != row['run_id'] or report.get('fingerprint') != row['fingerprint']
        or signature(doc)['fingerprint'] != row['fingerprint']
        or report.get('files') != row.get('files') or files(root) != row['files']):
        raise ValueError('Permanent history, thumbnail and video do not match')
    check(signature(doc), dict(version=1, builds=[b for b in data['builds'] if b is not row]))


def published(token):
    """The final job runs only after the configured upload jobs succeed."""
    if not series_event():
        raise ValueError('Expected a daily release')
    def change(data):
        row = next((b for b in data['builds'] if b['run_id'] == os.environ['GITHUB_RUN_ID']), None)
        if not row or row.get('slot','daily') != release_slot() or row['status'] not in ('ready', 'published') or not row.get('files'):
            raise ValueError('Missing verified recording')
        row['status'] = 'published'
        return data
    save(token, change)


if __name__ == '__main__':
    try:
        if sys.argv[1] == 'published':
            published(os.environ['HISTORY_TOKEN'])
        elif sys.argv[1] == 'ready':
            ready(Path(sys.argv[2]), os.environ['HISTORY_TOKEN'])
        else:
            raise ValueError('Unknown history operation')
    except Exception as error:
        sys.exit('History check failed ('+type(error).__name__+'). Inspect the run and upload receipts before retrying.')
