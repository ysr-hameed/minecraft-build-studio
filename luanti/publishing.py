"""Publishing copy based on the measured build and the two finished edits."""
from collections import Counter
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
    tip=feature['guide']
    cover=next((s for s in tall if s.get('label')=='Courtyard'),tall[0])
    moment=stamp(cover['at']+cover['frames']/50)
    seconds=round(sum(s['frames'] for s in tall)/25)
    steps=len(doc['shots'])
    tag=''.join(t.capitalize() for t in re.findall(r'[A-Za-z0-9]+',title) if t.lower() not in ('the','a'))[:32] or 'VoxelBuild'
    credit='Scripted Luanti gameplay in Minetest Game. Time compressed. AI-assisted production.'
    step_count=f"{steps} step" if steps==1 else f"{steps} steps"
    title1=f'{title} in {seconds} Seconds'
    longtitle=f'How to Build {title} in Luanti'
    info=doc['recording']
    return f"""{title}
Recording {info['run_id']} · {info['commit'][:12]}

YOUTUBE SHORTS

Recommended title
{title1}
The title names the build and gives the exact viewing time.

More titles
Building {title} | Watch the {detail.title()} Take Shape
{title} | A {size} Luanti Build

Opening visual
Start on the finished build. Cut back to the first block.

Caption
Can you spot the {detail} before the build starts?

Description
Watch {title} take shape on a {size} plot. Look for the {detail} at {stamp(feature['at'])}.
{credit}
#Shorts #Luanti #{tag}

Search phrases
{title} timelapse, Luanti builds, {detail} design, voxel architecture
Cover at {moment} · {title}
Pinned comment
Want to build it too? Follow the full guide in {step_count}. [Tutorial link]

INSTAGRAM REELS

Recommended caption
My favorite part of {title} is the {detail}. Would you keep it or change it?
The detail gives viewers a specific design choice to discuss.

More captions
One {size} plot, {step_count}. Which part of {title} would you try first?
Save this idea for your next {main} build. {tip}

{credit}
#Luanti #VoxelArt #{tag}
Cover at {moment} · Center the build and keep “{title}” inside the middle square.
Alt text
A block builder assembles {title} in a sped-up sequence, including the {detail}. The finished build appears again at the end.
Pinned question
What would you add to the {size} layout?

YOUTUBE TUTORIAL

Recommended title
{longtitle}
The title matches a how-to search and identifies the game.

More titles
{title} | {step_count.title()} and a Full Materials List
{title} Tutorial | {size} Block Layout

First ten seconds
Here’s {title}. We’ll start with the materials and work up to the {detail}.

Description
Build {title} on a {size} plot. The guide covers {step_count} and shows the materials as you go.
For the {detail}, follow this step. {tip}

Materials
{parts}

Chapters
{chapters(wide)}

{credit}
Game assets by Minetest Game contributors. Music made with OpenAI Sound. Full credits in the Studio archive.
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
