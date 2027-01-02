"""Collect rising themes and co-occurrences, never publish text taken from a feed."""
from collections import Counter
from datetime import datetime
import itertools
import math
import re

# Match parts and techniques independently. A signal needn't be one of the
# original subjects, nor does every final title have to occur in a feed.
CUES={
 'modern':'modern|contemporary|minimalist', 'pool':'pool|infinity pool',
 'villa':'villa|mansion|luxury home', 'farm':'mill|barn|farmhouse|wheat farm',
 'house':'house|house tutorial|starter home|cabin|chalet|survival base|cozy home|starter base',
 'smithy':'smithy|blacksmith|forge|smelter',
 'underground':'underground|burrow|hillside|hobbit|hidden base|mountain base',
 'bridge':'bridge|crossing', 'viaduct':'viaduct|railway|railroad',
 'suspension':'suspension|rope bridge', 'aqueduct':'aqueduct|canal',
 'tower':'tower|skyscraper|spire', 'pagoda':'pagoda|japanese|japan',
 'ship':'ship|pirate|galleon|boat', 'airship':'airship|blimp|steampunk|zeppelin',
 'reef':'reef|offshore|oil rig', 'island':'floating|skyblock|island',
 'lighthouse':'lighthouse|coast', 'castle':'castle|keep|medieval',
 'gatehouse':'fortress|bastion|gatehouse|city gate', 'tree':'tree|canopy|forest',
 'temple':'temple|ruins|ancient', 'pavilion':'pavilion|gazebo|kiosk',
 'lotus':'lotus|lily', 'hourglass':'hourglass|time', 'dome':'dome|biosphere|greenhouse',
 'mushroom':'mushroom|fungus', 'moon':'moon|lunar|crescent|eclipse',
 'star':'star|stellar|christmas', 'clock':'clock|clockwork|time',
 'wheel':'wheel|ferris|carnival', 'compass':'compass|navigation',
 'windmill':'windmill|wind turbine', 'flower':'flower|bloom|blossom|garden',
 'crystal':'crystal|geode|amethyst', 'flame':'flame|fire|lava|blaze|volcano',
 'sail':'sail|sailing', 'spire':'spire|wizard|magic', 'lantern':'lantern|lamp|light',
 'orb':'orb|sphere|pearl', 'balloon':'balloon', 'bell':'bell|bell tower',
 'pine':'pine|spruce|christmas tree', 'bonsai':'bonsai|sakura|cherry',
 'helix':'helix|dna|spiral|twist', 'ring':'ring|halo|orbit',
 'sword':'sword|blade', 'heart':'heart|valentine', 'coral':'coral|underwater',
 'wings':'wing|wings|angel|dragon|butterfly', 'copper':'copper|steampunk',
 'ocean':'ocean|sea|prismarine|aquatic|underwater', 'cherry':'cherry|sakura|pink',
 'nether':'nether|blackstone|lava', 'ice':'ice|winter|snow|frost',
 'amethyst':'amethyst|purple|end|ender', 'desert':'desert|sandstone|egypt',
 'forest':'forest|moss|oak|wood|jungle', 'chain':'chain', 'vine':'vine|overgrown',
 'cable':'cable','arc':'arch|arched','buttress':'buttress|gothic','ribbon':'ribbon',
 'fan':'fan|feather','fork':'fork|branch','cascade':'cascade|waterfall',
 'grove':'grove|orchard','crown':'crown|royal','crescent':'crescent|moon',
 'spiral':'spiral|helix','arch':'arched|arch','truss':'truss|railway','sling':'sling|cable',
}
PATTERNS={k:re.compile(r'\b(?:'+v+r')(?:s|es)?\b',re.I) for k,v in CUES.items()}


def momentum(feeds,now):
    fresh,older,reach=Counter(),Counter(),Counter()
    # Score the last seven days against a weekly baseline. Multiple copies of
    # the same title on one feed do not inflate its evidence.
    for rows in feeds:
        seen=set()
        weeks=[Counter(),Counter()]
        for text,stamp,views in rows:
            try:
                days=(now-datetime.fromisoformat(stamp.replace('Z','+00:00'))).total_seconds()/86400
            except (TypeError,ValueError,AttributeError):
                continue
            if not 0<=days<35 or not isinstance(text,str):
                continue
            text=' '.join(text[:240].casefold().split())
            if text in seen:continue
            seen.add(text)
            cues=sorted(k for k,pattern in PATTERNS.items() if pattern.search(text))
            if not cues or len(cues)>8:continue
            weight=(1+min(3,math.log1p(max(0,views)/(days+1))/5))/math.sqrt(len(cues))
            keys=cues+['+'.join(pair) for pair in itertools.combinations(cues,2)]
            for k in keys:weeks[int(days>=7)][k]+=weight
        for totals,week in zip((fresh,older),weeks):
            for k,w in week.items():totals[k]+=min(w,5)
        reach.update(weeks[0].keys())
    return {k:round(fresh[k]*(1+.3*min(reach[k]-1,4))*(1+fresh[k]/(fresh[k]+older[k]/4)),3)
            for k in sorted(fresh)}


def emerging(feeds,now):
    """Only recurring concrete words across independent sources. No copied titles."""
    from .concepts import WORDS
    support=Counter()
    for rows in feeds:
        here=set()
        for title,stamp,_ in rows:
            try:days=(now-datetime.fromisoformat(stamp.replace('Z','+00:00'))).total_seconds()/86400
            except (TypeError,ValueError,AttributeError):continue
            if 0<=days<14 and isinstance(title,str):
                here.update(set(re.findall(r'[a-z]{3,15}',title[:240].lower())) & WORDS)
        support.update(here)
    return {k:n for k,n in sorted(support.items(),key=lambda x:(-x[1],x[0])) if n>=2 and k not in CUES}
