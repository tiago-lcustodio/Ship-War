"""Cached procedural merchant portraits and equipment illustrations."""
from functools import lru_cache
from zlib import crc32
import math
import pygame
from rendering.ships import ship_surface


@lru_cache(maxsize=96)
def merchant_portrait(species, mood, name="", width=110, height=140):
    if species not in ("gray","reptilian","mantid") or mood not in ("happy","sad","angry"):
        raise ValueError("Unknown merchant species or mood")
    s=pygame.Surface((160,200))
    d=pygame.draw
    palettes={"gray":((148,174,159),(83,115,104),(193,211,194)),
              "reptilian":((114,145,92),(52,85,61),(159,182,119)),
              "mantid":((156,153,91),(86,104,63),(192,193,128))}
    base,shade,highlight=palettes[species]
    seed=crc32(name.encode())
    coat=((77,95,120),(109,82,74),(91,112,94),(105,93,123))[seed%4]
    s.fill((17,29,36))
    for y in range(12,195,13):
        d.line(s,(26,43,51),(4,y),(155,y))
    d.rect(s,(74,99,108),(1,1,158,198),2)
    d.polygon(s,coat,[(4,199),(13,171),(49,148),(111,148),(147,171),(156,199)])
    d.polygon(s,(34,48,57),[(49,150),(80,177),(111,150),(99,185),(80,194),(61,185)])
    d.line(s,(187,166,102),(20,178),(43,166),4)
    d.circle(s,(225,189,104),(132,178),5)
    d.rect(s,shade,(65,130,30,32),border_radius=7)
    if species=="gray":
        head=[(80,12),(44,16),(24,35),(17,63),(23,99),(43,128),(80,153),(117,128),(137,99),(143,63),(136,35),(116,16)]
    elif species=="reptilian":
        head=[(80,10),(53,21),(28,41),(21,74),(32,104),(46,134),(80,150),(114,134),(128,104),(139,74),(132,41),(107,21)]
        for x,y in ((36,30),(58,17),(80,7),(102,17),(124,30)):
            d.polygon(s,shade,[(x-9,y+17),(x,y-4),(x+9,y+17)])
    else:
        head=[(80,25),(47,32),(34,59),(35,92),(58,118),(62,140),(80,152),(98,140),(102,118),(125,92),(126,59),(113,32)]
        for side in (-1,1):
            d.lines(s,highlight,False,[(80+side*20,41),(80+side*35,19),(80+side*44,6)],4)
            d.circle(s,base,(80+side*44,6),4)
    d.polygon(s,shade,head)
    inner=[(round(80+(x-80)*.91),round(81+(y-81)*.94)) for x,y in head]
    d.polygon(s,base,inner)
    d.ellipse(s,highlight,(45,30,70,25))
    d.polygon(s,shade,[(112,43),(132,64),(125,102),(111,125),(80,148),(104,115)])
    for side in (-1,1):
        def pts(ls):
            return [(80+side*x,y) for x,y in ls]
        brow=83 if mood=="angry" else 73 if mood=="sad" else 70
        if species=="gray":
            d.polygon(s,(13,22,29),pts([(9,brow+9),(27,66),(55,70),(57,91),(39,105),(19,102)]))
            d.line(s,(105,145,151),(80+side*30,77),(80+side*46,78),3)
        elif species=="reptilian":
            d.polygon(s,shade,pts([(9,brow),(26,62),(55,70),(55,96),(29,104)]))
            d.polygon(s,(210,174,74),pts([(13,brow+4),(30,75),(51,78),(43,94),(25,97)]))
            d.line(s,(20,26,27),(80+side*31,78),(80+side*31,94),4)
            for j in range(3):
                d.arc(s,shade,(80+side*49-7,103+j*8,14,8),0,math.pi,2)
        else:
            d.ellipse(s,(47,60,47),(80+side*33-21,55,42,45))
            d.ellipse(s,(99,139,100),(80+side*33-16,59,32,31))
            for dx,dy in ((-8,-6),(2,-11),(8,4),(-4,8)):
                d.circle(s,(136,170,125),(80+side*33+dx,74+dy),2)
            d.lines(s,shade,False,pts([(14,111),(25,130),(7,143)]),5)
        # Brow shape communicates mood even in the small card.
        d.lines(s,shade,False,pts([(10,brow),(30,brow-9 if mood!="angry" else brow-15),(53,brow-7)]),3)
    if species!="mantid":
        for x in (74,86):
            d.ellipse(s,shade,(x-3,114,6,3))
    if mood=="happy":
        mouth=[(63,129),(71,135),(80,137),(89,135),(97,129)]
    elif mood=="sad":
        mouth=[(63,138),(71,132),(80,130),(89,132),(97,138)]
    else:
        mouth=[(64,135),(73,132),(87,132),(96,135)]
    d.lines(s,(40,57,48),False,mouth,3)
    # Distinct merchant badges/marks keyed to the displayed name.
    for i in range(1+seed%3):
        d.circle(s,shade,(36+i*7,112+((seed>>i)&3)*2),2)
    return pygame.transform.smoothscale(s,(width,height))


