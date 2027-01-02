"""Render a review of completed landmark scenes only. No release credentials or history writes."""
import json
from pathlib import Path
import sys
import rotation
from landmarks import BRIEFS, landmark
from courses import construction_review
from sequence import continuous
from editorial import inspect
from covers import render


def prepare():
    scenes=[]
    for kind in BRIEFS:
        scene=landmark(kind,2027)
        construction_review(scene)
        p=rotation.program(scene)
        continuous(p)
        scenes.append(p)
    Path('pair').mkdir(exist_ok=True)
    Path('pair/landscape.json').write_text(json.dumps(dict(portrait=False,gallery=scenes)))


def review():
    root=Path('out')
    p,ranges,_=inspect(root)
    for scene in p['gallery']:
        key='demo_'+scene['kind']
        report=render(scene,{'inspect':ranges[key]},root/'raw.mkv',Path('review')/scene['kind'])
        print(report['title'],report['selected_file'])


if __name__=='__main__':
    {'plan':prepare,'review':review}[sys.argv[1]]()
