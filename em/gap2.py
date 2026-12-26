from gap import *
J = [("gap 15, slot 40-100, silicon", 15., (40., 100.), True, 11.7), ("gap 15, slot 20-100, silicon", 15., (20., 100.), True, 11.7), ("gap 15, slot 40-100, LBE", 15., (40., 100.), True, 1.), ("gap 15, slot 20-100, LBE", 15., (20., 100.), True, 1.), ("gap 15, slot 5-200, LBE", 15., (5., 200.), True, 1.), ("gap 25, slot 20-100, LBE", 25., (20., 100.), True, 1.)]
with ThreadPoolExecutor(4) as ex:
    for n, L, C in ex.map(job, J): print("%-42s L %.3f nH/mm  C0 %.1f fF/mm" % (n, L, C), flush=True)
