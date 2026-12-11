"""Deterministic grid simulation, independent of the renderer and wall clock."""
from dataclasses import dataclass, field
from collections import deque
import random

W, H = 15, 11
DIRS = ((0, -1), (0, 1), (-1, 0), (1, 0))
NAMES = ('Lucas', 'Isa', 'Duda')
ITEMS = ('Coco extra', 'Chama tropical', 'Chinelo veloz', 'Escudo de concha',
         'Estrela-do-mar', 'Água de coco', 'Boia protetora', 'Relógio de areia',
         'Supercoco', 'Passos leves', 'Bomba em linha')

@dataclass
class Actor:
    id: int
    x: int
    y: int
    skin: int = 0
    bot: bool = False
    alive: bool = True
    hp: int = 3
    spawn: tuple = (1,1)
    capacity: int = 1
    reach: int = 2
    speed: float = .19
    shield: int = 0
    immune: float = 0
    supertime: float = 0
    ghost: float = 0
    cooldown: float = 0
    think: float = 0
    direction: int = 1
    old: tuple = (0, 0)
    move_left: float = 0
    score: int = 0
    placed: int = 0
    pickups: int = 0
    crates_destroyed: int = 0
    line: bool = False
    @property
    def pos(self): return (self.x, self.y)

@dataclass
class Bomb:
    pos: tuple
    owner: int
    reach: int
    fuse: float = 2.5
    passers: set = field(default_factory=set)

@dataclass
class Flame:
    pos: tuple
    owner: int
    life: float = .55

