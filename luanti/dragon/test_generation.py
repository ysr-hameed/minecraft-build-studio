"""Offline checks for topic discovery, generation, history and the optional model."""
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch
from copy import deepcopy
import json
import os
import unittest

import rotation
from rotation import daily, novelty, program
from dragon.discovery import momentum, emerging
import audience
import concepts
import formwork
import release

OWL={'name':'giant owl','palette':'copper','stages':[
    ['base',[['box',0,-11,0,-6,11,2,6]]],
    ['body',[['ball',1,0,9,0,7,8,5]]],
    ['wings',[['ball',2,-7,10,0,4,7,4],['ball',2,7,10,0,4,7,4]]],
    ['head',[['ball',3,0,19,0,8,6,5]]],
    ['eyes',[['ball',4,-3,20,-4,2,2,2],['ball',4,3,20,-4,2,2,2]]],
    ['detail',[['ball',6,0,17,-5,2,2,2]]]]}


class Generation(unittest.TestCase):
    day=date(2027,1,10)

    def setUp(self):
        self.enterContext(patch.dict(os.environ,{'COARENA_API_KEY':'','COARENA_MODEL':''}))
        self.archive=dict(version=1,builds=[])

    def record(self,kind,title):
        row=novelty.signature(dict(daily=dict(kind=kind,headline=title,
            composition='+'.join(sorted((kind,'first','second')))),
            shots=[dict(guide='Build a marker',chapter=0)],
            clicks=[dict(place=[0,0,0],item='stone',chapter=0)]))
        i=len(self.archive['builds'])
        self.archive['builds'].append(dict(row,status='planned',run_id=str(i+1),
            date=str(self.day-timedelta(days=400-i))))

    def test_hillside_signal_selects_workshop_only_once(self):
        now=datetime(2027,1,10,tzinfo=timezone.utc)
        for text in ['Survival underground house','Hillside base','A hidden base under a garden']:
            weights=momentum([[(text,now.isoformat(),55)]],now)
            self.assertGreater(weights['underground'],0)
        signals={'momentum':weights}
        result=rotation.choose(self.day,self.archive,signals)
        self.assertEqual(result.kind,'hollow')
        self.archive['builds'].append(dict(rotation.signature(result),date=str(self.day),status='planned',run_id='88'))
        self.assertNotEqual(rotation.choose(self.day+timedelta(days=1),self.archive,signals).kind,'hollow')

    def test_recent_signals_are_independent_and_deduplicated(self):
        now=datetime(2027,1,10,tzinfo=timezone.utc)
        one=('Building a copper owl tower',now.isoformat(),100)
        two=('Owl tower in survival',now.isoformat(),50)
        older=('Old tower',(now-timedelta(days=18)).isoformat(),5000)
        wrong=('A bridge from the future',(now+timedelta(days=1)).isoformat(),50000)
        a=momentum([[one]],now)
        self.assertEqual(a,momentum([[one,one,wrong,('castle','bad date',99)]],now))
        self.assertGreater(a['copper+tower'],0)
        self.assertGreater(a['tower'],momentum([[one,older]],now)['tower'])
        self.assertGreater(momentum([[one],[two]],now)['tower'],a['tower'])
        self.assertNotIn('owl',emerging([[one,one]],now))
        self.assertEqual(emerging([[one],[two]],now)['owl'],2)

    def test_past_original_catalogue_and_first_120_days(self):
        for kind in daily.CATEGORY:self.record(kind,kind.title())
        for i in range(125):self.record('archive','Old site '+str(i))
        with patch.object(rotation,'design',side_effect=AssertionError('legacy design')):
            for live in (True,False):
                with patch.object(rotation.trends,'research',side_effect=TimeoutError):
                    s=release.select(self.day,self.archive,live)
                from courtyards import DESIGNS
                from courses import construction_review
                self.assertIn(s.kind,set(formwork.BASES)|set(DESIGNS))
                if s.kind in DESIGNS:
                    construction_review(s)
                    self.assertGreaterEqual(len(s.chapters),12)
                    self.assertGreater(len(s.blocks),650)
                else:
                    self.assertIn(s.identity['focus'],formwork.related(s.kind))
                    self.assertGreater(len(s.blocks),1300)
                self.assertEqual(s.identity['signals'],[])
                pair=audience.design_titles(s.title)
                self.assertTrue(all('Minecraft Builders' in t and len(t)<=100 for t in pair))

    def test_independent_radial_route_when_all_primary_pairs_blocked(self):
        for focus in sorted(formwork.related('castle')):
            self.record('archive',formwork.subject_for('castle',focus)+' with old details')
        skip=(set(formwork.BASES)|set(daily.CATEGORY))-{'castle'}
        s=rotation.choose(self.day,self.archive,dict(momentum={'castle':50}),skip=skip)
        self.assertEqual(s.identity['focus'],'rosette')
        self.assertIn(str(s.identity['petals'])+'-Petal',s.title)
        self.assertGreaterEqual(len(s.chapters),8)
        self.archive['builds'].append(dict(rotation.signature(s),status='planned',
                                            run_id='8888',date=str(self.day)))
        novelty.validate(self.archive)

    def test_physical_layouts_have_different_cells_and_shared_camera_plans(self):
        seen=set()
        for layout in formwork.LAYOUTS:
            s=formwork.grow('castle','star','crystal','arch','copper',162,layout)
            wide,phone=program(s),program(s,True)
            self.assertEqual([r['blocks'] for r in wide['shots']],[r['blocks'] for r in phone['shots']])
            self.assertGreaterEqual(phone['hero'][0][2],-76.01)
            self.assertIn(layout,s.composition.split('+'))
            self.assertGreaterEqual(len(wide['shots']),8)
            seen.add(frozenset(s.blocks))
        self.assertEqual(len(seen),len(formwork.LAYOUTS))

    def test_repeat_checks_include_titles_and_resized_geometry(self):
        scene=concepts.compile_scene(OWL,12)
        row=rotation.signature(scene)
        past=dict(builds=[row])
        with self.assertRaisesRegex(novelty.Repeated,'title'):
            novelty.check(dict(row,composition='bear+owl+stone',kind='bear'),past)
        scaled=[(x*2,y*2,z*2) for x,y,z in row['cells']]
        with self.assertRaisesRegex(novelty.Repeated,'normalized'):
            novelty.check(dict(row,cells=scaled,headline='New Owl',composition='owl+snow+stone',
                               lessons=['Something else']),past)

    def generate_with_reply(self,value):
        # Fake only the HTTP boundary. Never send a prompt or credentials.
        result=[dict(data=[dict(id=daily.MODELS[0],pricing=dict(prompt='0',completion='0'))]),
                dict(choices=[dict(message=dict(content=json.dumps(value)))])]
        signals={'objects':{'owl':2,'unsafe text from a feed':100},'momentum':{'castle':7}}
        with patch.dict(os.environ,COARENA_API_KEY='test'),patch.object(daily,'request',side_effect=result) as req:
            scene=rotation.choose(self.day,self.archive,signals)
            self.assertEqual(req.call_count,2)
            self.assertNotIn('unsafe text',str(req.call_args))
            return scene

    def test_landmark_signals_and_cooldowns(self):
        from landmarks import shortlist
        for tags,expected in (({'modern':6,'modern+pool':4},'conservatory'),
                              ({'cherry':9},'pavilion'),({'windmill':4},'inn'),({'clock':8},'gatehouse')):
            ranked=shortlist([],set(),tags)
            self.assertEqual(ranked[0][1],expected)
            self.assertNotEqual(shortlist([],{expected},tags)[0][1],expected)
        self.assertEqual(shortlist([],set(),{})[0][2],[])

    def test_landmarks_work_in_both_layouts(self):
        from landmarks import BRIEFS,landmark
        from courses import construction_review
        from sequence import continuous
        for k in BRIEFS:
            s=landmark(k,2027)
            construction_review(s)
            self.assertGreater(len(s.blocks),1400)
            self.assertGreaterEqual(len(s.chapters),15)
            routes=[]
            for vertical in (False,True):
                plan=program(s,vertical)
                continuous(plan)
                routes.append([row['blocks'][idx-1] for row in plan['shots']
                               for g in row['work']['groups'] for idx in g])
                self.assertEqual(len(routes[-1]),len(s.blocks))
                self.assertLessEqual(sum(len(row['work']['ids']) for row in plan['shots']),
                                     900 if vertical else 1250)
            self.assertEqual(*routes)

    def test_unlisted_subject_from_solids(self):
        s=self.generate_with_reply(OWL)
        self.assertEqual(s.kind,'owl')
        self.assertNotIn('owl',formwork.BASES)
        self.assertEqual(s.title,'Giant Owl Sculpture')
        self.assertEqual(len(s.groups()),6)
        self.assertEqual(program(s)['identity']['height'],26)
        self.assertIn('layers',s.chapters[-1]['note'])

    def test_bad_model_uses_local_fallback(self):
        for bad in (dict(OWL,name='not a link example.com'),{},dict(OWL,stages=[])):
            s=self.generate_with_reply(bad)
            self.assertIn(s.kind,formwork.BASES)
            self.assertIn('castle',s.identity['signals'])
        for op in (['box',0,-30,0,-30,30,40,30],['eval',0,1,2,3],['ball',1,0,0,0,1,2,100]):
            bad=deepcopy(OWL)
            bad['stages'][0][1][0]=op
            with self.assertRaises(ValueError):concepts.compile_scene(bad,1)
        floating=deepcopy(OWL)
        floating['stages'][3][1][0][3]=32
        with self.assertRaisesRegex(ValueError,'Detached'):concepts.compile_scene(floating,1)


if __name__=='__main__':unittest.main()
