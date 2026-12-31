"""Build reproducible PCM soundtrack assets for the standalone installer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from systems.music import export_all

if __name__=='__main__':
    export_all(sys.argv[1] if len(sys.argv)>1 else 'build/audio')
