"""Offline regressions. Run with python3 -m unittest test_planner."""
import copy, json, math, unittest
from planner import compile_plan, resolve
from route import frame, edit

class Tests(unittest.TestCase):
    def test_catalogue(self):
        for name in ('check','tiny observatory','greenhouse','large workshop','small library',
                     'cafe with pool','tiny shrine','station','red cottage','tiny cabin',
                     'lighthouse','small castle','tower','bridge','pagoda','pyramid',
                     'modern house','pool','villa','solstice'):
            with self.subTest(name=name):
                doc=compile_plan(name)
                placed=set()
                for click in doc['clicks']:
                    cell=tuple(click['place'])
                    self.assertNotIn(cell,placed)
                    anchor=tuple(click['anchor'])
                    self.assertTrue(anchor[1]==-1 or anchor in placed)
                    placed.add(cell)
                if doc['direction'].get('mode')!='adaptive':continue
                for portrait in (True,False):
                    shots=frame(copy.deepcopy(doc),portrait)['direction']['shots']
                    for s in shots:s.update(src_start=0,src_end=4)
                    cuts=edit(shots,portrait)
                    if portrait:self.assertLess(sum(s['weight'] for s in cuts),60)
                    else:self.assertEqual([n for s in cuts if 'first' in s for n in range(s['first'],s['last']+1)],list(range(1,len(placed)+1)))
    def test_request_wins(self):
        self.assertEqual(resolve('tiny observatory',{'building':'cottage'})['title'],'Copper Observatory')
        self.assertEqual(resolve('bridge',{'building':'tower'})['title'],'Lantern Bridge')
    def test_example(self):
        doc=compile_plan('tiny forest observatory with a copper dome, telescope and garden lights')
        self.assertEqual(len(doc['clicks']),222)
        blocks=set()
        self.assertFalse(any('scaffold' in s for s in doc['direction']['shots']))
        for c in doc['clicks']:
            x,y,z=c['stride']
            supported=y<0 or (x,round(y-.51),z) in blocks
            self.assertEqual(c['flight'],not supported)
            self.assertTrue(math.dist(c['eye'],c['hit'])<=4.5)
            self.assertFalse(any((x,round(y+.3)+h,z) in blocks for h in (0,1)))
            blocks.add(tuple(c['place']))

    def test_vertical_flight_and_contact(self):
        from placement import validate, clear
        from route import stage
        cells=[[0,y,0] for y in reversed(range(8))]
        doc=stage(dict(title='Test post',clicks=[dict(place=p,item='stone') for p in cells],
            shots=[{'from':0,'end':8,'phase':'shell','chapter':1,'guide':'Build a post.'}]))
        self.assertEqual([c['place'][1] for c in doc['clicks']],list(range(8)))
        self.assertEqual(len(doc['direction']['shots']),1)
        self.assertFalse(doc['clicks'][0]['flight'])
        self.assertTrue(doc['clicks'][-1]['flight'])
        for a,b in zip(doc['clicks'],doc['clicks'][1:]):
            self.assertFalse(b['cut'])
            if a['stride']!=b['stride']:
                self.assertEqual(b['approach'],[a['stride']])
                self.assertGreater(b['stride'][1],a['stride'][1])
                self.assertGreater(b['delay'],.5)
        for y,c in enumerate(doc['clicks']):
            self.assertEqual(c['anchor'],[0,y-1,0])
            self.assertEqual(c['hit'],[0,y-.5,0])
            self.assertGreater(c['eye'][1],y-.5)
            self.assertTrue(clear(c['eye'],c['hit'],{(0,n,0) for n in range(y)}))
        bad=copy.deepcopy(doc)
        next(c for c in bad['clicks'] if c.get('approach')).pop('approach')
        with self.assertRaisesRegex(ValueError,'Unsafe worker'):validate(bad)
        bad=copy.deepcopy(doc)
        bad['clicks'][0]['flight']=True
        with self.assertRaisesRegex(ValueError,'Unsafe worker'):validate(bad)

    def test_flight_clearance_landing_and_replay(self):
        from placement import approach,arrival,validate
        # Lift over a ledge, cross, land. A ceiling blocks that route.
        floor,ledge=(0,-1,0),(1,1,0)
        wall={(1,0,0),ledge}
        self.assertEqual(approach(floor,ledge,wall,set()),[[0,-.49,0],[0,1.51,0]])
        self.assertEqual(approach(ledge,floor,wall,set()),[[1,1.51,0],[0,1.51,0]])
        self.assertIsNone(approach(floor,ledge,wall|{(0,3,0)},set()))
        self.assertIsNone(approach(floor,ledge,wall,{(0,1,0)}))
        other=dict(item='stone',stride=[12,-.49,0])
        self.assertEqual(arrival(other,(1,1,0),set(),set()),[[1,-.49,0]])
        self.assertEqual(arrival(other,(1,1,0),{(1,0,0)},set()),[[1,.51,0]])
        doc=compile_plan('tower')
        moving=next(c for c in doc['clicks'] if c.get('approach') and not c['cut'])
        delay=moving['delay']
        moving['delay']=.30
        with self.assertRaisesRegex(ValueError,'Unsafe worker movement'):validate(doc)
        moving['delay']=delay
        moving['approach'][0][0]+=1
        with self.assertRaisesRegex(ValueError,'Unsafe worker movement'):validate(doc)

    def test_glass_blocks_placement_and_interior_stays_inside(self):
        from placement import validate, clear, walk
        from route import stage
        self.assertFalse(clear((0,2.13,2),(0,.5,0),{(0,1,1)}))
        self.assertFalse(walk((0,0,0),(1,0,1)))
        self.assertFalse(walk((0,0,0),(0,2,0)))
        # A room with glass on every side and one opening in the roof.
        steps=[['foundation','Lay the floor.',[['stone',-2,0,-2,5,1,5]]],
               ['shell','Add glass walls.',[['glass',-2,1,-2,5,3,5],['air',-1,1,-1,3,3,3]]],
               ['roof','Add the roof.',[['oak_planks',-2,4,-2,5,1,5],['air',1,4,1,1,1,1]]],
               ['interior','Add a shelf.',[['bookshelf',0,1,1,1,1,1]]]]
        doc=compile_plan(json.dumps(dict(title='Glass room',steps=steps)))
        x,y,z=doc['clicks'][-1]['stride']
        self.assertTrue(abs(x)<2 and abs(z)<2 and y==.51)
        # Same real ground position and a legal distance, but a pane blocks the click.
        c=doc['clicks'][-1]
        c.update(stride=[0,-.49,3],eye=[0,-.49+1.62,3],anchor=[0,0,1],hit=[0,.5,1])
        with self.assertRaisesRegex(ValueError,'Blocked or unreachable'):validate(doc)
        # A buried cell is an authoring error, never a reason to fly.
        cells=[[a,0,b] for a in range(-1,2) for b in range(-1,2)]
        cells.extend([[1,1,0],[-1,1,0],[0,1,1],[0,1,-1],[1,2,0],[0,2,0],[0,1,0]])
        with self.assertRaisesRegex(ValueError,'Step 2: no clear standing position'):
            stage(dict(title='Closed',clicks=[dict(place=q,item='glass') for q in cells],
                shots=[{'from':0,'end':len(cells)-1,'phase':'shell','chapter':1,'guide':'Close the room.'},
                       {'from':len(cells)-1,'end':len(cells),'phase':'shell','chapter':2,'guide':'Fill the gap.'}]))

    def test_overhead_support_and_water(self):
        from placement import anchors, aim
        solid={(0,3,0)}
        self.assertEqual(aim((2,1.13,0),(0,2,0),anchors((0,2,0),solid,False),solid),
                         ((0,3,0),[0,2.5,0]))
        doc=compile_plan('pool')
        pool=set(map(tuple,doc['water']))
        for c in doc['clicks']:
            self.assertNotIn(tuple(c['anchor']),pool)
            x,y,z=c['stride']
            self.assertNotIn((x,round(y+.49),z),pool)
            if c['item']=='water_bucket':
                a,b,d=c['place']
                self.assertEqual(c['anchor'],[a,b-1,d])

    def test_compact(self):
        raw=dict(title='Wall',steps=[['foundation','Add the base.',[['stone',0,0,0,5,1,3]]]])
        self.assertEqual(len(compile_plan(json.dumps(raw))['clicks']),15)

    def test_landmark(self):
        from review_plan import review
        d=compile_plan('plan:moonrise')
        self.assertEqual(d['clicks'],compile_plan('Japanese mountain house')['clicks'])
        self.assertEqual(review(d),[])
        self.assertEqual(len(d['shots']),39)
        self.assertEqual(len(d['clicks']),1124)
        blocks={tuple(c['place']):c['item'] for c in d['clicks']}
        for y in range(1,6):
            self.assertIn((5,y,3-y),blocks)
            for h in (1,2,3):self.assertNotIn((5,y+h,3-y),blocks)
        from review_plan import reachable
        self.assertIn((0,5,1),reachable(set(blocks),(0,0,10)))
        self.assertNotIn((0,5,1),reachable(set(blocks)|{(5,5,1)},(0,0,10)))
        self.assertTrue(all((0,y,z) not in blocks for z in range(1,10) for y in (1,2)))
        self.assertEqual(sum(v=='sea_lantern' and z==3 and y>=7 for (x,y,z),v in blocks.items()),11)
        with self.assertRaises(ValueError):compile_plan('plan:../foo')
    def test_materials(self):
        import csv, tempfile, supplies, direction
        from pathlib import Path
        for key in ('moonrise','solstice','check'):
            d=compile_plan(key)
            shots=(direction.direct if key=='solstice' else frame)(d,False)['direction']['shots']
            for i,s in enumerate(shots):s.update(index=i+1,src_start=0,src_end=3)
            cut=(direction.select if key=='solstice' else edit)(shots,False)
            pages=supplies.pages(d)
            self.assertTrue(all(1<=len(page)<=12 for page in pages))
            for j in range(len(pages)):cut.insert(j+1,dict(page=j))
            for i,s in enumerate(cut):s.update(at=i*5,frames=125)
            with tempfile.TemporaryDirectory() as tmp:
                dest=Path(tmp)
                supplies.cards(d,cut,dest)
                with (dest/'Step-materials.csv').open() as f:rows=list(csv.DictReader(f))
                totals=supplies.Counter()
                for row in rows:totals[row['Luanti node']]+=int(row['Count'])
                self.assertEqual(totals,supplies.tally(d['clicks']))
                ass=(dest/'Guide.ass').read_text()
                for node,q in totals.items():
                    self.assertIn(supplies.name(node),ass)
                    self.assertIn(f'× {q}',ass)
                if key=='moonrise':
                    self.assertEqual(totals['wool:red'],100)
                    self.assertEqual(totals['default:water_source'],9)
                    self.assertIn('Stone bricks × 48',ass)
    def test_full_size(self):
        for name in ('library','shrine','greenhouse','observatory','cafe','cottage','station','workshop'):
            doc=compile_plan(name)
            self.assertGreaterEqual(len(doc['shots']),24)
            self.assertGreater(len(doc['clicks']),700)

    def test_parallel_camera_coverage(self):
        from parallel import matrix,window
        from direction import direct
        for key in ('moonrise','solstice','check','cafe with pool'):
            d=compile_plan(key)
            parts=len(matrix(d)['part'])
            if key=='check':self.assertEqual(parts,1)
            if key=='moonrise':self.assertEqual(parts,6)
            for phone in (False,True):
                doc=copy.deepcopy(d)
                (direct if key=='solstice' else frame)(doc,phone)
                work=[]
                for part in range(parts):
                    cfg=window(doc,part,parts)
                    self.assertEqual(cfg['preroll']+1,cfg['shots'][0]['first'])
                    self.assertEqual(cfg['skip'],int(part>0))
                    self.assertEqual(cfg['offset'],len(work))
                    work.extend(cfg['shots'][cfg['skip']:])
                    if part+1<parts:
                        self.assertTrue(cfg['close_slate'])
                        self.assertNotIn('hero',work[-1])
                        self.assertFalse(any(c['item']=='water_bucket'
                                             for c in doc['clicks'][:work[-1]['last']]))
                self.assertEqual(work,doc['direction']['shots'])
                self.assertEqual([i for s in work if 'first' in s for i in range(s['first'],s['last']+1)],
                                 list(range(1,len(doc['clicks'])+1)))

    def test_architecture(self):
        from architecture import verify
        d=compile_plan('plan:moonrise')
        spec=copy.deepcopy(d['architecture'])
        verify(d,spec)
        spec['destinations']['Ridge']=[0,99,0]
        with self.assertRaisesRegex(ValueError,'Cannot walk'):verify(d,spec)
        del spec['destinations']['Ridge']
        spec['clear'].append([0,8,3])
        with self.assertRaisesRegex(ValueError,'Blocked opening'):verify(d,spec)
        spec['clear'].pop()
        spec['details'][0]['counts']['sea_lantern']=12
        with self.assertRaisesRegex(ValueError,'found 11'):verify(d,spec)

    def test_tutorial_sound_timing(self):
        import cut, tempfile, audio_mix
        from pathlib import Path
        from unittest.mock import patch
        d=frame(compile_plan('plan:moonrise'),False)
        shots=d['direction']['shots']
        for i,s in enumerate(shots):
            clicks=d['clicks'][s['first']-1:s['last']] if 'first' in s else []
            s.update(index=i+1,start=0,end=2,src_start=0,src_end=2,
                     events=[((j+1)*2/(len(clicks)+1),c) for j,c in enumerate(clicks)])
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'take.json').write_text(json.dumps(d))
            (root/'shot.json').write_text(json.dumps(d['direction']))
            with patch.object(cut,'PORTRAIT',False),patch.object(audio_mix,'mix',side_effect=StopIteration) as mix:
                with self.assertRaises(StopIteration):cut.movie(root,shots)
            events,steps,duration,_=mix.call_args.args
            edit=json.loads((root/'edit.json').read_text())
            self.assertEqual(sum(s['frames'] for s in edit),duration*25)
            self.assertEqual([s['frames'] for s in edit if 'plate' in s],[125]*7)
            self.assertEqual(len(events),1124)
            self.assertLess(events[-1][0],duration)
            self.assertFalse(any(s['at']<=e[0]<s['at']+5 for s in edit if 'plate' in s for e in events))

    def test_detail_cards_and_short(self):
        from plates import insert,drawing
        d=compile_plan('plan:moonrise')
        for portrait in (False,True):
            shots=frame(copy.deepcopy(d),portrait)['direction']['shots']
            for i,s in enumerate(shots):s.update(index=i+1,src_start=0,src_end=2)
            cut=edit(shots,portrait)
            self.assertEqual([s['label'] for s in cut if 'hero' in s],['Preview','Courtyard','Builder','Lanterns'])
            total=sum(s['weight'] for s in cut)
            if portrait:
                self.assertTrue({1,12,20,37,39}.issubset({s.get('chapter') for s in cut}))
                self.assertLess(total,60)
                continue
            duration=insert(cut,total)
            diagrams={s['label']:drawing(d,s) for s in cut if 'plate' in s}
            self.assertEqual(duration,total+35)
            self.assertEqual(diagrams['Starting outline'][2],(15,1,11))
            self.assertEqual(diagrams['Stair profile'][0],'Side elevation')
            self.assertEqual(len(diagrams['Stair profile'][1]),15)
            self.assertEqual(diagrams['Roof course'][2],(11,1,9))
            moon=diagrams['Feature detail'][1]
            self.assertEqual([sum(y==j for x,y in moon) for j in range(3)],[3,5,3])

    def test_inventory_pages(self):
        import supplies
        items = list({v:k for k,v in supplies.NODES.items()}.values())
        for n in range(1,len(items)+1):
            doc = {'clicks':[{'item':k} for k in items[:n]]}
            orders = supplies.pages(doc)
            self.assertEqual(len(orders),math.ceil(n/12))
            self.assertEqual([node for page in orders for node,q in page],
                             [supplies.NODES[k] for k in items[:n]])
        self.assertEqual([len(page) for page in supplies.pages(compile_plan('moonrise'))],[8,8])

    def test_grove_textures_and_switching(self):
        import inventory, os, shutil, subprocess, tempfile
        from pathlib import Path
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for source in ('art.cjs','grove.cjs'):
                shutil.copy(inventory.ROOT/source,root)
            def generate(style):
                subprocess.run(['node',root/'art.cjs'],check=True,
                    env=dict(os.environ,JUNIPER_STYLE=style,JUNIPER_BUILDER='ember'))
                return inventory.capture_tiles()
            with patch.object(inventory,'PACK',root/'juniper/textures'):
                original=generate('woodland')
                grove=generate('grove')
                self.assertEqual(original['scout'],grove['scout'])
                self.assertEqual(grove,generate('grove'))
                self.assertEqual(original,generate('woodland'))
                self.assertFalse((inventory.PACK/'jun_shelf.png').exists())
            with patch.object(inventory,'PACK',root/'empty'):
                art=inventory.Inventory({'guide_tiles':grove})
                from supplies import NODES
                for name in set(NODES.values())-{inventory.WATER}:
                    self.assertEqual(art.face(name).size,(64,64),name)
                    icon=art.icon(name,64)
                    self.assertGreater(icon.getpixel((28,38))[3],0,name)
                    self.assertEqual(icon.getpixel((0,0))[3],0,name)

    def test_handbook_in_clean_editor(self):
        import os, shutil, subprocess, tempfile, inventory, handbook
        from pathlib import Path
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(inventory.ROOT/'art.cjs',root)
            with patch.object(inventory,'PACK',root/'juniper/textures'):
                subprocess.run(['node',root/'art.cjs'], check=True,
                               env=dict(os.environ,JUNIPER_STYLE='woodland',JUNIPER_BUILDER='ember'))
                tiles = inventory.capture_tiles()
            with patch.object(inventory,'PACK',root/'absent'):
                self.assertEqual(inventory.TILES['default:obsidian_glass'],'lagoon')
                self.assertEqual(inventory.TILES['wool:red'],'clay')
                art = inventory.Inventory({'guide_tiles':tiles})
                for node in inventory.TILES:
                    icon = art.icon(node,64)
                    self.assertEqual(icon.getpixel((0,0))[3],0)
                    self.assertGreater(icon.getpixel((28,38))[3],0)
                clicks = [dict(item=k,place=[n,0,0]) for n,k in enumerate(
                    ['stone_bricks','spruce_planks','gold_block','red_wool'])]
                doc = dict(title='Test',clicks=clicks,guide_tiles=tiles)
                shots = [dict(hero=True,at=0,frames=25),dict(page=0,at=1,frames=150),
                         dict(plate=1,begin=1,through=4,at=7,frames=125,note='Lay the border.',label='Base'),
                         dict(first=1,last=4,at=12,frames=101,chapter=1,label='Base',guide='Lay the border.')]
                cues = [(start,length) for start,length,_ in handbook.timeline(doc,shots)]
                self.assertEqual(cues,[(0,25),(25,150),(175,125),(300,50),(350,51)])