@lru_cache(maxsize=64)
def equipment_icon(kind, item_id=0, size=34):
    s=pygame.Surface((100,100),pygame.SRCALPHA)
    d=pygame.draw
    d.rect(s,(23,37,46),(1,1,98,98),border_radius=12)
    d.rect(s,(77,103,114),(1,1,98,98),3,border_radius=12)
    alloy=(139,162,174)
    if kind=="ship":
        art=ship_surface(item_id,86)
        s.blit(art,art.get_rect(center=(50,50)))
    elif kind=="primary":
        color=[(98,208,236),(120,226,245),(132,223,242),(245,160,75),(235,209,99),(116,241,160),(219,143,250)][item_id]
        xs=(35,65) if item_id==2 else (25,50,75) if item_id==4 else (50,)
        for x in xs:
            barrel=13 if len(xs)>1 else 26 if item_id in (3,6) else 18
            d.rect(s,alloy,(x-barrel//2,18,barrel,57),border_radius=4)
            d.rect(s,(44,60,73),(x-barrel//2+2,38,barrel-4,44),border_radius=4)
            d.rect(s,color,(x-4,22,8,31),border_radius=3)
        if item_id==1:
            d.line(s,color,(28,72),(72,72),5)
        elif item_id==5:
            d.polygon(s,color,[(50,7),(61,26),(50,43),(39,26)])
        elif item_id==6:
            d.circle(s,color,(50,65),19,4)
        d.rect(s,alloy,(29,75,42,8),border_radius=3)
    elif kind=="secondary":
        color=(239,161,77) if item_id==1 else (161,197,251)
        if item_id==0:
            d.circle(s,alloy,(50,50),24,5);d.line(s,alloy,(32,68),(68,32),5)
        elif item_id==1:
            for x in (34,66):
                d.polygon(s,alloy,[(x,13),(x+10,32),(x+10,76),(x-10,76),(x-10,32)])
                d.rect(s,color,(x-6,55,12,16))
                d.polygon(s,color,[(x-5,78),(x+5,78),(x,89)])
        elif item_id==2:
            d.circle(s,alloy,(50,52),30);d.circle(s,(105,230,166),(50,52),22)
            d.rect(s,alloy,(42,11,16,16),border_radius=3)
            d.circle(s,(210,255,218),(43,45),8)
        elif item_id in (3,4):
            for r in (15,27,39):
                d.circle(s,color if item_id==3 else (108,228,199),(50,50),r,4)
            d.polygon(s,alloy,[(50,24),(62,43),(43,49),(56,75),(34,53),(47,43)])
            if item_id==4:
                d.rect(s,alloy,(41,41,18,18),border_radius=3)
        else:
            d.lines(s,(145,191,255),False,[(18,23),(46,42),(32,48),(67,55),(53,64),(82,78)],7)
            for pos in ((18,23),(82,78),(67,55)):
                d.circle(s,(219,239,255),pos,6)
    elif kind=="defense":
        if item_id==0:
            d.circle(s,alloy,(50,50),24,5);d.line(s,alloy,(32,68),(68,32),5)
        elif item_id in (1,2,5):
            color=(101,205,234) if item_id!=5 else (201,138,250)
            pts=[(50,12),(80,25),(74,63),(50,85),(26,63),(20,25)]
            d.polygon(s,(49,82,103),pts);d.lines(s,color,True,pts,5)
            if item_id==2:
                d.lines(s,color,True,[(50,27),(66,35),(62,59),(50,70),(38,59),(34,35)],4)
            if item_id==5:
                d.circle(s,color,(50,49),15,5);d.line(s,color,(33,67),(67,31),4)
        elif item_id==3:
            for x in (19,51):
                for y in (22,53):
                    d.rect(s,alloy,(x,y,27,25),border_radius=3)
                    d.line(s,(242,178,101),(x+4,y+5),(x+23,y+5),4)
        else:
            d.rect(s,alloy,(20,23,60,56),border_radius=10)
            d.rect(s,(71,183,133),(27,30,46,42),border_radius=6)
            d.rect(s,(223,248,229),(44,36,12,30))
            d.rect(s,(223,248,229),(35,45,30,12))
    elif kind=="hull":
        d.polygon(s,alloy,[(50,15),(82,32),(79,68),(50,86),(21,68),(18,32)])
        d.lines(s,(49,70,85),True,[(50,26),(70,37),(68,61),(50,74),(32,61),(30,37)],5)
        d.line(s,(118,231,175),(50,62),(50,38),6);d.line(s,(118,231,175),(38,50),(62,50),6)
    elif kind=="nav_chip":
        d.rect(s,alloy,(23,23,54,54),border_radius=5)
        d.rect(s,(40,87,94),(30,30,40,40),border_radius=4)
        d.polygon(s,(143,247,233),[(50,34),(65,50),(50,66),(35,50)],3)
        for p in range(30,76,14):
            d.line(s,alloy,(p,15),(p,23),4);d.line(s,alloy,(p,77),(p,85),4)
    else:
        raise ValueError("Unknown equipment type")
    return pygame.transform.smoothscale(s,(size,size))
