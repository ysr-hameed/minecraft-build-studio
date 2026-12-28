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
            for yard in daily.YARDS:
                s=dict(kind=kind,shape=daily.shape(DAY),yard=yard,wall='brick',roof='blue')
                plan=daily.build(s)
                self.assertEqual(len(plan['steps']),len(plan['topics']))
                self.assertTrue(30<=len(plan['steps'])<=64)
                self.assertGreaterEqual(len(plan['architecture']['destinations']),5)

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_public_signals_and_repeat_guard(self):
        now=dt.datetime(2026,12,29,tzinfo=dt.timezone.utc)
        r=trends.rank([[('Minecraft castle','2026-12-28T00:00:00Z',1000),
                        ('Library in the woods','2026-10-01T00:00:00Z',9999999),
                        ('Windmill','2026-12-05T00:00:00Z',30)]],now)
        self.assertEqual(r['matched'],2)
        self.assertNotIn('library',r['scores'])
        self.assertEqual(daily.brief(DAY,r)['kind'],'castle')
        self.assertEqual(daily.brief(DAY,r,['castle'])['kind'],'windmill')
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
        request.side_effect=[models,TimeoutError(),answer(dict(kind='villa',roof='red',wall='oak',yard='pond'))]
        self.assertEqual(daily.brief(DAY)['source'],b)
        request.side_effect=TimeoutError()
        self.assertEqual(daily.brief(DAY)['source'],'local')

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_furniture_and_drafts(self):
        spec=daily.brief(DAY)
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
