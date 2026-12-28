"""Link each finished movie and publishing sheet to one Juniper request."""
import hashlib
import json
import os
import re
from pathlib import Path
import sys

MOVIES=('Short.mp4','Tutorial.mp4')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(data):
    return digest(json.dumps(data,sort_keys=True,separators=(',',':')).encode())


def recording(doc,idea,request,run,sha):
    return dict(run_id=str(run),commit=sha,idea=idea,take=request,
                title=doc['title'],actions=fingerprint(doc['clicks']),
                production=fingerprint([doc.get('media'),doc.get('review'),doc.get('shots'),doc.get('architecture')] +
                                       ([doc['daily']] if 'daily' in doc else [])))


def marker(info):
    return 'Juniper '+info['run_id']+' '+fingerprint(info)


def validate_plan(doc,run,sha,idea=None,take=None):
    info=doc.get('recording',{})
    expected=recording(doc,idea or info.get('idea'),take or info.get('take'),run,sha)
    if not info.get('idea') or not info.get('take') or info!=expected:
        raise ValueError('Wrong request, run, commit, title or action list')
    return info


def sign_export(root,doc,target,tags,visual):
    """Called only after the decoder has checked the complete export."""
    if 'recording' not in doc:return
    info=validate_plan(doc,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    if marker(info) not in tags.get('comment',''):
        raise ValueError('Movie metadata does not match the current recording')
    receipt=dict(recording=info,file=target.name,sha256=digest(target.read_bytes()),visual=visual)
    (root/'World/Export.json').write_text(json.dumps(receipt,indent=2)+'\n')


def validate_files(read,run,sha,idea=None,take=None):
    doc=json.loads(read('Plan.json'))
    info=validate_plan(doc,run,sha,idea,take)
    hashes={}
    visuals={}
    for filename,layout in zip(MOVIES,('Portrait','World')):
        receipt=json.loads(read(layout+'/Export.json'))
        data=read(filename)
        visual=receipt.get('visual','')
        if not re.fullmatch('[a-f0-9]{64}',visual) or visual in visuals.values():
            raise ValueError('Missing or duplicated decoded frames for '+filename)
        visuals[filename]=visual
        expected=dict(recording=info,file=filename,sha256=digest(data),visual=visual)
        if not data or receipt!=expected or marker(info).encode() not in data:
            raise ValueError('Wrong or stale export for '+filename)
        hashes[filename]=expected['sha256']
    return doc,dict(**info,files=hashes,visuals=visuals)


def stamp():
    path=Path('Blueprint.json')
    doc=json.loads(path.read_text())
    lines=Path('request.txt').read_text().splitlines()
    run=os.environ['GITHUB_RUN_ID']
    manual=os.getenv('IDEA','').strip()
    daily=doc.get('daily')
    if daily:
        manual='daily:'+daily['date']
    if not manual and (len(lines)<2 or not lines[1].strip()):
        raise ValueError('Add a unique take ID to line two of request.txt')
    from media import settings
    from originality import check_submission
    idea=manual or lines[0].strip()
    retake=os.getenv('JUNIPER_RETAKE')=='true' if manual else 'retake=yes' in lines[1:]
    doc['media']=settings([] if manual else lines,run,os.environ)
    if daily and daily.get('shape') and os.getenv('JUNIPER_MUSIC') in (None,'','auto'):
        from score import manifest
        doc['media']['track']=manifest(doc)
    doc['review']=check_submission(doc,idea,retake,manual=bool(manual))
    print('Design review',doc['review'])
    doc['recording']=recording(doc,idea,
                               ('Daily ' if daily else 'Dispatch ')+run if manual else lines[1].strip(),run,os.environ['GITHUB_SHA'])
    path.write_text(json.dumps(doc))


SUPPLEMENTS=('Publishing.txt','Credits.txt','Review.txt','Tutorial.srt')
LICENSES=('LICENSE.txt','media-license.txt','Guide/Licenses/player_api.txt',
          'Guide/Licenses/wool.txt','Guide/Licenses/bucket.txt')


def check_licenses(read):
    for name in LICENSES:
        if b'Attribution-ShareAlike' not in read(name):
            raise ValueError('Missing license for '+name)


def report(doc):
    media=doc['media']
    review=doc['review']
    track=media['track']
    lines=[doc['title'], 'Recording '+doc['recording']['run_id'], '',
           'Review before uploading',
           'Compared with '+str(review['compared'])+' saved plans. This does not search social platforms.',
           'Retake declared' if review['retake'] else 'New design requested',
           *['Check similar design '+value for value in review['similar']],
           'Both exports checked against this request. See Recording.json for the decoded frame signatures.',
           'Game and mod notices included. Keep public credits and respect ShareAlike for adaptations.',
           'Builder outfit '+media['skin'],
           'Music credit '+track['credit'] if track else 'No background music added. Game sound effects are enabled.',
           'Tutorial voice '+('CMU Flite SLT, synthetic English' if media['voice']=='slt' else 'off'),
           'Use Tutorial.srt as a timed teaching track. Check its timing against the tutorial.',
           'Confirm commercial rights for every extra asset. Keep proof privately.']
    if re.search(r'\bminecraft\b',doc['title'],re.I):
        lines.append('Review the game name in the title. This is Luanti footage.')
    if not doc.get('architecture'):
        lines.append('Confirm this design has a distinct layout and lesson. No architecture brief was supplied.')
    for key in ('track','custom'):
        if media.get(key):lines.append('Review reference for '+key+' — '+media[key]['evidence'])
    if track and track['ai']:lines.append('Disclose AI music in the YouTube upload settings.')
    lines+=['Check the AI disclosure settings for the actual finished edit on both platforms.',
            'Check that the title says Luanti and the lessons match what happens on screen.',
            'Compare with your channel. Explain a new technique and remove repetitive or misleading clips.',
            'Review YouTube Studio and Instagram Account Status before posting.',
            'This report cannot verify ownership, Content ID, channel eligibility or monetization approval.']
    return '\n'.join(lines)+'\n'


def package(root):
    from publishing import publishing
    from narration import subtitles
    from media import attribution
    read=lambda name:(root/name).read_bytes()
    doc,record=validate_files(read,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_SHA'])
    check_licenses(read)
    wide=json.loads(read('World/edit.json'))
    tall=json.loads(read('Portrait/edit.json'))
    outputs={'Publishing.txt':publishing(doc,wide,tall,read('Guide/Step-materials.csv').decode()),
             'Credits.txt':attribution(doc,True)+'\nSee Guide/Licenses for individual notices.\n',
             'Review.txt':report(doc),
             'Tutorial.srt':subtitles(doc,wide)}
    for name,value in outputs.items():
        if not value.strip():raise ValueError('Missing '+name)
        (root/name).write_text(value)
    for name in SUPPLEMENTS+LICENSES:
        record['files'][name]=digest(read(name))
    (root/'Recording.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[1]=='stamp':stamp()
    elif sys.argv[1]=='package':package(Path(sys.argv[2]))
    else:raise SystemExit('Expected stamp or package')
