import os, sys, traceback
f = os.environ["PPD_SCRIPT"]
try:
    exec(compile(open(f).read(), f, "exec"), {"__name__": "__main__", "__file__": f})
except Exception:
    traceback.print_exc()
