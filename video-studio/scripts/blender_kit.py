"""Shared Blender toolkit for 3D mechanical explainers (references/explainer-3d.md).

Import from a scene script run headless:
    import sys; sys.path.insert(0, r"<skill>/scripts"); from blender_kit import *

Gives: scene setup (Eevee, motion blur, filmic-free colour so neon stays saturated),
materials (metal, copper, paint, glass flow tube, emission), modelling helpers (tube between
points, lathe, convex hull, boolean cut-in-half), glowing flow tubes with sliding chevrons,
turbo wheels, a piston/conrod/crank rig with correct kinematics, a shot-list camera rig
(one framing per caption, eased glides, whips), and a resumable render loop.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector


# ---------------------------------------------------------------- args, scene
def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return dict(zip(argv[::2], argv[1::2]))


def frames_arg(s):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def setup(res=100, samples=32, transparent=False, fps=30, blur=0.5, world=(0.012, 0.013, 0.018)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = res
    sc.render.fps = fps
    sc.render.film_transparent = transparent
    sc.render.use_motion_blur = blur > 0
    sc.render.motion_blur_shutter = blur or 0.5
    sc.eevee.taa_render_samples = samples
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = True
    sc.view_settings.view_transform = "Standard"  # AgX/Filmic wash neon out
    w = bpy.data.worlds.new("world")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*world, 1)
    return sc


# ---------------------------------------------------------------- materials
def mat(name, color, metal=0.0, rough=0.4, emit=None, strength=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if coat and "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = coat
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    return m


def bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


# Flow colours used across the format: hot exhaust, cold intake, escaping air.
HOT, COLD, WHITE_AIR = (1.0, 0.13, 0.0), (0.05, 0.42, 1.0), (0.8, 0.9, 1.0)


def flow_mats(name, rgb):
    """Glass tube + bright chevron pair. Keep emission <= ~1 on the tube: higher clips to yellow/white."""
    tube = mat(f"{name}_tube", rgb, 0.0, 0.1, emit=rgb, strength=1.0, alpha=0.5)
    arrow = mat(f"{name}_arrow", rgb, emit=tuple(min(1.0, c * 0.5 + 0.5) for c in rgb), strength=10)
    return tube, arrow


# ---------------------------------------------------------------- modelling
def collection(name="scene"):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


ROOT = None


def _link(o):
    global ROOT
    if ROOT is None:
        ROOT = collection()
    for c in list(o.users_collection):
        c.objects.unlink(o)
    ROOT.objects.link(o)
    return o


def empty(name="grp", parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    _link(o)
    o.parent = parent
    o.location = loc
    return o


def from_bm(bm, m, name="part", smooth=True, parent=None, subdiv=0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    _link(o)
    if m:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if subdiv:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = subdiv
    o.parent = parent
    return o


def bevel(o, width=0.02, segments=3):
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = width, segments
    b.limit_method = "ANGLE"
    return o


def cylinder(r, depth, m, loc=(0, 0, 0), axis="Z", verts=64, parent=None, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = from_bm(bm, m, "cyl", parent=parent)
    o.location = loc
    o.rotation_euler = {"Z": (0, 0, 0), "Y": (math.pi / 2, 0, 0), "X": (0, math.pi / 2, 0)}[axis]
    return o


def box(size, m, loc=(0, 0, 0), parent=None, bev=0.02):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = from_bm(bm, m, "box", smooth=False, parent=parent)
    o.location = loc
    if bev:
        bevel(o, bev)
    return o


def rod(a, b, r, m, verts=16, parent=None):
    """Cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    o = from_bm(bm, m, "rod", parent=parent)
    o.location = (a + b) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def lathe(profile, m, axis="X", segments=64, parent=None, name="lathe"):
    """Revolve a (radius, position) profile around an axis: housings, pots, nozzles."""
    bm = bmesh.new()
    rings = []
    for k in range(segments):
        a = 2 * math.pi * k / segments
        ring = []
        for r, x in profile:
            y, z = r * math.cos(a), r * math.sin(a)
            co = {"X": (x, y, z), "Z": (y, z, x), "Y": (y, x, z)}[axis]
            ring.append(bm.verts.new(co))
        rings.append(ring)
    for k in range(segments):
        A, B = rings[k], rings[(k + 1) % segments]
        for i in range(len(profile) - 1):
            bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, m, name, parent=parent)
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.04
    return o


