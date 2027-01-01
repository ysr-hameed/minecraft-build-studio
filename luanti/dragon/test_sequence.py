"""Verify the exported camera contract rather than only the source geometry."""
import datetime as dt
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import defaultdict
import unittest
from unittest.mock import patch
import rotation, editorial, route
from sequence import continuous, palette
from hollow import lodge
from smithy import forge

class Courses(unittest.TestCase):
    def test_anchored_courses(self):
        for s in (lodge(712),forge(872)):
            p=rotation.program(s,True)
            continuous(p)
            placed=set()
            for row in p['shots']:
                groups=row['work']['groups']
                self.assertEqual(len(groups[0]),1)
                self.assertEqual(len(groups[-1]),1)
                for group in groups:
                    for i in group:
                        x,y,z,m,_=row['blocks'][i-1]
                        if y>0:
                            self.assertTrue(placed.intersection(((x,y-1,z),(x,y+1,z),
                                (x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1))), (x,y,z,m))
                        if m in ('lantern_floor','dirt_with_grass','anvil','red_carpet') and y>0:
                            self.assertIn((x,y-1,z),placed)
                        if m=='lantern_ceiling':self.assertIn((x,y+1,z),placed)
                        placed.add((x,y,z))
            self.assertEqual(placed,set(s.blocks))
    def test_job_order_across_both_formats(self):
        for scene in (lodge(98217199),forge(872)):
            a,b=[rotation.program(scene,tall) for tall in (False,True)]
            for plan in (a,b):
                continuous(plan)
                for row in plan['shots']:
                    for group in row['work']['groups']:
                        self.assertEqual(len({row['blocks'][i-1][3] for i in group}),1)
                self.assertTrue(all(x[1]==0 for x in plan['shots'][0]['blocks']))
            def route_ids(plan):
                return [[i for g in s['work']['groups'] for i in g] for s in plan['shots']]
            self.assertEqual(route_ids(a),route_ids(b))
            for wide,tall in zip(a['shots'],b['shots']):
                self.assertGreater(wide['work']['beat'],tall['work']['beat'])
                self.assertGreaterEqual(len(wide['work']['ids']),len(tall['work']['ids']))
                if len(wide['blocks'])<=48:
                    self.assertEqual(len(wide['blocks']),len(wide['work']['ids']))
            if scene.kind=='hollow':
                self.assertTrue(all(block[3]!='glass' for row in a['shots'][:6] for block in row['blocks']))
                windows=a['shots'][6]
                order=[windows['blocks'][i-1][3] for g in windows['work']['groups'] for i in g]
                self.assertEqual(order[:18],['glass']*18)
                self.assertNotIn('glass',order[18:])
    def test_chimney_sits_on_masonry(self):
        for seed in (712,98217199):
            s=lodge(seed)
            for x in (-9,-8,-7):
                self.assertEqual(s.blocks[x,7,2][1],'stonebrick')
                self.assertEqual(s.blocks[x,8,2][1],'stonebrick')
    def test_unlit_world(self):
        from quality import unlit
        dark=bytes([200])*64*22+bytes(64*42)
        self.assertTrue(unlit(dark*4))
        self.assertFalse(unlit(dark*3+bytes([47])*4096))
        self.assertFalse(unlit(bytes([29])*16384))
    def test_full_edits(self):
        for scene in (forge(872),lodge(712),rotation.extend(rotation.design('portal',14063622),14063622)):
            with TemporaryDirectory() as tmp:
                rotation.plan_pair(scene,tmp)
                p=json.loads((Path(tmp)/'portrait.json').read_text())
                self.assertEqual(p['materials'],palette(p))
                clocks=defaultdict(lambda:(1,12))
                for i,r in enumerate(p['shots'],1):
                    w=r['work']
                    self.assertEqual(sorted(n for g in w['groups'] for n in g),list(range(1,len(r['blocks'])+1)))
                    self.assertEqual([g[-1] for g in w['groups']],w['ids'])
                    if p['compact']:self.assertTrue(all(len(g)==1 for g in w['groups']))
                    points=[b[:3] for b in r['blocks']]
                    for x,y,z in w['steps']:points.extend(((x,y,z),(x,y+1.9,z)))
                    self.assertTrue(route.fits(w['cam'],points,True))
                    clocks['hits'+str(i)]=[1.2+.41*j for j in range(len(w['ids']))]
                    clocks['work'+str(i)]=(1,clocks['hits'+str(i)][-1]+1.5)
                cuts=editorial.edits(p,clocks,True)
                self.assertFalse(any(c['badge'] for c in cuts))
                self.assertLess(sum(c['frames'] for c in cuts),60*25)
                self.assertEqual([c['key'] for c in cuts if c['key'].startswith('work')],
                                 ['work'+str(i+1) for i in range(len(p['shots']))])
                if p['compact']:
                    self.assertEqual(sum(len(c.get('hits',[])) for c in cuts),len(scene.blocks))
    def test_unknown_material_and_tampered_course(self):
        p=rotation.program(forge(872),True)
        continuous(p)
        p['shots'][0]['blocks'][0]=(0,0,0,'made_up_block',0)
        with self.assertRaises(ValueError):palette(p)
        with TemporaryDirectory() as tmp,patch('editorial.Catalog'):
            root=Path(tmp)
            (root/'zero').write_text('0')
            (root/'program.json').write_text(json.dumps(p))
            (root/'timeline.log').write_text('0 SHOT work1\n100000 COURSE 1 2\n100100 CONTACT 1 1\n800000 END work1\n810000 BUILT 199\n820000 DONE\n')
            with self.assertRaisesRegex(ValueError,'Omitted or repeated'):editorial.inspect(root)
    def test_history_accepts_new_build(self):
        sig=rotation.signature(forge(872))
        hist=dict(version=1,builds=[dict(sig,status='planned',date='2027-01-10',run_id='4')])
        rotation.novelty.validate(hist)
        with patch.dict('os.environ',{'COARENA_API_KEY':''}):
            other=rotation.choose(dt.date(2027,1,11),hist,{'momentum':{'smithy':30}})
            self.assertNotEqual(other.kind,'smithy')


