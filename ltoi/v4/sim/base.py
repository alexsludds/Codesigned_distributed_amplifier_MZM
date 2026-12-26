import time, sys; sys.argv = sys.argv[:1]
from tapscan0 import *; from abt import f, fmt
D = asbuilt(); t = time.time(); print("SerDes %.0f GHz" % (rx.FTX/1e9), fmt(f(D)), "%.0f s" % (time.time()-t))
r = tran(D, dt=.4e-12, probes=[f"v(r{s}{i})" for i in range(12) for s in "pn"]); i = r["t"] > 300e-12; x = r["x"][i]; print("rail swing pp per pillar", np.ptp(x, 0).round(2))
