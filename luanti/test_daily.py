import datetime as dt
import json
import os
from unittest import TestCase, mock
import daily, trends
from social import drafts
from score import manifest

DAY=dt.date(2026,12,29)

class DailyTests(TestCase):
    def test_geometry_rotation(self):
        self.assertEqual(len({tuple(daily.shape(DAY+dt.timedelta(days=i))) for i in range(120)}),120)
        self.assertEqual(set(daily.KINDS),set(trends.THEMES))
        for kind in daily.KINDS:
            if kind not in daily.DESIGNS:
                continue
            for yard in daily.YARDS:
                s=dict(kind=kind,shape=daily.shape(DAY),yard=yard,wall='brick',roof='blue')
                plan=daily.build(s)
                self.assertEqual(len(plan['steps']),len(plan['topics']))
                self.assertTrue(30<=len(plan['steps'])<=64)
                self.assertGreaterEqual(len(plan['architecture']['destinations']),5)

    def test_district_workshops_support_access_and_rotation(self):
        from districts import SUBJECTS
        from plan_checks import diagnose
        from planner import resolve
        from originality import cells
        from review_plan import reachable
        for i,kind in enumerate(SUBJECTS):
            for seed,yard in enumerate(daily.YARDS):
                spec=dict(kind=kind,seed=i+seed*len(SUBJECTS),wall='oak',roof='blue',yard=yard)
                plan=daily.build(spec)
                self.assertEqual(plan,daily.build(spec))
                self.assertEqual(len(plan['steps']),len(plan['topics']))
                self.assertEqual(diagnose(resolve(json.dumps(plan))['chapters']),[],(kind,seed))
                site=plan['architecture']
                walk=reachable(cells(plan),tuple(site['entry']))
                self.assertTrue(all(tuple(p) in walk for p in site['destinations'].values()),kind)

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_subjects_can_return_without_repeating_a_composition(self):
        archive=dict(builds=[dict(kind=k) for k in daily.DESIGNS])
        seen=set()
        for i in range(90):
            day=DAY+dt.timedelta(days=i)
            recent=[r['kind'] for r in archive['builds']]
            spec=daily.brief(day,{},recent)
            option=next(daily.candidates(day,spec,archive))
            self.assertNotIn(option['kind'],recent[-daily.COOLDOWN:])
            self.assertNotIn(option['composition'],seen)
            seen.add(option['composition'])
            archive['builds'].append(option)
        self.assertEqual(len(seen),90)

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_public_signals_and_repeat_guard(self):
        now=dt.datetime(2026,12,29,tzinfo=dt.timezone.utc)
        r=trends.rank([[('Minecraft castle','2026-12-28T00:00:00Z',1000),
                        ('Library in the woods','2026-10-01T00:00:00Z',9999999),
                        ('Windmill','2026-12-05T00:00:00Z',30)]],now)
        self.assertEqual(r['matched'],2)
        self.assertNotIn('library',r['scores'])
        self.assertNotIn(daily.brief(DAY,r)['kind'],daily.DESIGNS)
        self.assertNotIn(daily.brief(DAY,r,['castle'])['kind'],daily.DESIGNS)
        self.assertEqual(daily.brief(DAY,{'scores':{'dragon':2,'villa':500}})['kind'],'dragon')
        self.assertIn(daily.brief(DAY)['kind'],daily.KINDS)

    @mock.patch.dict(os.environ,COARENA_API_KEY='test-only',COARENA_MODEL='')
    @mock.patch('daily.request')
    def test_price_gate_and_invalid_answer(self,request):
        a,b=daily.MODELS[:2]
        models=dict(data=[dict(id=a,pricing=dict(prompt='0',completion='0.02')),
                          dict(id=b,pricing=dict(prompt='0',completion='0'))])
        def answer(value):return dict(choices=[dict(message=dict(content=json.dumps(value)))])
        request.side_effect=[models,answer(dict(roof='run commands'))]
        self.assertEqual(daily.brief(DAY)['source'],'local')
        self.assertEqual(request.call_args.args[2]['model'],b)
        models['data'][0]['pricing']['completion']='0'
        request.side_effect=[models,TimeoutError(),answer(dict(kind='dragon',roof='red',wall='oak',yard='pond'))]
        self.assertEqual(daily.brief(DAY)['source'],b)
        request.side_effect=TimeoutError()
        self.assertEqual(daily.brief(DAY)['source'],'local')

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_furniture_and_drafts(self):
        spec=dict(daily.brief(DAY),kind='villa')
        doc=daily.compile_plan(json.dumps(daily.build(spec)))
        furniture=[c for c in doc['clicks'] if c.get('indoors')]
        self.assertTrue(furniture)
        self.assertTrue(all(not c['flight'] and c['stride'][1]>=.51 for c in furniture))
        self.assertEqual(len(doc['architecture']['destinations']),5)
        r,t,*_=spec['shape']
        for x,z in [(-r,-t),(r,t)]:
            self.assertEqual([y for c in doc['clicks'] for a,y,b in [c['place']]
                              if (a,b)==(x,z) and 0<y<6],list(range(1,6)))
        doc.update(recording={'run_id':'42'},daily=dict(spec,date=DAY.isoformat()))
        doc['media']=dict(track=manifest(doc))
        doc['daily']['date']='2026-12-30'
        self.assertNotEqual(doc['media']['track']['seed'],manifest(doc)['seed'])
        edit=[dict(at=0,frames=375),dict(at=15,frames=400,first=1,label='Stone outline')]
        out=drafts(doc,edit,edit)
        self.assertEqual(out['status'],'draft')
        self.assertIn('00:15  Stone outline',out['youtube_tutorial']['description'])
        self.assertIn('31 seconds',out['youtube_short']['description'])
        self.assertIn('CC BY-SA',out['instagram_reel']['caption'])
        self.assertIn('Original music',out['instagram_reel']['caption'])

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_minecraft_adaptation(self):
        from publishing import SUFFIX, NOTICE, builder_title, publishing
        from blocksaaz import with_link
        doc=dict(title='Copper Castle',daily=dict(kind='castle'),shots=[],
                 recording=dict(run_id='42',commit='test'),clicks=[
                     dict(item='cut_copper',place=[0,0,0]),
                     dict(item='sea_lantern',place=[0,1,0])])
        edit=[dict(frames=1225,at=0,first=1,label='Roof',guide='Add the light.')]
        for model in (False,True):
            if model:
                response=dict(short='Copper Castle Timelapse in Luanti',tutorial='How to Build a Copper Castle in Luanti',
                              hook='Watch the copper roof take shape.',lesson='Add a light on top.',
                              reel='What would you put on the roof?')
                def generate(prompt,validate,fallback):
                    with self.assertRaises(ValueError):
                        validate(dict(response,short='Minecraft Castle filmed in Luanti'))
                    return validate(response),'test'
                with mock.patch('social.ask',side_effect=generate):
                    out=drafts(doc,edit,edit)
            else:out=drafts(doc,edit,edit)
            for key in ('youtube_short','youtube_tutorial'):
                title=out[key]['title']
                self.assertTrue(title.endswith(SUFFIX))
                self.assertIn('Luanti',title[:-len(SUFFIX)])
                self.assertLessEqual(len(title),100)
                self.assertIn('Minecraft castle ideas',out[key]['tags'])
                self.assertNotIn('Minecraft',out[key]['tags'])
            for key in ('youtube_short','youtube_tutorial','instagram_reel'):
                copy=out[key]
                text=copy.get('description',copy.get('caption'))
                self.assertIn('cut copper instead of copper blocks',text)
                self.assertIn('sea lanterns instead of Mese lamps',text)
                self.assertIn(NOTICE,text)
                if key!='youtube_tutorial':self.assertIn('#MinecraftBuildIdeas',text)
            ig=with_link(out['instagram_reel'],'instagram_reel','https://youtu.be/abcdefghijk',
                         out['youtube_tutorial']['title'])
            self.assertLessEqual(len(ig['caption']),2200)
            self.assertIn('https://youtu.be/abcdefghijk',ig['caption'])
        self.assertLessEqual(len(builder_title('X'*100,doc,True)),100)
        sheet=publishing(doc,edit,edit,'Material,Unit,Count\nCopper,blocks,1\nLamp,blocks,1\n')
        self.assertEqual(sheet.count(SUFFIX),2)
        self.assertEqual(sheet.count(NOTICE),3)
        doc['clicks'].pop()
        self.assertNotIn('Minecraft',json.dumps(drafts(doc,edit,edit)))


