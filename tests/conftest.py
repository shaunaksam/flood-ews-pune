import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

for name in ("satpy", "pyresample", "pyresample.geometry"):
    if name not in sys.modules:
        sys.modules[name] = types.ModuleType(name)
sys.modules["satpy"].Scene = object