class Match:
    def __init__(self, settings=None, seed=None):
        self.settings = dict(mode=0, bots=2, difficulty=1, map=0, minutes=3,
                             rounds=3, powerups=True, lives=3)
        self.settings.update(settings or {})
        self.rng = random.Random(seed)
        self.wins = [0]*4
        self.round = 0
        self.finished = False
        self.champion = None
        self.stats = {'bombs': 0, 'pickups': 0, 'crates': 0}
        self.start_round()

    def start_round(self):
        self.round += 1
        self.time = self.settings['minutes']*60
        self.countdown = 3.0
        self.result = None
        self.over = False
        self.end_reason = None
        self.elapsed = 0
        self.events = []
        self.bombs, self.flames, self.items = [], [], {}
        self.walls = {(x, y) for y in range(H) for x in range(W)
                      if x in (0,W-1) or y in (0,H-1) or (x%2==0 and y%2==0)}
        spawns = [(1,1), (W-2,H-2), (W-2,1), (1,H-2)]
        safe = set()
        for x,y in spawns:
            # A clear 3x3 corner includes a turn around the first fixed pillar.
            # Two adjacent empty cells alone can still trap a player with a bomb.
            inward_x=1 if x==1 else -1;inward_y=1 if y==1 else -1
            safe.update((x+inward_x*dx,y+inward_y*dy) for dx in range(3) for dy in range(3))
        self.crates = {(x,y) for y in range(1,H-1) for x in range(1,W-1)
                       if (x,y) not in self.walls|safe and self.rng.random()<.60}
        humans = 2 if self.settings['mode'] in (1,2) else 1
        bots = 0 if self.settings['mode']==1 else min(self.settings['bots'],4-humans)
        self.actors = [Actor(i,*spawns[i], skin=self.settings.get(f'skin{i}',i%3),
                             bot=i>=humans, old=spawns[i], spawn=spawns[i],
                             hp=1 if i>=humans else self.settings['lives'], reach=1 if self.settings['lives']==1 else 2,
                             speed=(.36,.31,.27)[self.settings['difficulty']] if i>=humans else .19)
                       for i in range(humans+bots)]
    def solid(self,p): return p in self.walls or p in self.crates
    def bomb_at(self,p): return next((b for b in self.bombs if b.pos==p),None)
    def walkable(self,p,a=None):
        if not (0<=p[0]<W and 0<=p[1]<H):return False
        if self.solid(p): return False
        b=self.bomb_at(p)
        return b is None or (a is not None and (a.id in b.passers or a.ghost>0))

    def move(self,a,d):
        if not a.alive or a.cooldown>0 or self.countdown>0 or self.over: return False
        dx,dy = DIRS[d]; p=(a.x+dx,a.y+dy)
        a.direction=d
        if not self.walkable(p,a): return False
        a.old=a.pos
        a.x,a.y=p
        a.cooldown=a.speed; a.move_left=a.speed
        for b in self.bombs:
            if b.pos!=a.pos: b.passers.discard(a.id)
        return True

    def place(self,a):
        if not a.alive or self.over or self.countdown>0 or self.bomb_at(a.pos): return False
        if sum(b.owner==a.id for b in self.bombs)>=a.capacity: return False
        self.bombs.append(Bomb(a.pos,a.id,a.reach+(2 if a.supertime>0 else 0),
                               passers={p.id for p in self.actors if p.alive and p.pos==a.pos}))
        a.placed+=1; self.stats['bombs']+=1; self.events.append(('place',a.pos))
        return True

    def rays(self,p,reach):
        cells=[p]
        for dx,dy in DIRS:
            for n in range(1,reach+1):
                q=(p[0]+dx*n,p[1]+dy*n)
                if q in self.walls: break
                cells.append(q)
                if q in self.crates or self.bomb_at(q): break
        return cells

    def place_line(self,a):
        """Deploy remaining inventory forward, never jumping an occupied cell."""
        if not a.line or not a.alive or self.countdown>0 or self.over:return 0
        available=a.capacity-sum(b.owner==a.id for b in self.bombs)
        dx,dy=DIRS[a.direction];placed=0
        start=1 if self.bomb_at(a.pos) else 0
        for n in range(start,start+available):
            p=(a.x+dx*n,a.y+dy*n)
            if not (0<=p[0]<W and 0<=p[1]<H) or self.solid(p) or self.bomb_at(p):break
            if n and any(other.alive and other.id!=a.id and other.pos==p for other in self.actors):break
            self.bombs.append(Bomb(p,a.id,a.reach+(2 if a.supertime>0 else 0),
                                   passers={other.id for other in self.actors if other.alive and other.pos==p}))
            placed+=1;a.placed+=1;self.stats['bombs']+=1;self.events.append(('place',p))
        return placed

    def danger(self,extra=None):
        """Predict earliest chain ignition for every bomb, then project rays."""
        bombs=list(self.bombs)+([extra] if extra else [])
        burning={f.pos for f in self.flames}
        times=[0 if b.pos in burning else b.fuse for b in bombs]
        for _ in bombs:
            changed=False
            for i,b in enumerate(bombs):
                cells=self.rays(b.pos,b.reach)
                for j,c in enumerate(bombs):
                    if c.pos in cells and times[j]>times[i]:
                        times[j]=times[i]; changed=True
            if not changed: break
        result={f.pos:0 for f in self.flames}
        for b,t in zip(bombs,times):
            for p in self.rays(b.pos,b.reach): result[p]=min(result.get(p,999),t)
        return result

    def escape(self,a,extra=None):
        danger=self.danger(extra)
        queue=deque([(a.pos,[])])
        seen={a.pos}
        while queue:
            p,path=queue.popleft()
            if p not in danger: return path
            for d,(dx,dy) in enumerate(DIRS):
                q=(p[0]+dx,p[1]+dy); arrival=(len(path)+1)*a.speed
                if q in seen or not self.walkable(q,a): continue
                # Never plan to walk through an already-burning or imminent tile.
                if q in danger and danger[q] < arrival+.22: continue
                seen.add(q); queue.append((q,path+[d]))
        return None

    def bot_update(self,a,dt):
        a.think-=dt
        if a.think>0 or a.cooldown>0:return
        level=self.settings['difficulty']
        a.think=(.24,.10,.015)[level]
        danger=self.danger()
        if a.pos in danger:
            path=self.escape(a)
            if path:
                if level!=0 or self.rng.random()>.17:self.move(a,path[0])
                return
        near=any((a.x+dx,a.y+dy) in self.crates for dx,dy in DIRS)
        enemy=any(p.alive and p.id!=a.id and (p.x==a.x or p.y==a.y)
                  and abs(p.x-a.x)+abs(p.y-a.y)<=a.reach for p in self.actors)
        candidate=Bomb(a.pos,a.id,a.reach)
        if (near or enemy) and self.escape(a,candidate) and a.pos not in danger:
            if self.place(a): return
        moves=[]
        for d,(dx,dy) in enumerate(DIRS):
            q=(a.x+dx,a.y+dy)
            if self.walkable(q,a) and danger.get(q,999)>1:
                score=self.rng.random()
                if level>0:
                    targets=list(self.items) or [p.pos for p in self.actors if p.alive and p.id!=a.id]
                    if targets: score-=min(abs(q[0]-t[0])+abs(q[1]-t[1]) for t in targets)*.13
                    if q==a.old:score-=.25
                moves.append((score,d))
        if moves:self.move(a,max(moves)[1])

    def explode(self,b):
        if b not in self.bombs:return
        self.bombs.remove(b)
        cells=self.rays(b.pos,b.reach)
        self.events.append(('explode',b.pos))
        # Snapshot rays before removing crates; one blast cannot penetrate its own obstacle.
        for p in cells:
            self.items.pop(p,None)
            self.flames.append(Flame(p,b.owner))
            if p in self.crates:
                self.crates.remove(p)
                self.stats['crates']+=1
                self.actors[b.owner].score+=10
                self.actors[b.owner].crates_destroyed+=1
                if self.settings['powerups'] and self.rng.random()<.4:
                    pool=[0,0,0,1,1,1,2,2,10] if self.settings['lives']==1 else [0,1,2,3,4,5,6,8,9,10]
                    self.items[p]=self.rng.choice(pool)
            other=self.bomb_at(p)
            if other:self.explode(other)
    def hurt(self,a):
        if a.immune>0 or not a.alive:return
        if a.shield:
            a.shield=0;a.immune=1.5;self.events.append(('shield',a.pos));return
        a.hp=max(0,a.hp-1)
        if a.hp<=0:
            a.alive=False;a.immune=0
        else:
            a.x,a.y=a.spawn;a.old=a.spawn;a.cooldown=0;a.move_left=0
            a.immune=3
        self.events.append(('damage',a.pos))

    def pickup(self,a,k):
        a.pickups+=1;a.score+=25;self.stats['pickups']+=1
        if k==0:a.capacity=min(5,a.capacity+1)
        elif k==1:a.reach=min(7,a.reach+1)
        elif k==2:a.speed=max((.27,.23,.20)[self.settings['difficulty']] if a.bot else .105,a.speed-.018)
        elif k==3:a.shield=1
        elif k==4:a.score+=250
        elif k==5:a.hp=min(1 if a.bot else self.settings['lives'],a.hp+1)
        elif k==6:a.immune=7
        elif k==7:self.time+=20
        elif k==8:a.supertime=12
        elif k==9:a.ghost=10
        elif k==10:a.line=True
        self.events.append(('pickup',a.pos))

    def finish(self,winner,reason='winner'):
        if self.over:return
        self.over=True;self.result=winner;self.end_reason=reason if winner is not None or reason=='defeat' else 'draw'
        if reason=='defeat':
            self.finished=True;self.champion=None
        if winner is not None and winner<4:self.wins[winner]+=1
        needed=self.settings['rounds']//2+1
        if winner is not None and winner<4 and self.wins[winner]>=needed:
            self.finished=True;self.champion=winner
        self.events.append(('round_end',(0,0)))

    def update(self,dt):
        if self.over:return
        dt=min(dt,.05)
        if self.countdown>0:self.countdown=max(0,self.countdown-dt);return
        self.time=max(0,self.time-dt);self.elapsed+=dt
        for a in self.actors:
            for attr in ('cooldown','move_left','immune','supertime','ghost'):
                setattr(a,attr,max(0,getattr(a,attr)-dt))
        for f in self.flames:f.life-=dt
        self.flames=[f for f in self.flames if f.life>0]
        for b in list(self.bombs):
            b.fuse-=dt
            if b.fuse<=0 or any(f.pos==b.pos for f in self.flames):self.explode(b)
        for a in self.actors:
            if not a.alive:continue
            if a.bot:self.bot_update(a,dt)
            if any(f.pos==a.pos for f in self.flames):self.hurt(a)
            if a.pos in self.items and not any(f.pos==a.pos for f in self.flames):
                self.pickup(a,self.items.pop(a.pos))
        alive=[a for a in self.actors if a.alive]
        if (alive and self.settings['mode']!=1 and any(not a.bot for a in self.actors)
                and not any(not a.bot for a in alive)):
            self.finish(None,'defeat')
        elif len(alive)<=1:self.finish(alive[0].id if alive else None)
        elif self.time<=0:self.finish(None)