class DailyDiversity(TestCase):
    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_house_only_feeds_and_model_cannot_override_rotation(self):
        from contextlib import redirect_stdout
        import io
        archive=dict(builds=[dict(kind=k) for k in ('library','lighthouse','pagoda')])
        previous=['library','lighthouse','pagoda']
        used=set()
        pairs=[]
        with redirect_stdout(io.StringIO()):
            for n in range(730):
                day=DAY+dt.timedelta(days=n)
                spec=daily.brief(day,{'scores':{'villa':5000,'cottage':1000,'dragon':99}},previous)
                opt=next(daily.candidates(day,spec,archive))
                self.assertIn(opt['kind'],daily.CATEGORY)
                self.assertNotIn(opt['kind'],previous[-daily.COOLDOWN:])
                self.assertNotIn(opt['composition'],used)
                self.assertFalse(set(opt['composition'].split('+')) & {'treehouse','lodge','archive','depot','hangar','conservatory'})
                pair=frozenset((opt['kind'],opt['partner']))
                self.assertNotIn(pair,pairs[-daily.PAIR_COOLDOWN:])
                self.assertIn(opt['partner'],opt['composition'].split('+'))
                pairs.append(pair)
                opt['headline']=' & '.join(daily.districts.SUBJECTS[k][0] for k in (opt['kind'],opt['partner']))
                used.add(opt['composition'])
                previous.append(opt['kind'])
                archive['builds'].append(opt)
        self.assertEqual(set(previous[3:]),set(daily.CATEGORY))

    def test_community_titles_supply_only_aggregate_signals(self):
        from io import BytesIO
        rss=b'<rss><channel><item><title>Giant submarine</title><pubDate>Wed, 30 Dec 2026 02:00:00 GMT</pubDate></item></channel></rss>'
        with mock.patch('trends.urlopen',return_value=BytesIO(rss)):
            rows=trends.community('https://example.org/feed')
        result=trends.rank([rows],dt.datetime(2026,12,30,3,tzinfo=dt.timezone.utc))
        self.assertGreater(result['scores']['submarine'],0)
        self.assertNotIn('Giant submarine',json.dumps(result))
