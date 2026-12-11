"""Load painted PNG artwork. No procedural artwork or image-generation fallback."""
from pathlib import Path
import pygame as pg

INK=(27,24,44); WHITE=(255,248,226); GOLD=(255,205,63)
_cells={}
_skins={}
_tiles={}
_background=None
_arena=None
_festival=None

def load(root):
    global _background, _arena, _festival
    root=Path(root)/'assets'/'painted'
    atlas=pg.image.load(str(root/'tropical-atlas.png')).convert_alpha()
    _cells.clear()
    for row in range(4):
        for col in range(8):
            x=round(col*atlas.get_width()/8); y=round(row*atlas.get_height()/4)
            right=round((col+1)*atlas.get_width()/8); bottom=round((row+1)*atlas.get_height()/4)
            cell=atlas.subsurface((x,y,right-x,bottom-y)).copy()
            bounds=cell.get_bounding_rect(min_alpha=24)
            _cells[row,col]=cell.subsurface(bounds).copy() if bounds.width else cell
    _background=pg.image.load(str(root/'tropical-beach.png')).convert()
    _arena=pg.image.load(str(root/'tropical-arena.png')).convert()
    _festival=pg.image.load(str(root/'festival-luau.png')).convert()
    tiles=pg.image.load(str(root/'map-tiles.png')).convert()
    for row in range(2):
        for col in range(3):
            x=round(col*tiles.get_width()/3);y=round(row*tiles.get_height()/2)
            r=round((col+1)*tiles.get_width()/3);b=round((row+1)*tiles.get_height()/2)
            _tiles[col,bool(row)]=tiles.subsurface((x,y,r-x,b-y)).copy()
    skins=pg.image.load(str(root/'skins-reference.png')).convert_alpha()
    for row in range(3):
        for col in range(4):
            x=round(col*skins.get_width()/4);y=round(row*skins.get_height()/3)
            r=round((col+1)*skins.get_width()/4);b=round((row+1)*skins.get_height()/3)
            cell=skins.subsurface((x,y,r-x,b-y)).copy()
            _skins[row,col]=cell.subsurface(cell.get_bounding_rect(min_alpha=32)).copy()

def image(row,col,size):
    return pg.transform.smoothscale(_cells[row,col],size)

def background(size,night=False,arena=False):
    result=pg.transform.smoothscale(_festival if night and arena else _arena if arena else _background,size)
    if night and not arena:
        tint=pg.Surface(size,pg.SRCALPHA);tint.fill((20,15,75,115));result.blit(tint,(0,0))
    return result

def character(skin=0,direction=1,frame=0,action='walk',bot=False,size=1):
    row=1 if bot or skin==2 else 0
    col=(4 if bot or skin==1 else 0)+{1:0,0:1,2:2,3:3}[direction]
    s=pg.Surface((int(32*size),int(40*size)),pg.SRCALPHA)
    bob=size if action=='walk' and frame%2 else 0
    source=_cells[row,col] if bot else _skins[skin,{1:0,0:1,2:2,3:3}[direction]]
    sprite=pg.transform.smoothscale(source,(int((31 if bot else 30)*size),int((26 if bot else 38)*size)))
    s.blit(sprite,(int(size),int((12 if bot else 2)*size-bob)))
    if action=='defeat':
        out=pg.Surface(s.get_size(),pg.SRCALPHA)
        out.blit(pg.transform.scale(s,(int(32*size),int(20*size))),(0,int(20*size)));return out
    return s

def tile(kind,night=False):
    return pg.transform.smoothscale(_tiles[kind,bool(night)],(48,48))

def coconut(t=0):return image(2,3,(32,32))
def explosion():return image(2,4,(48,48))
def icon(k):
    if k==10:
        # Compose three copies of the supplied coconut sprite; no generated art.
        result=pg.Surface((28,28),pg.SRCALPHA)
        for x in (0,7,14):result.blit(image(2,3,(14,19)),(x,4))
        return result
    return image(3,{8:1,9:2}.get(k,k),(28,28))
