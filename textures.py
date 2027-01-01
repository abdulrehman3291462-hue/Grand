import os, random
from PIL import Image, ImageDraw
from ursina import Texture
from save_system import DIR
import asset_paths
from panda3d.core import SamplerState

def _sharp(path):
    """Loads with mipmaps so large maps do not shimmer."""
    t = Texture(Image.open(path).convert("RGBA"))
    t._texture.setMinfilter(SamplerState.FT_linear_mipmap_linear)
    t._texture.setAnisotropicDegree(4)
    return t
CACHE = os.path.join(DIR, "cache_textures_flat")
BASE = {"asphalt":(105,108,116), "paving":(196,192,186), "sand":(236,214,164), "stucco":(240,235,240), "leaves":(40,150,75),
        "brick":(205,130,105), "fabric":(235,235,235), "hair":(235,235,235), "skin":(235,230,225), "watch":(235,235,235)}
_cache = {}

def tex(name):
    if name in _cache: return _cache[name]
    folder = "assets/textures/"
    for override in (asset_paths.texture(name), folder+name+".png", folder+name+".jpg"):
        if os.path.isfile(override):
            try:
                _cache[name] = _sharp(override)
                return _cache[name]
            except Exception as error: print("bad texture", override, error)
    path = os.path.join(CACHE, name+".png")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        rng = random.Random(name)
        im = Image.new("RGB", (512,512), BASE[name]); d = ImageDraw.Draw(im)
        shade = lambda v: tuple(max(0,min(255,c+v)) for c in BASE[name])
        for _ in range(60 if name in ("asphalt","sand","leaves") else 0):
            x,y = rng.randrange(480), rng.randrange(480)
            d.ellipse((x,y,x+30,y+18), fill=shade(rng.randint(-5,5)))
        if name == "paving":
            for y in range(0,512,128):
                for x in range(0,512,128): d.rectangle((x+3,y+3,x+125,y+125), fill=shade(rng.randint(-6,6)+8))
        if name == "brick":
            for y in range(0,512,64): d.line((0,y,512,y), fill=shade(25), width=4)
        if name == "stucco":
            for y in range(30,480,128):
                d.rectangle((0,y+92,512,y+104), fill=(255,255,255))          # balcony slab
                for x in range(24,480,128):
                    d.rectangle((x,y,x+80,y+78), fill=(70,120,165))
                    d.line((x+40,y,x+40,y+78), fill=(215,235,245), width=5)
        im.save(path)
    _cache[name] = Texture(Image.open(path).convert("RGBA"))
    return _cache[name]

def pbr_maps():
    """{albedo texture id: (normal, roughness)} for sets that are complete."""
    found = {}
    for name in asset_paths.PBR_SETS:
        paths = [asset_paths.texture(name,k) for k in ("normal","roughness")]
        if name in _cache and all(map(os.path.isfile,paths)):
            try: found[id(_cache[name])] = tuple(_sharp(p) for p in paths)
            except Exception as error: print("bad PBR map", name, error)
    return found
