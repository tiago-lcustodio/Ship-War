"""Independent persisted audio controls with keyboard and mouse navigation."""
import pygame
from settings import SCREEN_WIDTH,SCREEN_HEIGHT
from rendering.interface_art import menu_backdrop


class AudioScene:
    def __init__(self,game):
        self.game=game; self.selected=0
        self.background=menu_backdrop(SCREEN_WIDTH,SCREEN_HEIGHT)
        self.title=pygame.font.SysFont('couriernew',44,bold=True)
        self.font=pygame.font.SysFont('couriernew',23,bold=True)
        self.small=pygame.font.SysFont('couriernew',15)
        self.rows=[pygame.Rect(115,235+i*70,490,54) for i in range(4)]

    def activate(self,direction=1):
        sound=self.game.sound
        if self.selected<2:
            sound.adjust(('music_volume','effects_volume')[self.selected],direction*.1)
            sound.play('select')
        elif self.selected==2:
            sound.toggle_mute(); sound.play('confirm')
        else: self.game.show_menu()

    def handle_event(self,event):
        if event.type==pygame.KEYDOWN:
            if event.key==pygame.K_ESCAPE: self.game.show_menu()
            elif event.key==pygame.K_UP: self.selected=(self.selected-1)%4
            elif event.key==pygame.K_DOWN: self.selected=(self.selected+1)%4
            elif event.key in (pygame.K_LEFT,pygame.K_RIGHT) and self.selected<2:
                self.activate(-1 if event.key==pygame.K_LEFT else 1)
            elif event.key in (pygame.K_RETURN,pygame.K_SPACE): self.activate()
        elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            for i,rect in enumerate(self.rows):
                if rect.collidepoint(event.pos):
                    self.selected=i
                    if i<2:
                        key=('music_volume','effects_volume')[i]
                        value=max(0.,min(1.,round((event.pos[0]-380)/190,1)))
                        self.game.sound.adjust(key,value-getattr(self.game.sound,key))
                        self.game.sound.play('select')
                    else: self.activate()
                    break

    def update(self,dt): pass

    def draw(self,screen):
        screen.blit(self.background,(0,0)); overlay=pygame.Surface(screen.get_size(),pygame.SRCALPHA)
        overlay.fill((4,10,18,175)); screen.blit(overlay,(0,0))
        def center(text,font,y,color=(226,235,235)):
            image=font.render(text,True,color); screen.blit(image,image.get_rect(center=(SCREEN_WIDTH//2,y)))
        center('AUDIO',self.title,115,(250,225,160))
        sound=self.game.sound
        labels=('MUSIC','SOUND FX','MUTE: '+('ON' if sound.muted else 'OFF'),'BACK')
        for i,(label,rect) in enumerate(zip(labels,self.rows)):
            selected=i==self.selected; color=(245,206,111) if selected else (170,195,204)
            pygame.draw.rect(screen,(19,34,45),rect,border_radius=6)
            pygame.draw.rect(screen,color,rect,2,border_radius=6)
            image=self.font.render(label,True,color); screen.blit(image,(rect.x+18,rect.centery-image.get_height()//2))
            if i<2:
                value=(sound.music_volume,sound.effects_volume)[i]
                bar=pygame.Rect(380,rect.centery-5,190,10)
                pygame.draw.rect(screen,(48,67,76),bar,border_radius=4)
                if value: pygame.draw.rect(screen,color,(bar.x,bar.y,round(bar.w*value),bar.h),border_radius=4)
                pct=self.small.render(f'{value:.0%}',True,color); screen.blit(pct,(323,rect.centery-8))
        center('UP / DOWN  •  LEFT / RIGHT  •  ENTER',self.small,567)
        center('F10: MUTE FROM ANY SCREEN  •  ESC: BACK',self.small,592)
        if not sound.enabled: center('Audio device unavailable',self.small,620,(235,150,105))
