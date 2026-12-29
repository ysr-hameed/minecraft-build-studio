"""Permanent, fail-closed daily build history. No viewer data or credentials."""
import base64
import copy
import hashlib
import json
import os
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
            or row.get('status') not in ('planned', 'ready', 'published')
            or not re.fullmatch('[0-9a-f]{64}', row.get('fingerprint', ''))
            or not isinstance(row.get('lessons'), list) or not row['lessons']
            or not isinstance(row.get('cells'), list) or not row['cells']):
            raise ValueError('Invalid permanent build record')
        for p in row['cells']:
            if len(p) != 3 or any(type(n) is not int or abs(n) > 10000 for n in p):
                raise ValueError('Invalid saved geometry')
        if not all(isinstance(s, str) and len(s) < 1000 for s in row['lessons']):
            raise ValueError('Invalid saved lessons')
        seen.add(row['run_id'])
    return data


def request(token, payload=None):
    req = Request(URL + ('?ref=main' if payload is None else ''),
                  data=None if payload is None else json.dumps(payload).encode(),
                  method='GET' if payload is None else 'PUT',
                  headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                           'Content-Type': 'application/json', 'User-Agent': 'BlockSaaz'})
    with build_opener(NoRedirect).open(req, timeout=30) as reply:
        return json.loads(reply.read(2000000))


def series_event():
    import datetime as dt
    event = os.getenv('GITHUB_EVENT_NAME')
    if event == 'schedule':
        return True
    if (event != 'push' or os.getenv('GITHUB_REPOSITORY') != REPO
            or os.getenv('GITHUB_REF') != 'refs/heads/main'
            or os.getenv('GITHUB_WORKFLOW_REF') != REPO + '/.github/workflows/juniper.yml@refs/heads/main'):
        return False
    payload = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    return (payload.get('before') == '920d590d24d20f8468a9361a938bb25447f71821'
            and payload.get('after') == os.environ['GITHUB_SHA']
            and payload['head_commit']['message'] == 'Recover and publish the approved BlockSaaz episode for 2026-12-29'
            and dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date().isoformat() == '2026-12-29')


def history(token=None):
    if token:
        reply = request(token)
        data = json.loads(base64.b64decode(reply['content'], validate=False))
        return validate(data), reply['sha']
    if series_event():
        raise ValueError('Scheduled runs require live permanent history')
    return validate(json.loads((ROOT / 'history.json').read_text())), None


def overlap(a, b):
    # Align by the median, not the edge of a newly added outlying decoration.
    def centered(points):
        axes = list(zip(*points))
        mid = [sorted(v)[len(v)//2] for v in axes]
        return {(x-mid[0], y-mid[1], z-mid[2]) for x, y, z in points}
    other = centered(b)
    return max(len(shape & other) / len(shape | other)
               for variant in views(set(map(tuple, a))) for shape in [centered(variant)])


def check(candidate, data):
    best = 0.0
    for old in data['builds']:
        if candidate['kind'] == old['kind']:
            raise Repeated('This building topic has already been reserved')
        geometry = overlap(candidate['cells'], old['cells'])
        best = max(best, geometry)
        a, b = set(candidate['lessons']), set(old['lessons'])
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
                       content=base64.b64encode((json.dumps(updated, separators=(',', ':'))+'\n').encode()).decode())
        try:
            request(token, payload)
            return updated
        except HTTPError as error:
            if error.code not in (409, 422) or attempt == 2:
                raise ValueError('Could not save permanent history; publishing is blocked') from None
    raise ValueError('Permanent history write failed')


def reserve(doc, token):
    entry = dict(signature(doc), run_id=os.environ['GITHUB_RUN_ID'], date=doc['daily']['date'], status='planned')
    def change(data):
        existing = next((b for b in data['builds'] if b['run_id'] == entry['run_id']), None)
        if existing:
            if existing['fingerprint'] != entry['fingerprint']:
                raise Repeated('This run already reserved a different build')
            return data
        if any(b['date'] == entry['date'] for b in data['builds']):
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
        if not row or row['fingerprint'] != sig['fingerprint']:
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
        or report.get('run_id') != row['run_id'] or report.get('fingerprint') != row['fingerprint']
        or signature(doc)['fingerprint'] != row['fingerprint']
        or report.get('files') != row.get('files') or files(root) != row['files']):
        raise ValueError('Permanent history, thumbnail and video do not match')
    check(signature(doc), dict(version=1, builds=[b for b in data['builds'] if b is not row]))


if __name__ == '__main__':
    try:
        if sys.argv[1] != 'ready': raise ValueError('Unknown history operation')
        ready(Path(sys.argv[2]), os.environ['HISTORY_TOKEN'])
    except Exception as error:
        sys.exit('History check failed ('+type(error).__name__+'). No upload is allowed.')
