"""Headless regression checks for complete player-facing flows."""
import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame as pg
from core.app import App, DEFAULT
from core import screens
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]

class PlayerFlows(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory()
  self.old_appdata=os.environ.get('APPDATA')
  os.environ['APPDATA']=self.temp.name
  self.app=App(ROOT)
  self.app.setup['lives']=3
 def tearDown(self):
  pg.quit()
  if self.old_appdata is None:os.environ.pop('APPDATA',None)
  else:os.environ['APPDATA']=self.old_appdata
  self.temp.cleanup()
 def key(self,key):
  self.app.key_event(pg.event.Event(pg.KEYDOWN,key=key,mod=0))
 def test_solo_defeat_result_and_retry(self):
  a=self.app;a.new_match();a.match.countdown=0
  a.match.actors[0].hp=1
  a.match.hurt(a.match.actors[0]);a.process_game(.01);a.draw()
  self.assertEqual(a.state,'result')
  retry=next(fn for _,fn,label in a.buttons if label=='TENTAR NOVAMENTE')
  retry();self.assertEqual(a.state,'game');self.assertTrue(a.match.actors[0].alive)
  self.assertFalse(a.match.over);self.assertEqual(a.match.countdown,3)
 def test_pause_options_controls_and_resume(self):
  a=self.app;a.new_match();a.pause();snapshot=(a.match.time,a.match.elapsed)
  a.pause_page('options');a.volume('music',-.1);a.back();self.assertEqual(a.state,'pause')
  a.pause_page('controls');a.draw();a.state='items';self.key(pg.K_ESCAPE);self.key(pg.K_ESCAPE)
  self.assertEqual(a.state,'pause');self.assertEqual((a.match.time,a.match.elapsed),snapshot)
  self.key(pg.K_ESCAPE);self.assertEqual(a.state,'game')
 def test_remap_conflict_cancel_save_and_defaults(self):
  a=self.app;a.state='options';a.pending=(0,0)
  self.key(pg.K_UP);self.assertEqual(a.pending,(0,0))
  self.key(pg.K_ESCAPE);self.assertIsNone(a.pending)
  a.pending=(0,0);self.key(pg.K_q)
  self.assertEqual(a.options['keys'][0][0],pg.K_q)
  saved=json.loads(a.save_file.read_text());self.assertEqual(saved['options']['keys'][0][0],pg.K_q)
  a.reset_options();self.assertEqual(a.options['keys'],DEFAULT['keys'])
 def test_mode_configuration_and_skins_reach_match(self):
  a=self.app;a.setup.update(mode=2,bots=3,skin0=2,skin1=0,map=1,minutes=5)
  a.cycle('rounds',[1,3,5]);self.assertEqual(a.setup['bots'],2)
  a.new_match();self.assertEqual([p.skin for p in a.match.actors[:2]],[2,0])
  self.assertEqual(len(a.match.actors),4);self.assertEqual(a.match.time,300)
  a.setup['mode']=1;a.new_match();self.assertEqual(len(a.match.actors),2)
  a.state='setup';a.draw()
  self.assertFalse(any(label=='Sem bots no duelo' for _,_,label in a.buttons))
 def test_keyboard_starts_setup_and_confirmation_cancel(self):
  a=self.app;a.draw();self.key(pg.K_RETURN);self.assertEqual(a.state,'setup')
  a.new_match();a.pause();a.ask('restart');a.draw()
  self.key(pg.K_ESCAPE);self.assertIsNone(a.confirm);self.assertEqual(a.state,'pause')
 def test_invalid_preferences_do_not_break_startup(self):
  path=self.app.save_file;path.parent.mkdir(parents=True,exist_ok=True)
  path.write_text(json.dumps({'options':{'resolution':'broken','master':100,'keys':[[]]},'record':{'wins':'bad'}}))
  a=App(ROOT);self.assertEqual(a.options['master'],1)
  self.assertEqual(a.options['resolution'],0);self.assertEqual(a.options['keys'],DEFAULT['keys'])
  self.assertEqual(a.record['wins'],0)
 def test_painted_solo_selection_starts_chosen_character(self):
  a=self.app;a.state='setup';a.draw()
  next(fn for _,fn,label in a.buttons if label=='INICIAR')()
  self.assertEqual(a.state,'skins');a.draw()
  next(fn for _,fn,label in a.buttons if label=='DUDA')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  self.assertEqual(a.state,'game');self.assertEqual(a.match.actors[0].skin,2)
  self.assertEqual(a.match.actors[0].hp,3)
 def test_painted_local_selection_confirms_both_players(self):
  a=self.app;a.setup['mode']=1;a.state='setup';a.draw()
  next(fn for _,fn,label in a.buttons if label=='INICIAR')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='ISA')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  self.assertEqual(a.skin_player,1);self.assertEqual(a.state,'skins');a.draw()
  next(fn for _,fn,label in a.buttons if label=='DUDA')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  self.assertEqual(a.state,'game');self.assertEqual([p.skin for p in a.match.actors],[1,2])
  self.assertEqual([p.hp for p in a.match.actors],[3,3])
 def test_hud_hearts_change_after_losing_life(self):
  a=self.app;a.new_match();a.match.countdown=0;a.draw()
  full=pg.image.tobytes(a.canvas.subsurface((284,33,105,26)),'RGBA')
  a.match.hurt(a.match.actors[0]);a.draw()
  spent=pg.image.tobytes(a.canvas.subsurface((284,33,105,26)),'RGBA')
  self.assertNotEqual(full,spent)
  self.assertEqual(a.match.actors[0].hp,2);self.assertFalse(a.match.over)
 def test_illustrated_settings_tabs_and_saved_values(self):
  a=self.app;a.state='options';a.draw()
  next(fn for _,fn,label in a.buttons if label=='AUMENTAR master')()
  self.assertAlmostEqual(a.options['master'],.8)
  next(fn for _,fn,label in a.buttons if label=='video')();a.draw()
  old=a.options['shake'];next(fn for _,fn,label in a.buttons if label=='TREMOR')()
  self.assertNotEqual(old,a.options['shake'])
  next(fn for _,fn,label in a.buttons if label=='keys')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='P1 TECLA 0')()
  self.key(pg.K_q);self.assertEqual(a.options['keys'][0][0],pg.K_q)
 def test_line_bomb_keyboard_and_pause(self):
  a=self.app;a.new_match();a.match.countdown=0;a.match.crates.clear()
  p=a.match.actors[0];p.capacity=3;p.line=True;p.direction=3
  self.key(pg.K_e);self.assertEqual(len(a.match.bombs),3)
  a.pause();snapshot=len(a.match.bombs);self.key(pg.K_e)
  self.assertEqual(len(a.match.bombs),snapshot)
 def test_crab_hud_never_draws_lives_or_card(self):
  a=self.app;a.new_match();bot=a.match.actors[1]
  a.canvas.fill((17,23,31));before=pg.image.tobytes(a.canvas,'RGBA')
  a.hud(bot,20,20);a.draw_hearts(bot,20,20)
  self.assertEqual(pg.image.tobytes(a.canvas,'RGBA'),before)
 def test_menu_characters_are_reused_and_saved_for_both_players(self):
  a=self.app;a.open_menu('skins');a.draw()
  next(fn for _,fn,label in a.buttons if label=='DUDA')()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')();a.draw()
  self.assertEqual(a.skin_player,1)
  next(fn for _,fn,label in a.buttons if label=='LUCAS')()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  self.assertEqual(a.state,'menu');self.assertEqual(a.skin_confirmed,[True,True])
  a.setup['mode']=1;a.go('setup');a.draw()
  next(fn for _,fn,label in a.buttons if label=='INICIAR')()
  self.assertEqual(a.state,'game');self.assertEqual([p.skin for p in a.match.actors],[2,0])
  restored=App(ROOT);self.assertEqual(restored.skin_confirmed,[True,True])
  self.assertEqual([restored.setup['skin0'],restored.setup['skin1']],[2,0])
 def test_local_start_only_asks_for_missing_player_selection(self):
  a=self.app;a.setup['skin0']=2;a.skin_confirmed[0]=True
  a.setup['mode']=1;a.state='setup';a.draw()
  next(fn for _,fn,label in a.buttons if label=='INICIAR')()
  self.assertEqual(a.state,'skins');self.assertEqual(a.skin_player,1)
  a.draw();next(fn for _,fn,label in a.buttons if label=='ISA')()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  self.assertEqual(a.state,'game');self.assertEqual([p.skin for p in a.match.actors],[2,1])
 def test_reopening_menu_characters_can_change_saved_selection(self):
  a=self.app;a.skin_confirmed=[True,True];a.open_menu('skins');a.draw()
  next(fn for _,fn,label in a.buttons if label=='ISA')()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')();a.draw()
  next(fn for _,fn,label in a.buttons if label=='DUDA')()
  next(fn for _,fn,label in a.buttons if label=='CONFIRMAR')()
  a.setup['mode']=0;screens.begin_selection(a,True)
  self.assertEqual(a.state,'game');self.assertEqual(a.match.actors[0].skin,1)
 def test_local_results_identify_each_winner_and_loser(self):
  a=self.app;a.setup.update(mode=1,rounds=1,skin0=1,skin1=2)
  for winner in (0,1):
   a.new_match();a.match.finish(winner);a.state='result';a.draw()
   view=screens.result_presentation(a.match)
   self.assertEqual(view['screen'],'result-local')
   self.assertEqual(view['statuses'],('winner','loser') if winner==0 else ('loser','winner'))
   self.assertEqual(a.match.wins[winner],1)
   next(fn for _,fn,label in a.buttons if label=='REVANCHE')()
   self.assertEqual([p.skin for p in a.match.actors],[1,2]);self.assertEqual(a.match.wins,[0,0,0,0])
 def test_local_draw_and_bots_defeating_both_humans(self):
  a=self.app;a.setup['mode']=1;a.new_match();a.match.finish(None)
  self.assertEqual(screens.result_presentation(a.match)['statuses'],('draw','draw'))
  a.setup.update(mode=2,bots=2);a.new_match();a.match.finish(None,'defeat');a.state='result';a.draw()
  view=screens.result_presentation(a.match)
  self.assertEqual(view['statuses'],('loser','loser'))
  self.assertEqual(view['screen'],'result-local')
  self.assertIn('TENTAR NOVAMENTE',[label for _,_,label in a.buttons])
 def test_results_use_painted_words_and_real_statistics(self):
  a=self.app;a.setup['skin0']=2;a.new_match();m=a.match
  m.actors[0].placed=12;m.actors[0].pickups=3;m.actors[0].crates_destroyed=7;m.elapsed=83
  m.finish(0);a.state='result'
  with patch.object(a,'font',side_effect=AssertionError('Result must use PNG lettering')):
   with patch.object(a,'hud_number',wraps=a.hud_number) as numbers:
    a.draw()
    self.assertEqual([call.args[0] for call in numbers.call_args_list],[12,7,3,'01:23'])
  next(fn for _,fn,label in a.buttons if label=='PRÓXIMA RODADA')()
  self.assertEqual(a.match.round,2);self.assertEqual(a.match.wins[0],1)
 def test_p2_win_uses_victory_music(self):
  a=self.app;a.setup['mode']=1;a.new_match();a.match.finish(1)
  with patch.object(a.audio,'music') as music:a.process_game(.01)
  music.assert_called_with('vitoria');self.assertEqual(a.state,'result')
 def test_cancelled_character_change_preserves_confirmed_choice(self):
  a=self.app;a.setup['skin0']=1;a.skin_confirmed=[True,True]
  a.open_menu('skins');a.draw()
  next(fn for _,fn,label in a.buttons if label=='DUDA')()
  next(fn for _,fn,label in a.buttons if label=='VOLTAR')()
  self.assertEqual(a.state,'menu');screens.begin_selection(a,True)
  self.assertEqual(a.state,'game');self.assertEqual(a.match.actors[0].skin,1)

if __name__=='__main__':unittest.main()
