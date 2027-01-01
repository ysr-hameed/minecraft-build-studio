"""Write drafts from verified movie timings. No upload or social access."""
import json
import re
import sys
from pathlib import Path

from daily import ask
from channel import description
from media import attribution
from publishing import SUFFIX, builder_tip, builder_title, chapters


def drafts(doc,wide,tall):
    title=doc['title']
    day=doc.get('daily',{})
    topic=day.get('kind',title).lower()
    if topic == 'gantry':topic='crane'
    feature=day.get('feature')
    count=sum(c['item']!='dig' for c in doc['clicks'])
    steps=len(doc['shots'])
    seconds=round(sum(x['frames'] for x in tall)/25)
    tag=''.join(re.findall('[A-Za-z0-9]+',topic.title()))[:35]
    detail=f'Watch the {topic} rise from the first floorboards to the {feature}.' if feature else f'Watch {title} take shape.'
    if day.get('composition'):
        detail=f"Watch {title.split(' with ')[0]} take shape, one block at a time."
    choices=dict(short=f'{title} in Luanti ({seconds}s)',
                 tutorial=f'How to Build {title} in Luanti',
                 hook=detail,
                 reel='Which part would you build first?',
                 lesson='Start with the floor. Follow each step with the block names and counts on screen.')
    tip=builder_tip(doc)
    title_limit=100-len(SUFFIX) if tip else 90
    def validate(data):
        if set(data)!=set(choices):
            raise ValueError('Missing caption')
        for field,text in data.items():
            limit=title_limit if field in ('short','tutorial') else 170
            if (not isinstance(text,str) or not 10<=len(text.strip())<=limit
                or not text.isprintable() or re.search(
                r'[0-9#@<>/{}]|\w\.\w|https?|minecraft|survival|official|viral|real time|no ai|subscribe',text,re.I)):
                raise ValueError('Invalid draft')
            if limit==title_limit and (topic not in text.lower() or 'luanti' not in text.lower()):
                raise ValueError('Missing subject')
        if len(set(data.values()))!=len(data):
            raise ValueError('Duplicate copy')
        return data
    if day:
        prompt=(f'Write YouTube and Instagram drafts for {title}, a scripted Luanti build. '
                'Use clear English. Put the building type and a visible feature early in both titles. '
                'Use how to build in the tutorial and timelapse for the Short. Return JSON strings short and tutorial (different titles, '
                f'each naming Luanti and {topic}, {title_limit} characters max), hook (one sentence for the timelapse), '
                'lesson (teach one real step), reel (a short question about a design choice). '
                'Each sentence at most 170 characters. No numbers, hashtags, links, ranking claims, '
                'other games or invented features. Use these steps as facts only. '+
                json.dumps([s['guide'] for s in doc['shots']],ensure_ascii=False))
        copy,source=ask(prompt,validate,choices)
    else:
        copy,source=choices,'local'
    common=['Luanti',topic+' build','Minetest Game']
    if feature:common.extend([feature,topic+' tutorial'])
    if day.get('composition'):common.extend(day['composition'].split('+'))
    elif feature:common.append('two storey '+topic)
    hashtag=''
    if tip:
        copy=dict(copy,short=builder_title(copy['short'],doc,True),
                  tutorial=builder_title(copy['tutorial'],doc,False))
        common.append('Minecraft build ideas')
        if day.get('kind'):common.append(f'Minecraft {topic} ideas')
        hashtag=' #MinecraftBuildIdeas'
        tip+='\n\n'
    stats=f'{count:,} placements in {steps} steps.'
    if day.get('composition'):
        x,_,z=zip(*(c['place'] for c in doc['clicks']))
        stats+=f' Site {max(x)-min(x)+1} × {max(z)-min(z)+1}.'
    elif day.get('shape'):
        r,t,*_=day['shape']
        stats+=f' Main floor {2*r+1} × {2*t+1}.'
    feature_tag=''.join(re.findall('[a-zA-Z]+',(feature or 'Block Build').title()))
    reel_tags=' '.join(dict.fromkeys(f'#Luanti #{tag} #{feature_tag} #BlockBuild{hashtag}'.split()))
    result=dict(status='draft',run_id=doc['recording']['run_id'],source=source,
        youtube_short=dict(file='Short.mp4',title=copy['short'][:100],tags=common+['block timelapse'],
            description=f"{copy['hook']} {seconds} seconds · {count:,} placements.\n\n{tip}"+
                        f'#Shorts #Luanti #{tag} #{feature_tag}{hashtag}\n\nCredits\n'+attribution(doc)),
        instagram_reel=dict(file='Short.mp4',
            caption=f"{copy['reel']}\n{title} · {count:,} placements.\n\n{tip}{reel_tags}\n\nCredits\n"+
                    attribution(doc)),
        youtube_tutorial=dict(file='Tutorial.mp4',title=copy['tutorial'][:100],
            tags=common+['Luanti building tutorial',topic+' step by step'],
            description=f"{copy['lesson']} {stats}\n\n{tip}"+chapters(wide)+'\n\n'+attribution(doc,True)))

    for kind in ('youtube_short','instagram_reel','youtube_tutorial'):
        field='caption' if kind=='instagram_reel' else 'description'
        result[kind][field]=description(result[kind][field])
    return result


def save(root):
    def load(name):return json.loads((root/name).read_text())
    result=drafts(load('Plan.json'),load('World/edit.json'),load('Portrait/edit.json'))
    (root/'Social.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print('Prepared three drafts for recording',result['run_id'])


if __name__=='__main__':
    save(Path(sys.argv[1]))
