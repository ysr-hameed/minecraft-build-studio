"""Daily builds. A model can choose the brief but cannot submit geometry or commands."""
import datetime as dt
import itertools
import json
import os
import random
import subprocess
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler

import districts
from estates import DESIGNS, build as estate
from planner import compile_plan, WOOD, ROOF
from originality import compare

ROOT = Path(__file__).resolve().parent
FEATURES = {**{k:v[3] for k,v in DESIGNS.items()}, **{k:v[1] for k,v in districts.SUBJECTS.items()}}
KINDS = tuple(FEATURES)
COOLDOWN = 7


def build(spec):
    if spec['kind'] in districts.SUBJECTS:
        return districts.build(spec)
    return estate(spec)


def eligible(recent):
    # Preserve the one-use rule for the original shared estate template.
    # New subjects can lead again only after a break, with a new design.
    return [k for k in KINDS if k not in recent[-COOLDOWN:] and
            (k in districts.SUBJECTS or k not in recent)]


YARDS = ('garden','pond','arch')
MODELS = ('gpt-6-2-sol','deepseek-v4-1-flash-1017','gpt-6-1-terra','gpt-6-1-sol','gpt-6-luna')
BASE = 'https://coarena.ai/api/v1/'
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path, key=None, payload=None):
    headers = {'Accept':'application/json'}
    data = None
    if payload is not None:
        headers['Authorization'] = 'Bearer '+key
        headers['Content-Type'] = 'application/json'
        data = json.dumps(payload).encode()
    with build_opener(NoRedirect).open(Request(BASE+path, data=data, headers=headers), timeout=40) as reply:
        return json.loads(reply.read(500000))


def zero_price(row):
    from decimal import Decimal
    prices = row.get('pricing') or {}
    return all(Decimal(str(prices.get(field,'NaN'))) == 0 for field in ('prompt','completion'))


def ask(prompt, validate, fallback):
    key = os.getenv('COARENA_API_KEY','').strip()
    if key:
        try:
            free = {m['id'] for m in request('models')['data'] if m['id'] in MODELS and zero_price(m)}
        except Exception:
            print('Could not confirm model prices.')
            free = set()
        model = os.getenv('COARENA_MODEL') or MODELS[0]
        for name in dict.fromkeys((model, MODELS[1])):
            if name not in free:
                continue
            try:
                response = request('chat/completions',key,dict(model=name,max_tokens=1800,
                    messages=[dict(role='system',content='Return only the requested JSON object in English.'),
                              dict(role='user',content=prompt)]))
                raw = response['choices'][0]['message']['content'].strip()
                result = validate(json.loads(raw.removeprefix('```json').removesuffix('```').strip()))
                print('Used CoArena model',name)
                return result,name
            except HTTPError as error:
                print('CoArena request for',name,'returned HTTP',error.code)
                if error.code==401:break
            except Exception:
                # Never write an HTTP body, key, or model output to a public log.
                print('No valid answer from',name)
        print('No verified free response. Using local rules.')
    else:
        print('No CoArena secret. Using local rules.')
    return fallback,'local'


def previous():
    from novelty import history
    data, _ = history(os.getenv('HISTORY_TOKEN'))
    return [row['kind'] for row in data['builds']]


def shape(day):
    # Vary actual dimensions every day, including on a cache miss.
    slots=list(itertools.product((5,6),(4,5),(-1,0,1),(2,3),range(4,9)))
    random.Random(413).shuffle(slots)
    return list(slots[day.toordinal()%len(slots)])


