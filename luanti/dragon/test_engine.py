import datetime
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from topics import design,topics
from catalog import Catalog
from director import program,validate
import rotation
from rotation import daily,novelty
from editorial import inspect,edits,takes
from quality import longest
import audience


class Tests(unittest.TestCase):
    def test_daily_roster_and_native_materials(self):
        self.assertEqual(set(daily.CATEGORY),set(topics)|{'portal'})
        db=Catalog(os.environ['CATALOG_PATH']) if os.getenv('CATALOG_PATH') else None
        for kind in daily.CATEGORY:
            with self.subTest(kind=kind):
                s=rotation.extend(design(kind,23),23)
                a,b=program(s),program(s,True)
                self.assertEqual([r['blocks'] for r in a['shots']],[r['blocks'] for r in b['shots']])
                self.assertEqual(len(s.chapters),s.main_steps+2)
                self.assertGreaterEqual(len(s.chapters),6)
                self.assertTrue(all(r['note'] and r['blocks'] for r in a['shots']))
                self.assertNotEqual(a['hero'],b['hero'])
                if db:
                    db.materials(a)
                    for p in (a,b):
                        cuts=edits(p,__import__('collections').defaultdict(lambda:(1,12)),p['portrait'])
                        draft=audience.drafts(p,db,cuts)
                        for channel in ('youtube_short','instagram_reel') if p['portrait'] else ('youtube_tutorial',):
                            copy=draft[channel]
                            if 'title' in copy:
                                self.assertIn('Minecraft Builders',copy['title'])
                                self.assertLessEqual(len(copy['title']),100)
                            desc=copy.get('description',copy.get('caption'))
                            self.assertIn('Mineclonia on Luanti',desc)
                            self.assertIn('Minecraft palette options',desc)
                            self.assertLess(len(desc),2200)

    def test_worker_and_clean_short(self):
        from collections import defaultdict
        from graphics import card
        from PIL import Image
        plan=program(rotation.extend(design('portal',14063622),14063622),True)
        takes=defaultdict(lambda:(1,8))
        for i,row in enumerate(plan['shots'],1):
            ids=row['work']['ids']
            cells=[row['blocks'][k-1][:3] for k in ids]
            self.assertGreaterEqual(len(ids),3)
            for a,b in zip(cells,cells[1:]):
                self.assertEqual(sum(abs(u-v) for u,v in zip(a,b)),1)
            takes['hits'+str(i)]=[1.2+.36*n for n in range(len(ids))]
            if 'next' in row['work']:
                takes['hits'+str(i)+'b']=[1.2+.36*n for n in range(len(row['work']['next']['ids']))]
        cuts=edits(plan,takes,True)
        self.assertLess(sum(c['frames'] for c in cuts),60*25)
        self.assertGreaterEqual(sum(len(c.get('hits',[])) for c in cuts),40)
        self.assertFalse(any(c['badge'] for c in cuts))
        from finish import framing
        travel=next(c for c in cuts if c['key']=='travel_overworld')
        self.assertTrue(travel['reverse'])
        self.assertEqual(travel['frames'],32)
        self.assertIn('trim=end_frame=32,reverse',framing(travel,True))
        for key in ('ignite','travel_nether'):
            for portrait in (False,True):
                self.assertIn('crop=',framing(dict(key=key),portrait))
        with TemporaryDirectory() as folder:
            path=Path(folder)/'card.png'
            for cut in [cuts[0],cuts[1],cuts[2],dict(cuts[1],badge='01 / 12')]:
                card(cut,plan,True,path,None)
                with Image.open(path) as overlay:self.assertIsNone(overlay.getbbox())

    def test_pagoda_observer(self):
        import route, math
        for portrait in (False,True):
            plan=program(rotation.extend(design('portal',14063622),14063622),portrait)
            seen=set()
            for j,row in enumerate(plan['shots'],1):
                level=-100
                for key,w in takes(j,row):
                    cam=w['cam']
                    angle=round(math.degrees(math.asin((cam['eye'][1]-cam['target'][1])/math.dist(cam['eye'],cam['target']))))
                    seen.add(angle)
                    self.assertGreaterEqual(math.dist(cam['eye'],cam['target']),9)
                    actions=[dict(place=row['blocks'][k-1][:3],stride=p) for k,p in zip(w['ids'],w['steps'])]
                    self.assertEqual(len(actions),len(w['ids']))
                    self.assertTrue(route.fits(cam,route.action_points(actions),portrait))
                    self.assertTrue(all(a['place'][1]>level for a in actions))
                    level=w['level']
            self.assertTrue({34,47,58,72}.issubset(seen))
            self.assertLess(min(seen),25)

    def test_planted_workshop(self):
        from hollow import lodge
        from collections import defaultdict
        scene=lodge(712)
        db=Catalog(os.environ['CATALOG_PATH']) if os.getenv('CATALOG_PATH') else None
        for tall in (True,False):
            plan=program(scene,tall)
            if db:self.assertGreaterEqual(len(db.materials(plan)),25)
            first=plan['shots'][0]['work']
            self.assertEqual(first['cam'],first['next']['cam'])
            self.assertTrue(set(first['ids']).isdisjoint(first['next']['ids']))
            self.assertGreater(first['min_z'],first['next']['min_z'])
            self.assertEqual(len(first['ids']),20)
            self.assertNotIn('dirt',[b[3] for row in plan['shots'] for b in row['blocks']])
            for row,items in zip(plan['shots'][2:4],[['furnace']*3+['crafting_table']*2,['slab_spruce']*3]):
                self.assertEqual([row['blocks'][i-1][3] for i in row['work']['ids']],items)
            for z in range(-10,6):
                for y in (2,3):self.assertNotIn((0,y,z),scene.blocks)
            if tall:
                clocks=defaultdict(lambda:(1,10))
                clocks['hits3']=[1.24+k*.47 for k in range(5)]
                edl=edits(plan,clocks,True)
                shot=next(c for c in edl if c['key']=='work3')
                self.assertGreaterEqual(shot['start']+shot['speed']*shot['frames']/25-clocks['hits3'][-1],.94)
                self.assertGreater(shot['frames']/25-shot['hits'][-1],.3)
                self.assertLess(sum(c['frames'] for c in edl),1500)
                self.assertFalse(any(c['badge'] for c in edl))

    def test_builder_log(self):
        with TemporaryDirectory() as folder,patch('editorial.Catalog'):
            root=Path(folder)
            (root/'zero').write_text('0')
            row=dict(work=dict(ids=[2,1]),blocks=[[],[]])
            (root/'program.json').write_text(json.dumps(dict(shots=[row])))
            log=root/'timeline.log'
            data='0 SHOT work1\n200000 CONTACT 1 2\n600000 CONTACT 1 1\n900000 END work1\n920000 BUILT 2\n940000 DONE\n'
            log.write_text(data)
            self.assertEqual(inspect(root)[1]['hits1'],[.2,.6])
            for line in ('','240000 CONTACT 1 1','600000 CONTACT 1 2','600000 CONTACT 2 1'):
                log.write_text(data.replace('600000 CONTACT 1 1\n',line+'\n' if line else ''))
                with self.assertRaises(ValueError):inspect(root)

    def test_frame_and_walkway(self):
        s=design('portal')
        self.assertEqual(110,sum(2*r+1 for r in s.portal))
        self.assertEqual(46,sum(m=='obsidian' for _,m,_ in s.blocks.values()))
        s.portal[-1]-=1
        with self.assertRaisesRegex(ValueError,'rectangular'):validate(s)
        s.portal[-1]+=1
        for k in ((0,1,0),(0,3,-10),(0,0,0)):
            s.blocks[k]=(0,'stone',0)
            with self.assertRaises(ValueError):validate(s)
            del s.blocks[k]

    def test_reject_unusable_plans(self):
        s=design('rocket')
        s.put('stone',101,0,0)
        with self.assertRaisesRegex(ValueError,'Outside set'):validate(s)
        with self.assertRaises(ValueError):rotation.choose(datetime.date.today(),{},{})

    def test_cooldown_and_trend(self):
        day=datetime.date(2026,12,30)
        archive=dict(version=1,builds=[])
        a=rotation.choose(day,archive,dict(scores={'radar':15}))
        self.assertEqual(a.kind,'radar')
        stamp=rotation.signature(a)
        archive['builds'].append(dict(stamp,date=day.isoformat(),status='published',run_id='1'))
        with self.assertRaises(novelty.Repeated):novelty.check(stamp,archive)
        b=rotation.choose(day+datetime.timedelta(days=1),archive,dict(scores={'radar':20,'robot':18}))
        self.assertNotEqual(daily.CATEGORY[a.kind],daily.CATEGORY[b.kind])

    def test_titles_identify_each_distinct_scene(self):
        from itertools import combinations
        from surroundings import themes
        seen=set()
        for kind in daily.CATEGORY:
            for a,b in combinations(themes[design(kind).biome].split(),2):
                pair=audience.titles(kind,'+'.join([a,kind,b]),57)
                self.assertEqual(pair,audience.titles(kind,'+'.join([kind,b,a]),57))
                for title in pair:
                    self.assertLessEqual(len(title),100)
                    self.assertNotIn(title,seen)
                    seen.add(title)

    def test_one_plan_for_two_cuts(self):
        with TemporaryDirectory() as folder:
            scene=rotation.extend(design('portal',52),52)
            rotation.plan_pair(scene,folder)
            data=[json.loads((Path(folder)/p).read_text()) for p in ['landscape.json','portrait.json','proposal.json']]
            self.assertEqual(len({p['fingerprint'] for p in data}),1)
            self.assertEqual([p['portrait'] for p in data[:2]],[False,True])

    def test_editorial_and_proof(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            plan=program(design('portal'))
            for row in plan['shots']:row['work']=dict(ids=[1],beat=.4)
            (root/'program.json').write_text(json.dumps(plan))
            (root/'zero').write_text('0')
            (root/'engine.log').write_text('singleplayer teleported to\n'*2)
            log=root/'timeline.log'
            len_scene=len(design('portal').blocks)
            data=f'0 SHOT reveal\n5700000 END reveal\n5800000 BUILT {len_scene}\n6000000 IGNITED 110\n6100000 ARRIVED nether\n6200000 ARRIVED overworld\n6900000 DONE\n'
            data=data.replace('5800000 BUILT',''.join(
                f'{5700000+i*3000} SHOT work{i}\n{5701000+i*3000} CONTACT {i} 1\n{5702000+i*3000} END work{i}\n'
                for i in range(1,len(plan['shots'])+1))+'5800000 BUILT')
            with patch('editorial.Catalog'):
                log.write_text(data)
                plan,_,_=inspect(root)
                for bad in (data.replace('IGNITED 110','IGNITED 109'),data.replace('overworld','nether'),data.replace(str(len_scene),'0'),data[:-6]):
                    log.write_text(bad)
                    with self.assertRaises(ValueError):inspect(root)
                f=edits(plan,__import__('collections').defaultdict(lambda:(1,12)),False)
                self.assertEqual([r['key'] for r in f if r['key'].startswith('travel')],['travel_nether','travel_overworld'])
                self.assertEqual(f[0]['key'],'reveal')
                self.assertEqual(f[-1]['key'],'finish')
                self.assertLess(max(r['frames'] for r in f),250)

    def test_material_ambiguity_and_freezes(self):
        with TemporaryDirectory() as folder:
            file=Path(folder)/'names'
            file.write_text(json.dumps({'a:stone':{'hidden':False},'b:stone':{'hidden':False}}))
            with self.assertRaises(ValueError):Catalog(file).resolve('stone')
            self.assertEqual(longest([1,1,0,1,1,1]),3)


if __name__=='__main__':unittest.main()
