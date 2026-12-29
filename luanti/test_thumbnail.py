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

    def test_false_hero_and_cards_are_excluded(self):
        self.assertEqual(list(candidates([dict(hero=False,label='Preview',at=0,frames=25)])), [])

    def test_title_keeps_words_and_rejects_empty(self):
        from thumbnail import headline, typography
        self.assertEqual(headline({'title':'Red Lighthouse with Lantern Room'}), 'RED LIGHTHOUSE')
        self.assertEqual(headline({'title':'A very detailed mountain observatory'}), 'A VERY DETAILED MOUNTAIN')
        self.assertEqual(headline({'title':'Café Tower'}), 'CAFÉ TOWER')
        with self.assertRaises(ValueError): headline({'title':'!!!'})
        lines, font = typography('A VERY DETAILED MOUNTAIN', 465, 96, 2)
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
        self.assertTrue(all(d.textbbox((0,0), line, font=font)[2] <= 465 for line in lines))

    def test_three_options_winner_receipts_mobile_and_repeatability(self):
        import hashlib
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            movie = root/'test.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',
                            'testsrc2=size=1280x720:rate=25:duration=2',
                            '-c:v','libx264','-preset','ultrafast',str(movie)],check=True)
            edits = [dict(hero=True,label='Preview',at=0,frames=25),
                     dict(hero=True,label='Courtyard',at=1,frames=25)]
            doc = dict(title='Mountain Observatory',recording=dict(run_id='same-take'))
            report = generate(movie, doc, edits, root)
            self.assertEqual(len(report['variants']), 3)
            self.assertEqual(len({v['sha256'] for v in report['variants']}), 3)
            best = max(report['variants'], key=lambda v: v['score'])
            self.assertEqual(report['selected_file'], best['file'])
            self.assertEqual((root/'Thumbnail.jpg').read_bytes(), (root/best['file']).read_bytes())
            for i, variant in enumerate(report['variants'], 1):
                path = root/variant['file']
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),variant['sha256'])
                self.assertLess(path.stat().st_size,2000000)
                with Image.open(path) as im: self.assertEqual(im.size,(1280,720))
                with Image.open(root/f'Thumbnail-{i:02d}-mobile.jpg') as im:
                    self.assertEqual(im.size,(320,180))
                self.assertGreaterEqual(variant['phone_text_size'], 10)
            self.assertTrue((root/'Thumbnail-options.jpg').is_file())
            self.assertEqual(report,generate(movie,doc,edits,root))
            # Failed regeneration must not corrupt the last complete set.
            original = (root/'Thumbnail.json').read_bytes()
            with self.assertRaises(ValueError): generate(movie,doc,[],root)
            self.assertEqual(original,(root/'Thumbnail.json').read_bytes())

    def test_portrait_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            movie=root/'portrait.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',
                            'testsrc2=size=180x320:rate=25:duration=1',
                            '-c:v','libx264','-preset','ultrafast',str(movie)],check=True)
            with self.assertRaisesRegex(ValueError, '16:9'):
                generate(movie,{'title':'Tower'},[dict(hero=True,label='Preview',at=0,frames=25)],root)

    def test_measured_crop_contains_entire_subject(self):
        from PIL import Image
        from thumbnail import framed_image
        bounds=[410,170,840,610]
        _,crop=framed_image(Image.new('RGB',(1280,720)),bounds,(840,720))
        self.assertLessEqual(crop[0],bounds[0]);self.assertLessEqual(crop[1],bounds[1])
        self.assertGreaterEqual(crop[2],bounds[2]);self.assertGreaterEqual(crop[3],bounds[3])
        _,fallback=framed_image(Image.new('RGB',(1280,720)),None,(840,720))
        self.assertEqual(fallback,[0,0,1280,720])

    def test_projection_requires_known_static_camera(self):
        from thumbnail import subject_bounds
        doc={'clicks':[{'item':'stone','place':[0,0,0]}]}
        self.assertIsNone(subject_bounds(doc,{}))
        self.assertIsNone(subject_bounds(doc,{'eye':[0,3,10],'target':[0,0,0],'slide':[1,0,0]}))
        bbox=subject_bounds(doc,{'eye':[0,3,10],'target':[0,0,0]})
        self.assertTrue(0<bbox[0]<640<bbox[2]<1280)
        self.assertTrue(0<bbox[1]<360<bbox[3]<720)

    def test_brand_fonts_and_measured_mobile_layout(self):
        from PIL import Image
        from thumbnail import STYLES, compose, headline
        from handbook import font, gameplay
        title = headline(dict(title='Observatory & Conservatory with Glass Ribs',
                              daily={'composition':'archive+conservatory+observatory'}))
        self.assertEqual(title,'OBSERVATORY & CONSERVATORY')
        frame = Image.new('RGB',(1280,720),'#a0cce8')
        for style in STYLES:
            image, report = compose(frame,title,style,[210,90,1010,603])
            self.assertIn(report['typeface'],('Space Grotesk','Barlow Condensed'))
            self.assertEqual(' '.join(report['lines']).upper(),title)
            self.assertGreaterEqual(report['phone_text_size'],10)
            left,top,right,bottom = report['crop']
            self.assertTrue(left<=210 and top<=90 and right>=1010 and bottom>=603)
        self.assertEqual(font(23).getname()[0],'Space Grotesk')
        overlay=gameplay(None,3,36,'Roof','Step the roof in one block and join the two ridges.',[])
        self.assertEqual(overlay.size,(1280,720))
        self.assertEqual(overlay.getpixel((640,360))[3],0)
