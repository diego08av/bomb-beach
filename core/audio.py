"""Requested background theme with original synthesized fallback and effects."""
from array import array
from pathlib import Path
import math, wave, random
import pygame as pg
RATE=22050
TRACKS=('menu','praia','festival','selecao','vitoria','derrota')
SFX=('menu_hover','menu_confirm','menu_back','footstep_sand','footstep_stone','place_coconut',
'coconut_tick','coconut_explosion','crate_break','sandcastle_break','pickup','shield','damage',
'elimination','pause','countdown','round_win')

def wav(path,samples):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(samples.tobytes())

def generate(root):
    root=Path(root);(root/'music').mkdir(parents=True,exist_ok=True);(root/'sfx').mkdir(exist_ok=True)
    scales=[0,4,7,9,7,4,2,7,0,4,12,9,7,4,2,0]
    for j,name in enumerate(TRACKS):
        path=root/'music'/f'{name}.wav'
        if path.exists():continue
        beat=.28
        out=array('h')
        for n,note in enumerate(scales*2):
            hz=220*2**((note+j%3*2)/12)
            for i in range(int(RATE*beat)):
                t=i/RATE;env=min(1,t/.008)*math.exp(-t*12)
                melody=(math.sin(2*math.pi*hz*t)+.22*math.sin(4*math.pi*hz*t))*env
                bass=math.sin(2*math.pi*(110 if n%8<4 else 146.83)*t)*math.exp(-t*8)*.4
                drum=math.sin(2*math.pi*(90-100*t)*t)*math.exp(-t*38)*.45 if n%2==0 else 0
                out.append(int(6000*(melody+bass+drum)))
        wav(path,out)
    rng=random.Random(12)
    for j,name in enumerate(SFX):
        path=root/'sfx'/f'{name}.wav'
        if path.exists():continue
        out=array('h');duration=.38 if ('explosion' in name) else .13
        for i in range(int(RATE*duration)):
            t=i/RATE;env=(1-t/duration)**2
            noise=rng.uniform(-1,1) if ('explosion' in name or 'break' in name) else 0
            hz=(220+j*27)*(1+2*t if name in ('pickup','round_win') else 1-t)
            out.append(int(10000*env*(.65*math.sin(2*math.pi*hz*t)+.35*noise)))
        wav(path,out)

class Audio:
    def __init__(self,root,options):
        self.root=Path(root);self.options=options;self.track=None;self.music_path=None;self.sounds={};self.ready=False
        try:
            pg.mixer.init(RATE,-16,1,512);pg.mixer.set_num_channels(16)
            self.sounds={n:pg.mixer.Sound(str(self.root/'sfx'/f'{n}.wav')) for n in SFX}
            self.ready=True
        except pg.error:pass
    def music(self,name):
        if not self.ready:return
        theme=self.root/'music/theme.ogg'
        path=theme if theme.is_file() else self.root/'music'/f'{name}.wav'
        if self.music_path==path and pg.mixer.music.get_busy():self.track=name;self.volume();return
        pg.mixer.music.load(str(path));pg.mixer.music.play(-1)
        self.track=name;self.music_path=path;self.volume()
    def volume(self,paused=False):
        if self.ready:pg.mixer.music.set_volume(self.options['master']*self.options['music']*(.25 if paused else 1))
    def play(self,name):
        if self.ready and name in self.sounds:
            self.sounds[name].set_volume(self.options['master']*self.options['sfx']);self.sounds[name].play()
