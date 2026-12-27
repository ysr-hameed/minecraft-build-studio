"""Publishing copy based on the measured build and the two finished edits."""
from collections import Counter
from media import attribution
import csv
import io
import re

HEADINGS=('YOUTUBE SHORTS','INSTAGRAM REELS','YOUTUBE TUTORIAL')


def stamp(t):
    m,s=divmod(int(t),60)
    return f'{m:02d}:{s:02d}'


def chapters(edit):
    marks=['00:00  Finished build and materials']
    seen=set()
    last=0
    end=sum(s['frames'] for s in edit)/25
    for s in edit:
        if 'first' not in s:continue
        t=int(s['at'])
        topic=s.get('topic') or s['label']
        if topic in seen or t-last<12 or end-t<10:continue
        marks.append(f'{stamp(t)}  {topic}')
        last=t
        seen.add(topic)
    return '\n'.join(marks)


def publishing(doc,wide,tall,materials):
    title=doc['title'].strip()
    clicks=doc['clicks']
    spans=[max(v)-min(v)+1 for v in zip(*(c['place'] for c in clicks))]
    size=f'{spans[0]} × {spans[2]}'
    counts=Counter()
    for row in csv.DictReader(io.StringIO(materials)):
        if row['Unit']!='dug':counts[row['Material']]+=int(row['Count'])
    if sum(counts.values())!=sum(c['item']!='dig' for c in clicks):
        raise ValueError('Material totals differ from the filmed build')
    parts=', '.join(f'{name} × {n}' for name,n in counts.most_common())
    main=counts.most_common(1)[0][0].lower()
    work=[s for s in tall if 'first' in s]
    subjects=[s for s in work if s.get('topic')]
    highlights=[s for s in subjects if re.search(
        r'aquarium|skylight|bridge|telescope|tower|lantern|dome|balcony|waterfall',s['topic'],re.I)]
    feature=next((s for s in highlights if not re.search(
        r'base|foundation|border|frame|support',s['topic'],re.I)),None)
    if feature is None:feature=(subjects or work)[len(subjects or work)//2]
    detail=feature.get('topic',feature['label']).lower()
    if not feature.get('topic'):
        detail={'shell':'wall frame','access':'stairs','upper':'upper floor',
                'dig':'excavation','exterior':'landscaping'}.get(detail,detail)
    tip=feature['guide']
    cover=next((s for s in tall if s.get('label')=='Courtyard'),tall[0])
    moment=stamp(cover['at']+cover['frames']/50)
    seconds=round(sum(s['frames'] for s in tall)/25)
    steps=len(doc['shots'])
    tag=''.join(t.capitalize() for t in re.findall(r'[A-Za-z0-9]+',title) if t.lower() not in ('the','a'))[:32] or 'VoxelBuild'
    credit=attribution(doc)
    depth=doc.get('excavation',{}).get('depth')
    total=sum(counts.values())
    concept=doc.get('architecture',{}).get('concept','').strip()
    hook=re.split(r'(?<=[.!?]) ',concept)[0] if concept else f'{total:,} placements on a {size} plot.'
    opening='Open inside the finished room, then show the excavation.' if tall[0]['label']=='Inside' else 'Show the finished build before the first placement.'
    if depth:
        hook=f'The floor sits {depth} blocks below ground. '+hook
    elif spans[1]>max(spans[0],spans[2]):
        hook=f'{spans[1]} blocks tall on a {size} plot. '+(hook if concept else f'{total:,} placements from base to top.')
    elif doc.get('water'):
        hook=f'The water covers {len(doc["water"])} cells. '+hook
    step_count=f"{steps} step" if steps==1 else f"{steps} steps"
    title1=f'{title} in {seconds} Seconds'
    if depth:title1=f'{title} | {depth} Blocks Underground'
    elif feature.get('topic'):title1=f'{title} | {detail.title()} in {seconds}s'
    if len(title1)>100:title1=f'{title[:70]} in {seconds} Seconds'
    longtitle=f'How to Build {title[:76]} in Luanti'
    info=doc['recording']
    return f"""{title}
Recording {info['run_id']} · {info['commit'][:12]}

YOUTUBE SHORTS

Recommended title
{title1}

More titles
Building {title} | Watch the {detail.title()} Take Shape
{title} | A {size} Luanti Build

Opening visual
{opening}

Caption
{title} · Watch for the {detail} at {stamp(feature['at'])}.

Description
{hook} Watch the {detail} at {stamp(feature['at'])} in this Luanti timelapse.
{credit}
#Shorts #Luanti #{tag}

Search phrases
{title} timelapse, Luanti builds, {detail} design, voxel architecture
Cover at {moment} · {title}
Pinned comment
Want to build it too? Follow the full guide in {step_count}. [Tutorial link]

INSTAGRAM REELS

Recommended caption
{title} · {size}
{hook}
{tip}
{credit}
#Luanti #VoxelArt #{tag}

More captions
One {size} plot, {step_count}. Which part of {title} would you try first?
Try this with {main}. {tip}
Keep the credits above if you use another caption.
Cover at {moment} · Center the build and keep “{title}” inside the middle square.
Alt text
A block builder assembles {title} in a sped-up sequence, including the {detail}. The final shot shows the completed build.
Pinned question
What would you add to the {size} layout?

YOUTUBE TUTORIAL

Recommended title
{longtitle}

More titles
{title} | {step_count.title()} and a Full Materials List
{title} Tutorial | {size} Block Layout

First ten seconds
Here’s {title}. We’ll start with the materials and work up to the {detail}.

Description
Build {title} on a {size} plot. The guide covers {step_count} and shows the materials as you go.
{hook}
{tip}

Materials
{parts}

Chapters
{chapters(wide)}

{attribution(doc,True)}
#Luanti #BuildingTutorial #{tag}

Search phrase
{title} Luanti tutorial
Tags
{title}, Luanti building, Minetest Game, {detail}, {main} build, voxel tutorial
Thumbnail ideas
Show the finished outline with “{size} Build”.
Show the {detail} with “{step_count.title()}”.
Troubleshooting
If the edges do not line up, check the first row against the plan before adding another layer.
Pinned comment
Which part of {title} would you like to see in more detail?
End screen
Link to the matching {seconds}-second Short.
"""
