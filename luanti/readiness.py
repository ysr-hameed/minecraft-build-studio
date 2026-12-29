"""Read-only upcoming-episode preflight, including both camera layouts."""
import copy
import datetime as dt
import json
import os
from pathlib import Path
import tempfile

import daily
from novelty import history
from route import frame


def check(day):
    archive, _ = history(os.getenv('HISTORY_TOKEN'))
    remaining = sorted(set(daily.KINDS)-{r['kind'] for r in archive['builds']})
    print(f'{len(remaining)} unused building families remain.')
    if len(remaining) <= 3:
        print('::warning::Design catalogue nearly exhausted. Add original architecture before it runs out.')
    # This check must NEVER reserve a date, publish, or consume a model key.
    previous = {k: os.environ.get(k) for k in ('GITHUB_EVENT_NAME','COARENA_API_KEY','DAILY_RESEARCH','GITHUB_OUTPUT')}
    old_cwd = Path.cwd()
    try:
        os.environ['GITHUB_EVENT_NAME'] = 'readiness'
        for k in ('COARENA_API_KEY','DAILY_RESEARCH','GITHUB_OUTPUT'): os.environ.pop(k,None)
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            daily.plan(day)
            path=Path('Blueprint.json')
            if not path.exists(): raise ValueError('No original design is available for the upcoming episode')
            doc=json.loads(path.read_text())
            for portrait in (False,True): frame(copy.deepcopy(doc),portrait)
            result=dict(date=day.isoformat(),title=doc['title'],kind=doc['daily']['kind'],
                        placements=len(doc['clicks']),remaining_families=len(remaining),camera_layouts=['landscape','portrait'])
    finally:
        os.chdir(old_cwd)
        for k,v in previous.items():
            if v is None: os.environ.pop(k,None)
            else: os.environ[k]=v
    print('Readiness passed:',json.dumps(result))
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:
            out.write(f"\nUpcoming episode {result['date']}: {result['title']}. Both camera layouts passed. {len(remaining)} unused families. This is a preflight, not an upload receipt.\n")
    return result


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--date',type=dt.date.fromisoformat)
    args=p.parse_args()
    now=dt.datetime.now(daily.IST)
    day=args.date or (now.date()+dt.timedelta(days=now.hour>=15))
    check(day)
