import json, math, os, sys, random
from pathlib import Path
import pygame as pg
from .model import Match, W, H, NAMES, ITEMS
from . import art
from . import screens
from .bitmap_font import BitmapFamily
from .audio import Audio, generate

WIDTH, HEIGHT = 1200, 800
CELL, OX, OY = 48, 240, 156
BG=(12,31,49); PANEL=(20,55,76); MUTED=(155,189,200); GOLD=art.GOLD; WHITE=art.WHITE
MODES=['Solo contra caranguejos','Duelo local • P1 × P2','2 jogadores + bots • todos contra todos']
DEFAULT={'master':.7,'music':.45,'sfx':.7,'fullscreen':False,'resolution':0,'shake':True,
'keys':[[pg.K_w,pg.K_s,pg.K_a,pg.K_d,pg.K_SPACE],[pg.K_UP,pg.K_DOWN,pg.K_LEFT,pg.K_RIGHT,pg.K_RETURN]]}

class App:
    def __init__(self,root):
        pg.init();pg.display.set_caption('Bomb Beach • Festival de cocos')
        self.root=Path(root)
        save_root=Path(os.environ.get('APPDATA',str(Path.home()/'.local/share')))/'BombBeach'
        self.save_file=save_root/'save.json'
        self.options=dict(DEFAULT);self.options['keys']=[k[:] for k in DEFAULT['keys']]
        self.record={'matches':0,'wins':0,'bombs':0,'pickups':0}
        self.character_preferences=None
        try:
            saved=json.loads(self.save_file.read_text())
            options=saved.get('options',{})
            for k in ('master','music','sfx'):
                value=options.get(k,DEFAULT[k])
                if isinstance(value,(int,float)) and math.isfinite(value):self.options[k]=max(0,min(1,value))
            for k in ('fullscreen','shake'):
                if isinstance(options.get(k),bool):self.options[k]=options[k]
            if type(options.get('resolution')) is int:self.options['resolution']=options['resolution']%3
            keys=options.get('keys')
            if (isinstance(keys,list) and len(keys)==2 and all(isinstance(row,list) and len(row)==5 for row in keys)
                    and all(type(k) is int and k>0 and k!=pg.K_ESCAPE for row in keys for k in row)
                    and len(set(k for row in keys for k in row))==10):self.options['keys']=keys
            for k in self.record:
                value=saved.get('record',{}).get(k,0)
                if type(value) is int and value>=0:self.record[k]=value
            characters=saved.get('characters',{})
            skins=characters.get('skins');confirmed=characters.get('confirmed')
            if (isinstance(skins,list) and len(skins)==2 and all(type(v) is int and 0<=v<3 for v in skins)
                    and isinstance(confirmed,list) and len(confirmed)==2 and all(type(v) is bool for v in confirmed)):
                self.character_preferences=(skins,confirmed)
        except (OSError,ValueError,TypeError,AttributeError):pass
        self.display_mode()
        self.canvas=pg.Surface((WIDTH,HEIGHT));self.clock=pg.time.Clock();self.fonts={}
        self.bitmap=BitmapFamily(self.root);self.ui=screens.PaintedUI(self.root)
        self.state='menu';self.return_to='menu';self.running=True;self.t=0;self.match=None
        self.setup={'mode':0,'bots':2,'difficulty':1,'map':0,'minutes':3,'rounds':3,'powerups':True,'skin0':0,'skin1':1,'lives':1}
        self.skin_confirmed=[False,False];self.skin_queue=[]
        if self.character_preferences is not None:
            skins,confirmed=self.character_preferences
            self.setup.update(skin0=skins[0],skin1=skins[1]);self.skin_confirmed=confirmed[:]
        self.skin_draft=[self.setup['skin0'],self.setup['skin1']]
        self.options_tab='audio'
        self.skin_player=0;self.skin_action='setup';self.skin_return='menu'
        self.buttons=[];self.hover=None;self.pending=None;self.confirm=None;self.mouse=(-1,-1);self.focus=None
        self.round_saved=False;self.particles=[];self.shake=0;self.toast='';self.toast_time=0
        generate(self.root/'assets');art.load(self.root)
        self.audio=Audio(self.root/'assets',self.options);self.audio.music('menu')
        self.tiles={(k,n):pg.transform.scale(art.tile(k,n),(CELL,CELL)) for n in (False,True) for k in range(3)}
        self.sprites={}
        self.icons=[pg.transform.smoothscale(art.icon(k),(32,32)) for k in range(11)]
        self.backgrounds={night:art.background((WIDTH,HEIGHT),night) for night in (False,True)}
        self.arena_backgrounds={night:art.background((WIDTH,HEIGHT),night,True) for night in (False,True)}
        self.flame=art.explosion()
        hearts=pg.image.load(str(self.root/'assets/painted/ui/hearts.png')).convert_alpha()
        self.hearts=[]
        for col in range(2):
            half=hearts.subsurface((col*(hearts.get_width()//2),0,hearts.get_width()//2,hearts.get_height())).copy()
            half=half.subsurface(half.get_bounding_rect(min_alpha=80)).copy()
            self.hearts.append(pg.transform.scale(half,(28,26)))
        self.count_beep=4

    def display_mode(self):
        sizes=[(1200,800),(960,640),(1440,960)]
        size=sizes[self.options['resolution']%3]
        flags=pg.FULLSCREEN if self.options['fullscreen'] else pg.RESIZABLE
        try:self.screen=pg.display.set_mode(size,flags)
        except pg.error:
            self.options['fullscreen']=False;self.options['resolution']=1
            self.screen=pg.display.set_mode((960,640),pg.RESIZABLE)
    def save(self):
        try:
            self.save_file.parent.mkdir(parents=True,exist_ok=True)
            temp=self.save_file.with_suffix('.tmp')
            temp.write_text(json.dumps({'options':self.options,'record':self.record,
                'characters':{'skins':[self.setup['skin0'],self.setup['skin1']],'confirmed':self.skin_confirmed}},ensure_ascii=False,indent=2))
            temp.replace(self.save_file)
        except OSError:self.toast='Não foi possível salvar as preferências.';self.toast_time=4
    def font(self,size,bold=False):
        key=(size,bold)
        if key not in self.fonts:self.fonts[key]=self.bitmap.font(size)
        return self.fonts[key]
    def text(self,txt,x,y,size=22,color=WHITE,bold=False,center=False):
        s=self.font(size,bold).render(str(txt),True,color)
        self.canvas.blit(s,(x-s.get_width()/2 if center else x,y))
    def panel(self,rect,color=PANEL,border=(57,109,130)):
        self.ui.part(self.canvas,'panel',rect)
    def button(self,label,rect,action,accent=False,disabled=False):
        r=pg.Rect(rect);hot=r.collidepoint(self.mouse) or self.focus==len(self.buttons)
        color=(255,225,102) if hot and accent else (255,191,33) if accent else (67,135,246) if hot else (32,86,194)
        if disabled:color=(49,69,89)
        self.ui.part(self.canvas,'gold' if accent else 'blue',r)
        if hot and not disabled:pg.draw.rect(self.canvas,(255,245,180),r,2,border_radius=14)
        size=21
        while size>12 and self.font(size,True).size(label)[0]>r.width-20:size-=1
        self.text(label,r.centerx,r.centery-self.font(size).get_height()//2,size,MUTED if disabled else INK if accent else WHITE,True,True)
        if not disabled:self.buttons.append((r,action,label))
    def image_button(self,label,rect,action):
        r=pg.Rect(rect)
        if r.collidepoint(self.mouse) or self.focus==len(self.buttons):
            pg.draw.rect(self.canvas,(255,241,137),r,3,border_radius=14)
        self.buttons.append((r,action,label))
    @staticmethod
    def default_keys():return [row[:] for row in DEFAULT['keys']]
    @staticmethod
    def key_label(key):
        names={pg.K_SPACE:'ESPAÇO',pg.K_RETURN:'ENTER',pg.K_UP:'CIMA',pg.K_DOWN:'BAIXO',pg.K_LEFT:'ESQ',pg.K_RIGHT:'DIR'}
        return names.get(key,pg.key.name(key).upper())
    def sprite(self,skin,direction=1,frame=0,action='walk',bot=False,size=1):
        key=(skin,direction,frame%6,action,bot,size)
        if key not in self.sprites:
            self.sprites[key]=art.character(skin,direction,frame,action,bot,size)
        return self.sprites[key]
    def background(self,night=False):
        self.canvas.blit(self.backgrounds[bool(night)],(0,0))
    def title(self,title,sub=''):
        self.ui.part(self.canvas,'header',(85,20,1030,120))
        size=36
        while self.font(size).size(title)[0]>740:size-=1
        self.text(title,600,48,size,GOLD,True,True)
        if sub:self.text(sub,600,112,15,MUTED,center=True)
    def go(self,state):
        self.audio.play('menu_confirm');self.state=state;self.pending=None;self.confirm=None;self.focus=None
        self.audio.volume()
        self.audio.music('selecao' if state in ('setup','skins') else 'menu')
    def new_match(self):
        self.match=Match(self.setup);self.state='game';self.round_saved=False;self.particles=[];self.count_beep=4;self.focus=None
        self.audio.volume()
        self.audio.music('festival' if self.setup['map'] else 'praia')
    def pause(self):
        self.state='pause';self.audio.play('pause');self.audio.volume(True)
    def resume(self):
        self.state='game';self.audio.volume()
    def menu(self):
        screens.menu(self)

    def open_menu(self,state):
        if state=='exit':self.running=False;return
        if state=='skins':screens.begin_selection(self);return
        self.return_to='menu';self.go(state)
    def cycle(self,key,values):
        value=self.setup[key];self.setup[key]=values[(values.index(value)+1)%len(values)]
        if self.setup['mode']==2:self.setup['bots']=min(2,self.setup['bots'])
    def setup_screen(self):
        screens.setup(self)

    def skins(self):
        screens.skins(self)

    def controls(self):
        screens.controls(self)

    def items_screen(self):
        self.ui.draw('items',self.canvas)
        self.image_button('VOLTAR',(420,671,360,73),lambda:setattr(self,'state','controls'))
    def back(self):
        self.state=self.return_to;self.pending=None;self.focus=None;self.audio.play('menu_back')
        self.audio.volume(self.state=='pause')
    def options_screen(self):
        screens.options(self)
    def volume(self,key,delta):
        self.options[key]=max(0,min(1,round(self.options[key]+delta,1)));self.audio.volume(self.return_to=='pause');self.save()
    def reset_options(self):
        self.options.update(DEFAULT);self.options['keys']=[row[:] for row in DEFAULT['keys']]
        self.pending=None;self.display_mode();self.audio.volume(self.return_to=='pause');self.save()
    def toggle(self,key):self.options[key]=not self.options[key];self.save()
    def toggle_fullscreen(self):self.toggle('fullscreen');self.display_mode()
    def resolution(self):self.options['resolution']=(self.options['resolution']+1)%3;self.display_mode();self.save()
    def credits(self):
        self.background(True);self.title('FEITO PARA JOGAR JUNTO','Bomb Beach • um arcade tropical original')
        self.panel((200,180,800,440))
        lines=['Projeto solicitado por Diego.','Personagens: Lucas, Isa e Duda.','Programação: Codex. Artes PNG: ImageGen.','Referências visuais fornecidas pelo usuário.','Trilhas sintetizadas originalmente para o projeto.','Tecnologia: Python + pygame-ce (SDL).','Inspirado no gênero clássico de arenas com bombas.']
        for i,line in enumerate(lines):self.text(line,600,212+i*45,19,GOLD if i==0 else WHITE,center=True)
        self.text(f"Partidas: {self.record['matches']}    Vitórias P1: {self.record['wins']}    Cocos: {self.record['bombs']}",600,560,19,MUTED,center=True)
        self.button('VOLTAR',(430,704,340,58),lambda:self.go('menu'))
    def actor_name(self,a):return f'Caranguejo {a.id}' if a.bot else NAMES[a.skin]
    def arena(self):
        m=self.match;night=bool(m.settings['map']);self.canvas.blit(self.arena_backgrounds[night],(0,0))
        self.hud_panel((434,20,332,115))
        self.hud_word(14,(500,33,200,42))
        self.hud_number(f'{int(m.time)//60:02}:{int(m.time)%60:02}',600,82,33,center=True)
        humans=[a for a in m.actors if not a.bot]
        self.hud(humans[0],24,20)
        if len(humans)>1:self.hud(humans[1],786,20)
        self.panel((OX-12,OY-12,W*CELL+24,H*CELL+24),(41,85,102) if not night else (36,34,60))
        board=pg.Surface((W*CELL,H*CELL))
        for y in range(H):
            for x in range(W):
                p=(x,y);k=1 if p in m.walls else 2 if p in m.crates else 0
                board.blit(self.tiles[(k,night)],(x*CELL,y*CELL))
        for p,k in m.items.items():board.blit(self.icons[k],(p[0]*CELL+8,p[1]*CELL+8+int(math.sin(self.t*5)*2)))
        for b in m.bombs:
            size=40+int(math.sin(self.t*(12 if b.fuse<1 else 5))*2)
            board.blit(pg.transform.scale(art.coconut(self.t),(size,size)),(b.pos[0]*CELL+(CELL-size)//2,b.pos[1]*CELL+5))
        for f in m.flames:
            x=f.pos[0]*CELL+24;y=f.pos[1]*CELL+24
            board.blit(self.flame,(x-24,y-24))
        for a in sorted(m.actors,key=lambda a:a.y):
            if not a.alive:continue
            t=1-a.move_left/a.speed if a.speed else 1
            xx=a.old[0]*(1-t)+a.x*t if a.move_left else a.x
            yy=a.old[1]*(1-t)+a.y*t if a.move_left else a.y
            if a.immune>0 and int(self.t*14)%2==0:continue
            action='walk' if a.move_left else 'idle'
            s=self.sprite(a.skin,a.direction,int(self.t*10) if a.move_left else int(self.t*3),action,a.bot,1.2)
            board.blit(s,(xx*CELL+5,yy*CELL-3))
            if a.shield:pg.draw.circle(board,(111,234,243),(int(xx*CELL+24),int(yy*CELL+24)),22,2)
        sx=random.randint(-3,3) if self.shake>0 and self.options['shake'] else 0
        self.canvas.blit(board,(OX+sx,OY))
        for p in self.particles:
            pg.draw.circle(self.canvas,p[4],(int(p[0]),int(p[1])),max(1,int(p[5]*5)))
        self.hud_panel((240,699,720,84))
        self.hud_word(12,(346,711,115,21));self.hud_number(m.round,478,712,20)
        screens.painted_value(self,{1:29,3:30,5:31}[m.settings['rounds']],(561,707,245,29))
        for i,a in enumerate(m.actors):
            x=310+i*150;self.canvas.blit(self.sprite(a.skin,bot=a.bot,size=.65),(x,740))
            self.hud_number(m.wins[a.id],x+40,742,19)
        if m.countdown>0:
            self.overlay();self.hud_number(math.ceil(m.countdown),600,310,115,center=True)
            self.hud_word(15,(400,454,400,48))
    def hud_word(self,index,rect):
        rect=pg.Rect(rect);source=self.ui.hud_labels[index]
        scale=min(rect.w/source.get_width(),rect.h/source.get_height())
        size=(max(1,round(source.get_width()*scale)),max(1,round(source.get_height()*scale)))
        image=self.ui.scaled(('hudword',index),source,size)
        self.canvas.blit(image,image.get_rect(center=rect.center))
    def hud_panel(self,rect):
        pg.draw.rect(self.canvas,(5,24,44),rect,border_radius=12)
        pg.draw.rect(self.canvas,(44,191,205),rect,2,border_radius=12)
    def hud_number(self,value,x,y,height,center=False,dark=False):
        key=('number',str(value),height,dark)
        if key not in self.ui.cache:
            images=[]
            for ch in str(value):
                index=10 if ch==':' else 11 if ch=='/' else int(ch)
                source=self.ui.hud_labels[index];h=round(height*.72) if ch==':' else height
                images.append(pg.transform.smoothscale(source,(max(1,round(source.get_width()*h/source.get_height())),h)))
            result=pg.Surface((sum(i.get_width()+3 for i in images),height),pg.SRCALPHA);dx=0
            for image in images:result.blit(image,(dx,(height-image.get_height())//2));dx+=image.get_width()+3
            if dark:result.fill((20,38,64,255),special_flags=pg.BLEND_RGBA_MULT)
            self.ui.cache[key]=result
        image=self.ui.cache[key];self.canvas.blit(image,(x-image.get_width()//2 if center else x,y))
    def hud(self,a,x,y):
        if a.bot:return
        self.canvas.blit(self.ui.player_cards[a.skin],(x,y))
        patch=self.ui.player_cards[a.skin].subsurface((372,82,7,9))
        self.canvas.blit(self.ui.scaled(('heart-clear',a.skin),patch,(111,35)),(x+258,y+8))
        self.draw_hearts(a,x+260,y+13)
        available=a.capacity-sum(b.owner==a.id for b in self.match.bombs)
        self.hud_number(f'{available}/{a.capacity}',x+200,y+48,18)
        self.hud_number(a.reach+(2 if a.supertime>0 else 0),x+344,y+48,18)
        active=[k for k,enabled in ((10,a.line),(3,a.shield),(8,a.supertime>0),(9,a.ghost>0),(6,a.immune>0),(2,a.speed<.19)) if enabled]
        for slot,k in enumerate(active[:3]):self.canvas.blit(pg.transform.smoothscale(self.icons[k],(23,23)),(x+203+slot*55,y+76))
        if not a.alive:self.hud_word(16,(x+127,y+76,240,25))
    def draw_hearts(self,a,x,y):
        if a.bot:return
        for life in range(self.match.settings['lives']):self.canvas.blit(self.hearts[0 if life<a.hp else 1],(x+life*35,y))
    def overlay(self):
        shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);shade.fill((3,12,25,185));self.canvas.blit(shade,(0,0))
    def pause_screen(self):
        screens.pause(self)

    def pause_page(self,page):self.return_to='pause';self.state=page
    def ask(self,what):self.confirm=what
    def confirmation(self):
        self.overlay();self.buttons=[];self.panel((330,265,540,240))
        self.text('REINICIAR A PARTIDA?' if self.confirm=='restart' else 'SAIR PARA O MENU?',600,300,25,GOLD,True,True)
        self.text('A partida atual será encerrada.',600,350,18,MUTED,center=True)
        self.button('CANCELAR',(360,420,220,54),lambda:setattr(self,'confirm',None))
        self.button('CONFIRMAR',(620,420,220,54),self.confirm_action,True)
    def confirm_action(self):
        if self.confirm=='restart':self.new_match()
        else:self.go('menu')
        self.confirm=None;self.audio.volume()
    def result(self):
        screens.result(self)

    def next_round(self):
        if self.match.finished:self.new_match()
        else:
            self.match.start_round();self.state='game';self.count_beep=4;self.particles=[]
            self.audio.music('festival' if self.setup['map'] else 'praia')
    def process_game(self,dt):
        m=self.match
        keys=pg.key.get_pressed()
        for p,a in enumerate([a for a in m.actors if not a.bot]):
            for direction,key in enumerate(self.options['keys'][p][:4]):
                if keys[key]:
                    if m.move(a,direction):self.audio.play('footstep_stone' if m.settings['map'] else 'footstep_sand')
                    break
        m.update(dt)
        if m.countdown>0 and math.ceil(m.countdown)!=self.count_beep:
            self.count_beep=math.ceil(m.countdown);self.audio.play('countdown')
        for event,pos in m.events:
            sound={'place':'place_coconut','explode':'coconut_explosion','damage':'damage','pickup':'pickup','shield':'shield','round_end':'round_win'}.get(event)
            if sound:self.audio.play(sound)
            if event=='explode':
                self.shake=.18
                for _ in range(15):self.particles.append([OX+pos[0]*CELL+24,OY+pos[1]*CELL+24,random.uniform(-120,120),random.uniform(-160,20),GOLD,random.uniform(.3,.7)])
        m.events.clear()
        for p in self.particles:p[0]+=p[2]*dt;p[1]+=p[3]*dt;p[3]+=200*dt;p[5]-=dt
        self.particles=[p for p in self.particles if p[5]>0];self.shake=max(0,self.shake-dt)
        if m.over:
            self.state='result'
            human_won=any(p.id==m.result and not p.bot for p in m.actors)
            self.audio.music('selecao' if m.end_reason=='draw' else 'vitoria' if human_won else 'derrota')
            if m.finished and not self.round_saved:
                self.record['matches']+=1;self.record['wins']+=int(m.champion==0)
                self.record['bombs']+=m.stats['bombs'];self.record['pickups']+=m.stats['pickups'];self.save();self.round_saved=True
    def key_event(self,e):
        if self.pending is not None:
            if e.key==pg.K_ESCAPE:self.pending=None;return
            used=[k for row in self.options['keys'] for k in row]
            p,j=self.pending
            if e.key in (pg.K_e,pg.K_RCTRL) or (e.key in used and e.key!=self.options['keys'][p][j]):
                self.toast='Essa tecla já está em uso. Escolha outra.';self.toast_time=3;return
            self.options['keys'][p][j]=e.key;self.pending=None;self.save();return
        if e.key==pg.K_ESCAPE:
            if self.confirm:self.confirm=None
            elif self.state=='game':self.pause()
            elif self.state=='pause':self.resume()
            elif self.state=='items':self.state='controls'
            elif self.state not in ('menu','result'):self.back() if self.state in ('options','controls') else self.go('menu')
            return
        if self.state=='game':
            for p,a in enumerate([a for a in self.match.actors if not a.bot]):
                if e.key==self.options['keys'][p][4]:self.match.place(a)
                if e.key==(pg.K_e if p==0 else pg.K_RCTRL):self.match.place_line(a)
        elif self.buttons:
            if e.key in (pg.K_TAB,pg.K_DOWN,pg.K_RIGHT,pg.K_UP,pg.K_LEFT):
                step=-1 if e.key in (pg.K_UP,pg.K_LEFT) or (e.key==pg.K_TAB and getattr(e,'mod',0)&pg.KMOD_SHIFT) else 1
                self.focus=(0 if step==1 else len(self.buttons)-1) if self.focus is None else (self.focus+step)%len(self.buttons)
                self.audio.play('menu_hover')
            elif e.key in (pg.K_RETURN,pg.K_KP_ENTER,pg.K_SPACE):
                index=self.focus if self.focus is not None and self.focus<len(self.buttons) else 0
                self.audio.play('menu_confirm');self.buttons[index][1]();self.buttons=[]
    def draw(self):
        self.buttons=[]
        {'menu':self.menu,'setup':self.setup_screen,'skins':self.skins,'controls':self.controls,
        'items':self.items_screen,'options':self.options_screen,'credits':self.credits,
        'game':self.arena,'pause':self.pause_screen,'result':self.result}[self.state]()
        if self.confirm:self.confirmation()
        if self.toast_time>0:
            self.panel((230,4,740,42));self.text(self.toast,600,12,17,GOLD,center=True)
    def run(self,max_frames=None,screenshot=None):
        frames=0
        while self.running:
            dt=min(self.clock.tick(60)/1000,.05);self.t+=dt;self.toast_time=max(0,self.toast_time-dt)
            sw,sh=self.screen.get_size();scale=min(sw/WIDTH,sh/HEIGHT);dw,dh=int(WIDTH*scale),int(HEIGHT*scale);px,py=(sw-dw)//2,(sh-dh)//2
            mx,my=pg.mouse.get_pos();self.mouse=((mx-px)/scale,(my-py)/scale)
            for e in pg.event.get():
                if e.type==pg.QUIT:self.running=False
                elif e.type==pg.KEYDOWN:self.key_event(e)
                elif e.type==pg.MOUSEMOTION:self.focus=None
                elif e.type==pg.WINDOWFOCUSLOST and self.state=='game':self.pause()
                elif e.type==pg.MOUSEBUTTONDOWN and e.button==3 and self.state=='game':
                    self.match.place_line(self.match.actors[0])
                elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                    for r,fn,label in self.buttons:
                        if r.collidepoint(self.mouse):self.audio.play('menu_confirm');fn();self.buttons=[];break
            if self.state=='game':self.process_game(dt)
            self.draw()
            hot=next((label for r,_,label in self.buttons if r.collidepoint(self.mouse)),None)
            if hot and hot!=self.hover:self.audio.play('menu_hover')
            self.hover=hot
            self.screen.fill((3,12,25));self.screen.blit(pg.transform.smoothscale(self.canvas,(dw,dh)),(px,py));pg.display.flip()
            frames+=1
            if max_frames and frames>=max_frames:
                if screenshot:pg.image.save(self.canvas,screenshot)
                break
        self.save();pg.quit()

INK=art.INK
