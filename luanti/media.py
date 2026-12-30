"""Declared, reviewed assets for the two edits. No network downloads."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
PIN=json.loads((ROOT/'packages.json').read_text())['mtg-pin.zip']['source'].split('/')[-1]
SOURCE='https://github.com/luanti-org/minetest_game/tree/'+PIN
LICENSE='https://creativecommons.org/licenses/by-sa/3.0/'
CREDIT=('Scripted Luanti gameplay · AI-assisted build and edit\n'
        'Game art and sounds adapted by Juniper from Minetest Game\n'
        '© Perttu Ahola, MirceaKitsune, Jordach and contributors · CC BY-SA 3.0 unless noted\n'
        +LICENSE+'\n'+SOURCE)


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def approved(file,entry):
    if (file.is_symlink() or not file.is_file() or not isinstance(entry,dict) or
            entry.get('commercial') is not True or entry.get('redistribution') is not True or
            not all(isinstance(entry.get(k),str) and entry[k].strip()
                    and entry[k].isprintable() for k in ('credit','evidence')) or
            entry.get('sha256')!=checksum(file)):
        raise ValueError('Missing rights review or changed asset for '+file.name)
    return entry


def settings(lines,run,env,root=ROOT):
    def option(key,default):
        return env.get('JUNIPER_'+key.upper()) or next(
            (s.split('=',1)[1].strip() for s in lines[1:] if s.startswith(key+'=')),default)
    voice=option('voice','off')
    music=option('music','auto')
    skin=env.get('JUNIPER_BUILDER') or next((s[5:].strip() for s in lines[1:] if s.startswith('skin=')),'ember')
    if skin not in ('ember','glacier','original','custom'):
        raise ValueError('Unknown builder outfit')
    if voice not in ('off','slt') or music not in ('auto','off','approved'):
        raise ValueError('Use voice=slt or off and music=auto, approved or off')
    rights=json.loads((root/'rights.json').read_text())
    data=dict(voice=voice,skin=skin,track=None)
    tracks=rights['tracks']
    if not isinstance(tracks,list):raise ValueError('Expected a list of reviewed tracks')
    if music=='approved' and not tracks:raise ValueError('No reviewed music is available')
    if tracks and music!='off':
        entry=tracks[int(run)%len(tracks)]
        name=entry['file']
        if not re.fullmatch(r'[a-zA-Z0-9_-]+\.ogg',name) or type(entry.get('ai')) is not bool:
            raise ValueError('Expected a local Ogg file and AI music declaration')
        data['track']=approved(root/'audio'/name,entry)
    if skin=='custom':
        data['custom']=approved(root/'skins/custom.png',rights.get('skin'))
    for key in ('track','custom'):
        if data.get(key):
            if len(data[key]['credit'])>350:raise ValueError('Shorten the public credit to 350 characters')
    return data


SCORE_CREDIT = 'Original music · BlockSaaz, generated in Juniper'
MINECLONIA_CREDIT = ('Mineclonia source and credits · https://github.com/mineclonia-mirror/mineclonia/tree/'
                     '83ca01d3558818ee2704928ede362327c72506c0')


def attribution(doc,tutorial=False):
    data=doc.get('media',{})
    lines=[MINECLONIA_CREDIT if data.get('game')=='mineclonia' else CREDIT]
    for key in ('track','custom'):
        if data.get(key):lines.append(data[key]['credit'])
    if tutorial and data.get('voice')=='slt':
        lines.append('Synthetic English narration with CMU Flite (SLT).')
    return '\n'.join(lines)
