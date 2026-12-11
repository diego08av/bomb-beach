"""Only crop the supplied artwork; never synthesize or redraw image content."""
from pathlib import Path
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'painted'/'ui'
OUT.mkdir(parents=True,exist_ok=True)
source=pg.image.load(str(ROOT/'assets/referencias/menu_controles_sprites.png'))
for name,rect in {'menu':(0,0,1037,498),'controls':(1047,0,625,498)}.items():
    pg.image.save(source.subsurface(rect),str(OUT/f'{name}.png'))
source=pg.image.load(str(ROOT/'assets/referencias/tela_pausa.png'))
pg.image.save(source,str(OUT/'pause.png'))
print('Menu, controles e pausa: recortes das imagens fornecidas.')
