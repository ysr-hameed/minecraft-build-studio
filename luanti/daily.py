"""Daily builds. A model can choose the brief but cannot submit geometry or commands."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPRedirectHandler

from atelier import hall
from planner import compile_plan, WOOD, ROOF
from originality import compare

ROOT = Path(__file__).resolve().parent
KINDS = ('library','greenhouse','station','cottage','observatory','workshop','shrine','cafe')
EXTRAS = ('gate','pergola','garden','pavilion','pond','bell')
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


def calendar(day):
    # Vary the structure even with no credentials. A full round visits every
    # combination of building, annex, hall size and path length once.
    i = (day-dt.date(2026,12,28)).days
    kind = KINDS[i%8]
    extra = EXTRAS[(i-i//8)%6]
    large = bool((i//48+i)%2)
    length = 4+((i//96+i)%4)
    return kind, extra, large, length


def candidates(day):
    # Alternate sets of subjects so yesterday's building cannot win again.
    kind,extra,large,length=calendar(day)
    alt=KINDS[(KINDS.index(kind)+4)%len(KINDS)]
    offset=EXTRAS.index(extra)
    offers=[(kind,extra),(alt,EXTRAS[(offset+2)%6]),(kind,EXTRAS[(offset+4)%6])]
    return [(k,e,large,length) for k,e in offers]


def brief(day):
    offers=candidates(day)
    features={'library':'lit clock tower and bookshelves','station':'clock tower and platform',
              'greenhouse':'stepped glass dome over planting beds','cottage':'side bedroom and roof terrace',
              'observatory':'glass dome and telescope','workshop':'clock tower and workbench',
              'cafe':'serving counter and glass terrace','shrine':'gold sun and lanterns'}
    options={'wall':list(WOOD),'roof':list(ROOF),'yard':['path','garden','pool']}
    choices=dict(topic=1,wall=list(WOOD)[day.toordinal()%len(WOOD)],
                 roof=list(ROOF)[(day.toordinal()//2)%len(ROOF)],yard='garden')
    menu=[dict(topic=i,building=k,feature=features[k],outside=e)
          for i,(k,e,_,_) in enumerate(offers,1)]
    def check(data):
        if (set(data)!=set(choices) or type(data['topic']) is not int or data['topic'] not in (1,2,3)
                or any(data[k] not in v for k,v in options.items())):
            raise ValueError('Unknown topic or material')
        return data
    prompt=(f'Choose the strongest BlockSaaz Luanti video for {day}. Compare these three projects for '
            'a clear opening view on a phone, a memorable night reveal and a building lesson that '
            'works in a full tutorial. Choose a roof that contrasts with the wall and a yard that '
            'complements the feature. Return only topic (integer 1, 2 or 3), wall, roof and yard. '
            'Projects '+json.dumps(menu)+' Allowed materials and yards '+json.dumps(options))
    picked,source=ask(prompt,check,choices)
    kind,extra,large,length=offers[picked['topic']-1]
    print('Selected topic',picked['topic'],'of',len(offers),kind,extra)
    return dict(kind=kind,extra=extra,large=large,length=length,source=source,**picked)


def design(spec):
    kind, extra = spec['kind'],spec['extra']
    r = 6 if spec['large'] else 5
    roof = ROOF[spec['roof']]
    base = hall(dict(building=kind,size='large' if r==6 else 'medium',
                     roof=spec['roof'],yard=spec['yard']), WOOD[spec['wall']],roof)
    steps = [[s['phase'],s['guide'],s['ops']] for s in base['chapters']]
    water = steps.pop() if steps[-1][0]=='water' else None
    # Build a side path to a separate, usable garden feature on the right.
    x = r+spec['length']+1
    def add(tip,*ops):
        steps.append(['exterior',tip,list(ops)])
    def b(m,a,h,z,w=1,t=1,d=1):
        return [m,x+a,h,z,w,t,d]
    stone,post,light,plank = 'stone_bricks','dark_oak_planks','sea_lantern','birch_planks'
    add('Turn right at the porch. Lay a path one block wide.',
        [stone,3,0,5,x-6,1,1])
    add('Build a 7 by 7 stone base at the end of the path.',b(stone,-3,0,1,7,1,7))
    if extra=='gate':
        add('Build two posts, 5 blocks high. Leave 3 blocks between them.',
            *[b(post,a,1,4,1,5) for a in (-2,2)])
        add('Join the posts. Add a second beam one block above the first.',
            b('red_concrete',-3,5,4,1),b('red_concrete',-1,5,4,3),b('red_concrete',3,5,4),
            b(roof,-4,6,4,9))
        add('Hang a lamp just inside each post.',*[b(light,a,4,4) for a in (-1,1)])
    elif extra=='pond':
        add('Make a square pond. Keep the middle 3 by 3 area open.',
            b(stone,-2,1,2,5),b(stone,-2,1,6,5),*[b(stone,a,1,3,1,1,3) for a in (-2,2)])
        add('Light the back corners of the pond.',*[b(light,a,2,2) for a in (-2,2)])
        steps.append(['water','Fill the pond from two sides.',[b('water_bucket',-1,1,3,3,1,3)]])
    elif extra=='garden':
        add('Plant two rows of leaves. Leave a path down the middle.',
            *[b('oak_leaves',a,1,2,1,1,5) for a in (-2,2)])
        add('Add a bench at the back. Put a lamp on each side.',
            b(plank,-1,1,2,3),b(post,-1,2,2,3),*[b(light,a,2,2) for a in (-2,2)])
    else:
        add('Place four posts around a 5 by 5 square. Make each post 4 blocks high.',
            *[b(post,a,1,z,1,4) for a in (-2,2) for z in (2,6)])
        add('Join the posts with two beams. Let each end stick out one block.',
            *[b(plank,a,5,1,1,1,7) for a in (-2,2)])
        if extra=='pergola':
            add('Lay four roof beams. Leave a gap between each pair.',
                *[b(roof,-3,6,z,7) for z in (1,3,5,7)])
            add('Hang a light from each of the middle beams.',b(light,0,5,3),b(light,0,5,5))
        elif extra=='pavilion':
            add('Cover the frame with a 7 by 7 roof.',b(roof,-3,6,1,7,1,7))
            add('Add a smaller roof layer. Put a light at the front and back.',
                b(roof,-2,7,2,5,1,5),b(light,0,5,2),b(light,0,5,6))
        else:
            add('Put a beam across the middle. Hang a gold bell below it.',
                b(roof,-3,6,4,7),b('gold_block',0,5,4,1,1,1),b('gold_block',-1,4,4,3))
            add('Place a lamp above each end of the beam.',*[b(light,a,7,4) for a in (-3,3)])
    if water:steps.append(water)
    title = f"{spec['roof'].title()} {kind.title()} with a {extra.title()}"
    entry = [0,0,8]
    details = [dict(name='Garden lights',min=[x-4,1,1],max=[x+4,8,7],counts={light:2}),
               dict(name='Front doorway',min=[-1,4,4],max=[1,4,4],counts={light:1})]
    architecture = dict(concept=f'The path connects the {kind} to a small {extra}.',
        approach='Walk through the porch or turn right at the door.',
        roof='A stepped glass roof' if kind in ('greenhouse','observatory') else 'A peaked roof with windows at both ends.',
        night='Lamps mark the door and the side path.',entry=entry,
        destinations={'Main room':[0,0,1],'Side room':[-r-1,0,0],'Garden path':[x-3,0,4]},
        clear=[[0,1,4],[0,2,4]],details=details)
    topics=['Stone outline','Wood floor','Side room floor','Corner posts','Back wall',
            'Back windows','Right wall','Side doorway','Left window','Right window',
            'Door frame','Side room posts','Glass walls','Back of the room','Side room',
            'Main room','Top beams','Side roof']
    if kind in ('library','station','workshop'):
        topics+=['Clock tower','Clock face','Tower roof']
    else:
        topics+=['Telescope' if kind=='observatory' else 'Roof railing']
    topics+=[('Glass dome' if kind in ('greenhouse','observatory') else 'Roof')+f' layer {i}' for i in range(1,5)]
    topics+=['Skylight' if kind in ('greenhouse','observatory') else 'Roof ridge',
             'Porch','Porch roof','Station platform' if kind=='station' else 'Front path','Path lights']
    if spec['yard']=='garden':topics.append('Hedges')
    if water:topics.append('Pool border')
    topics+=['Side path',extra.title()+' floor']
    topics+={'gate':['Gate posts','Gate beams','Gate lights'],
             'garden':['Hedges','Garden bench'],'pond':['Pond edges','Pond lights','Fill the pond'],
             'pergola':['Pergola posts','Side beams','Open roof','Hanging lights'],
             'pavilion':['Pavilion posts','Side beams','Pavilion roof','Roof lights'],
             'bell':['Bell posts','Side beams','Gold bell','Bell lights']}[extra]
    if water:topics.append('Fill the pool')
    return dict(title=title,steps=steps,topics=topics,architecture=architecture)


def plan(day):
    spec = brief(day)
    os.environ.pop("COARENA_API_KEY",None)
    raw = design(spec)
    doc = compile_plan(json.dumps(raw))
    compare(doc,ROOT/'plans')
    doc['daily'] = dict(date=day.isoformat(),**spec)
    Path('Blueprint.json').write_text(json.dumps(doc))
    Path('DailyPlan.json').write_text(json.dumps(raw,indent=2)+'\n')
    print(day,doc['title'],len(doc['clicks']),'actions')


if __name__=='__main__':
    plan(dt.datetime.now(IST).date())
