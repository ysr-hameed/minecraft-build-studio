"""Bridge the Mineclonia recorder to BlockSaaz's existing release controls.

Only reserve() writes to history. Rendering and packaging use the plan artifact
from this run, never a second selection from a possibly changed feed.
"""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import rotation
from rotation import daily, novelty, trends
import audience
import delivery
import media
import blocksaaz
from editorial import inspect
from series_trigger import IST, REPO, series_event, release_slot

LAYOUTS = {'landscape': ('World', 'Tutorial.mp4'), 'portrait': ('Portrait', 'Short.mp4')}
PAIR = Path('pair')
APPROVED_GATE = 14063622


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')


def today():
    return dt.datetime.now(IST).date()


def select(day, archive, live):
    novelty.validate(archive)
    recent = [row['kind'] for row in archive['builds']]
    # Launch with the approved design once. Reservations, even unfinished ones,
    # consume the design just as they do for every other daily selection.
    if 'portal' not in recent and 'portal' in daily.eligible(recent):
        scene = rotation.extend(rotation.design('portal', APPROVED_GATE), APPROVED_GATE)
        try:
            novelty.check(rotation.signature(scene), archive)
            return scene
        except novelty.Repeated:
            pass
    signals = {}
    if live:
        try:
            signals=trends.research()
        except (OSError, ValueError, TimeoutError):
            print('Feed research unavailable. Using local design rules.')
    return rotation.choose(day, archive, signals)


def prepare(scene, day, folder, run, sha, slot="daily"):
    rotation.plan_pair(scene, folder)
    programs = {k: read(folder/(k+'.json')) for k in LAYOUTS}
    wide = programs['landscape']
    if [s['blocks'] for s in wide['shots']] != [s['blocks'] for s in programs['portrait']['shots']]:
        raise ValueError('Layout placements disagree')
    doc = rotation.document(scene)
    doc['title'] = scene.title
    doc['daily'].update(date=day.isoformat(), source='mineclonia', seed=scene.seed,
                        programs={k: delivery.fingerprint(p) for k,p in programs.items()})
    doc['media'] = dict(game='mineclonia', voice='off', track=dict(ai=True, credit=media.SCORE_CREDIT))
    if slot == 'extra':
        doc['daily']['slot'] = 'extra'
    info = delivery.recording(doc, 'daily:'+day.isoformat(), 'Daily '+run, run, sha)
    doc['recording'] = info
    write(folder/'Plan.json', doc)
    for layout, take in programs.items():
        take['recording'] = info
        write(folder/(layout+'.json'), take)
    subprocess.run(['node', str(Path(__file__).with_name('test_guide.cjs')),
                    str(folder/'landscape.json')], check=True)
    return doc


# Explicitly approved revision of the unpublished workshop. One dated main
# push only. Regular timers and fallback triggers never select a preview.
PREVIEW='52906226308'
APPROVED_FILES={
    'Short.mp4':'4732120bdf7ad1cf61f428cbe8beb50be9bed5ed2533a36bcc290f2ee2738c54',
    'Tutorial.mp4':'b0d14adefaeb330764bd0c12ec52de0f15efe7f70772920f0fec576a51fe7bb6',
    'Thumbnail.jpg':'69ce2f51e5a04c943b0dc9fcadf989c6e967183a56c2f9072c7c2f6c7a8d04ab',
}


def workshop():
    return today().isoformat()=='2026-12-31' and release_slot()=='extra'


def previous(data):
    novelty.require_published_daily(data,'2026-12-31')
    rows=[r for r in data['builds'] if r['date']=='2026-12-31' and r.get('slot')=='extra']
    if (not workshop() or len(rows)!=1 or rows[0]['run_id']!='52903803267'
            or rows[0]['status']!='ready' or rows[0]['fingerprint']!='aa4f8177de71a8c4a32c5049cc9d20dc5b0ce0c329a0b97068efc88fc079bf2b'):
        raise ValueError('Expected the unposted December workshop')
    return rows[0]


def reserve_revision(doc,token):
    for kind in blocksaaz.FILES:
        url=f'https://api.github.com/repos/{REPO}/actions/artifacts?name=blocksaaz-2026-12-31-extra-{kind}'
        if blocksaaz.api(url,token)['total_count']!=0:
            raise ValueError('Publication already attempted')
    def change(data):
        old=previous(data)
        i=data['builds'].index(old)
        candidate=novelty.signature(doc)
        if candidate['fingerprint']!='8ab4d7a995a6c4a258e046de1dbda541f419b4a2529b72394931e9819abbdf41':
            raise ValueError('Unexpected build')
        novelty.check(candidate,dict(version=1,builds=[r for r in data['builds'] if r is not old]))
        data['builds'][i]=dict(candidate,run_id=os.environ['GITHUB_RUN_ID'],slot='extra',
            date=old['date'],status='planned',supersedes=old,approved_preview=PREVIEW,
            preview_files=APPROVED_FILES)
        return data
    novelty.save(token,change)


