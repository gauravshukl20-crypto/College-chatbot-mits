import sys
sys.path.insert(0, 'app')
from main import DOCS, EMBS

print(f"DOCS loaded: {len(DOCS) if DOCS else 0}")
print(f"EMBS: {type(EMBS)}")
if EMBS is not None:
    print(f"EMBS shape: {EMBS.shape if hasattr(EMBS, 'shape') else 'No shape'}")
    print(f"EMBS size: {EMBS.size if hasattr(EMBS, 'size') else 'No size'}")
