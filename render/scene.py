"""3-D render of the driver chip on the photonic chip, built from the real GDS shapes with the real layer heights.
~/eda/blender/bin/python render/scene.py PIC.gds EIC.gds OUT.png VIEW [samples] [width]
VIEW  hero      light-input end                 end    driver chip ends, modulator runs on      (BOND=1: chips joined, else lifted apart)
      bond      close-up of the pillars         undercut  chip sawn through an undercut cavity
      cell      one head cell, all layers       hbt    its transistors
CAM='(position), (aim), lens' overrides the camera; FOC='(point), f-number' the focus. 1 unit = 100 um. Not to scale: the width of the light, the lift when BOND is not set."""
import sys, os, json, math, random, bpy, numpy as np, klayout.db as db; from mathutils import Vector
PIC, EIC, OUT, VIEW = sys.argv[1:5]; SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 64; WX = int(sys.argv[6]) if len(sys.argv) > 6 else 1280; U = .01
CLOSE = VIEW in ('undercut', 'cell', 'hbt'); BOND = CLOSE or VIEW == 'bond' or bool(os.environ.get('BOND')); GAP = 15. if BOND else 230.
FAR = VIEW in ('end', 'undercut'); J_ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(EIC)), 'eic.json'))); XR, X6 = J_['box'][2], [x for n, x, y in J_['pillars'] if n == 'CP6'][0]          # right edge of the driver chip, head cell 6 (the one shown close up)
CUT = float(os.environ.get('CUT', XR+228)); dE, dC = (XR-6455)*U, (X6-1167)*U          # undercut: chip sawn at x = CUT (must lie inside an opening of layer 48); shifts of the end view and of the cell views
WIN = dict(undercut=(CUT-1300, -700, CUT, 700), cell=(X6-147, -260, X6+153, 260), hbt=(X6-67, -110, X6+73, 110)).get(VIEW)          # only this part of the chips is built, um
CAMS = dict(hero=((-13.6, -11.2, 10.4), (9.0, .6, -1.2), 37) if BOND else ((-13.2, -10.8, 9.8), (9.8, 1.5, -.6), 40), end=((86.5+dE, -11., 11.), (64.5+dE, 1., -.2), 40), bond=((-5.2, -4.6, 2.6), (.3, .3, -.1), 42),
            undercut=((CUT*U+3.1, -1.75, 1.25), (CUT*U-.7, .08, -.13), 42), cell=((11.12+dC, -.92, 1.02), (11.685+dC, -.015, .3), 58), hbt=((11.52+dC, -.42, .72), (11.672+dC, -.13, .345), 50))
