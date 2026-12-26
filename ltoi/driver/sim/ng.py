"""Minimal ngspice runner: run a netlist, return requested vectors as numpy arrays."""
import os, subprocess, tempfile, pathlib, shutil
import numpy as np
PDK = os.environ.get("PDK_ROOT_IHP", os.path.expanduser("~/eda/IHP-Open-PDK")) + "/ihp-sg13g2"
MODELS = PDK + "/libs.tech/ngspice/models"
NGSPICE = os.environ.get("NGSPICE", "ngspice")

def run(net, analysis, vecs, pre="", post="", timeout=300, keep=None):
    """_run with retries (tighter tolerance, the other matrix solver, a 10 Gohm shunt): some decks abort at the very first step with the default one"""
    for k, init in enumerate(("", "option reltol=1e-4\n", "sparse", "option rshunt=1e10\n")):
        try: return _run(net, analysis, vecs, pre, post, timeout, keep, init)
        except RuntimeError as e:
            if "transient aborted" not in str(e) or k == 3: raise

def _run(net, analysis, vecs, pre="", post="", timeout=300, keep=None, init=""):
    """net: circuit cards. analysis: control line(s). vecs: ngspice expressions (real).
    Returns array [npts, 1+len(vecs)], first column = sweep."""
    d = tempfile.mkdtemp(prefix="ng_")
    try:
        deck = f"""* auto
{net}
.control
set wr_singlescale
set numdgt=9
option numdgt=9
set num_threads=1
{pre}
{analysis}
{post}
wrdata out.txt {' '.join(vecs)}
quit
.endc
.end
"""
        pathlib.Path(d, "a.cir").write_text(deck)
        if keep: pathlib.Path(keep).write_text(deck)
        ini = pathlib.Path(d, ".spiceinit")
        ini.write_text("set ngbehavior=hsa\nset ng_nomodcheck\n"+("" if init == "sparse" else "option klu\n") + os.environ.get("NG_INIT", "")+("" if init == "sparse" else init))
        p = subprocess.run([NGSPICE, "-b", "a.cir"], cwd=d, capture_output=True, text=True, timeout=timeout)
        f = pathlib.Path(d, "out.txt")
        if not f.exists():
            raise RuntimeError(("transient aborted at the first point: " if "is a scalar" in p.stderr else "")+p.stdout[-3000:]+p.stderr[-3000:])
        x = np.loadtxt(f)
        if post == "linearize":          # linearize pads an aborted run with zeros (its last sample can be non-zero again)
            z = np.flatnonzero(~np.any(x[1:, 1:], axis=1))
            if len(z): raise RuntimeError("transient aborted: zeros from %.4g s" % x[z[0]+1, 0])
        return x
    finally:
        shutil.rmtree(d, ignore_errors=True)

def lib(corner="typ"):
    return f'.lib {MODELS}/cornerHBT.lib hbt_{corner}'
