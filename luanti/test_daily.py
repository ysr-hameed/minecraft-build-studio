import datetime as dt
import json
import os
from unittest import TestCase, mock

import daily
from social import drafts


class DailyTests(TestCase):
    def test_calendar(self):
        dates=[dt.date(2026,12,28)+dt.timedelta(days=i) for i in range(384)]
        self.assertEqual(len(set(map(daily.calendar,dates))),384)
        for a,b in zip(dates,dates[1:]):
            self.assertTrue({s[0] for s in daily.candidates(a)}.isdisjoint(s[0] for s in daily.candidates(b)))
        with mock.patch.dict(os.environ,COARENA_API_KEY=''), mock.patch('builtins.print'):
            for d in dates[:48]:
                spec=daily.brief(d)
                for yard in ('pool','garden','path'):
                    plan=daily.design(dict(spec,yard=yard))
                    self.assertEqual(len(plan['steps']),len(plan['topics']))

    @mock.patch.dict(os.environ,COARENA_API_KEY='test-only',COARENA_MODEL='')
    @mock.patch('daily.request')
    def test_price_gate_and_invalid_answer(self,request):
        a,b=daily.MODELS[:2]
        models=dict(data=[dict(id=a,pricing=dict(prompt='0',completion='0.02')),
                          dict(id=b,pricing=dict(prompt='0',completion='0'))])
        def answer(value):return dict(choices=[dict(message=dict(content=json.dumps(value)))])
        request.side_effect=[models,answer(dict(roof='run commands'))]
        result=daily.brief(dt.date(2026,12,30))
        self.assertEqual(result['source'],'local')
        self.assertEqual(request.call_args.args[2]['model'],b)
        models['data'][0]['pricing']['completion']='0'
        request.side_effect=[models,TimeoutError(),answer(dict(topic=2,roof='red',wall='oak',yard='pool'))]
        result=daily.brief(dt.date(2026,12,30))
        self.assertEqual(result['source'],b)
        self.assertEqual(result['roof'],'red')
        self.assertEqual(result['kind'],daily.candidates(dt.date(2026,12,30))[1][0])
        request.side_effect=TimeoutError()
        self.assertEqual(daily.brief(dt.date(2026,12,30))['source'],'local')

    @mock.patch.dict(os.environ,COARENA_API_KEY='')
    def test_furniture_and_drafts(self):
        spec=daily.brief(dt.date(2026,12,28))
        doc=daily.compile_plan(json.dumps(daily.design(spec)))
        furniture=[c for c in doc['clicks'] if c.get('indoors')]
        self.assertTrue(furniture)
        self.assertTrue(all(not c['flight'] and c['stride'][1]>=.51 for c in furniture))
        for x,z in [(-5,-4),(5,4)]:
            self.assertEqual([y for c in doc['clicks'] for a,y,b in [c['place']]
                              if (a,b)==(x,z) and 0<y<6],list(range(1,6)))
        doc.update(recording={'run_id':'42'},daily=spec)
        edit=[dict(at=0,frames=375),dict(at=15,frames=400,first=1,label='Stone outline')]
        out=drafts(doc,edit,edit)
        self.assertEqual(out['status'],'draft')
        self.assertIn('00:15  Stone outline',out['youtube_tutorial']['description'])
        self.assertIn('31 seconds',out['youtube_short']['description'])
        self.assertIn('CC BY-SA',out['instagram_reel']['caption'])
