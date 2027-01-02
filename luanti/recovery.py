"""Bounded same-day recovery before an upload starts; never resend uncertain media."""
import datetime as dt
import json
import os
import time
from http.client import RemoteDisconnected, IncompleteRead
from urllib.error import HTTPError, URLError
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO='ysr-hameed/minecraft-build-studio'
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args): return None


def api(path,method='GET',payload=None):
    if not path.startswith('/actions/'):
        raise ValueError('Unexpected recovery endpoint')
    req=Request('https://api.github.com/repos/'+REPO+path,method=method,
        data=json.dumps(payload or {}).encode() if method=='POST' else None,
        headers={'Authorization':'Bearer '+(os.getenv('GH_TOKEN') or os.environ['HISTORY_TOKEN']),
                 'Accept':'application/vnd.github+json','Content-Type':'application/json',
                 'User-Agent':'BlockSaaz-recovery','X-GitHub-Api-Version':'2022-11-28'})
    # Read failures are safe to retry. A dropped dispatch or rerun reply
    # can already represent an accepted action, so send each POST only once.
    for attempt in range(3):
        try:
            with build_opener(NoRedirect).open(req,timeout=30) as response:
                raw=response.read(4000000)
                return json.loads(raw) if raw else {}
        except HTTPError as error:
            if method!='GET' or attempt==2 or error.code not in (502,503,504):
                raise
            error.close()
        except (RemoteDisconnected, IncompleteRead, ConnectionError, TimeoutError, URLError):
            if method!='GET' or attempt==2:
                raise
        time.sleep(2**(attempt+1))


def items(path,key):
    rows=[]
    for page in range(1,11):
        data=api(path+('&' if '?' in path else '?')+f'per_page=100&page={page}')
        rows.extend(data[key])
        if len(rows)>=data['total_count']: return rows
    raise ValueError('Recovery listing incomplete; no retry allowed')


def decision(run,jobs,artifacts,today,history):
    reserved=any(str(r['run_id'])==str(run['id']) and r.get('date')==today.isoformat()
                 for r in history['builds'])
    # Only a live date reservation can promote a push/dispatch to a retryable episode.
    owned_event=run.get('event')=='schedule' or (reserved and run.get('event') in ('push','workflow_dispatch'))
    if (not owned_event or run.get('head_branch')!='main'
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
    if any(str(r['run_id'])==str(run['id']) for r in history['builds']) and any(j['name']=='plan' and j.get('conclusion') in ('failure','timed_out') for j in jobs):
        return False,'Plan reserved before failure; preserve the original take for review'
    return True,'Retry failed jobs on the original commit and run'


def failed_capture(row, day):
    """Allow one replacement only if the original could never reach upload."""
    if (row.get('slot','daily')!='daily' or row['date']!=day.isoformat()
        or row.get('status')!='planned' or not str(row.get('run_id','')).isdigit() or 'files' in row
        or ('replaces' in row and (not row['replaces'].get('run_id') or row.get('camera_revision',0)>=3))):
        return False
    rid=int(row['run_id'])
    run=api(f'/actions/runs/{rid}')
    if (run['id']!=rid or run['status']!='completed'
        or run['conclusion'] not in ('failure','timed_out')
        or run['head_branch']!='main' or run['path']!='.github/workflows/juniper.yml'
        or run['event'] not in ('push','schedule','workflow_dispatch')
        or run['repository']['full_name']!=REPO):
        return False
    jobs=items(f'/actions/runs/{rid}/jobs?filter=all','jobs')
    # Retain the successful camera artifact and retry only the failed job first.
    if run.get('run_attempt',1)<2 and any(j['name'].startswith('capture (')
            and j['conclusion']=='success' for j in jobs):
        return False
    if not any(j['name'].startswith('capture (') and j['conclusion'] in ('failure','timed_out')
               and any(s['name']=='Record Mineclonia and verify this layout'
                       and s.get('conclusion') in ('failure','timed_out') for s in j['steps'])
               for j in jobs):
        return False
    if any(j.get('conclusion')!='skipped' and j['name']!='plan'
           and not j['name'].startswith('capture (') for j in jobs):
        return False
    if any(a['name'].startswith('blocksaaz-') for a in items(f'/actions/runs/{rid}/artifacts','artifacts')):
        return False
    return not any(items(f'/actions/artifacts?name=blocksaaz-{day.isoformat()}-{kind}','artifacts')
                   for kind in ('youtube_tutorial','youtube_short','instagram_reel'))


def recover_missing(now):
    # Only timer events may start a new episode. A completed workflow must never
    # recursively create a replacement. The planner still checks live history
    # under the same lock as the main schedule, even if both start together.
    if now.time() < dt.time(7, 15):
        print('Before the India release window.')
        return
    day=now.date().isoformat()
    runs=items('/actions/workflows/juniper.yml/runs?branch=main&created='+day,'workflow_runs')
    for run in runs:
        if run['status']!='completed':
            print('A recording is already queued or running.',run['id'])
            return
    # Never infer a missing upload from a failed or incomplete history read.
    # Claims are created before bytes are sent and survive ambiguous outcomes.
    for kind in ('youtube_tutorial','youtube_short','instagram_reel'):
        name=f'blocksaaz-{day}-{kind}'
        if items('/actions/artifacts?name='+name,'artifacts'):
            raise ValueError('Upload already reserved. Inspect receipts.')
    api('/actions/workflows/juniper.yml/dispatches','POST',
        {'ref':'main','inputs':{'build':'daily','publish_date':day}})
    print('Requested missing daily recording for',day)


def main():
    from novelty import history
    now=dt.datetime.now(IST)
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    archive,_=history(os.environ['GH_TOKEN'])
    today=[r for r in archive['builds'] if r['date']==now.date().isoformat()]
    # Timers only recover the regular daily release. An explicitly requested
    # extra can recover its own pre-upload failure on workflow completion.
    triggered_id=str(event.get('workflow_run',{}).get('id',''))
    slot='extra' if any(r.get('slot')=='extra' and str(r['run_id'])==triggered_id for r in today) else 'daily'
    today=[r for r in today if r.get('slot','daily')==slot]
    if len(today)>1:
        raise ValueError('Conflicting reservations')
    if today and today[0]['status']=='published':
        print('Today is already published.')
        return
    if 'workflow_run' in event:
        triggered=event['workflow_run']
        if triggered['conclusion'] not in ('failure','timed_out'):
            return
        if today and str(triggered['id'])!=str(today[0]['run_id']):
            return
        if not today and triggered['event']!='schedule':
            return
        run_ids=[triggered['id']]
    elif today:
        run_ids=[today[0]['run_id']]
    elif os.environ.get('GITHUB_EVENT_NAME')=='schedule':
        return recover_missing(now)
    else:
        print('No reserved run to retry.')
        return
    for run_id in run_ids:
        run=api(f'/actions/runs/{int(run_id)}')
        jobs=items(f'/actions/runs/{int(run_id)}/jobs?filter=latest','jobs')
        artifacts=items(f'/actions/runs/{int(run_id)}/artifacts','artifacts')
        retry,reason=decision(run,jobs,artifacts,now.date(),archive)
        print(run_id,reason)
        if today and failed_capture(today[0],now.date()):
            api('/actions/workflows/juniper.yml/dispatches','POST',
                {'ref':'main','inputs':{'build':'daily','publish_date':now.date().isoformat()}})
            print('Requested alternate design after failed capture',run_id)
            return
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
