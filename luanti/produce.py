"""Submit an approved Luanti plan to Juniper and retrieve both finished edits."""
import argparse
import csv
import io
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parent
REPO = 'ysr-hameed/minecraft-build-studio'
WORKFLOW = 'juniper.yml'


def run(*cmd, cwd=ROOT):
    return subprocess.check_output(cmd, cwd=cwd, text=True).strip()


def gh(*args):
    return run('gh', *args, '--repo', REPO)


def check(plan):
    from planner import compile_plan
    from review_plan import review
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}\.json',plan.name) or plan.is_symlink():
        raise ValueError('Use a regular plan file with a lowercase name ending in .json')
    raw=json.loads(plan.read_text())
    if not isinstance(raw,dict) or not ('steps' in raw or 'chapters' in raw):
        raise ValueError('Submit measured steps or chapters, not a catalogue or model prompt')
    doc=compile_plan(json.dumps(raw,separators=(',',':'),ensure_ascii=False))
    review(doc)
    return doc


def submit(plan,style,skin):
    # An isolated checkout avoids publishing unrelated staged files or changing
    # the agent's current branch. A concurrent push rejects our normal push.
    remote=run('git','remote','get-url','--push','origin')
    if remote not in {prefix+REPO+suffix for prefix in
            ('https://github.com/','git@github.com:','ssh://git@github.com/')
            for suffix in ('','.git')}:
        raise ValueError('Expected origin to point to '+REPO)
    gh('workflow','view',WORKFLOW)
    run('git','fetch','origin','refs/heads/main')
    parent=run('git','rev-parse','FETCH_HEAD')
    with tempfile.TemporaryDirectory() as temp:
        tree=Path(temp)/'checkout'
        run('git','worktree','add','--detach',tree,parent)
        try:
            work=tree/'luanti'
            target=work/'plans'/plan.name
            if target.is_symlink() or target.parent.resolve()!=work/'plans':
                raise ValueError('Unsafe plan destination')
            if target.exists() and json.loads(target.read_text())!=json.loads(plan.read_text()):
                raise ValueError('A different plan already uses that name. Choose a new plan name.')
            shutil.copyfile(plan,target)
            request=work/'request.txt'
            request.write_text(f'plan:{plan.stem}\nTake {secrets.token_hex(6)}\nstyle={style}\nskin={skin}\n')
            # Check exactly the compiler and plan that Actions will receive.
            subprocess.run([sys.executable,'review_plan.py','--plan',target],cwd=work,check=True)
            run('git','add','--',target,request,cwd=tree)
            run('git','commit','-m','Record Luanti plan '+plan.stem,cwd=tree)
            sha=run('git','rev-parse','HEAD',cwd=tree)
            run('git','push','origin','HEAD:refs/heads/main',cwd=tree)
            print('Submitted',sha,flush=True)
            return sha
        finally:
            run('git','worktree','remove','--force',tree)


def wait_for_run(sha):
    for _ in range(36):
        rows=json.loads(gh('run','list','--workflow',WORKFLOW,'--branch','main',
                           '--event','push','--commit',sha,'--json','databaseId,headSha,url'))
        for row in rows:
            if row['headSha']==sha:
                print(row['url'],flush=True)
                rid=str(row['databaseId'])
                subprocess.run(['gh','run','watch',rid,'--exit-status','--repo',REPO],check=True)
                return rid
        time.sleep(5)
    raise RuntimeError(f'No Juniper push run found for {sha}. Check Actions and the request file.')


def verify(archive):
    with zipfile.ZipFile(archive) as z:
        bad=z.testzip()
        if bad:
            raise ValueError('Corrupt Studio entry '+bad)
        for key in ('Short.mp4','Tutorial.mp4','Plan.json','Guide/Materials.csv',
                    'Guide/Step-materials.csv','World/timeline.log','Portrait/timeline.log'):
            if z.getinfo(key).file_size==0:
                raise ValueError('Empty Studio entry '+key)
        actions=json.loads(z.read('Plan.json'))['clicks']
        for key in ('World','Portrait'):
            lines=z.read(key+'/timeline.log').decode().splitlines()
            numbers=[int(row.split()[2]) for row in lines if ' BLOCK ' in row]
            if not lines[-1].endswith(' DONE') or numbers!=list(range(1,len(actions)+1)):
                raise ValueError('Incomplete recording in '+key)
        rows=list(csv.DictReader(io.StringIO(z.read('Guide/Step-materials.csv').decode())))
        if (sum(int(r['Count']) for r in rows)!=len(actions) or
            sum(int(r['Count']) for r in rows if r['Unit']=='dug')!=sum(c['item']=='dig' for c in actions)):
            raise ValueError('Guide does not match the recorded work')
        for name in ('Short.mp4','Tutorial.mp4'):
            with z.open(name) as src, (archive.parent/name).open('xb') as dst:
                shutil.copyfileobj(src,dst)


def collect(rid):
    dest=ROOT/'Movies'/rid
    dest.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        folder=Path(temp)/'result'
        folder.mkdir()
        path=folder/'Studio.zip'
        endpoint=f'repos/{REPO}/actions'
        rows=json.loads(run('gh','api',f'{endpoint}/runs/{rid}/artifacts?per_page=100'))['artifacts']
        matches=[r for r in rows if r['name']=='Studio-'+rid and not r['expired']]
        if len(matches)!=1:
            raise ValueError('Missing or expired Studio artifact for run '+rid)
        with path.open('xb') as stream:
            subprocess.run(['gh','api',f"{endpoint}/artifacts/{matches[0]['id']}/zip"],
                           stdout=stream,check=True)
        verify(path)
        folder.rename(dest)
    print('Ready for visual review in',dest)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    cmd=ap.add_mutually_exclusive_group(required=True)
    cmd.add_argument('--check',type=Path)
    cmd.add_argument('--submit',type=Path,help='Publish the approved plan and request to main and record')
    cmd.add_argument('--resume',help='Follow a submitted commit without resubmitting')
    ap.add_argument('--style',choices=['woodland','juniper','grove'],default='woodland')
    ap.add_argument('--skin',choices=['ember','glacier','original','custom'],default='ember')
    args=ap.parse_args()
    if args.resume:
        if not re.fullmatch('[0-9a-f]{40}',args.resume):
            ap.error('Supply the full recording commit SHA')
        collect(wait_for_run(args.resume))
    else:
        check(args.check or args.submit)
        if args.submit:
            collect(wait_for_run(submit(args.submit,args.style,args.skin)))