def approved_media():
    """Keep the reviewed video and audio streams intact and attach provenance."""
    import quality
    layout=os.environ['LAYOUT']
    root=Path('out')
    doc=validated(PAIR)
    if not workshop() or doc['daily'].get('slot')!='extra':
        raise ValueError('Not the workshop request')
    source,_,_=inspect(root)
    expected=read(PAIR/(layout+'.json'))
    if source!={k:v for k,v in expected.items() if k!='recording'}:
        raise ValueError('Preview and production plans differ')
    movie=root/LAYOUTS[layout][1]
    if delivery.digest(movie.read_bytes())!=APPROVED_FILES[movie.name]:
        raise ValueError('Unreviewed movie')
    if layout=='landscape':
        cover=read(root/'Thumbnail.json')
        if delivery.digest((root/'Thumbnail.jpg').read_bytes())!=APPROVED_FILES['Thumbnail.jpg']:
            raise ValueError('Unreviewed cover')
        cover.update(run_id=os.environ['GITHUB_RUN_ID'],source_preview=PREVIEW)
        write(root/'Thumbnail.json',cover)
    write(root/'program.json',expected)
    comment=f'Mineclonia on Luanti. BlockSaaz preview {PREVIEW}. '+delivery.marker(doc['recording'])
    tmp=movie.with_suffix('.release.mp4')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',movie,'-map','0:v:0','-map','0:a:0',
                    '-map_chapters','0','-c','copy','-metadata','comment='+comment,'-movflags','+faststart',tmp],check=True)
    tmp.replace(movie)
    frames=sum(c['frames'] for c in read(root/'cuts.json'))
    write(root/'quality.json',quality.verify(movie,layout=='portrait',frames))
    print('Verified reviewed streams from preview',PREVIEW,layout,frames)


def plan():
    day = today()
    archive, _ = novelty.history(os.getenv('HISTORY_TOKEN'))
    slot = release_slot()
    dates = [(r['date'],r.get('slot','daily')) for r in archive['builds']]
    if any(d > day.isoformat() for d,_ in dates) or len(dates) != len(set(dates)):
        raise ValueError('Inconsistent daily reservation dates')
    if slot == 'extra':
        novelty.require_published_daily(archive, day.isoformat())
    if workshop():
        from hollow import lodge
        previous(archive)
        scene=lodge(712)
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print('approved_preview='+PREVIEW,file=out)
    elif (day.isoformat(),slot) in dates:
        daily.skip('Today already has a recording. Keep its original run.')
        return
    else:
        scene = select(day, archive, os.getenv('DAILY_RESEARCH') == 'on')
    os.environ.pop('COARENA_API_KEY',None)
    prepare(scene, day, PAIR, os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_SHA'], slot)
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        print('ready=true', 'engine=mineclonia', 'parts=1',
              'matrix='+json.dumps({'layout': list(LAYOUTS), 'part': [0]}),
              f'episode=episode-{day}-{scene.kind}', sep='\n', file=out)


def check():
    """Exercise both camera programs without reserving a date or contacting a channel."""
    archive, _ = novelty.history(os.getenv('HISTORY_TOKEN'))
    day = today()
    if dt.datetime.now(IST).hour >= 15 or any(r['date']==day.isoformat() for r in archive['builds']):
        day += dt.timedelta(days=1)
    with tempfile.TemporaryDirectory() as folder:
        doc = prepare(select(day, archive, False), day, Path(folder), '0', 'preflight')
        novelty.check(novelty.signature(doc), archive)
        print('Mineclonia readiness passed', day, doc['title'], len(doc['clicks']), 'placements, both layouts')


def validated(folder):
    doc = read(folder/'Plan.json')
    run = os.environ['GITHUB_RUN_ID']
    delivery.validate_plan(doc, run, os.environ['GITHUB_SHA'], 'daily:'+today().isoformat(), 'Daily '+run)
    if doc['daily']['date'] != today().isoformat() or doc['daily']['source'] != 'mineclonia':
        raise ValueError('Wrong daily plan')
    if novelty.signature(doc)['fingerprint'] != read(folder/'proposal.json')['fingerprint']:
        raise ValueError('Changed daily reservation')
    return doc


def reserve():
    if (not series_event() or os.getenv('GITHUB_REPOSITORY') != REPO
            or os.getenv('GITHUB_REF') != 'refs/heads/main'):
        raise ValueError('Reservation requires an approved main release')
    doc = validated(PAIR)
    if doc['daily'].get('slot','daily') != release_slot():
        raise ValueError('Plan belongs to a different release slot')
    if workshop():
        return reserve_revision(doc,os.environ['HISTORY_TOKEN'])
    novelty.reserve(doc, os.environ['HISTORY_TOKEN'])


def verify_take(root, layout, doc):
    p, _, catalog = inspect(root)
    if (p['portrait'] != (layout=='portrait') or p.get('recording') != doc['recording']
            or delivery.fingerprint({k:v for k,v in p.items() if k!='recording'}) != doc['daily']['programs'][layout]):
        raise ValueError('Recording differs from the reserved camera program')
    cuts = read(root/'cuts.json')
    if read(root/'quality.json')['frames'] != sum(c['frames'] for c in cuts):
        raise ValueError('Edit length differs from verified footage')
    return p, catalog, cuts


def seal():
    """Run inside the isolated recorder after quality.verify decoded the finished movie."""
    root = Path('out')
    layout = os.environ['LAYOUT']
    doc = validated(PAIR)
    verify_take(root, layout, doc)
    movie = root/LAYOUTS[layout][1]
    tags = json.loads(subprocess.check_output(['ffprobe', '-v','error','-show_format','-of','json', movie]))['format']['tags']
    frames = subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2','-i',movie,
        '-filter_threads','1','-vf','scale=96:54,format=gray','-f','rawvideo','-'])
    if len(frames) != 96*54*read(root/'quality.json')['frames']:
        raise ValueError('Incomplete video decode')
    (root/'World').mkdir(exist_ok=True)
    delivery.sign_export(root, doc, movie, tags, delivery.digest(frames))


