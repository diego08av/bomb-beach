"""Supplied illustrated screens with live values and real interactive regions."""
from pathlib import Path
import pygame as pg
from .model import NAMES

def lettering(sheet,rect):
    """Extract the already-painted cream lettering, without drawing new type."""
    cell=sheet.subsurface(rect).copy().convert_alpha()
    mask=pg.mask.from_threshold(cell,(255,240,190,255),(110,110,110,255))
    alpha=mask.to_surface(setcolor=(255,255,255,255),unsetcolor=(255,255,255,0))
    cell.blit(alpha,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    bounds=cell.get_bounding_rect()
    return cell.subsurface(bounds).copy() if bounds.w else cell

class PaintedUI:
    def __init__(self,root):
        root=Path(root)/'assets/painted/ui'
        self.screens={name:pg.image.load(str(root/f'{name}.png')).convert() for name in ('menu','controls','pause')}
        sheet=pg.image.load(str(root/'screens-atlas.png')).convert()
        w,h=sheet.get_width()//2,sheet.get_height()//2
        for name,col,row in [('victory',0,0),('defeat',1,0),('skins',0,1),('setup',1,1)]:
            self.screens[name]=sheet.subsurface((col*w,row*h,w,h)).copy()
        sheet=pg.image.load(str(root/'components.png')).convert_alpha()
        boxes={'gold':(8,150,368,165),'blue':(392,150,368,165),'green':(776,150,368,165),
               'red':(1160,150,368,165),'panel':(6,542,371,441),'paper':(400,550,352,425),
               'header':(772,677,376,150),'card':(1168,552,352,421)}
        self.parts={name:sheet.subsurface(rect).copy() for name,rect in boxes.items()}
        self.cache={};self.placements={}
        for name in ('menu','setup','skins','items','controls','options-audio','options-video','options-keys',
                     'victory','defeat','result-local','result-draw'):
            path=root/f'{name}-hd.png'
            if path.exists():self.screens[name]=pg.image.load(str(path)).convert()
        labelpath=root/'labels-hd.png'
        self.labels=[]
        if labelpath.exists():
            sheet=pg.image.load(str(labelpath)).convert()
            # The generated lettering has optical row spacing; crop its real bands.
            bands=(0,.112,.217,.315,.407,.495,.585,.675,.765,.855,1)
            for row in range(10):
                for col in range(4):
                    w,h=sheet.get_size()
                    self.labels.append(lettering(sheet,(round(col*w/4),round(bands[row]*h),round((col+1)*w/4)-round(col*w/4),round(bands[row+1]*h)-round(bands[row]*h))))
        sheet=pg.image.load(str(root/'hud-labels.png')).convert();w,h=sheet.get_size()
        self.hud_labels=[lettering(sheet,(round(c*w/6),round(r*h/4),round((c+1)*w/6)-round(c*w/6),round((r+1)*h/4)-round(r*h/4))) for r in range(4) for c in range(6)]
        self.player_cards=[]
        for name in ('lucas','isa','duda'):
            image=pg.image.load(str(root/f'hud-{name}.png')).convert_alpha()
            image=image.subsurface(image.get_bounding_rect(min_alpha=80)).copy()
            self.player_cards.append(pg.transform.smoothscale(image,(390,115)))
        sheet=pg.image.load(str(root/'result-labels.png')).convert();w,h=sheet.get_size()
        self.result_labels=[lettering(sheet,(round(c*w/4),round(r*h/4),round((c+1)*w/4)-round(c*w/4),round((r+1)*h/4)-round(r*h/4))) for r in range(4) for c in range(4)]
        sheet=pg.image.load(str(root/'result-buttons.png')).convert_alpha();w,h=sheet.get_size()
        self.result_buttons=[]
        for top in (.065,.377,.690):
            cell=sheet.subsurface((round(w*.045),round(top*h),round(w*.91),round(h*.284))).copy()
            self.result_buttons.append(cell.subsurface(cell.get_bounding_rect(min_alpha=80)).copy())
    def draw(self,name,canvas):
        image=self.screens[name];w,h=canvas.get_size();scale=min(w/image.get_width(),h/image.get_height())
        rect=pg.Rect(0,0,round(image.get_width()*scale),round(image.get_height()*scale));rect.center=(w//2,h//2)
        canvas.fill((10,49,91));canvas.blit(self.scaled(name,image,rect.size),rect)
        self.placements[name]=(rect,scale)
    def rect(self,name,rect):
        origin,scale=self.placements[name]
        x,y,w,h=rect
        return pg.Rect(round(origin.x+x*scale),round(origin.y+y*scale),round(w*scale),round(h*scale))
    def scaled(self,key,image,size):
        key=(key,tuple(size))
        if key not in self.cache:self.cache[key]=pg.transform.smoothscale(image,size)
        return self.cache[key]
    def part(self,canvas,name,rect):
        rect=pg.Rect(rect);image=self.parts[name]
        key=('part',name,rect.size)
        if key not in self.cache:
            # Nine slices keep painted corners intact when the panel changes size.
            if name in ('panel','paper','card'):
                source=image;sw,sh=source.get_size();edge=min(34,rect.w//4,rect.h//4)
                result=pg.Surface(rect.size,pg.SRCALPHA)
                sx=(0,34,sw-34,sw);sy=(0,34,sh-34,sh)
                dx=(0,edge,rect.w-edge,rect.w);dy=(0,edge,rect.h-edge,rect.h)
                for y in range(3):
                    for x in range(3):
                        piece=source.subsurface((sx[x],sy[y],sx[x+1]-sx[x],sy[y+1]-sy[y]))
                        result.blit(pg.transform.scale(piece,(dx[x+1]-dx[x],dy[y+1]-dy[y])),(dx[x],dy[y]))
            else:result=pg.transform.scale(image,rect.size)
            self.cache[key]=result
        canvas.blit(self.cache[key],rect)

def hotspot(a,name,label,rect,action):a.image_button(label,a.ui.rect(name,rect),action)
def live(a,name,text,xy,size=20,align='center'):
    rect=a.ui.rect(name,(*xy,1,1));image=a.font(size).render(str(text))
    x=rect.x-image.get_width() if align=='right' else rect.x-image.get_width()//2 if align=='center' else rect.x
    a.canvas.blit(image,(x,rect.y))

def field_text(a,name,text,box,size=24):
    """Center the visible bitmap pixels, rather than the font's transparent margins."""
    target=a.ui.rect(name,box)
    while True:
        image=a.font(size).render(str(text))
        bounds=image.get_bounding_rect(min_alpha=32)
        if bounds.w<=target.w-16 and bounds.h<=target.h-12 or size<=10:break
        size-=1
    image=image.subsurface(bounds)
    a.canvas.blit(image,image.get_rect(center=target.center))



def change(a,key,values,step):
    current=a.setup[key];a.setup[key]=values[(values.index(current)+step)%len(values)]

def select_mode(a,mode):
    a.setup['mode']=mode
    if mode==2:a.setup['bots']=min(2,a.setup['bots'])

def begin_selection(a,start=False):
    required=range(1 if a.setup['mode']==0 else 2)
    a.skin_queue=[p for p in required if not a.skin_confirmed[p]] if start else [0,1]
    if start and not a.skin_queue:a.new_match();return
    a.skin_draft=[a.setup['skin0'],a.setup['skin1']]
    a.skin_player=a.skin_queue[0];a.skin_action='start' if start else 'menu'
    a.skin_return='setup' if start else 'menu';a.go('skins')

def confirm_skin(a):
    a.setup[f'skin{a.skin_player}']=a.skin_draft[a.skin_player]
    a.skin_confirmed[a.skin_player]=True;a.save()
    if a.skin_queue:a.skin_queue.pop(0)
    if a.skin_queue:
        a.skin_player=a.skin_queue[0];a.focus=None
    elif a.skin_action=='start':a.new_match()
    else:a.go('menu')

def skins(a):
    name='skins';a.ui.draw(name,a.canvas);p=a.skin_player;chosen=a.skin_draft[p]
    for i,x in enumerate((153,465,777)):
        rect=pg.Rect(x,249,268,378)
        if i==chosen:
            pg.draw.rect(a.canvas,(255,216,44),rect,4,border_radius=24)
            painted_value(a,36+p,(x+100,235,70,39))
        hd_hit(a,NAMES[i].upper(),rect,lambda i=i:a.skin_draft.__setitem__(p,i))
    hd_hit(a,'VOLTAR',(211,679,309,70),lambda:a.go(a.skin_return))
    hd_hit(a,'CONFIRMAR',(674,679,318,70),lambda:confirm_skin(a))

def result_presentation(m):
    """Resolve individual outcomes before choosing their illustrated screen."""
    humans=[p for p in m.actors if not p.bot]
    draw=m.end_reason=='draw'
    statuses=tuple('draw' if draw else 'winner' if p.id==m.result else 'loser' for p in humans)
    screen='result-local' if len(humans)==2 else 'result-draw' if draw else 'victory' if statuses[0]=='winner' else 'defeat'
    action=2 if m.end_reason=='defeat' else 1 if m.finished else 0
    qualifier=11 if draw else 10 if all(s=='loser' for s in statuses) else (9 if m.finished else 8) if len(humans)==2 else 13 if m.finished else 12
    return {'screen':screen,'humans':humans,'statuses':statuses,'action':action,'qualifier':qualifier}

def result_word(a,index,rect):
    target=pg.Rect(rect);image=a.ui.result_labels[index]
    scale=min(target.w/image.get_width(),target.h/image.get_height())
    size=(max(1,round(image.get_width()*scale)),max(1,round(image.get_height()*scale)))
    image=a.ui.scaled(('result-label',index),image,size)
    a.canvas.blit(image,image.get_rect(center=target.center))

def result(a):
    m=a.match;view=result_presentation(m);name=view['screen'];a.ui.draw(name,a.canvas)
    if name=='result-local':
        result_word(a,view['qualifier'],(260,166,680,35))
        for p,actor in enumerate(view['humans']):
            cx=353+p*492
            result_word(a,{'winner':0,'loser':1,'draw':2}[view['statuses'][p]],(cx-145,315,290,35))
            image=a.sprite(actor.skin,size=3.8)
            if view['statuses'][p]=='loser':image=image.copy();image.set_alpha(175)
            a.canvas.blit(image,image.get_rect(midbottom=(cx,511)))
            a.hud_word(19+actor.skin,(cx-100,515,200,24))
            a.hud_number(m.wins[actor.id],447+p*492,552,28,center=True)
        primary=(175,654,410,94);menu_rect=(623,654,402,94)
    else:
        actor=view['humans'][0]
        qualifier=(330,187,530,36) if name=='victory' else (320,207,560,34) if name=='defeat' else (320,196,560,34)
        result_word(a,view['qualifier'],qualifier)
        a.hud_word(19+actor.skin,(180,310,280,38))
        image=a.sprite(actor.skin,size=6)
        if name=='defeat':image=image.copy();image.set_alpha(175)
        a.canvas.blit(image,image.get_rect(midbottom=(322,588)))
        rows=(375,438,501,564) if name=='victory' else (391,451,512,573) if name=='defeat' else (392,448,502,557)
        values=(actor.placed,actor.crates_destroyed,actor.pickups,f'{int(m.elapsed)//60:02}:{int(m.elapsed)%60:02}')
        for value,y in zip(values,rows):a.hud_number(value,970,y-13,26,center=True,dark=name=='result-draw')
        primary=(164,652,420,94) if name=='victory' else (194,660,389,85) if name=='defeat' else (176,645,410,94)
        menu_rect=(629,652,402,94) if name=='victory' else (621,660,375,85) if name=='defeat' else (640,645,389,94)
    image=a.ui.result_buttons[view['action']]
    a.canvas.blit(a.ui.scaled(('result-button',view['action']),image,primary[2:]),primary[:2])
    hd_hit(a,('PRÓXIMA RODADA','REVANCHE','TENTAR NOVAMENTE')[view['action']],primary,a.next_round)
    hd_hit(a,'MENU',menu_rect,lambda:a.go('menu'))

def pause(a):
    name='pause';a.arena();a.overlay()
    # Keep the real frozen arena behind the supplied pause panel.
    source=a.ui.screens[name];crop=pg.Rect(412,95,840,780)
    scale=min(960/crop.w,740/crop.h)
    target=pg.Rect(0,0,round(crop.w*scale),round(crop.h*scale));target.center=(600,400)
    origin=pg.Rect(round(target.x-crop.x*scale),round(target.y-crop.y*scale),round(source.get_width()*scale),round(source.get_height()*scale))
    a.ui.placements[name]=(origin,scale)
    a.canvas.blit(a.ui.scaled('pause-panel',source.subsurface(crop),target.size),target)
    actions=[('CONTINUAR',self_fn(a,'resume')),('REINICIAR',lambda:a.ask('restart')),
             ('CONTROLES',lambda:a.pause_page('controls')),('OPÇÕES',lambda:a.pause_page('options')),
             ('SAIR PARA O MENU',lambda:a.ask('menu'))]
    for (label,action),y in zip(actions,(346,435,522,611,698)):
        hotspot(a,name,label,(597,y,473,77),action)

def self_fn(a,name):return getattr(a,name)



# High resolution illustrated screens. Every static label belongs to the PNG.
# Values below are cropped from an ImageGen lettering sheet, never system fonts.
def painted_value(a,index,rect):
    target=pg.Rect(rect);image=a.ui.labels[index]
    scale=min((target.w-12)/image.get_width(),(target.h-12)/image.get_height())
    size=(max(1,round(image.get_width()*scale)),max(1,round(image.get_height()*scale)))
    image=a.ui.scaled(('label',index),image,size)
    a.canvas.blit(image,image.get_rect(center=target.center))

def hd_hit(a,label,rect,action):a.image_button(label,rect,action)

def menu(a):
    a.ui.draw('menu',a.canvas)
    for label,rect,state in [('JOGAR',(703,282,327,80),'setup'),('SKINS',(707,378,322,74),'skins'),
                             ('OPÇÕES',(707,469,322,74),'options'),('SAIR',(707,561,322,75),'exit')]:
        hd_hit(a,label,rect,lambda state=state:a.open_menu(state))

def options(a):
    tab=a.options_tab;name='options-'+tab;a.ui.draw(name,a.canvas)
    tabs={'audio':[(183,229,272,64),(465,229,270,64),(745,229,272,64)],
          'video':[(146,207,307,64),(455,207,292,64),(748,207,304,64)],
          'keys':[(184,176,266,60),(466,176,266,60),(748,176,273,60)]}[tab]
    def switch(value):a.options_tab=value;a.pending=None;a.focus=None
    for rect,key in zip(tabs,('audio','video','keys')):hd_hit(a,key,rect,lambda key=key:switch(key))
    if tab=='audio':
        for i,key in enumerate(('master','music','sfx')):
            y=330+i*89
            hd_hit(a,'DIMINUIR '+key,(581,y,65,52),lambda key=key:a.volume(key,-.1))
            hd_hit(a,'AUMENTAR '+key,(918,y,65,52),lambda key=key:a.volume(key,.1))
            value=round(a.options[key]*100);index=11 if value==45 else max(0,min(10,round(value/10)))
            painted_value(a,index,(691,y+2,184,48))
        back=(189,644,301,65);reset=(570,644,445,65)
    elif tab=='video':
        values=(12 if a.options['fullscreen'] else 13,[14,15,16][a.options['resolution']],12 if a.options['shake'] else 13)
        for i,(index,action) in enumerate(zip(values,(a.toggle_fullscreen,a.resolution,lambda:a.toggle('shake')))):
            y=309+i*92;hd_hit(a,('TELA CHEIA','RESOLUÇÃO','TREMOR')[i],(606,y,412,57),action)
            painted_value(a,index,(627,y+3,325,51))
        back=(201,629,269,66);reset=(574,629,426,66)
    else:
        for p in range(2):
            for j in range(5):
                rect=pg.Rect(388+p*479,317+j*49,142,40)
                hd_hit(a,f'P{p+1} TECLA {j}',rect,lambda p=p,j=j:setattr(a,'pending',(p,j)))
                if a.pending==(p,j):
                    pg.draw.rect(a.canvas,(255,204,65),rect,3,border_radius=8)
                    painted_value(a,39,rect)
                else:
                    image=a.font(18).render(a.key_label(a.options['keys'][p][j]))
                    bounds=image.get_bounding_rect();image=image.subsurface(bounds)
                    if image.get_width()>rect.w-12:image=pg.transform.smoothscale(image,(rect.w-12,image.get_height()))
                    a.canvas.blit(image,image.get_rect(center=rect.center))
        back=(185,632,302,64);reset=(596,632,423,64)
    hd_hit(a,'VOLTAR',back,a.back);hd_hit(a,'RESTAURAR PADRÕES',reset,a.reset_options)

def setup(a):
    a.ui.draw('setup',a.canvas)
    for mode,y in enumerate((231,319,403)):
        rect=pg.Rect(114,y,385,72)
        if a.setup['mode']==mode:pg.draw.rect(a.canvas,(255,239,141),rect,3,border_radius=19)
        hd_hit(a,('1 JOGADOR (VS BOTS)','2 JOGADORES (LOCAL)','2 JOGADORES + BOTS')[mode],rect,lambda mode=mode:select_mode(a,mode))
    s=a.setup
    fields=[('map',[0,1],[17,18]),('bots',[1,2] if s['mode']==2 else [1,2,3],[20,21] if s['mode']==2 else [20,21,22]),
            ('difficulty',[0,1,2],[23,24,25]),('minutes',[2,3,5],[26,27,28]),('rounds',[1,3,5],[29,30,31]),('lives',[1,3],[32,33])]
    for i,(key,values,labels) in enumerate(fields):
        y=234+i*58
        index=19 if s['mode']==1 and key=='bots' else labels[values.index(s[key])]
        painted_value(a,index,(818,y+4,227,42))
        if s['mode']==1 and key in ('bots','difficulty'):continue
        for x,step in ((777,-1),(1063,1)):
            hd_hit(a,key+str(step),(x,y,27,45),lambda key=key,values=values,step=step:change(a,key,values,step))
        hd_hit(a,key,(813,y,245,45),lambda key=key,values=values:change(a,key,values,1))
    hd_hit(a,'VOLTAR',(191,644,332,73),lambda:a.go('menu'))
    hd_hit(a,'INICIAR',(672,644,333,73),lambda:begin_selection(a,True))
    def help_page():a.return_to='setup';a.state='controls'
    hd_hit(a,'COMO JOGAR',(111,500,390,110),help_page)

def controls(a):
    a.ui.draw('controls',a.canvas)
    hd_hit(a,'VOLTAR',(118,667,199,57),a.back)
    hd_hit(a,'ITENS',(898,667,182,57),lambda:setattr(a,'state','items'))
