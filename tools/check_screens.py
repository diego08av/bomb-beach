"""Render all states and verify pause/restart without a physical display."""
import os,sys,tempfile
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pygame as pg
from core.app import App
preferences=tempfile.TemporaryDirectory()
os.environ['APPDATA']=preferences.name
app=App(ROOT);app.mouse=(-1,-1)
app.setup['lives']=3
out=ROOT/'verification';out.mkdir(exist_ok=True)
for state in ('menu','setup','skins','controls','items','options','credits','game','pause','result'):
 if state=='game':app.new_match();app.match.countdown=0
 if state=='result':app.match.finish(0)
 app.state=state;app.draw();pg.image.save(app.canvas,str(out/f'{state}.png'))
 # No overlapping clickable targets on a screen.
 for i,(a,_,_) in enumerate(app.buttons):
  assert all(not a.colliderect(b) for b,_,_ in app.buttons[i+1:]),state
app.new_match();app.match.countdown=0
for tab in ('audio','video','keys'):
 app.state='options';app.options_tab=tab;app.draw();pg.image.save(app.canvas,str(out/f'options_{tab}.png'))
app.state='game'
for expected in (2,1):
 actor=app.match.actors[0];actor.immune=0;app.match.hurt(actor)
 assert actor.hp==expected and actor.alive
 app.draw();pg.image.save(app.canvas,str(out/f'lives_{expected}.png'))
app.match.actors[0].immune=0;app.match.hurt(app.match.actors[0]);app.process_game(.01)
assert app.state=='result' and app.match.end_reason=='defeat'
app.draw();pg.image.save(app.canvas,str(out/'solo_defeat.png'))
app.next_round();assert app.state=='game' and app.match.actors[0].alive
app.setup['map']=1;app.new_match();app.match.countdown=0;app.draw()
pg.image.save(app.canvas,str(out/'festival.png'))
app.new_match();app.match.countdown=0;app.match.place(app.match.actors[0]);app.pause()
before=(app.match.time,app.match.bombs[0].fuse,app.match.elapsed)
app.run(3)
assert (app.match.time,app.match.bombs[0].fuse,app.match.elapsed)==before
print('14 capturas; botões sem sobreposição; três vidas, derrota/revanche e pausa verificadas.')
