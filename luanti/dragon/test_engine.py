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
from editorial import inspect,edits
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
            for row in plan['shots']:row.pop('work')
            (root/'program.json').write_text(json.dumps(plan))
            (root/'zero').write_text('0')
            (root/'engine.log').write_text('singleplayer teleported to\n'*2)
            log=root/'timeline.log'
            len_scene=len(design('portal').blocks)
            data=f'0 SHOT reveal\n5700000 END reveal\n5800000 BUILT {len_scene}\n6000000 IGNITED 110\n6100000 ARRIVED nether\n6200000 ARRIVED overworld\n6900000 DONE\n'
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
