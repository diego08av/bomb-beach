import os,sys
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from core.audio import generate
pg.init();generate(ROOT/'assets');pg.quit()
print('Áudio verificado. Artes PNG preservadas, sem geração procedural.')
