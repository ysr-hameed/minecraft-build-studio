"""Link each finished movie and publishing sheet to one Juniper request."""
import hashlib
import json
import os
from pathlib import Path
import sys

MOVIES=('Short.mp4','Tutorial.mp4')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(data):
    return digest(json.dumps(data,sort_keys=True,separators=(',',':')).encode())


def recording(doc,idea,request,run,sha):
    return dict(run_id=str(run),commit=sha,idea=idea,take=request,
                title=doc['title'],actions=fingerprint(doc['clicks']))


def marker(info):
    return 'Juniper '+info['run_id']+' '+fingerprint(info)


def validate_plan(doc,run,sha,idea=None,take=None):
    info=doc.get('recording',{})
    expected=recording(doc,idea or info.get('idea'),take or info.get('take'),run,sha)
    if not info.get('idea') or not info.get('take') or info!=expected:
        raise ValueError('Wrong request, run, commit, title or action list')
    return info


def sign_export(root,doc,target,tags):
    """Called only after the decoder has checked the complete export."""
    if 'recording' not in doc:return
    info=validate_plan(doc,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    if marker(info) not in tags.get('comment',''):
        raise ValueError('Movie metadata does not match the current recording')
    receipt=dict(recording=info,file=target.name,sha256=digest(target.read_bytes()))
    (root/'World/Export.json').write_text(json.dumps(receipt,indent=2)+'\n')


def validate_files(read,run,sha,idea=None,take=None):
    doc=json.loads(read('Plan.json'))
    info=validate_plan(doc,run,sha,idea,take)
    hashes={}
    for filename,layout in zip(MOVIES,('Portrait','World')):
        receipt=json.loads(read(layout+'/Export.json'))
        data=read(filename)
        expected=dict(recording=info,file=filename,sha256=digest(data))
        if not data or receipt!=expected or marker(info).encode() not in data:
            raise ValueError('Wrong or stale export for '+filename)
        hashes[filename]=expected['sha256']
    return doc,dict(**info,files=hashes)


def stamp():
    path=Path('Blueprint.json')
    doc=json.loads(path.read_text())
    lines=Path('request.txt').read_text().splitlines()
    run=os.environ['GITHUB_RUN_ID']
    manual=os.getenv('IDEA','').strip()
    if not manual and (len(lines)<2 or not lines[1].strip()):
        raise ValueError('Add a unique take ID to line two of request.txt')
    doc['recording']=recording(doc,manual or lines[0].strip(),
                               'Dispatch '+run if manual else lines[1].strip(),run,os.environ['GITHUB_SHA'])
    path.write_text(json.dumps(doc))


def package(root):
    from publishing import publishing
    read=lambda name:(root/name).read_bytes()
    doc,record=validate_files(read,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    copy=publishing(doc,json.loads(read('World/edit.json')),json.loads(read('Portrait/edit.json')),
                    read('Guide/Step-materials.csv').decode())
    (root/'Publishing.txt').write_text(copy)
    record['files']['Publishing.txt']=digest(copy.encode())
    (root/'Recording.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='stamp':stamp()
    elif sys.argv[1]=='package':package(Path(sys.argv[2]))
    else:raise SystemExit('Expected stamp or package')
