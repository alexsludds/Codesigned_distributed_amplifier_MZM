from optj3 import *; import optj3; from family import rec
rc = json.load(open("family.json"))["recipe"]; optj3.imp2 = lambda v, s=1.: rec(rc, 1.17); r, R = perf5(dict(d1=.55, h1=.15, d2=1.6), fine=True, full=True); print({k: round(float(q), 3) for k, q in r.items()}, R["Cy"].round(), R["C"].round(), (KR*R["Rs"]).round(1))
