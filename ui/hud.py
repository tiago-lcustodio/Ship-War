"""Compact instrument panel, keeping the original 34px/100px playfield bounds."""
from functools import lru_cache
import math
import pygame
from rendering.portraits import nihl_portrait, portrait_state
from rendering.trade_art import equipment_icon
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, BOTTOM_PANEL_HEIGHT
from game_data import LEVELS, PRIMARY_WEAPONS, SECONDARY_WEAPONS, DEFENSE_MODULES


class RetroHUD:
    def __init__(self):
        self.font=pygame.font.SysFont("couriernew",14,bold=True)
        self.small_font=pygame.font.SysFont("couriernew",12,bold=True)
        self.tiny_font=pygame.font.SysFont("couriernew",10,bold=True)
        self._text = lru_cache(maxsize=160)(self._render_text)
        self.portraits={state:nihl_portrait(state,72) for state in
                        ("normal","focused","hit","wounded","critical")}
        self.top=pygame.Surface((SCREEN_WIDTH,34),pygame.SRCALPHA)
        self.top.fill((9,19,27,220))
        pygame.draw.line(self.top,(68,108,121),(0,33),(SCREEN_WIDTH,33),1)
        self.bottom=pygame.Surface((SCREEN_WIDTH,BOTTOM_PANEL_HEIGHT))
        self.bottom.fill((12,23,32))
        pygame.draw.line(self.bottom,(85,145,145),(0,0),(SCREEN_WIDTH,0),2)
        for x in (91,480):
            pygame.draw.line(self.bottom,(51,76,87),(x,7),(x,92),1)

    def get_mood(self,player):
        return portrait_state(player.hp,player.max_hp,player.invulnerable_timer)

    def special_suffix(self,config):
        return " *" if config.get("special",False) else ""

    def _render_text(self,style,text,color):
        return getattr(self,style).render(text,True,color)

    def label(self,screen,text,color,x,y,style="small_font",max_width=None,right=False):
        image=self._text(style,text,color)
        if max_width and image.get_width()>max_width:
            image=pygame.transform.smoothscale(image,(max_width,max(1,round(image.get_height()*max_width/image.get_width()))))
        rect=image.get_rect(topright=(x,y)) if right else image.get_rect(topleft=(x,y))
        screen.blit(image,rect)
        return rect

    @staticmethod
    def segments(screen,x,y,width,filled,total,color):
        total=max(1,int(total))
        for i in range(total):
            left=x+(i*width)//total
            right=x+((i+1)*width)//total
            pygame.draw.rect(screen,color if i<filled else (45,61,73),
                             (left,y,max(1,right-left-2),5),border_radius=1)

    def draw(self,screen,player,level_number,nav_core_parts,nav_chips=0,remaining=None):
        screen.blit(self.top,(0,0))
        hull_color=(244,116,91) if player.hp<=player.max_hp*.34 else (130,235,174)
        self.label(screen,f"HULL {player.hp}/{player.max_hp}",hull_color,10,3)
        self.segments(screen,10,22,116,player.hp,player.max_hp,hull_color)
        shield=(100,195,250)
        if player.shield_capacity:
            self.label(screen,f"SHIELD {player.shield_points}/{player.shield_capacity}",shield,142,3)
            self.segments(screen,142,22,112,player.shield_points,player.shield_capacity,shield)
        else:
            self.label(screen,"SHIELD --",(116,139,151),142,8)
        self.label(screen,f"CR {player.money}",(245,215,110),269,8,max_width=110)
        self.label(screen,f"{level_number:02d}  {LEVELS[level_number]['name']}",(230,235,230),
                   SCREEN_WIDTH-10,3,max_width=320,right=True)
        if remaining is not None:
            seconds=max(0,math.ceil(remaining))
            timer=f"{seconds//60:02d}:{seconds%60:02d}"
            self.label(screen,timer,(125,221,219),SCREEN_WIDTH-10,18,style="tiny_font",right=True)

        y=SCREEN_HEIGHT-BOTTOM_PANEL_HEIGHT
        screen.blit(self.bottom,(0,y))
        mood=self.get_mood(player)
        screen.blit(self.portraits[mood],(10,y+5))
        self.label(screen,"NIHL",(161,210,201),32,y+81,style="tiny_font")
        primary=PRIMARY_WEAPONS[player.primary_id]
        secondary=SECONDARY_WEAPONS[player.secondary_id]
        defense=DEFENSE_MODULES[player.defense_id]
        if not player.secondary_id:
            secondary_status="NONE"
        elif player.secondary_timer<=0:
            secondary_status=secondary["name"]+self.special_suffix(secondary)+"  [READY]"
        else:
            secondary_status=secondary["name"]+self.special_suffix(secondary)+f"  [{player.secondary_timer:.1f}s]"
        rows=[
            ("ship",getattr(player,"ship_id",0),"SHIP",player.ship_name,(205,217,220)),
            ("primary",player.primary_id,"PRIMARY",primary["name"]+self.special_suffix(primary),(122,222,238)),
            ("secondary",player.secondary_id,"SECONDARY",secondary_status,(230,192,110)),
            ("defense",player.defense_id,"DEFENSE",defense["name"]+self.special_suffix(defense),(167,205,252)),
        ]
        for i,(kind,item_id,label,name,color) in enumerate(rows):
            yy=y+5+i*22
            screen.blit(equipment_icon(kind,item_id,19),(99,yy))
            self.label(screen,label,(131,153,165),124,yy+3,style="tiny_font",max_width=76)
            self.label(screen,name,color,202,yy+2,max_width=264)
        self.label(screen,f"NAV CORE {nav_core_parts}/3",(124,232,196),492,y+8)
        self.segments(screen,492,y+24,125,nav_core_parts,3,(124,232,196))
        self.label(screen,f"NAV CHIPS {nav_chips}",(110,206,239),492,y+36)
        if player.overheat_timer>0:
            self.label(screen,f"OVERHEAT {player.overheat_timer:.1f}s",(255,127,84),492,y+55)
        elif "overheat_after" in primary:
            self.label(screen,f"HEAT {player.overheat_shots}/{primary['overheat_after']}",(235,192,100),492,y+55)
        self.label(screen,"* SECRET EQUIPMENT",(144,151,174),492,y+80,style="tiny_font")