def subtitles(cuts):
    def stamp(frame):
        sec, ms = divmod(frame*40, 1000)
        return f'{sec//3600:02}:{sec//60%60:02}:{sec%60:02},{ms:03}'
    lines, at = [], 0
    for cut in cuts:
        end = at+cut['frames']
        if cut['title']:
            lines.append(f"{len(lines)+1}\n{stamp(at)} --> {stamp(end)}\n{cut['title']}\n{cut['note']}\n".rstrip())
        at = end
    return '\n\n'.join(lines)+'\n'


def package(takes, dest, pair):
    doc = validated(pair)
    run = doc['recording']['run_id']
    dest.mkdir()
    shutil.copyfile(pair/'Plan.json',dest/'Plan.json')
    drafts = dict(run_id=run, source='mineclonia')
    for layout, (sub, movie) in LAYOUTS.items():
        src = takes/f'Juniper-{layout}-{run}'
        p, db, cuts = verify_take(src, layout, doc)
        if (src/movie).stat().st_size > (300_000_000 if p['portrait'] else 5_000_000_000):
            raise ValueError('Video exceeds delivery limit')
        shutil.copyfile(src/movie, dest/movie)
        folder = dest/sub
        folder.mkdir()
        shutil.copyfile(src/'World/Export.json', folder/'Export.json')
        for name in ('cuts.json','timeline.log','quality.json','program.json'):
            shutil.copyfile(src/name,folder/name)
        for channel, copy in audience.drafts(p, db, cuts).items():
            if channel in blocksaaz.FILES:
                drafts[channel] = dict(copy, file=movie)
        if not p['portrait']:
            cover = read(src/'Thumbnail.json')
            jpeg = (src/'Thumbnail.jpg').read_bytes()
            if (cover['run_id'] != run or cover['sha256'] != delivery.digest(jpeg)
                    or len(jpeg)>2_000_000 or (cover['width'],cover['height']) != (1280,720)):
                raise ValueError('Mismatched tutorial cover')
            for file in src.glob('Thumbnail*'):
                shutil.copyfile(file,dest/file.name)
            shutil.copyfile(src/'Blueprint.html', dest/'Blueprint.html')
            shutil.copytree(src/'Licenses',dest/'Licenses')
            (dest/'Tutorial.srt').write_text(subtitles(cuts))
    write(dest/'Social.json',drafts)
    _, receipt = delivery.validate_files(lambda name:(dest/name).read_bytes(), run, os.environ['GITHUB_SHA'])
    for kind in blocksaaz.FILES:
        blocksaaz.verify_recording(dest, kind, run, os.environ['GITHUB_SHA'])
        print('Verified for delivery',kind, drafts[kind]['file'])
    credits = media.attribution(doc)
    (dest/'Credits.txt').write_text(credits+'\nSee Licenses for upstream notices.\n')
    (dest/'Publishing.txt').write_text('\n\n'.join(
        '\n'.join([k, drafts[k].get('title',''), drafts[k].get('description') or drafts[k]['caption']])
        for k in blocksaaz.FILES)+'\n')
    (dest/'Review.txt').write_text(f"{doc['title']}\n{len(doc['clicks'])} placements in both layouts.\n"
        "Scripted creative build in Mineclonia on Luanti. Check the linked tutorial and public cover after posting.\n")
    for name in (*delivery.SUPPLEMENTS, 'Social.json','Blueprint.html','Thumbnail.jpg'):
        receipt['files'][name] = delivery.digest((dest/name).read_bytes())
    write(dest/'Recording.json',receipt)
    print(doc['title'],len(doc['clicks']),'identical placements. Both verified movies, cover and channel drafts match.')


if __name__ == '__main__':
    if sys.argv[1] == 'package':
        package(*map(Path,sys.argv[2:]))
    else:
        {'approved':approved_media,'plan':plan,'check':check,'reserve':reserve,'seal':seal}[sys.argv[1]]()
