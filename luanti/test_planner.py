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
                if name=='solstice':continue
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
        for c in doc['clicks']:
            x,y,z=c['stride']
            self.assertTrue(y<0 or (x,round(y-.51),z) in blocks)
            self.assertTrue(math.dist((x,y+1.48,z),c['place'])<5)
            self.assertFalse(c.get('flight'))
            self.assertFalse(any((x,round(y+.3)+h,z) in blocks for h in (0,1)))
            blocks.add(tuple(c['place']))
    def test_compact(self):
        raw=dict(title='Wall',steps=[['foundation','Add the base.',[['stone',0,0,0,5,1,3]]]])
        self.assertEqual(len(compile_plan(json.dumps(raw))['clicks']),15)
