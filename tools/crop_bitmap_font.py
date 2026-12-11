"""Extract glyphs from Diego's font reference; no letters are drawn or generated."""
from collections import deque
import json
from pathlib import Path
import shutil
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/painted/font';OUT.mkdir(parents=True,exist_ok=True)
source=Path('C:/Users/diego/Downloads/Fonte Pixel Bomb Beach Tropical.png')
shutil.copyfile(source,OUT/'reference.png')
sheet=pg.image.load(str(source))
rows=[('ABCDEFGHIJKLMNOPQRSTUVWXYZ',285,359,316,1698,350),
      ('abcdefghijklmnopqrstuvwxyz',384,474,316,1698,450),
      ('0123456789',491,567,316,925,556),
      ('!?.,:;\u2019"()[]{}+-×÷=%/\\<>@#$&*_',591,663,316,1698,650),
      ('ÁÂÃÀÉÊËÍÎÏÓÔÕÒÚÛÜÇÑ',672,757,312,1460,746)]
def dark(c):return c.r<155 and c.g<115 and c.b<115
def gold(c):return c.r>170 and c.g<185 and c.b<105
manifest={}
for chars,y0,y1,x0,x1,baseline in rows:
    runs=[];start=None
    for x in range(x0,x1+1):
        on=x<x1 and any((lambda c:c.r<105 and c.g<80 and c.b<80)(sheet.get_at((x,y))) for y in range(y0,y1))
        if on and start is None:start=x
        if not on and start is not None:runs.append((start,x));start=None
    assert len(runs)==len(chars),(chars,len(runs))
    for ch,(left,right) in zip(chars,runs):
        left-=1;right+=1
        glyph=sheet.subsurface((left,y0,right-left,y1-y0)).copy()
        glyph=pg.Surface(glyph.get_size(),pg.SRCALPHA);glyph.blit(sheet,(-left,-y0))
        w,h=glyph.get_size();outside=set();queue=deque()
        for x in range(w):queue.extend(((x,0),(x,h-1)))
        for y in range(h):queue.extend(((0,y),(w-1,y)))
        while queue:
            x,y=queue.popleft()
            if (x,y) in outside or not (0<=x<w and 0<=y<h):continue
            c=glyph.get_at((x,y))
            if dark(c) or gold(c):continue
            outside.add((x,y));queue.extend(((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
        for y in range(h):
            for x in range(w):
                c=glyph.get_at((x,y))
                neutral=max(c.r,c.g,c.b)-min(c.r,c.g,c.b)<32
                if (x,y) in outside or not (dark(c) or gold(c) or neutral):glyph.set_at((x,y),(0,0,0,0))
        bounds=glyph.get_bounding_rect(min_alpha=1)
        glyph=glyph.subsurface(bounds).copy()
        filename=f'{ord(ch):04x}.png';pg.image.save(glyph,str(OUT/filename))
        manifest[ch]={'file':filename,'top':y0+bounds.y-baseline+66,'advance':glyph.get_width()+3}
(OUT/'glyphs.json').write_text(json.dumps({'height':80,'glyphs':manifest},ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(manifest)} caracteres recortados da imagem original.')
