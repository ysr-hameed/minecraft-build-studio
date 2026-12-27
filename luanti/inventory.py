"""Item art from the captured Juniper pack and the pinned Minetest Game."""
import base64
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import re

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent
MODS = ROOT / '.runtime/games/minetest_game/mods'
PACK = ROOT / 'juniper/textures'
WATER = 'default:water_source'
SHELF = 'default:bookshelf'
NEAREST = Image.Resampling.NEAREST


def overrides():
    # Read the single-tile overrides directly, including tinted wool and glass.
    lua = (ROOT / 'juniper/init.lua').read_text()
    result = {}
    for table, body in re.findall(r'for id,t in pairs\(\{([^}]+)\}\) do\s*(.*?)end', lua, re.S):
        mod = 'wool' if 'wool:' in body else 'default'
        for node, tile in re.findall(r"(\w+)='(\w+)'", table):
            result[mod + ':' + node] = tile
    return result


TILES = overrides()
GROVE = {SHELF:'shelf', **{'wool:'+key:key for key in ('blue','white','black','orange','yellow','green')}}


def capture_tiles():
    # The parallel editor runs in a clean container without Node. Keep the
    # exact art from capture in each take so a later pack switch can't alter it.
    selected = set(TILES.values()) | {'scout'}
    if (PACK/'jun_shelf.png').is_file():selected.update(GROVE.values())
    return {k: base64.b64encode((PACK / f'jun_{k}.png').read_bytes()).decode('ascii')
            for k in sorted(selected)}


class Inventory:
    def __init__(self, doc):
        self.files = doc.get('guide_tiles', {})

    def art(self, key):
        src = BytesIO(base64.b64decode(self.files[key], validate=True)) if self.files else PACK / f'jun_{key}.png'
        with Image.open(src) as im:
            return im.convert('RGBA')

    @lru_cache(maxsize=96)
    def face(self, node):
        if node in GROVE and ('shelf' in self.files if self.files else (PACK/'jun_shelf.png').is_file()):
            return self.art(GROVE[node])
        if node in TILES:
            return self.art(TILES[node])
        mod, key = node.split(':')
        if node == WATER:
            key = 'water'
        with Image.open(MODS / mod / 'textures' / f'{mod}_{key}.png') as im:
            return im.convert('RGBA')

    @lru_cache(maxsize=128)
    def icon(self, node, size):
        if node == WATER:
            with Image.open(MODS / 'bucket/textures/bucket_water.png') as im:
                return im.convert('RGBA').resize((size, size), NEAREST)
        # Three parallelograms in a 32 x 32 sprite. Keep the texels sharp
        # and light each side separately to make dark materials legible.
        side = self.face(node)
        top = self.face('default:wood') if node == SHELF else side
        sprite = Image.new('RGBA', (64, 64))
        for tile, light, matrix in (
                (top, 1.18, (.25,.5,-8, -.25,.5,8)),
                (side, 1, (.5,0,0, -.25,.5,-8)),
                (top, .72, (.5,0,-16, .25,.5,-24))):
            face = ImageEnhance.Brightness(tile).enhance(light)
            # The projection was authored in 16px tile coordinates.
            matrix = tuple(v * face.width / 16 for v in matrix)
            sprite.alpha_composite(face.transform(sprite.size, Image.Transform.AFFINE, matrix, NEAREST))
        return sprite.resize((size, size), NEAREST)

    def head(self):
        atlas = self.art('scout')
        face = atlas.crop((8, 8, 16, 16))
        face.alpha_composite(atlas.crop((40, 8, 48, 16)))
        return face.resize((48, 48), NEAREST)
