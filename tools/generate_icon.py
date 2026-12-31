"""Write a multi-resolution Windows ICO using the same procedural window art."""
import io
import struct
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import pygame
from rendering.app_icon import app_icon


def write_icon(path):
    sizes=(16,24,32,48,64,128,256)
    entries=[]
    for size in sizes:
        buffer=io.BytesIO()
        pygame.image.save(app_icon(size),buffer,"icon.png")
        entries.append((size,buffer.getvalue()))
    position=6+16*len(entries)
    with open(path,"wb") as output:
        output.write(struct.pack("<HHH",0,1,len(entries)))
        for size,data in entries:
            dimension=size if size<256 else 0
            output.write(struct.pack("<BBBBHHII",dimension,dimension,0,0,1,32,len(data),position))
            position+=len(data)
        for _,data in entries:
            output.write(data)


if __name__=="__main__":
    target=Path(sys.argv[1] if len(sys.argv)>1 else "build/ship-war.ico")
    target.parent.mkdir(parents=True,exist_ok=True)
    write_icon(target)
    print(target)