def hull(points, m, subdiv=0, parent=None, name="hull"):
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    return from_bm(bm, m, name, subdiv=subdiv, parent=parent)


def cutter(parent=None, size=40, y=0.0):
    """Hidden box removing everything at y < `y` (camera side): the cutaway."""
    c = box((size, size, size), None, (0, y - size / 2, 0), parent=parent, bev=0)
    c.hide_render = True
    c.display_type = "WIRE"
    return c


def cut(o, c, op="DIFFERENCE"):
    mod = o.modifiers.new("cut", "BOOLEAN")
    mod.operation = op
    mod.object = c
    return o


# ---------------------------------------------------------------- flows
def smooth_path(pts, n=20):
    """Catmull-Rom through (x, z) points -> dense (x, z) list."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def chevron_mesh(m, size=1.0):
    bm = bmesh.new()
    for s in (1, -1):
        g = bmesh.ops.create_cube(bm, size=1.0)
        vs = g["verts"]
        bmesh.ops.scale(bm, vec=(0.42 * size, 0.14 * size, 0.12 * size), verts=vs)
        bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=Matrix.Rotation(s * math.radians(45), 3, "Y"))
        bmesh.ops.translate(bm, verts=vs, vec=(-0.14 * size, 0, s * 0.14 * size))
    me = bpy.data.meshes.new("chev")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


class Flow:
    """Glass tube along an (x, z) path at depth y, with chevrons that slide along it.
    update(phase, k): phase in path units (advance it every frame), k = 0..1 visibility/size."""

    def __init__(self, pts, tube_m, arrow_m, parent=None, r=0.42, gap=0.62, y=0.0, size=1.0, tube=True):
        self.pts = smooth_path(pts)
        self.seg = [math.dist(a, b) for a, b in zip(self.pts, self.pts[1:])]
        self.len = sum(self.seg)
        self.gap, self.y = gap, y
        if tube:
            cu = bpy.data.curves.new("flow", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = r
            cu.bevel_resolution = 6
            sp = cu.splines.new("POLY")
            sp.points.add(len(self.pts) - 1)
            for p, (x, z) in zip(sp.points, self.pts):
                p.co = (x, y, z, 1)
            self.tube = bpy.data.objects.new("flow", cu)
            _link(self.tube)
            cu.materials.append(tube_m)
            self.tube.parent = parent
        me = chevron_mesh(arrow_m, size)
        self.arrows = []
        for _ in range(int(self.len / gap) + 1):
            o = bpy.data.objects.new("arrow", me)
            _link(o)
            o.parent = parent
            self.arrows.append(o)

    def at(self, s):
        for (a, b), d in zip(zip(self.pts, self.pts[1:]), self.seg):
            if s <= d:
                u = s / d if d else 0
                return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), math.atan2(b[1] - a[1], b[0] - a[0])
            s -= d
        return None, 0

    def update(self, phase, k=1.0, reverse=False):
        for i, o in enumerate(self.arrows):
            s = (phase % self.gap) + i * self.gap
            if reverse:
                s = self.len - s
            p, a = self.at(s)
            if p is None or k < 0.03 or s < 0:
                o.hide_render = True
                continue
            o.hide_render = False
            o.location = (p[0], self.y, p[1])
            o.rotation_euler = (0, -a + (math.pi if reverse else 0), 0)
            o.scale = (k, k, k)


# ---------------------------------------------------------------- mechanisms
def bladed_wheel(r, length, blades, m, hub_m, axis_x=True, twist=35, parent=None, name="wheel"):
    """Compressor/turbine wheel: a conical hub plus twisted blades, spinning about X."""
    root = empty(name, parent)
    hub = cylinder(r * 0.28, length, hub_m, axis="X", r2=r * 0.12, parent=root)
    hub.rotation_euler = (0, math.pi / 2, 0)
    for i in range(blades):
        arm = empty("blade", root)
        arm.rotation_euler = (2 * math.pi * i / blades, 0, 0)  # around the shaft
        b = box((length * 0.95, 0.04, r * 0.78), m, (0, 0, r * 0.55), parent=arm, bev=0.012)
        b.rotation_euler = (0, 0, math.radians(twist))  # blade pitch
    return root


class PistonRig:
    """Piston + conrod + crank about Y. update(deg): 0 = top dead centre. Rod stays pinned at both ends."""

    def __init__(self, x, crank_z, R, L, bore, piston_m, rod_m, crank_m, parent=None):
        self.R, self.L, self.cz = R, L, crank_z
        self.root = empty("rig", parent, (x, 0, crank_z))
        self.piston = empty("piston", self.root)
        cylinder(bore * 0.98, bore * 0.9, piston_m, parent=self.piston, verts=48)
        for dz in (0.3, 0.2, 0.1):
            cylinder(bore * 0.995, 0.03, rod_m, (0, 0, bore * dz), parent=self.piston, verts=48)
        cylinder(0.12 * bore, bore * 1.2, rod_m, (0, 0, -0.1 * bore), axis="Y", parent=self.piston, verts=16)
        self.rod = empty("rod", self.root)
        box((0.22 * bore, 0.2 * bore, L), rod_m, (0, 0, L / 2), parent=self.rod, bev=0.04 * bore)
        cylinder(0.24 * bore, 0.24 * bore, rod_m, axis="Y", parent=self.rod)
        cylinder(0.18 * bore, 0.24 * bore, rod_m, (0, 0, L), axis="Y", parent=self.rod)
        self.crank = empty("crank", self.root)
        for y in (-0.3 * bore, 0.3 * bore):
            cylinder(R * 1.3, 0.16 * bore, crank_m, (0, y, 0), axis="Y", parent=self.crank, verts=48)
        cylinder(0.14 * bore, 0.8 * bore, rod_m, (0, 0, R), axis="Y", parent=self.crank, verts=16)

    def update(self, deg):
        th = math.radians(deg)
        cx, cz = self.R * math.sin(th), self.R * math.cos(th)
        pin = cz + math.sqrt(self.L ** 2 - cx ** 2)
        self.piston.location = (0, 0, pin)
        self.rod.location = (cx, 0, cz)
        self.rod.rotation_euler = (0, math.atan2(-cx, pin - cz), 0)  # local +Z points at the piston pin
        self.crank.rotation_euler = (0, th, 0)
        return pin


# ---------------------------------------------------------------- camera: one framing per caption
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)  # smootherstep: fast middle, soft ends


class ShotCam:
    """shots: list of (t, loc, target, lens). The camera glides to each framing over `move` s
    (fast eased glide, like the reference), then drifts slowly toward `drift` until the next."""

    def __init__(self, shots, move=0.35, drift=0.04):
        d = bpy.data.cameras.new("cam")
        self.cam = bpy.data.objects.new("cam", d)
        _link(self.cam)
        bpy.context.scene.camera = self.cam
        self.shots, self.move, self.drift = shots, move, drift

    def update(self, t):
        sh = self.shots
        i = max(k for k in range(len(sh)) if sh[k][0] <= t) if t >= sh[0][0] else 0
        t0, loc, tgt, lens = sh[i]
        if i > 0 and t - t0 < self.move:
            _, ploc, ptgt, plens = sh[i - 1]
            u = ease((t - t0) / self.move)
            loc = Vector(ploc).lerp(Vector(loc), u)
            tgt = Vector(ptgt).lerp(Vector(tgt), u)
            lens = plens + (lens - plens) * u
        loc, tgt = Vector(loc), Vector(tgt)
        dt = max(0.0, t - t0 - self.move)
        loc = loc + (tgt - loc).normalized() * self.drift * dt * 3  # slow push-in while text types
        self.cam.location = loc
        self.cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.lens = lens


def area_light(name, loc, target, energy, color=(1, 1, 1), size=4):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.color, ld.size = energy, color, size
    o = bpy.data.objects.new(name, ld)
    _link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------------------------------------------------------------- render loop
def render_frames(handler, out, frames, ext="png", resume=True, fps=30):
    """Call handler(t) on every (sub)frame, render the list of frames, skip existing files."""
    sc = bpy.context.scene

    def on_frame(scene, *_):
        handler((scene.frame_current + scene.frame_subframe) / fps)

    bpy.app.handlers.frame_change_pre.append(on_frame)
    sc.render.image_settings.file_format = "PNG" if ext == "png" else "JPEG"
    if ext == "png":
        sc.render.image_settings.color_mode = "RGBA"
    os.makedirs(out, exist_ok=True)
    for fr in frames:
        path = os.path.join(out, f"{fr:04d}.{ext}")
        if resume and os.path.exists(path):
            continue
        sc.frame_set(fr)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("rendered", path, flush=True)
