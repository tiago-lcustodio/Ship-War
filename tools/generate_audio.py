"""Build reproducible PCM soundtrack assets for the standalone installer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from systems.music import export_all, SCORE_REVISION
from systems.score_cache import prepare_previews

if __name__=='__main__':
    destination=Path(sys.argv[1] if len(sys.argv)>1 else 'build/audio')
    export_all(destination)
    count=prepare_previews(destination/SCORE_REVISION,destination/SCORE_REVISION)
    from systems.music import TRACKS
    if count!=len(TRACKS): raise SystemExit('Failed to package all soundtrack introductions')
