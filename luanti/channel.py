"""References confirmed by BlockSaaz publication receipts, not placeholder URLs."""
import re

INSTAGRAM = 'https://www.instagram.com/blocksaaz/'
EMAIL = 'blocksaaz@gmail.com'
# Long video, Short, display title. Keep old pairs for questions on older uploads.
PAIRS = (
    ('u-djZf9of2w','MUhNvBzjhaA','Hidden Hillside Workshop'),
    ('aSzBljmvGYw','UiDDnPb-llc','Dragon Nether Portal'),
    ('V25EjW1LiRI','o7Y1H7MutiU','Pagoda'),
    ('cxSw-IWx10U','Wjtnrw70_E8','Lighthouse'),
    ('Q9FKRsnXBCE','9D6G-5zDFMo','Aurora Lantern'),
    ('Cm6vgTxHdlc','4nYG9iphXIU','Library'),
)
PARTNERS = {short:wide for wide,short,_ in PAIRS}


def description(text,video=''):
    """Append missing links without changing chapters, credits or an existing lead."""
    missing=[]
    if INSTAGRAM.rstrip('/') not in text:missing.append('Instagram  '+INSTAGRAM)
    if EMAIL not in text:missing.append('Business enquiries  '+EMAIL)
    if not missing and 'More builds from BlockSaaz' in text:return text
    excluded={video,PARTNERS.get(video)}
    others=[f'{label}  https://youtu.be/{wide}' for wide,_,label in PAIRS
            if wide not in excluded and wide not in text]
    if others and 'More builds from BlockSaaz' not in text:
        missing.append('\nMore builds from BlockSaaz\n'+'\n'.join(others[:2]))
    return text.rstrip()+'\n\n'+'\n'.join(missing) if missing else text


def first_comment(title,url):
    if not re.fullmatch(r'https://youtu\.be/[a-zA-Z0-9_-]{11}',url):
        raise ValueError('Expected the paired public tutorial')
    subject=title.split(' | ')[0]
    return f'Want to build this? Look for “{subject}” in the Videos tab on @blocksaaz. The full walkthrough includes block counts and layer maps.\n{url}'
