"""Check real decoding, seamless scene changes, and offline audio fallback."""
import hashlib,json,os,shutil,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import pygame as pg
from core.audio import Audio
ROOT=Path(__file__).resolve().parents[1]

class RequestedMusic(unittest.TestCase):
 def setUp(self):
  pg.init();self.audio=Audio(ROOT/'assets',{'master':.7,'music':.45,'sfx':.7})
 def tearDown(self):pg.quit()
 def test_requested_audio_decodes_and_matches_source_record(self):
  path=ROOT/'assets/music/theme.ogg'
  metadata=json.loads((path.parent/'theme-source.json').read_text(encoding='utf-8'))
  self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),metadata['sha256'])
  self.assertIn('3YVrTDggKxM',metadata['source_url'])
  self.assertAlmostEqual(pg.mixer.Sound(str(path)).get_length(),metadata['duration_seconds'],delta=2)
 def test_music_continues_when_scenes_change_and_restarts_if_stopped(self):
  self.assertTrue(self.audio.ready)
  with patch('core.audio.pg.mixer.music.load',wraps=pg.mixer.music.load) as load:
   for scene in ('menu','selecao','praia','festival','vitoria','derrota'):self.audio.music(scene)
   self.assertEqual(load.call_count,1);self.assertTrue(pg.mixer.music.get_busy())
   self.assertEqual(self.audio.music_path,ROOT/'assets/music/theme.ogg')
   pg.mixer.music.stop();self.audio.music('menu');self.assertEqual(load.call_count,2)
 def test_original_track_remains_available_without_requested_theme(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);(root/'music').mkdir()
   shutil.copy2(ROOT/'assets/music/menu.wav',root/'music/menu.wav')
   self.audio.root=root;self.audio.music('menu')
   self.assertEqual(self.audio.music_path,root/'music/menu.wav')
   self.assertTrue(pg.mixer.music.get_busy())
   pg.mixer.music.stop();pg.mixer.music.unload()

if __name__=='__main__':unittest.main()
