"""Render the PIC / assembly: view.py gds out.png [x0 y0 x1 y1] [width]"""
import sys, klayout.lay as lay, klayout.db as db
C = [((49,0),"#dff3ee",0),((48,0),"#00b894",0),((3,0),"#c9c9c9",0),((2,0),"#aaaaaa",0),((21,0),"#fcae91",0),((20,0),"#9ecae1",0),((25,0),"#de2d26",5),((24,0),"#3182bd",5),((1,0),"#1a1a1a",0),((102,0),"#7a0177",5),((41,0),"#41ab5d",5),((45,0),"#e6a817",9),((47,0),"#c51b8a",0),((46,0),"#8c6d1f",1),((100,0),"#d95f0e",0),((101,0),"#d7301f",1),((64,0),"#000000",1),((200,0),"#4a1486",6),((202,0),"#d95f0e",1)]
g, o = sys.argv[1:3]; b = list(map(float, sys.argv[3:7])); w = int(sys.argv[7]) if len(sys.argv) > 7 else 1800; v = lay.LayoutView(); v.load_layout(g, True); v.max_hier(); v.clear_layers()
for (l, d), c, p in C:
    q = lay.LayerProperties(); q.source = f"{l}/{d}@1"; q.fill_color = q.frame_color = int(c[1:], 16); q.dither_pattern = p; q.width = 1; v.insert_layer(v.end_layers(), q)
v.set_config("background-color", "#ffffff"); v.set_config("grid-visible", "false"); v.set_config("text-visible", "false"); bb = db.DBox(*b) if b else v.active_cellview().cell.dbbox(); v.zoom_box(bb); v.save_image(o, w, int(w*bb.height()/bb.width()))
