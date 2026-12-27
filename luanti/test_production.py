"""Test the repo's submission and excavation paths without publishing a request."""
import copy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from designs import Unsupported
from planner import compile_plan
from placement import validate
import produce
import route
import supplies


class ProductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=compile_plan('underground skylight base')

    def test_excavation_and_camera_coverage(self):
        doc=self.base
        digs=[c for c in doc['clicks'] if c['item']=='dig']
        self.assertEqual(len(digs),13*11*6)
        self.assertEqual(len({tuple(c['place']) for c in digs}),len(digs))
        self.assertEqual(doc['clicks'][:len(digs)],digs)
        self.assertEqual(sum(supplies.tally(doc['clicks']).values()),547)
        for c in digs:
            x,y,z=c['place']
            self.assertEqual(c['hit'],[x,y+.5,z])
            self.assertNotEqual((x,z),(c['stride'][0],c['stride'][2]))
        from parallel import matrix,window
        for portrait in (True,False):
            d=route.frame(copy.deepcopy(doc),portrait)
            parts=len(matrix(doc)['part'])
            work=[]
            for i in range(parts):
                cfg=window(d,i,parts)
                self.assertEqual(cfg['preroll']+1,cfg['shots'][0]['first'])
                work.extend(cfg['shots'][cfg['skip']:])
            self.assertEqual(work,d['direction']['shots'])
            self.assertEqual(sum(s['label']=='Inside' for s in work),1)
            for s in work:s.update(src_start=0,src_end=4)
            edit=route.edit(work,portrait)
            self.assertIn('Dig',[s['label'] for s in edit])
            if portrait:self.assertLess(sum(s['weight'] for s in edit),60)

    def test_bucket_and_builder_fit_both_crops(self):
        import math
        for portrait in (True,False):
            doc=route.frame(copy.deepcopy(self.base),portrait)
            s=next(t for t in doc['direction']['shots'] if t['label']=='Water')
            x,y,z=s['eye']
            a,b,c=[u-v for u,v in zip(s['target'],s['eye'])]
            r=math.hypot(a,c)
            d=math.hypot(r,b)
            vf=math.tan(math.radians(65 if portrait else 54)/2)
            hf=vf*(9/16 if portrait else 16/9)
            for action in doc['clicks'][s['first']-1:s['last']]:
                u,v,w=action['stride']
                for i,j,k in (action['place'],action['stride'],(u,v+1.9,w)):
                    along=((i-x)*a+(k-z)*c)/r
                    depth=(along*r+(j-y)*b)/d
                    self.assertGreater(depth,0)
                    self.assertLess(abs((i-x)*c-(k-z)*a)/r,depth*hf*.93)
                    self.assertLess(abs((j-y)*r-along*b)/d,depth*vf*.75)

    def test_dig_progress_tracks_all_six_layers(self):
        from handbook import excavation_layers
        doc=route.frame(copy.deepcopy(self.base),False)
        shots=doc['direction']['shots']
        for s in shots:s.update(src_start=0,src_end=5)
        ordered=route.edit(shots,False)
        cursor=0
        for s in ordered:
            s['at']=cursor/25
            s['frames']=round(25*s['weight'])
            cursor+=s['frames']
        digs=[s for s in ordered if s['label']=='Dig']
        self.assertEqual(len(digs),66)
        self.assertGreater(digs[0]['frames'],digs[1]['frames'])
        layers=list(excavation_layers(doc,ordered))
        self.assertEqual(len(layers),6)
        for i,(start,length,label) in enumerate(layers):
            self.assertEqual(label,f'Dig · Layer {i+1} of 6')
            self.assertEqual(start,round(digs[11*i]['at']*25))
            self.assertEqual(length,sum(s['frames'] for s in digs[11*i:11*i+11]))

    def test_step_headings_are_independent_of_build_order(self):
        shots=self.base['direction']['shots']
        headings={s['chapter']:s.get('topic') for s in shots}
        self.assertEqual(headings[11],'Bed')
        self.assertEqual(headings[14],'Desk and chair')
        self.assertEqual(headings[19],'Roof frame')
        self.assertEqual(headings[24],'Pond')
        bad={'title':'Bad headings','topics':['Wrong\nheading'],
             'steps':[['foundation','Start here.',[['stone',0,0,0,2,1,2]]]]}
        with self.assertRaisesRegex(ValueError,'topic'):
            compile_plan(json.dumps(bad))

    def test_steady_views_in_both_edits(self):
        from itertools import groupby
        import math
        for portrait in (False,True):
            doc=route.frame(copy.deepcopy(self.base),portrait)
            shots=doc['direction']['shots']
            for s in shots:s.update(src_start=0,src_end=1)
            cut=route.edit(shots,portrait)
            work=[s for s in cut if 'first' in s]
            def setup(s):return (s['eye'],s['target'],s.get('fov'))
            groups=[list(g) for _,g in groupby(work,key=setup)]
            self.assertLessEqual(len(groups),14 if portrait else 24)
            for group in groups:
                self.assertGreaterEqual(sum(s['weight'] for s in group),1.5 if portrait else 2.5)
            for s in work:
                x,y,z=[v-t for v,t in zip(s['eye'],s['target'])]
                self.assertLess(math.degrees(math.atan2(y,math.hypot(x,z))),68)
                self.assertTrue(route.fits(s,route.action_points(doc['clicks'][s['first']-1:s['last']]),portrait),s['first'])
            self.assertEqual(doc['clicks'],self.base['clicks'])

    def test_short_follows_the_work(self):
        import math
        from portrait import scenes
        d=route.frame(copy.deepcopy(self.base),True)
        work=route.highlights([s for s in d['direction']['shots'] if 'first' in s])
        self.assertEqual({s['chapter'] for s in work},set(range(1,25)))
        self.assertEqual(sum(s['label']=='Dig' for s in work),2)
        scale={}
        for s,(actions,pts,_,walls,glass,props) in zip(work,scenes(d,work)):
            self.assertTrue(route.fits(s,pts,True))
            self.assertEqual(route.visibility(s,actions,walls,glass,props),0)
            vf=math.tan(math.radians(s.get('fov',65))/2)
            scale[s['chapter']]=len(pts)/sum(math.dist(s['eye'],p)*vf for p in pts)
        for chapter in (11,12,13,14,16,18,24):
            self.assertGreater(scale[chapter],2*scale[2])
        self.assertGreater(scale[21],scale[19])

    def test_short_learns_from_geometry(self):
        from portrait import preference
        def row(length):
            return preference([dict(place=(i,0,0),stride=(i,.5,1)) for i in range(length)])
        self.assertGreater(row(2)[0],row(6)[0])
        self.assertGreater(row(6)[0],row(14)[0])
        self.assertLess(row(2)[1],row(14)[1])

    def test_other_builds_reuse_the_view(self):
        for name in ('bridge','tiny cabin'):
            for portrait in (False,True):
                doc=route.frame(compile_plan(name),portrait)
                work=[s for s in doc['direction']['shots'] if 'first' in s]
                changes=sum(a['eye']!=b['eye'] for a,b in zip(work,work[1:]))
                self.assertLess(changes,len(work)//2)
                validate(doc)

    def test_bad_geometry(self):
        from excavation import bounds
        for bad in (0,-1,13,True,2.3):
            with self.assertRaises(ValueError):
                bounds(dict(x=1,z=1,width=3,length=3,depth=bad))
        d=copy.deepcopy(self.base)
        d['clicks'][0]['hit'][1]-=1
        with self.assertRaisesRegex(ValueError,'Unsafe excavation'):validate(d)
        from architecture import verify
        bad=copy.deepcopy(d['architecture'])
        bad['room_view']['eye']=[0,2,-1]
        with self.assertRaisesRegex(ValueError,'Obstructed'):verify(d,bad)

    def test_no_substitute(self):
        with patch('planner.subprocess.run') as sub:
            for s in ('underwater railway house','underground castle','cafe with working elevator'):
                with self.assertRaises(Unsupported):compile_plan(s)
            sub.assert_not_called()
            sub.side_effect=OSError('unavailable')
            with self.assertRaisesRegex(Unsupported,'No alternate'):compile_plan('ai: cottage')

    def test_guide_counts(self):
        from plates import insert,drawing
        doc=copy.deepcopy(self.base)
        edit=route.frame(doc,False)['direction']['shots']
        for i,s in enumerate(edit):
            s.update(index=i+1,at=i*4,frames=100,src_start=0,src_end=4)
        ordered=route.edit(edit,False)
        insert(ordered,sum(s['weight'] for s in ordered))
        for s in ordered:
            if 'plate' in s:drawing(doc,s)
        with tempfile.TemporaryDirectory() as td:
            supplies.cards(doc,ordered,Path(td))
            with (Path(td)/'Step-materials.csv').open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(sum(int(r['Count']) for r in rows if r['Unit']=='dug'),858)
            self.assertEqual(sum(int(r['Count']) for r in rows),len(doc['clicks']))

    def test_watch_uses_exact_sha(self):
        sha='c'*40
        runs=[dict(headSha='x'*40,databaseId=9,url='wrong'),dict(headSha=sha,databaseId=12,url='expected')]
        with patch('produce.gh',return_value=json.dumps(runs)) as gh,patch('produce.subprocess.run') as watch:
            self.assertEqual(produce.wait_for_run(sha),'12')
            self.assertIn('push',gh.call_args.args)
            self.assertIn('juniper.yml',gh.call_args.args)
            self.assertIn('12',watch.call_args.args[0])
            self.assertIn('--exit-status',watch.call_args.args[0])

    def test_verify_pair(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            for complete in (False,True):
                archive=folder/'Studio.zip'
                with zipfile.ZipFile(archive,'w') as z:
                    z.writestr('Plan.json',json.dumps(dict(clicks=[dict(item='stone')])))
                    z.writestr('Guide/Materials.csv','Stone')
                    z.writestr('Guide/Step-materials.csv','Count,Unit\n1,blocks\n')
                    for file in ('Short.mp4','Tutorial.mp4'):z.writestr(file,b'test entry')
                    z.writestr('World/timeline.log','1 BLOCK 1\n2 DONE\n')
                    z.writestr('Portrait/timeline.log','1 BLOCK 1\n'+('2 DONE\n' if complete else ''))
                if complete:
                    produce.verify(archive)
                    for file in ('Short.mp4','Tutorial.mp4'):
                        self.assertEqual((folder/file).read_bytes(),b'test entry')
                else:
                    with self.assertRaisesRegex(ValueError,'Incomplete'):produce.verify(archive)
                    self.assertFalse((folder/'Short.mp4').exists())
