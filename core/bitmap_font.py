"""Bitmap typeface cut from the user's official font sheet."""
import json
from pathlib import Path
import pygame as pg

class BitmapFamily:
    def __init__(self,root):
        root=Path(root)/'assets/painted/font'
        self.spec=json.loads((root/'glyphs.json').read_text(encoding='utf-8'))['glyphs']
        self.glyphs={ch:pg.image.load(str(root/info['file'])).convert_alpha() for ch,info in self.spec.items()}
        self.cache={}
    def font(self,size):return BitmapFont(self,size)

class BitmapFont:
    def __init__(self,family,size):self.family=family;self.pixels=size;self.scale=size/60
    def normalize(self,text):
        return str(text).upper().translate(str.maketrans({'•':'*','−':'-','–':'-','—':'-','…':'...','º':'O','ª':'A','’':"'",'↑':'CIMA','↓':'BAIXO','←':'ESQ','→':'DIR'}))
    def advance(self,ch):return 24 if ch==' ' else self.family.spec.get(ch,self.family.spec['?'])['advance']
    def size(self,text):
        text=self.normalize(text)
        return max(1,round(sum(self.advance(ch) for ch in text)*self.scale)),max(1,round(88*self.scale))
    def get_height(self):return self.size('')[1]
    def render(self,text,antialias=True,color=None):
        text=self.normalize(text);out=pg.Surface(self.size(text),pg.SRCALPHA);x=0
        for ch in text:
            if ch!=' ':
                ch='\u2019' if ch=="'" else ch
                if ch not in self.family.glyphs:ch='?'
                key=(ch,self.pixels)
                if key not in self.family.cache:
                    source=self.family.glyphs[ch]
                    self.family.cache[key]=pg.transform.scale(source,(max(1,round(source.get_width()*self.scale)),max(1,round(source.get_height()*self.scale))))
                out.blit(self.family.cache[key],(round(x),round(self.family.spec[ch]['top']*self.scale)))
            x+=self.advance(ch)*self.scale
        return out
