import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deckkit import Deck
import deck_a, deck_b, deck_c, deck_d, deck_e, deck_int
from deck_common import PDR
d = Deck()
deck_a.build(d)
deck_d.build_primary(d)
deck_c.build_mech(d)
def _app(deck):
    deck_e.build_runbook(deck)
    deck_d.build_cad_appendix(deck)
    deck_c.build_drawings_appendix(deck)
    try:
        deck_int.build_appendix(deck)
    except NameError:
        pass
hooks = {'appendix_first': _app}
hooks['after_electrical'] = deck_int.build
deck_b.build(d, hooks)
import re
def _res(txt):
    return re.sub(r"\{#(\w+)\}", lambda m: str(d.keys[m.group(1)]), txt)
for s in d.slides:
    s.notes = _res(s.notes or "")
    for kind, it in s.items:
        if kind == "text":
            for p in it["paras"]:
                p["runs"] = [(_res(t), st) for t, st in p["runs"]]
for i, s in enumerate(d.slides, 1):
    for w in getattr(s, "warn", []):
        print(f"slide {i}: {w}")
d.save_pptx(os.path.join(PDR, "PP_Drone_PDR.pptx"), title="PP Drone - Preliminary Design Review", author="PP Drone project")
d.save_pdf(os.path.join(PDR, "PP_Drone_PDR.pdf"))
print("slides", len(d.slides))
