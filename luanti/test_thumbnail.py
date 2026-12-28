import json
from pathlib import Path
import subprocess
import tempfile
from unittest import TestCase
from thumbnail import candidates, generate, quality

class ThumbnailTests(TestCase):
    def test_only_finished_uncovered_views(self):
        base=dict(hero=True,label='Courtyard',at=2,frames=50)
        rows=[base,dict(base,page=0),dict(base,plate=1),dict(base,label='Inside'),dict(at=0,label='Wall',frames=50)]
        self.assertEqual(len(list(candidates(rows))),2)
        self.assertIsNone(quality(bytes(160*90)))
        self.assertIsNone(quality(bytes([255])*(160*90)))

    def test_actual_ffmpeg_output_is_jpeg_and_matches_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            movie=root/'test.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=1280x720:rate=25:duration=1',
                            '-c:v','libx264','-preset','ultrafast',str(movie)],check=True)
            report=generate(movie,dict(title='Example Library',recording=dict(run_id='test')),
                            [dict(hero=True,label='Courtyard',at=0,frames=25)],root)
            result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',root/'Thumbnail.jpg']))['streams'][0]
            self.assertEqual((result['width'],result['height'],result['codec_name']),(1280,720,'mjpeg'))
            self.assertEqual(report['title'],'EXAMPLE LIBRARY')
            self.assertLess((root/'Thumbnail.jpg').stat().st_size,2000000)
            with self.assertRaises(ValueError):generate(movie,dict(title='Test'),[],root)
