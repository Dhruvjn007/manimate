"""DSA Playlist video: built from script.json by common.dsa_auto."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common.dsa_auto import make_scenes  # noqa: E402

globals().update(make_scenes(__name__, __file__))
