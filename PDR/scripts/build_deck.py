import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import Deck
import deck_a, deck_b
from deck_common import PDR
d = Deck()
deck_a.build(d)
deck_b.build(d)
for i, s in enumerate(d.slides, 1):
    for w in getattr(s, "warn", []):
        print(f"slide {i}: {w}")
d.save_pptx(os.path.join(PDR, "PP_Drone_PDR.pptx"), title="PP Drone - Preliminary Design Review", author="PP Drone project")
d.save_pdf(os.path.join(PDR, "PP_Drone_PDR.pdf"))
print("slides", len(d.slides))