HP, HA, HL = eval(os.environ['CAM']) if 'CAM' in os.environ else CAMS[VIEW]
FP, FN = eval(os.environ['FOC']) if 'FOC' in os.environ else dict(hero=((4., -1., 1.), 2.2), end=((68.+dE, -1., .5), 2.4), bond=((-1.1, -1.2, .16), 1.4), undercut=((CUT*U, -.2, 0.), 2.), cell=((11.67+dC, -.13, .35), 4.), hbt=((11.67+dC, -.14, .35), 11.))[VIEW]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def mat(n, col, metal=0., rough=.4, emit=0., coat=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes["Principled BSDF"].inputs; i["Base Color"].default_value = (*col, 1); i["Metallic"].default_value = metal; i["Roughness"].default_value = rough; i["Coat Weight"].default_value = coat
    if emit: i["Emission Color"].default_value = (*col, 1); i["Emission Strength"].default_value = emit
    return m
def clear(n, tint, ior=1.3, body=0., col=(.3, .5, .8)):
    """see-through without bending the view: tinted transparency, surface reflection, a little body colour"""
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; [N.remove(q) for q in list(N)]
    t, g, d, f, a, b, o = [N.new("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "BsdfDiffuse", "Fresnel", "MixShader", "MixShader", "OutputMaterial")]
    t.inputs[0].default_value = (*tint, 1); g.inputs["Roughness"].default_value = .06; d.inputs[0].default_value = (*col, 1); f.inputs[0].default_value = ior; a.inputs[0].default_value = body
    h, k = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = -1.; k.inputs[2].default_value = 1.; w = N.new("ShaderNodeMath"); w.operation = "MULTIPLY"          # reflect at outer faces only
    for x, y in ((h.outputs["Backfacing"], k.inputs[0]), (k.outputs[0], w.inputs[0]), (f.outputs[0], w.inputs[1]), (t.outputs[0], a.inputs[1]), (d.outputs[0], a.inputs[2]), (w.outputs[0], b.inputs[0]), (a.outputs[0], b.inputs[1]), (g.outputs[0], b.inputs[2]), (b.outputs[0], o.inputs[0])): L.new(x, y)
    return m
def raw(n, V, F, m, smooth=False):
    e = bpy.data.meshes.new(n); e.from_pydata(V, [], F); e.update(); o = bpy.data.objects.new(n, e); S.collection.objects.link(o); e.materials.append(m)
    if smooth: e.polygons.foreach_set("use_smooth", np.ones(len(e.polygons), bool))
    return o
def mesh(n, polys, z0, z1, m):
    """extrude hole-free polygons (um) from z0 to z1"""
    V, F = [], []
    for p in polys:
        k, b = len(p), len(V); V += [(x*U, y*U, z0*U) for x, y in p]+[(x*U, y*U, z1*U) for x, y in p]; F += [tuple(range(b+k, b+2*k)), tuple(range(b+k-1, b-1, -1))]+[(b+i, b+(i+1) % k, b+k+(i+1) % k, b+k+i) for i in range(k)]
    return raw(n, V, F, m) if V else None
class G:
    def __init__(s, f, flip=False): s.l = db.Layout(); s.l.read(f); s.t = s.l.top_cell(); s.f = flip
    def r(s, *k):
        r = db.Region(s.t.begin_shapes_rec(s.l.layer(*k))).merged(); r = r.transformed(db.Trans(db.Trans.M0)) if s.f else r
        return r & db.Region(db.DBox(*WIN).to_itype(s.l.dbu)) if WIN else r
    def p(s, r):
        """pieces without holes, counter-clockwise"""
        return [[(a.x*s.l.dbu, a.y*s.l.dbu) for a in q.each_point_hull()][::-1] for q in (r.decompose_trapezoids_to_region() if any(a.holes() for a in r.each()) else r).each()]
def box(n, x0, y0, x1, y1, z0, z1, m):
    if WIN: x0, y0, x1, y1 = max(x0, WIN[0]), max(y0, WIN[1]), min(x1, WIN[2]), min(y1, WIN[3])
    return mesh(n, [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], z0, z1, m) if x1 > x0 and y1 > y0 else None
P, E = G(PIC), G(EIC, True)
# --- materials
AU = mat("gold", (1., .63, .22), 1., .24); AUD = mat("gold, lower metal", (.85, .42, .16), 1., .3); CU = mat("copper", (.95, .36, .18), 1., .2); AL = mat("top metal 2", (.93, .80, .60), 1., .25); AL1 = mat("top metal 1", (.55, .62, .80), 1., .3)
SUB = mat("silicon", (.055, .075, .12), .25, .42); SAW = mat("sawn silicon", (.11, .15, .23), .1, .5); CAV = mat("cavity wall", (.03, .34, .40), .1, .4); SI = mat("silicon slab", (.10, .30, .55), .2, .25); OX = clear("oxide", (.90, .96, 1.), 1.1, .02, (.2, .5, .8)); BODY = clear("driver chip", (.90, .94, 1.), 1.12, .02); FL = mat("floor", (.006, .008, .014), .2, .32); PN = [mat("p side", (.95, .10, .25), 0., .4, .5), mat("n side", (.05, .30, 1.), 0., .4, .6)]
# --- photonic chip: z = 0 is the top of the buried oxide (2 um), Metal1 1.1-1.6, Metal2 3.4-6.2 um. Undercut = isotropic etch, 40 um reach from every opening in layer 48
bb = P.t.dbbox(P.l.layer(64, 0)); X0, X1 = (max(bb.left, WIN[0]), min(bb.right, WIN[2])) if WIN else (bb.left, bb.right); ZS, ZB, ZT, RU, YC = -2., -140., 6.2, 40., 150.; g = 1. if CLOSE else 2.5
def openings():
    """distance from the nearest oxide opening on a grid, um (all openings, also those outside the window)"""
    xs, ys = np.linspace(X0, X1, int(round((X1-X0)/g))+1), np.linspace(-YC, YC, int(round(2*YC/g))+1); dx, dy = xs[1]-xs[0], ys[1]-ys[0]; D = np.full((len(xs), len(ys)), 1e9); s = db.Region(P.t.begin_shapes_rec(P.l.layer(48, 0))).merged()
    for q in s.each():
        b = q.bbox().to_dtype(P.l.dbu); i0, i1 = np.searchsorted(xs, (b.left-RU-1, b.right+RU+1)); j0, j1 = np.searchsorted(ys, (b.bottom-RU-1, b.top+RU+1))
        if i1 > i0: u = np.maximum(np.maximum(b.left-xs[i0:i1], xs[i0:i1]-b.right), 0.)[:, None]; v = np.maximum(np.maximum(b.bottom-ys[j0:j1], ys[j0:j1]-b.top), 0.)[None]; D[i0:i1, j0:j1] = np.minimum(D[i0:i1, j0:j1], np.hypot(u, v))
    return xs, ys, D
xs, ys, D = openings(); Z = ZS-np.sqrt(np.maximum(RU**2-D**2, 0.)); nx, ny = Z.shape; Xg, Yg = np.meshgrid(xs, ys, indexing="ij"); I = np.arange(nx*ny).reshape(nx, ny)
top = raw("silicon top", np.stack([Xg.ravel()*U, Yg.ravel()*U, Z.ravel()*U], 1).tolist(), np.stack([I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()], 1).tolist(), SUB, True); top.data.materials.append(CAV); top.data.polygons.foreach_set("material_index", (np.minimum(D[:-1, :-1], D[1:, 1:]) < RU).ravel().astype(np.int32))
for i in (0, nx-1): raw("silicon end", [(xs[i]*U, y*U, ZB*U) for y in ys]+[(xs[i]*U, y*U, z*U) for y, z in zip(ys, Z[i])], [(j, j+1, ny+j+1, ny+j) for j in range(ny-1)], SAW if VIEW == 'undercut' else SUB)
for y0, y1 in ((bb.bottom, -YC), (YC, bb.top)):
    box("silicon", X0, y0, X1, y1, ZB, ZS, SUB)
    if VIEW == 'undercut': raw("sawn", [((X1+.02)*U, y*U, z*U) for y, z in ((y0, ZB), (y1, ZB), (y1, ZS), (y0, ZS))], [(0, 1, 2, 3)], SAW)
ox = db.Region(db.DBox(X0, bb.bottom, X1, bb.top).to_itype(P.l.dbu))-P.r(48, 0); mesh("oxide", P.p(ox), ZS, ZT-.15, OX)
mesh("slab", P.p(P.r(3, 0)), 0., .3, SI); mesh("m1", P.p(P.r(41, 0)), 1.1, 1.6, AUD); mesh("m2", P.p(P.r(45, 0)), 3.4, ZT, AU); mesh("open", P.p(P.r(46, 0)), ZT, ZT+.3, AL); mesh("P", P.p(P.r(21, 0)), .3, .6, PN[0]); mesh("N", P.p(P.r(20, 0)), .3, .6, PN[1])
if CLOSE: mesh("contacts", P.p(P.r(40, 0)), .3, 1.1, AUD); mesh("vias", P.p(P.r(44, 0)), 1.6, 3.4, AUD)
# --- light: the drawn guides, widened; amplitude levels run along both arms
LM = [mat(f"light{i}", (1., .16+.05*i, .02+.02*i), 0., .5, e) for i, e in enumerate((1.2, 3., 6., 11.) if FAR or VIEW == 'bond' or CLOSE else (3., 7., 13., 22.))]; random.seed(4)
core = P.r(1, 0); core = core-core.sized(-3000).sized(3000); lit = core.sized(700 if CLOSE else 900); T = [[] for _ in LM]; xj = P.t.dbbox(P.l.layer(20, 0))
for x in np.arange(bb.left, bb.right, 55.):
    k = 2 if x < xj.left else random.randrange(4)
    if WIN and not WIN[0]-55 < x < WIN[2]: continue
    for s, b in ((1, (0, 60)), (-1, (-60, 0))): T[k if s > 0 or x < xj.left else 3-k] += P.p(lit & db.Region(db.DBox(x, b[0], x+55, b[1]).to_itype(P.l.dbu)))
[mesh(f"light{i}", t, .2, 3., m) for i, (t, m) in enumerate(zip(T, LM))]
# --- pillars
def cyl(x, y, r, z0, z1, m): return mesh("pillar", [[(x+r*math.cos(a), y+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 49)[:-1]]], z0, z1, m)
SN = mat("solder", (.80, .82, .86), 1., .3); zb = ZT+GAP
for q in db.Region(E.t.begin_shapes_rec(E.l.layer(9, 35))).merged().each():
    c = q.bbox().center(); x, y = c.x*E.l.dbu, -c.y*E.l.dbu; h1, h2 = (9., 13.2) if BOND else (26., 32.)
    if WIN and not (WIN[0]+10 < x < WIN[2]-10 and WIN[1]+10 < y < WIN[3]-10): continue
    cyl(x, y, 10, zb-h1, zb, CU); cyl(x, y, 9.4 if not BOND else 10.6, zb-h2, zb-h1, SN); cyl(x, y, 11, ZT, ZT+2, CU)
# --- driver chip, flipped: IHP SG13G2 stack counted upwards from the face of TopMetal2; the transistors sit 13.8 um above it, then the silicon
W_ = mat("tungsten", (.62, .64, .68), 1., .35); M1, M2, M3, M4, M5 = [mat(f"metal{i+1}", c, 1., .3) for i, c in enumerate(((.62, .27, .11), (.96, .70, .36), (.80, .84, .92), (.45, .60, .92), (.70, .56, .86)))]
CAPT = mat("mim plate", (.05, .30, 1.), 0., .4, .6); ACT = mat("active silicon", (.05, .55, .50), .1, .3, .12); POLY = mat("polysilicon", (.80, .16, .30), .1, .35, .1); EM = mat("emitter", (1., .42, .05), 0., .4, 14.)
STACK = [((134, 0), 0., 3., AL), ((126, 0), 5.8, 7.8, AL1), ((36, 0), 8.45, 8.6, CAPT), ((67, 0), 8.65, 9.14, M5), ((50, 0), 9.68, 10.17, M4), ((30, 0), 10.71, 11.2, M3), ((10, 0), 11.74, 12.23, M2), ((8, 0), 12.77, 13.19, M1), ((5, 0), 13.6, 13.8, POLY), ((1, 0), 13.83, 14.1, ACT)]
if CLOSE and VIEW != 'undercut': STACK += [((133, 0), 3., 5.8, W_), ((125, 0), 7.8, 8.65, W_), ((66, 0), 9.14, 9.68, W_), ((49, 0), 10.17, 10.71, W_), ((29, 0), 11.2, 11.74, W_), ((19, 0), 12.23, 12.77, W_), ((6, 0), 13.19, 13.83, W_), ((33, 0), 14.1, 14.35, EM), ((156, 0), 14.1, 14.35, EM)]
for k, a, b, m in STACK:
    r = E.r(*k)-E.r(k[0], 23) if k == (126, 0) else E.r(*k)
    if not CLOSE and k[0] in (67, 50, 30, 10, 8, 1): r = r.with_area(0, int(2500/E.l.dbu**2), False)          # wide shots: ground planes of the lower metals left out, they would hide the pillars and the light
    mesh("eic %d/%d" % k, E.p(r), zb+a, zb+b, m)
eb = E.t.dbbox(E.l.layer(39, 4))
if VIEW not in ('cell', 'hbt'): box("driver", eb.left, eb.bottom, eb.right, eb.top, zb-.3, zb+64, BODY)          # cell, hbt: silicon taken off
bpy.ops.mesh.primitive_plane_add(size=600, location=(40, 0, ZB*U-.02)); bpy.context.object.data.materials.append(FL)
# --- light rig, camera
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.012, .02, .045, 1); W.node_tree.nodes["Background"].inputs[1].default_value = 1.6
def area(loc, at, sx, sy, e, col):
    if FAR: loc, at = [(63.+(dE if VIEW == 'end' else 0)-q[0], q[1], q[2]) for q in (loc, at)]          # same light rig, turned to the other end
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; o = bpy.data.objects.new("a", l); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(o)
area((10, 28, 22), (15, 0, 0), 70, 16, 5000 if FAR else 14000, (.55, .72, 1.)); area((-22, -14, 16), (8, 0, 0), 18, 18, 6500, (1., .82, .62)); area((70, -10, 30), (45, 0, 0), 60, 20, 10000, (.75, .62, 1.))
if VIEW == 'undercut': xc = 63-CUT*U; area((xc-3.3, -2.5, 2.), (xc+.6, 0, -.3), 3., 2., 90, (1., .86, .7)); area((xc-4.3, .6, -.1), (xc+.6, 0, -.25), 1.5, .8, 45, (.6, .95, 1.))          # onto the sawn face
C = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", C); S.collection.objects.link(o); S.camera = o
o.location = HP; o.rotation_euler = (Vector(HA)-Vector(HP)).to_track_quat("-Z", "Y").to_euler(); C.lens = HL; C.clip_start = .01; C.clip_end = 1000; C.dof.use_dof = True; C.dof.focus_distance = (Vector(FP)-Vector(HP)).length; C.dof.aperture_fstop = FN
S.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
for d in pr.devices: d.use = d.type == "METAL"
S.cycles.device = "GPU"; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 12; S.cycles.transparent_max_bounces = 48; S.render.resolution_x = WX; S.render.resolution_y = WX*9//16; S.view_settings.view_transform = "AgX"; S.view_settings.exposure = dict(cell=-.5, hbt=.1).get(VIEW, .5); S.view_settings.look = "AgX - Medium High Contrast"
S.render.filepath = OUT; S.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("rendered", OUT)
