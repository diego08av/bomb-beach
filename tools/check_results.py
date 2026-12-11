"""Capture every result variant with actual match data and clickable buttons."""
import os,sys,tempfile
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pygame as pg
from core.app import App
from core.screens import result_presentation

with tempfile.TemporaryDirectory() as preferences:
 os.environ['APPDATA']=preferences
 app=App(ROOT);out=ROOT/'verification';out.mkdir(exist_ok=True)
 scenarios=[
  ('result-local-p1',1,3,0,None,('winner','loser')),
  ('result-local-p2-final',1,1,1,None,('loser','winner')),
  ('result-local-draw',1,3,None,None,('draw','draw')),
  ('result-local-bots-win',2,3,None,'defeat',('loser','loser')),
  ('result-solo-victory',0,3,0,None,('winner',)),
  ('result-solo-champion',0,1,0,None,('winner',)),
  ('result-solo-defeat',0,3,None,'defeat',('loser',)),
  ('result-solo-draw',0,3,None,None,('draw',)),
 ]
 for name,mode,rounds,winner,reason,expected in scenarios:
  app.setup.update(mode=mode,rounds=rounds,bots=2,skin0=1,skin1=2)
  app.new_match();m=app.match;m.countdown=0;m.elapsed=83
  m.actors[0].placed=12;m.actors[0].crates_destroyed=7;m.actors[0].pickups=3
  m.finish(winner,reason or 'winner');app.state='result';app.draw()
  assert result_presentation(m)['statuses']==expected,name
  assert len(app.buttons)==2,name
  assert not app.buttons[0][0].colliderect(app.buttons[1][0]),name
  pg.image.save(app.canvas,str(out/f'{name}.png'))
  app.buttons[0][1]();assert app.state=='game',name
  assert app.match.actors[0].skin==1,name
 pg.quit()
print('8 resultados capturados: P1/P2, empate, bots, vitória, campeão e derrota; cliques verificados.')
