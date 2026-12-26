"""Official metal DRC tables on overlapping x windows of the filled EIC (the merged ground mesh makes the full-chip spacing rules very slow). Markers within 6 um of a cut line are discarded; windows overlap by 40 um, so every place is checked away from a cut."""
import klayout.db as db, os, subprocess, re, glob, xml.etree.ElementTree as ET, collections; from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); O = H+"/out/drcwin"; os.makedirs(O, exist_ok=True); ly = db.Layout(); ly.read(H+"/out/eic_fill.gds"); t = ly.top_cell(); bb = t.dbbox(); W, OV = 700., 40.; xs = []; x = bb.left
while x < bb.right: xs.append((x, min(x+W+OV, bb.right))); x += W
for i, (a, b) in enumerate(xs): c = ly.clip(t.cell_index(), db.DBox(a, bb.bottom, b, bb.top)); n = db.Layout(); n.dbu = ly.dbu; q = n.create_cell("win"); q.copy_tree(ly.cell(c)); n.write(f"{O}/w{i}.gds")
P = os.path.expanduser("~/eda/IHP-Open-PDK"); env = dict(os.environ, PDK_ROOT=P, PDK="ihp-sg13g2", PATH="/Applications/KLayout/klayout.app/Contents/MacOS:"+os.environ["PATH"])
def run(j): i, tb = j; r = subprocess.run(["nice", "-n", "15", os.path.expanduser("~/eda/venv/bin/python"), P+"/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py", f"--path={O}/w{i}.gds", "--topcell=win", f"--run_dir={O}/r{i}_{tb}", "--run_mode=flat", "--mp=1", "--density_thr=1", f"--table={tb}"], env=env, capture_output=True, text=True); return j, len(glob.glob(f"{O}/r{i}_{tb}/*{tb}.lyrdb"))
J = [(i, tb) for tb in ("metal1", "metaln") for i in range(len(xs))]; bad = collections.Counter(); ex = {}; ok = 0
with ThreadPoolExecutor(int(os.environ.get("NP", 4))) as pool:
    for (i, tb), n in pool.map(run, J):
        ok += n > 0; a, b = xs[i]
        for f in glob.glob(f"{O}/r{i}_{tb}/*.lyrdb"):
            for it in ET.parse(f).getroot().iter("item"):
                v = it.find("values/value").text; c = [float(q) for q in re.findall(r"\(?(-?[\d.]+),-?[\d.]+", v.split(":", 1)[1])]; cut = [e for e in (a, b) if bb.left+1 < e < bb.right-1]
                if any(min(abs(q-e) for q in c) < 6 for e in cut): continue
                k = it.findtext("category").strip("'"); bad[k] += 1; ex.setdefault(k, (i, v[:120]))
        print("window", i, tb, "finished" if n else "NO REPORT", dict(bad), flush=True)
print("reports", ok, "of", len(J), "| violations away from the cuts", sum(bad.values()), ex)
