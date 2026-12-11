import unittest
from core.model import Match, Bomb, Flame

class Rules(unittest.TestCase):
 def fresh(self,**settings):
  m=Match(dict(mode=1,rounds=1,**settings),seed=42);m.countdown=0;m.crates.clear();return m
 def test_spawns_safe(self):
  for seed in range(50):
   m=Match({'bots':3},seed)
   for a in m.actors:
    self.assertFalse(m.solid(a.pos))
    self.assertGreaterEqual(sum(m.walkable((a.x+dx,a.y+dy),a) for dx,dy in ((0,1),(0,-1),(1,0),(-1,0))),2)
 def test_bomb_exit_no_reentry(self):
  m=self.fresh();a=m.actors[0];self.assertTrue(m.place(a));self.assertFalse(m.place(a))
  self.assertTrue(m.move(a,3));a.cooldown=0;self.assertFalse(m.move(a,2))
 def test_wall_and_crate_stop(self):
  m=self.fresh();m.crates={(3,1)}
  b=Bomb((1,1),0,6);m.bombs=[b];m.explode(b)
  cells={f.pos for f in m.flames};self.assertIn((3,1),cells);self.assertNotIn((4,1),cells)
  self.assertFalse(any(p in m.walls for p in cells))
 def test_chain(self):
  m=self.fresh();m.bombs=[Bomb((1,1),0,2),Bomb((3,1),1,2)]
  m.explode(m.bombs[0]);self.assertFalse(m.bombs);self.assertIn((5,1),{f.pos for f in m.flames})
 def test_chain_prediction(self):
  m=self.fresh();m.bombs=[Bomb((1,1),0,2,.3),Bomb((3,1),1,3,2.5)]
  self.assertAlmostEqual(m.danger()[(5,1)],.3)
 def test_simultaneous_elimination_draw(self):
  m=self.fresh()
  for a in m.actors:a.hp=1
  m.flames=[Flame(a.pos,0) for a in m.actors];m.update(.01)
  self.assertTrue(m.over);self.assertIsNone(m.result)
 def test_boosts_caps(self):
  m=self.fresh();a=m.actors[0]
  for k in (0,1,2):
   for _ in range(50):m.pickup(a,k)
  self.assertEqual(a.capacity,5);self.assertEqual(a.reach,7);self.assertGreaterEqual(a.speed,.105)
 def test_shield(self):
  m=self.fresh();a=m.actors[0];a.shield=1;m.hurt(a)
  self.assertTrue(a.alive);self.assertEqual(a.shield,0);m.hurt(a);self.assertTrue(a.alive)
 def test_round_reset(self):
  m=self.fresh();m.place(m.actors[0]);m.items[(5,5)]=0;m.finish(0);m.start_round()
  self.assertFalse(m.bombs);self.assertFalse(m.items);self.assertEqual(m.wins[0],1)
 def test_bot_simulations(self):
  for difficulty in range(3):
   for seed in range(10):
    m=Match({'bots':3,'difficulty':difficulty},seed);m.countdown=0;m.actors[0].bot=True
    for _ in range(2400):
     m.update(.05)
     for a in m.actors:self.assertNotIn(a.pos,m.walls)
     if m.over:break
    self.assertGreater(m.stats['bombs'],0)
 def test_time(self):
  m=self.fresh();m.time=.01;m.update(.05);self.assertTrue(m.over);self.assertIsNone(m.result)
 def test_solo_death_stops_remaining_bots(self):
  m=Match({'bots':3},seed=3);m.countdown=0
  m.actors[0].hp=1
  m.hurt(m.actors[0]);m.update(.01)
  self.assertTrue(m.over);self.assertTrue(m.finished);self.assertEqual(m.end_reason,'defeat')
  self.assertEqual(sum(a.alive for a in m.actors),3)
  frozen=(m.time,m.elapsed,m.stats.copy());m.update(.05)
  self.assertEqual((m.time,m.elapsed,m.stats),frozen)
 def test_two_humans_can_keep_playing_until_both_die(self):
  m=Match({'mode':2,'bots':2},seed=4);m.countdown=0
  for a in m.actors[:2]:a.hp=1
  m.hurt(m.actors[0]);m.update(.01);self.assertFalse(m.over)
  m.hurt(m.actors[1]);m.update(.01)
  self.assertTrue(m.over);self.assertEqual(m.end_reason,'defeat')
 def test_finish_is_idempotent(self):
  m=self.fresh();m.finish(0);m.finish(0);self.assertEqual(m.wins[0],1)
 def test_three_lives_respawn_and_final_elimination(self):
  m=Match({'bots':2},seed=10);m.countdown=0;a=m.actors[0]
  self.assertEqual(a.hp,3);a.x,a.y=3,1
  m.hurt(a);self.assertEqual(a.hp,2);self.assertEqual(a.pos,a.spawn)
  self.assertTrue(a.alive);self.assertEqual(a.immune,3)
  m.hurt(a);self.assertEqual(a.hp,2)
  a.immune=0;m.hurt(a);self.assertEqual(a.hp,1);self.assertTrue(a.alive)
  a.immune=0;m.hurt(a);m.update(.01)
  self.assertEqual(a.hp,0);self.assertFalse(a.alive);self.assertEqual(m.end_reason,'defeat')
 def test_coconut_drink_restores_one_life_up_to_three(self):
  m=self.fresh();a=m.actors[0];a.hp=1
  m.pickup(a,5);self.assertEqual(a.hp,2)
  m.pickup(a,5);m.pickup(a,5);self.assertEqual(a.hp,3)
 def test_classic_one_hit_and_initial_range(self):
  m=self.fresh(lives=1);a=m.actors[0]
  self.assertEqual(a.hp,1);self.assertEqual(a.reach,1)
  m.hurt(a);self.assertFalse(a.alive)
 def test_multiple_bombs_capacity_and_recovery(self):
  m=self.fresh();a=m.actors[0];m.pickup(a,0)
  self.assertTrue(m.place(a));m.move(a,3);a.cooldown=0
  self.assertTrue(m.place(a));m.move(a,3);a.cooldown=0
  self.assertFalse(m.place(a));m.explode(m.bombs[0])
  self.assertTrue(m.place(a));self.assertLessEqual(len(m.bombs),a.capacity)
 def test_line_requires_item_and_uses_available_inventory(self):
  m=self.fresh();a=m.actors[0];a.capacity=5;a.direction=3
  self.assertEqual(m.place_line(a),0);m.pickup(a,10)
  self.assertEqual(m.place_line(a),5)
  self.assertEqual([b.pos for b in m.bombs],[(1,1),(2,1),(3,1),(4,1),(5,1)])
  self.assertEqual(m.place_line(a),0)
  self.assertEqual(m.bombs[0].passers,{a.id});self.assertEqual(m.bombs[1].passers,set())
 def test_line_stops_at_crate_player_and_existing_bomb(self):
  for obstacle in ('crate','player','bomb'):
   m=self.fresh();a=m.actors[0];a.capacity=5;a.line=True;a.direction=3
   if obstacle=='crate':m.crates.add((3,1))
   elif obstacle=='player':m.actors[1].x,m.actors[1].y=3,1
   else:m.bombs.append(Bomb((3,1),1,1))
   self.assertEqual(m.place_line(a),2)
   self.assertFalse(any(b.owner==a.id and b.pos[0]>2 for b in m.bombs))
 def test_bomb_stops_ray_but_starts_its_own_chain(self):
  m=self.fresh();m.bombs=[Bomb((1,1),0,7),Bomb((3,1),1,1)]
  self.assertNotIn((5,1),m.rays((1,1),7))
  m.explode(m.bombs[0]);self.assertIn((4,1),{f.pos for f in m.flames})
  self.assertNotIn((5,1),{f.pos for f in m.flames});self.assertFalse(m.bombs)
 def test_line_uses_inventory_remaining_after_single_bomb(self):
  m=self.fresh();a=m.actors[0];a.line=True;a.capacity=4;a.direction=3
  m.place(a);self.assertEqual(m.place_line(a),3)
  self.assertEqual(len(m.bombs),4)
 def test_bomb_placed_in_fire_ignites_immediately(self):
  m=self.fresh();a=m.actors[0];a.immune=2
  m.flames=[Flame(a.pos,1)];m.place(a)
  self.assertEqual(m.danger()[(3,1)],0)
  m.update(.01);self.assertFalse(m.bombs)
 def test_every_spawn_has_a_turn_and_safe_bomb_escape(self):
  for lives in (1,3):
   for seed in range(50):
    m=Match({'mode':2,'bots':2,'lives':lives},seed);m.countdown=0
    for a in m.actors:
     seen={a.pos};queue=[a.pos]
     for x,y in queue:
      for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
       p=(x+dx,y+dy)
       if p not in seen and m.walkable(p,a):seen.add(p);queue.append(p)
     self.assertGreaterEqual(len(seen),8)
     path=m.escape(a,Bomb(a.pos,a.id,a.reach))
     self.assertTrue(path, (seed,lives,a.id))
 def test_crabs_always_have_one_life_and_cannot_heal_past_one(self):
  for lives in (1,3):
   m=Match({'bots':3,'lives':lives});m.countdown=0
   for bot in m.actors[1:]:
    self.assertEqual(bot.hp,1);m.pickup(bot,5);self.assertEqual(bot.hp,1)
    m.hurt(bot);self.assertFalse(bot.alive)
 def test_bot_speed_is_slower_and_separated_by_difficulty(self):
  intervals=[]
  for level in range(3):
   m=Match({'bots':1,'difficulty':level});human,bot=m.actors
   self.assertEqual(human.speed,.19);self.assertGreater(bot.speed,human.speed)
   intervals.append(bot.speed)
  self.assertGreater(intervals[0],intervals[1]);self.assertGreater(intervals[1],intervals[2])
  self.assertEqual(intervals,[.36,.31,.27])
 def test_speed_items_preserve_bot_difficulty_limits(self):
  intervals=[]
  for level in range(3):
   m=Match({'bots':1,'difficulty':level});human,bot=m.actors
   for _ in range(50):m.pickup(bot,2);m.pickup(human,2)
   self.assertEqual(human.speed,.105);intervals.append(bot.speed)
  self.assertEqual(intervals,[.27,.23,.20])
if __name__=='__main__':unittest.main()
