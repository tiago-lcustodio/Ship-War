import io
import struct
import tempfile
import unittest
from pathlib import Path
import pygame
from rendering.app_icon import app_icon
from tools.generate_icon import write_icon


class AppIconTests(unittest.TestCase):
    def test_window_art(self):
        icon=app_icon(64)
        self.assertEqual(icon.get_size(),(64,64))
        self.assertEqual(icon.get_at((0,0)).a,0)
        self.assertGreater(icon.get_at((32,32)).a,0)
        self.assertIs(icon,app_icon(64))

    def test_multiresolution_ico(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"ship-war.ico"
            write_icon(path)
            data=path.read_bytes()
        self.assertEqual(struct.unpack_from("<HHH",data), (0,1,7))
        for i,expected in enumerate((16,24,32,48,64,128,256)):
            w,h,_,_,planes,bits,length,start=struct.unpack_from("<BBBBHHII",data,6+16*i)
            self.assertEqual((w or 256,h or 256,planes,bits),(expected,expected,1,32))
            image=pygame.image.load(io.BytesIO(data[start:start+length]),"icon.png")
            self.assertEqual(image.get_size(),(expected,expected))
