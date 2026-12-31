"""Exercise the release interface with no GitHub writes, secrets or uploads."""
import datetime as dt
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release
from release import delivery, novelty, media, rotation, audience


class DailyRelease(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, dict(PATH=os.environ['PATH'],GITHUB_RUN_ID='21', GITHUB_SHA='a'*40,
            GITHUB_EVENT_NAME='push', GITHUB_REPOSITORY=release.REPO, GITHUB_REF='refs/heads/main',
            GITHUB_OUTPUT=str(self.root/'output')), clear=True))
        self.enterContext(patch.object(release,'PAIR',self.root/'pair'))
        self.archive = dict(version=1, builds=[])
        self.enterContext(patch.object(novelty,'history',return_value=(self.archive,None)))
        self.day = release.today()

    def test_chapters_start_on_work_instead_of_recap(self):
        def cut(key,n,title,duration):
            return dict(key=key,n=n,title=title,frames=duration*25)
        cuts=[cut('inspect',0,'Preview',3),cut('work1',1,'Floor',11),
              cut('build1',1,'Floor',4),cut('work2',2,'Walls',12),
              cut('build2',2,'Walls',4),cut('work3',3,'Windows',7),
              cut('build3',3,'Windows',5),cut('finish',0,'Reveal',5)]
        self.assertEqual(audience.markers(cuts).splitlines(),[
            '00:00  Finished build / Floor','00:18  Walls','00:34  Windows'])

    def test_approved_first_then_rotate(self):
        scene = release.select(self.day,self.archive,False)
        self.assertEqual((scene.kind,len(scene.blocks)),('portal',11694))
        self.assertEqual(scene.composition,'beacon+crystal+portal')
        row = dict(rotation.signature(scene),run_id='12',date=str(self.day),status='planned')
        self.archive['builds'].append(row)
        with patch.object(release.trends,'research',return_value={'scores':{'portal':99,'rocket':9}}):
            next_scene=release.select(self.day+dt.timedelta(days=1),self.archive,True)
        self.assertEqual(next_scene.kind,'rocket')
        self.assertNotEqual(scene.composition,next_scene.composition)

    def test_files_only_and_binding(self):
        with patch.object(novelty,'reserve') as reserve:
            release.plan()
            with self.assertRaises(ValueError):
                release.reserve()
            reserve.assert_not_called()
        doc = release.validated(release.PAIR)
        self.assertEqual(doc['daily']['date'],str(self.day))
        self.assertIn('engine=mineclonia', (self.root/'output').read_text())
        for layout in release.LAYOUTS:
            p = release.read(release.PAIR/(layout+'.json'))
            self.assertEqual(p.pop('recording'), doc['recording'])
            self.assertEqual(delivery.fingerprint(p), doc['daily']['programs'][layout])
        os.environ['GITHUB_SHA']='b'*40
        with self.assertRaises(ValueError):
            release.validated(release.PAIR)

    def test_duplicate_date_skips_before_research(self):
        self.archive['builds'].append(dict(date=str(self.day)))
        os.environ.update(GITHUB_EVENT_NAME='schedule',DAILY_RESEARCH='on')
        with patch.object(release.trends,'research') as research,patch.object(release.daily,'skip') as skip:
            release.plan()
            skip.assert_called_once()
            research.assert_not_called()
        self.assertFalse(release.PAIR.exists())

    def test_daily_reservation_matches_both_layouts(self):
        os.environ.update(GITHUB_EVENT_NAME='schedule',HISTORY_TOKEN='mock')
        with patch.object(novelty,'reserve') as reserve:
            release.plan()
            reserve.assert_not_called()
            release.reserve()
            reserve.assert_called_once_with(release.validated(release.PAIR),'mock')
        doc = release.validated(release.PAIR)
        p = release.read(release.PAIR/'portrait.json')
        for change in ('portrait','blocks'):
            with self.subTest(change=change):
                take = dict(p, portrait=False) if change=='portrait' else dict(p, shots=[])
                with patch.object(release,'inspect',return_value=(take,None,None)):
                    with self.assertRaisesRegex(ValueError,'camera program'):
                        release.verify_take(self.root,'portrait',doc)

    def test_readiness_is_read_only(self):
        with patch.object(novelty,'reserve') as reserve,patch.object(release.trends,'research') as research:
            release.check()
            research.assert_not_called()
            reserve.assert_not_called()
        self.assertFalse(release.PAIR.exists())

    def test_media_and_timed_steps(self):
        doc = dict(media=dict(game='mineclonia',track=dict(credit=media.SCORE_CREDIT)))
        self.assertIn('mineclonia-mirror',media.attribution(doc))
        self.assertNotIn('Minetest Game',media.attribution(doc))
        steps = [dict(title='',note='',frames=25),dict(title='Jaw',note='Tip',frames=99)]
        self.assertIn('00:00:01,000 --> 00:00:04,960\nJaw\nTip',release.subtitles(steps))
        self.assertEqual(set(audience.SUBJECTS),set(release.daily.CATEGORY))


if __name__=='__main__':
    unittest.main()
