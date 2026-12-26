"""Exports the O-band cells of the Luxtelligence ltoi300 kit (MIT licence, github.com/Luxtelligence/lxt_pdk_gf, commit d16db6a) that the modulator uses -> kit_cells.gds and kit_ports.json. Run with PYTHONPATH on the kit."""
import json, os, gdsfactory as gf, ltoi300; from ltoi300 import cells as c; ltoi300.PDK.activate() if hasattr(ltoi300, "PDK") else None; H = os.path.dirname(os.path.abspath(__file__))
t = gf.Component("kit_cells"); O = {}
for n in ("mmi1x2_oband", "mmi2x2_oband", "edge_coupler_oband"):
    q = getattr(c, n)(); r = t.add_ref(q); b = q.dbbox(); O[n] = dict(cell=q.name, box=[b.left, b.bottom, b.right, b.top], ports={p.name: dict(x=p.dcenter[0], y=p.dcenter[1], w=p.dwidth, a=p.orientation) for p in q.ports}); print(n, O[n])
w = getattr(c, "terminated_mzm_2x2mmi_oband")(); w.write_gds(H+"/data/kit_mzm.gds"); print("mzm", w.dbbox(), [(str(l), a) for l, a in ((l, w.area(l)) for l in w.layers)])
t.write_gds(H+"/kit_cells.gds"); json.dump(O, open(H+"/kit_ports.json", "w"), indent=1)
