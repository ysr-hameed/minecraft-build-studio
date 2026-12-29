"""Bounded same-day recovery before an upload starts; never resend uncertain media."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO='ysr-hameed/minecraft-build-studio'
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args): return None


def api(path,method='GET'):
    if not path.startswith('/actions/'):
        raise ValueError('Unexpected recovery endpoint')
    req=Request('https://api.github.com/repos/'+REPO+path,method=method,
        data=b'{}' if method=='POST' else None,
        headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],
                 'Accept':'application/vnd.github+json','Content-Type':'application/json',
                 'User-Agent':'BlockSaaz-recovery','X-GitHub-Api-Version':'2022-11-28'})
    with build_opener(NoRedirect).open(req,timeout=30) as response:
        raw=response.read(4000000)
        return json.loads(raw) if raw else {}


def items(path,key):
    rows=[]
    for page in range(1,11):
        data=api(path+('&' if '?' in path else '?')+f'per_page=100&page={page}')
        rows.extend(data[key])
        if len(rows)>=data['total_count']: return rows
    raise ValueError('Recovery listing incomplete; no retry allowed')


def decision(run,jobs,artifacts,today,history):
    if (run.get('event')!='schedule' or run.get('head_branch')!='main'
        or run.get('path')!='.github/workflows/juniper.yml'
        or run.get('repository',{}).get('full_name')!=REPO):
        return False,'Not an owned daily recording'
    created=dt.datetime.fromisoformat(run['created_at'].replace('Z','+00:00')).astimezone(IST).date()
    if created!=today: return False,'Outside the original India date'
    if run.get('status')!='completed' or run.get('conclusion') not in ('failure','timed_out'):
        return False,'No completed failure to retry'
    if run.get('run_attempt',1)>=3: return False,'Three attempts used; needs investigation'
    if any(a['name'].startswith('blocksaaz-') for a in artifacts):
        return False,'An upload was reserved; reconcile the destination before retrying'
    for job in jobs:
        for step in job.get('steps',[]):
            if (step['name'] in ('Publish to @blocksaaz','Reserve this daily upload before contacting the platform')
                and step.get('status') in ('in_progress','completed') and step.get('conclusion')!='skipped'):
                return False,'Publication may have started; no automatic resend'
    reserved=any(str(r['run_id'])==str(run['id']) for r in history['builds'])
    if reserved and any(j['name']=='plan' and j.get('conclusion') in ('failure','timed_out') for j in jobs):
        return False,'Plan reserved before failure; preserve the original take for review'
    return True,'Retry failed jobs on the original commit and run'


def main():
    from novelty import history
    now=dt.datetime.now(IST)
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    if 'workflow_run' in event:
        run_ids=[event['workflow_run']['id']]
    else:
        runs=items('/actions/workflows/juniper.yml/runs?event=schedule&branch=main&created='+now.date().isoformat(),'workflow_runs')
        run_ids=[r['id'] for r in runs]
        if not run_ids:
            raise ValueError('No scheduled recording has started today; check the scheduler')
    archive,_=history(os.environ['GH_TOKEN'])
    for run_id in run_ids:
        run=api(f'/actions/runs/{int(run_id)}')
        jobs=items(f'/actions/runs/{int(run_id)}/jobs?filter=latest','jobs')
        artifacts=items(f'/actions/runs/{int(run_id)}/artifacts','artifacts')
        retry,reason=decision(run,jobs,artifacts,now.date(),archive)
        print(run_id,reason)
        if retry:
            # No blind network retries: a timed-out POST may already be accepted.
            api(f'/actions/runs/{int(run_id)}/rerun-failed-jobs','POST')
        elif run.get('conclusion') in ('failure','timed_out'):
            raise ValueError(reason)


if __name__=='__main__':
    try: main()
    except Exception as e:
        # Error classes/messages from our own checks only; never dump API bodies.
        print('::error::Daily recovery needs attention ('+type(e).__name__+'). Inspect the original run and upload receipts.')
        raise SystemExit(1) from None
