"""Exercise the release interface with no GitHub writes, secrets or uploads."""
import datetime as dt
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release
from release import delivery, novelty, media, rotation, audience


class DailyRelease(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, dict(PATH=os.environ['PATH'],GITHUB_RUN_ID='21', GITHUB_SHA='a'*40,
            GITHUB_EVENT_NAME='push', GITHUB_REPOSITORY=release.REPO, GITHUB_REF='refs/heads/main',
            GITHUB_OUTPUT=str(self.root/'output')), clear=True))
        self.enterContext(patch.object(release,'PAIR',self.root/'pair'))
        self.archive = dict(version=1, builds=[])
        self.enterContext(patch.object(novelty,'history',return_value=(self.archive,None)))
        self.day = release.today()

    def test_chapters_start_on_work_instead_of_recap(self):
        def cut(key,n,title,duration):
            return dict(key=key,n=n,title=title,frames=duration*25)
        cuts=[cut('inspect',0,'Preview',3),cut('work1',1,'Floor',11),
              cut('build1',1,'Floor',4),cut('work2',2,'Walls',12),
              cut('build2',2,'Walls',4),cut('work3',3,'Windows',7),
              cut('build3',3,'Windows',5),cut('finish',0,'Reveal',5)]
        self.assertEqual(audience.markers(cuts).splitlines(),[
            '00:00  Finished build / Floor','00:18  Walls','00:34  Windows'])

    def test_approved_first_then_rotate(self):
        scene = release.select(self.day,self.archive,False)
        self.assertEqual((scene.kind,len(scene.blocks)),('portal',11694))
        self.assertEqual(scene.composition,'beacon+crystal+portal')
        row = dict(rotation.signature(scene),run_id='12',date=str(self.day),status='planned')
        self.archive['builds'].append(row)
        with patch.object(release.trends,'research',return_value={'scores':{'portal':99,'rocket':9}}):
            next_scene=release.select(self.day+dt.timedelta(days=1),self.archive,True)
        self.assertEqual(next_scene.kind,'rocket')
        self.assertNotEqual(scene.composition,next_scene.composition)

    def test_files_only_and_binding(self):
        with patch.object(novelty,'reserve') as reserve:
            release.plan()
            with self.assertRaises(ValueError):
                release.reserve()
            reserve.assert_not_called()
        doc = release.validated(release.PAIR)
        self.assertEqual(doc['daily']['date'],str(self.day))
        self.assertIn('engine=mineclonia', (self.root/'output').read_text())
        for layout in release.LAYOUTS:
            p = release.read(release.PAIR/(layout+'.json'))
            self.assertEqual(p.pop('recording'), doc['recording'])
            self.assertEqual(delivery.fingerprint(p), doc['daily']['programs'][layout])
        os.environ['GITHUB_SHA']='b'*40
        with self.assertRaises(ValueError):
            release.validated(release.PAIR)

    def test_duplicate_date_skips_before_research(self):
        self.archive['builds'].append(dict(date=str(self.day)))
        os.environ.update(GITHUB_EVENT_NAME='schedule',DAILY_RESEARCH='on')
        with patch.object(release.trends,'research') as research,patch.object(release.daily,'skip') as skip:
            release.plan()
            skip.assert_called_once()
            research.assert_not_called()
        self.assertFalse(release.PAIR.exists())

    def test_daily_reservation_matches_both_layouts(self):
        os.environ.update(GITHUB_EVENT_NAME='schedule',HISTORY_TOKEN='mock')
        with patch.object(novelty,'reserve') as reserve:
            release.plan()
            reserve.assert_not_called()
            release.reserve()
            reserve.assert_called_once_with(release.validated(release.PAIR),'mock')
        doc = release.validated(release.PAIR)
        p = release.read(release.PAIR/'portrait.json')
        for change in ('portrait','blocks'):
            with self.subTest(change=change):
                take = dict(p, portrait=False) if change=='portrait' else dict(p, shots=[])
                with patch.object(release,'inspect',return_value=(take,None,None)):
                    with self.assertRaisesRegex(ValueError,'camera program'):
                        release.verify_take(self.root,'portrait',doc)

    def test_readiness_is_read_only(self):
        with patch.object(novelty,'reserve') as reserve,patch.object(release.trends,'research') as research:
            release.check()
            research.assert_not_called()
            reserve.assert_not_called()
        self.assertFalse(release.PAIR.exists())

    def test_media_and_timed_steps(self):
        doc = dict(media=dict(game='mineclonia',track=dict(credit=media.SCORE_CREDIT)))
        self.assertIn('mineclonia-mirror',media.attribution(doc))
        self.assertNotIn('Minetest Game',media.attribution(doc))
        steps = [dict(title='',note='',frames=25),dict(title='Jaw',note='Tip',frames=99)]
        self.assertIn('00:00:01,000 --> 00:00:04,960\nJaw\nTip',release.subtitles(steps))
        self.assertEqual(set(audience.SUBJECTS),set(release.daily.CATEGORY))