class BuildingLessons(unittest.TestCase):
    def test_all_chalet_instructions_fit_the_label(self):
        from chalet import chalet
        from graphics import font, instruction_lines
        for row in chalet().chapters:
            lines=instruction_lines(row['note'])
            self.assertEqual(' '.join(lines),row['note'])
            self.assertLessEqual(len(lines),2)
            self.assertTrue(all(font(24).getlength(line)<=766 for line in lines))

    def test_never_invent_a_starting_block(self):
        import courses
        for m in ('tree_spruce','glass','lantern_floor','lantern_ceiling'):
            with self.assertRaisesRegex(ValueError,'Unsupported placement'):
                courses.route(dict(blocks=[(0,3,0,m,0)]),set(),-1)
        with self.assertRaises(ValueError):
            courses.route(dict(blocks=[(0,1,0,'lantern_floor',0)]),{(1,1,0)},-1)

    def test_architecture_and_both_cameras(self):
        import courses
        from chalet import chalet,verify
        from courtyards import site,DESIGNS
        from itertools import groupby
        designs=[chalet(),*(site(kind,123) for kind in DESIGNS)]
        self.assertGreater(verify(designs[0]),25)
        for s in designs:
            courses.construction_review(s)
            plans=[rotation.program(s,tall) for tall in (False,True)]
            routes=[]
            for p in plans:
                continuous(p)
                full=[]
                for r in p['shots']:
                    w=r['work']
                    full.extend(r['blocks'][i-1] for g in w['groups'] for i in g)
                    for index,g in enumerate(w['groups'],1):
                        if str(index) in w['angles']:cam=w['angles'][str(index)]
                        points=[r['blocks'][i-1][:3] for i in g]
                        self.assertTrue(route.fits(cam,points,p['portrait']))
                        if 'slide' in cam:
                            from sequence import shifted
                            for d in (-1,1):
                                self.assertTrue(route.fits(shifted(cam,cam['slide'],d),points,False))
                routes.append(full)
            self.assertEqual(routes[0],routes[1])
            self.assertEqual(len(routes[0]),len(s.blocks))
        p=rotation.program(designs[0])
        continuous(p)
        self.assertTrue(all(not b[3].startswith('glass') for r in p['shots'][:7] for b in r['blocks']))
        for r in p['shots']:
            passes=[k for k,_ in groupby(r['blocks'][i-1][3] for g in r['work']['groups'] for i in g)]
            self.assertEqual(len(passes),len(set(passes)),r['title'])
        self.assertEqual(len(p['shots'][7]['work']['angles']),2)
        self.assertEqual(len(p['shots'][20]['work']['angles']),4)
        self.assertEqual(len(p['shots'][21]['work']['angles']),2)
        self.assertTrue(route.fits(dict(eye=p['hero'][0],target=p['hero'][1],fov=p['hero'][2]),
                         [b[:3] for r in p['shots'] for b in r['blocks']],False))