def brief(day,signals=None,recent=()):
    scores=(signals or {}).get('scores',{})
    offset=day.toordinal()%len(KINDS)
    rotation=KINDS[offset:]+KINDS[:offset]
    pool = eligible(recent)
    choices = [k for k in rotation if k in pool]
    # Rotate away from the shared estate layout between topical signals.
    if any(k in DESIGNS for k in recent[-3:]):
        choices.sort(key=lambda k:k in DESIGNS)
    choices.sort(key=lambda k:-scores.get(k,0))
    hot=[k for k in choices if scores.get(k,0)>0]
    # Keep all eligible designs on the table, even with sparse feeds.
    roof=list(ROOF)[day.toordinal()%len(ROOF)]
    default=dict(kind=choices[0],wall=list(WOOD)[(day.toordinal()//3)%len(WOOD)],
                 roof=roof,yard=YARDS[day.toordinal()%3])
    options=dict(kind=choices,roof=list(ROOF),wall=list(WOOD),yard=list(YARDS))
    def check(data):
        if set(data)!=set(options) or any(data[k] not in allowed for k,allowed in options.items()):
            raise ValueError('Unknown design choice')
        if hot and data['kind'] not in hot:
            data=dict(data,kind=hot[0])
        return data
    prompt=(f'Direct a BlockSaaz build on {day}. Compare the current Minecraft building themes '
        'by recency-weighted popularity, distinct silhouette on a phone, practical lesson, lit reveal and contrast. '
        'Prefer themes with a positive signal when available. Select a coherent wall, roof and landscape. Return JSON with exactly kind, wall, roof, yard. '
        'The construction is original scripted Luanti gameplay. Allowed choices '+json.dumps(options)+
        ' Themes with relative scores and techniques '+json.dumps({k:[scores.get(k,0),FEATURES[k]] for k in choices}))
    spec,source=ask(prompt,check,default)
    return dict(**spec,source=source,seed=day.toordinal(),shape=shape(day),mirror=bool((day.toordinal()+day.toordinal()//120)%2),research=signals or {},recent=list(recent[-COOLDOWN:]))


def candidates(day, spec, archive):
    """Search cheap, deterministic layout proposals before running the camera solver."""
    rows = archive['builds']
    recent = [r['kind'] for r in rows]
    pool = eligible(recent)
    lead = spec['kind']
    others = [k for k in pool if k != lead]
    rng = random.Random(day.toordinal())
    if lead in districts.SUBJECTS:
        rng.shuffle(others)
        others.sort(key=lambda k:k in DESIGNS)
    used = {r.get('composition') for r in rows}
    previous_sets = [set(r['composition'].split('+')) for r in rows[-3:] if 'composition' in r]
    # Multiple passes over the subjects allow a fresh site after an occlusion.
    for attempt in range(8):
        for kind in [lead, *others]:
            option = dict(spec,kind=kind,feature=FEATURES[kind])
            if kind != lead:
                option['source'] = 'local'
            if kind in districts.SUBJECTS:
                seed = rng.getrandbits(63)
                lots = districts.layout(kind, seed)
                # Never repeat the same set of structures in another order,
                # orientation, colour, size or plot arrangement.
                key = '+'.join(sorted(k for k,*_ in lots))
                members = set(key.split('+'))
                if key in used or (attempt < 3 and any(len(members & old) > 2 for old in previous_sets)):
                    continue
                used.add(key)
                option.update(seed=seed,composition=key,shape=[list(p) for p in lots])
                option.pop('mirror',None)
            elif attempt:
                continue
            yield option


def camera_check(doc):
    # Validate both captures BEFORE reserving this date. A bad candidate can
    # still be replaced by a fresh layout before the date is claimed.
    import copy
    from route import frame
    for portrait in (False, True):
        frame(copy.deepcopy(doc), portrait)


def plan(day):
    from trends import research
    live=os.getenv('DAILY_RESEARCH')=='on'
    from novelty import history, signature, check, reserve
    archive, _ = history(os.getenv('HISTORY_TOKEN'))
    recent = [row['kind'] for row in archive['builds']]
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule' and any(row['date'] == day.isoformat() for row in archive['builds']):
        return skip('An episode is already reserved for today. Retry its unfinished jobs.')
    spec=brief(day,research() if live else {},recent)
    os.environ.pop('COARENA_API_KEY',None)
    attempts = 0
    for option in candidates(day,spec,archive):
        try:
            raw=build(option)
            if option.get('composition'):
                option['headline'] = raw['title'].split(' with ')[0]
                if any(r.get('headline') == option['headline'] for r in archive['builds'][-28:]):
                    continue
            if 'steps' in raw and not 30 <= len(raw['steps']) <= 64:
                continue
            attempts += 1
            doc=compile_plan(json.dumps(raw))
            compare(doc,ROOT/'plans')
            doc['daily']=dict(date=day.isoformat(),**option)
            doc['novelty']=check(signature(doc),archive)
            if not 800<=len(doc['clicks'])<=2200 or len(doc['shots'])<30:
                raise ValueError('Check the scale of the lesson.')
            camera_check(doc)
            break
        except (ValueError,subprocess.CalledProcessError) as e:
            print('Skipping invalid design',option['kind'],type(e).__name__)
            if attempts >= 12:
                return skip('No fresh design passed the structure and lesson checks.')
    else:return skip('No fresh design passed the structure and lesson checks.')
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule':
        reserve(doc, os.environ['HISTORY_TOKEN'])
    Path('Blueprint.json').write_text(json.dumps(doc))
    Path('DailyPlan.json').write_text(json.dumps(raw,indent=2)+'\n')
    print(day,doc['title'],len(doc['clicks']),'actions')


def skip(reason):
    # A previous local file can never become today's fallback upload.
    for name in ('Blueprint.json', 'DailyPlan.json'):
        Path(name).unlink(missing_ok=True)
    print('SKIPPED:', reason)
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print('skip=true', file=out)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as out:
            print('No video today. '+reason, file=out)


if __name__=='__main__':
    try:
        plan(dt.datetime.now(IST).date())
    except Exception as error:
        # Never turn missing/corrupt history or an uncertain write into a reset.
        raise SystemExit('Daily planning stopped ('+type(error).__name__+'). No upload is allowed.') from None