class GuidedTutorial(unittest.TestCase):
    @staticmethod
    def edit(scene, portrait=False):
        from collections import defaultdict
        from sequence import continuous
        from editorial import edits
        p = rotation.program(scene,portrait)
        continuous(p)
        p['composition']=scene.composition
        clock=defaultdict(lambda:(0,10))
        for j,row in enumerate(p['shots'],1):
            work=row['work']
            hits=[(i+.5)*work['beat'] for i in range(len(work['ids']))]
            clock['hits'+str(j)]=hits
            clock['work'+str(j)]=(0,hits[-1]+1.6)
        return p,edits(p,clock,portrait)

    def test_every_step_from_first_prompt_through_last_layer(self):
        from hollow import lodge
        from collections import Counter
        import csv
        import tutorial
        p,cuts=self.edit(lodge(712))
        # Even a work take longer than the former 80-second limit keeps its last hit.
        longest=max((c for c in cuts if c.get('cues')),key=lambda c:c['frames'])
        self.assertGreater(longest['frames'],80*25)
        self.assertTrue(all(c['speed']==1 for c in cuts if c.get('cues')))
        self.assertEqual(next(c for c in cuts if c['key']=='plot')['extent'],[-17,17,-18,14,0,11])
        first=next(i for i,c in enumerate(cuts) if c.get('page'))
        self.assertEqual(cuts[first]['key'],'materials')
        self.assertGreater(cuts[first]['pages'],1)
        self.assertGreater(first,max(i for i,c in enumerate(cuts) if c.get('cues')))
        self.assertLess(sum(c['frames'] for c in cuts[:3]),6*25)
        self.assertIn('Step 9 layer maps',audience.markers(cuts))
        for n,row in enumerate(p['shots'],1):
            lesson=[c for c in cuts if c['n']==n]
            self.assertEqual(lesson[0]['key'],f'work{n}')
            self.assertEqual(lesson[1]['key'],f'build{n}')
            self.assertEqual(lesson[2]['key'],'prepare')
            self.assertEqual(lesson[-1]['key'],'layer')
            demo=next(c for c in lesson if c.get('cues'))
            self.assertEqual(len(demo['cues']),len(row['work']['groups']))
            self.assertEqual(demo['cues'][0]['frame'],0)
            for cue,hit in zip(demo['cues'],demo['hits']):
                self.assertLess(cue['frame'],hit*25)
                self.assertLess(hit*25,demo['frames'])
            maps=Counter()
            for c in lesson:
                if c['key']=='layer':
                    for y in range(c['lo'],c['hi']+1):
                        for item,count in c['items']:
                            maps[y,item]+=count
            self.assertEqual(maps,Counter((b[1],p['materials'][b[3]]) for b in row['blocks']))
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'list.csv'
            tutorial.checklist(path,p,cuts)
            with path.open() as f:
                entries=list(csv.DictReader(f))
            for full in (True,False):
                self.assertEqual(sum(int(e['Quantity']) for e in entries if (e['Step']=='0')==full),3111)
            with self.assertRaisesRegex(ValueError,'Material pages'):
                tutorial.checklist(path,p,cuts[:first]+cuts[first+1:])
            longest['cues'][0]['quantity']+=1
            with self.assertRaisesRegex(ValueError,'placement prompts'):
                tutorial.checklist(path,p,cuts)

    def test_copy_chapters_captions_and_clean_portrait(self):
        from smithy import forge
        import tutorial
        scene=forge(872)
        p,cuts=self.edit(scene)
        _,short=self.edit(scene,True)
        self.assertFalse(any(c.get('page') or c.get('cues') for c in short))
        self.assertLess(sum(c['frames'] for c in short),60*25)
        copy=audience.tutorial_copy(p,cuts,'CREDITS','#LanternForge','',p['title'])
        text=copy['description']
        self.assertIn('Step-by-Step Tutorial',copy['title'])
        self.assertIn('199 placements in 7 steps.',text)
        self.assertIn('Mineclonia on Luanti',text)
        self.assertIn('CREDITS',text)
        self.assertNotIn('Timelapse',text)
        self.assertLessEqual(len(text.encode()),5000)
        elapsed=0
        for c in cuts:
            if c['key']=='materials':
                for m,q in c['items']:
                    self.assertIn(f'{q:,} × {tutorial.name(m)}',text)
            if c['key'].startswith('work') and c['n']>1:
                m,s=divmod(elapsed//25,60)
                self.assertIn(f"{m:02}:{s:02}  {c['n']}. {c['title']}",text)
            elapsed+=c['frames']
        captions=release.subtitles(cuts)
        self.assertIn('Start at X',captions)
        self.assertIn('Layer 0',captions)
        demo=next(c for c in cuts if c.get('cues'))
        with self.assertRaisesRegex(ValueError,'Caption count'):
            release.subtitles([{**demo,'hits':[]}])

    def test_effects_and_variants(self):
        import tutorial
        p={'materials':{'up':'lantern','down':'lantern','pour':'water_bucket'},
           'shots':[{'blocks':[(0,0,0,'up',0),(1,0,0,'down',0),(2,0,0,'pour',0)]}]}
        sheet,=tutorial.shopping(p)
        self.assertEqual(sheet['items'],[('lantern',2),('water_bucket',1)])
        self.assertEqual(tutorial.name('water_bucket'),'Water pours')


class RenderChunks(unittest.TestCase):
    def test_find_only_blank_ranges(self):
        import numpy as np
        from finish import blank_ranges
        pixels=np.full((50,2,2),120,dtype=np.uint8)
        pixels[:,0,0]=255
        pixels[5:15]=0
        pixels[48:]=255
        self.assertEqual(blank_ranges(pixels),[(5,15),(48,50)])

    def test_preserve_timing_and_cumulative_counts(self):
        from finish import chunks
        cues=[dict(frame=i,through=i+1) for i in range(0,2000,20)]
        shot=dict(start=2.125,frames=2000,cues=cues,speed=1)
        pieces=list(chunks([shot]))
        self.assertEqual(len(pieces),3)
        offset=0
        original=[]
        for part in pieces:
            self.assertEqual(part['start'],shot['start']+offset/25)
            self.assertEqual(part['cues'][0]['frame'],0)
            for c in part['cues']:
                self.assertEqual(c['lesson_frame'],offset+c['frame'])
                original.append(dict(frame=c['lesson_frame'],through=c['through']))
            offset+=part['frames']
        self.assertEqual(original,cues)
        self.assertEqual(offset,shot['frames'])
        fast=dict(shot,speed=2)
        self.assertEqual(list(chunks([fast])),[fast])


if __name__=='__main__':
    unittest.main()
