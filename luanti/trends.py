"""Rank building themes from public Minecraft builder feeds. Never use media or send raw text to an LLM."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
import json, math, re

CHANNELS = (
    'UCyKUzAzeTuwxNrZ4AcugbMw', 'UCex12WK97jGWn3YS6pg8iJw', 'UCVdir2atJiIzWTBGTfp4b4g',
    'UCX_Kk_KdgWt_hXagbeHJPWQ', 'UCT0xloe4kxt269pR7XfpPKw', 'UCu0vDHhb-Z8CfC_bCkuTXEQ',
    'UCKtNUU-IsMgwU7QU2wOm8mA', 'UC8XAvvzpdg8LJnpqgQrvfxg', 'UC3-8qZ-rZvlSVWwkHoeelCA',
    'UC1ANc72wQdusmOHwOL1-93g',
)
THEMES = {
    'rocket':'rocket|launch pad|spaceship',
    'robot':'robot|mech|mecha',
    'radar':'radar|satellite|space station',
    'gantry':'crane|gantry|construction site',
    'observatory':'observatory|telescope|astronomy',
    'mushroom':'mushroom|fairy garden',
    'treehouse':'treehouse|tree house|jungle base',
    'arbor':'arbor|pergola|vine tunnel',
    'shrine':'shrine|sanctuary',
    'pyramid':'pyramid|desert temple',
    'obelisk':'obelisk|monument',
    'conservatory':'conservatory|botanical garden',
    'lodge':'lodge|log cabin',
    'archive':'archive|reading room',
    'hangar':'hangar|airfield',
    'depot':'depot|warehouse|train station',
    'castle':'castle|fortress|keep|battlements|medieval tower',
    'villa':'villa|modern house|modern base|mansion|modern home',
    'windmill':'windmill|mill|farmhouse|farm house|farms?',
    'lighthouse':'lighthouse|harbor|harbour|coastal|ocean|beach',
    'pagoda':'japanese|pagoda|shrine|temple|cherry blossom',
    'greenhouse':'greenhouse|garden|botanical|glass house',
    'library':'library|bookshelf|enchanting|enchantment',
    'chalet':'chalet|winter|snowy|mountain|cabin|lodge|spruce',
    'cottage':'cottage|starter house|starter base|survival house|cozy house|tiny house',
    'watchtower':'watchtower|watch tower|tower|outpost|medieval base',
    'workshop':'workshop|blacksmith|smithy|forge|storage house',
    'inn':'inn|tavern|hotel|medieval house|village',
}

def feed(cid):
    url='https://www.youtube.com/feeds/videos.xml?channel_id='+cid
    try:
        with urlopen(Request(url,headers={'User-Agent':'BlockSaaz/1.0 (+https://github.com/ysr-hameed/minecraft-build-studio)'}),timeout=9) as reply:
            raw=reply.read(800000)
        if b'<!DOCTYPE' in raw: return []
        rows=[]
        for entry in ET.fromstring(raw).findall('{*}entry'):
            stats=entry.find('.//{*}statistics')
            rows.append((entry.findtext('{*}title',''),entry.findtext('{*}published',''),
                         int(stats.get('views',0)) if stats is not None else 0))
        return rows
    except Exception as e:
        print('Feed unavailable',getattr(e,'code',type(e).__name__))
        return []

def rank(feeds,now):
    points={k:0 for k in THEMES}
    hits=recent=0
    for rows in feeds:
        channel=dict.fromkeys(points,0)
        for title,published,views in rows:
            try:age=(now-datetime.fromisoformat(published.replace('Z','+00:00'))).total_seconds()/86400
            except (TypeError,ValueError):continue
            if not 0<=age<=42: continue
            recent+=1
            matches=[k for k,words in THEMES.items() if re.search(r'\b('+words+r')\b',title,re.I)]
            if matches:
                hits+=1
                for k in matches:
                    channel[k]+=(1+math.log1p(max(0,views)/(age+1))/5)*.5**(age/10)/len(matches)
        for k,v in channel.items():points[k]+=min(v,5)
    return dict(feeds=sum(bool(rows) for rows in feeds),recent=recent,matched=hits,
                scores={k:round(v,4) for k,v in sorted(points.items(),key=lambda p:-p[1]) if v>0})

def research():
    with ThreadPoolExecutor(3) as pool:
        feeds=list(pool.map(feed,CHANNELS))
        missing=[i for i,rows in enumerate(feeds) if not rows]
        if missing:
            import time
            time.sleep(3)
            for i,rows in zip(missing,pool.map(feed,[CHANNELS[i] for i in missing])):
                feeds[i]=rows
        data=rank(feeds,datetime.now(timezone.utc))
    print('Public feed signals',json.dumps(data))
    return data

if __name__=='__main__':research()
