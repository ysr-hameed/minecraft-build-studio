"""Offline checks for the publishing safeguards."""
import json
from pathlib import Path
import tempfile
import unittest
import subprocess
from unittest.mock import patch

import media
import narration
import originality
import route


class Safeguards(unittest.TestCase):
    def test_reordered_recolored_and_mirrored(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            plan={'steps':[['foundation','Floor',[['stone',0,0,0,4,1,4],['air',0,0,0,1,1,1]]]]}
            (root/'old.json').write_text(json.dumps(plan))
            moved={'clicks':[dict(place=[5+x,0,7+z],item='oak_planks')
                     for x in reversed(range(4)) for z in range(4) if (x,z)!=(3,0)]}
            with self.assertRaisesRegex(ValueError,'matches old.json'):
                originality.compare(moved,root)
            self.assertTrue(originality.compare(moved,root,retake=True)['similar'])
            moved['clicks'].pop()
            self.assertTrue(originality.compare(moved,root)['similar'])
            self.assertEqual(originality.compare(moved,root,skip='old.json')['compared'],0)

    def test_same_named_request(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'plans').mkdir()
            doc={'steps':[['foundation','Floor',[['stone',0,0,0,4,1,4]]]]}
            with patch('originality.ROOT',root),patch('originality.subprocess.check_output',return_value='123\n'),patch('originality.subprocess.run') as history:
                history.side_effect=[subprocess.CompletedProcess([],0,'plan:existing\nTake 1'),
                                     subprocess.CompletedProcess([],0,json.dumps(doc))]
                with self.assertRaisesRegex(ValueError,'repeats'):
                    originality.check_submission(doc,'plan:existing',False)
                self.assertTrue(originality.check_submission(doc,'plan:existing',True)['retake'])

    def test_declared_rights_and_changed_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'audio').mkdir()
            song=root/'audio/example.ogg'
            song.write_bytes(b'test')
            def options(*lines):
                return media.settings(['test',*lines],23,{},root)
            catalog=root/'rights.json'
            catalog.write_text('{"tracks":[]}')
            self.assertIsNone(options()['track'])
            with self.assertRaisesRegex(ValueError,'No reviewed'):options('music=approved')
            with self.assertRaisesRegex(ValueError,'rights review'):options('skin=custom')
            entry=dict(file=song.name,commercial=True,redistribution=True,ai=True,
                       sha256=media.checksum(song),credit='Example credit',evidence='Record 12')
            catalog.write_text(json.dumps(dict(tracks=[entry])))
            self.assertEqual(options('voice=slt')['voice'],'slt')
            self.assertIn('Example credit',media.attribution({'media':options()}))
            self.assertIsNone(options('music=off')['track'])
            song.write_bytes(b'different')
            with self.assertRaisesRegex(ValueError,'changed asset'):options()

    def test_timed_lessons(self):
        edit=[dict(at=0,frames=100),dict(at=4,frames=125,first=1,last=1,
              chapter=1,guide='Leave two blocks open.'),dict(at=9,frames=125,first=2,last=2,
              chapter=1,guide='Leave two blocks open.')]
        captions=narration.subtitles({},edit)
        self.assertEqual(captions.count('Leave two blocks open.'),1)
        self.assertIn('00:00:04,000 -->',captions)

    def test_underground_short_opens_inside(self):
        work=dict(label='Dig',chapter=1,first=1,last=1,guide='Dig.',eye=[1],target=[0])
        shots=[work]+[dict(label=k,hero=True,hold=2) for k in ('Courtyard','Inside','Lanterns','Preview')]
        for s in shots:s.update(src_start=0,src_end=2)
        self.assertEqual(route.edit(shots,True)[0]['label'],'Inside')
        self.assertEqual(route.edit(shots,False)[0]['label'],'Preview')
