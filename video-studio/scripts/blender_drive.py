"""Cars driving through a real 3D world in Cycles (references/car-films.md).

Inspect a downloaded model BEFORE using it (opens with scripts disabled, changes nothing):
    blender -b --factory-startup --disable-autoexec -P blender_drive.py -- --inspect model.blend
Self-check of the driving maths (no render):
    blender -b --factory-startup -P blender_drive.py -- --selftest

In a scene script:
    import sys; sys.path.insert(0, r"<skill>/scripts"); from blender_drive import *
    sc = cycles(1920, 804, samples=128)
    car = rig_car(body_objs, {"FL": [...], "FR": [...], "RL": [...], "RR": [...]}, calipers={"FL": [...]})
    drive(car, path_points, speed=14, frames=90)                # metres, m/s
    cam = mounted_cam(car, (-3.2, 1.6, 0.7), (1.5, 0.6, 0.6), lens=20)
    render_seq("out/shots/s03", range(1, 91))
The model must first be at real scale (metres), nose towards +X, up +Z, tyres on z = 0.

Everything is KEYFRAMED with one continuous wheel angle. Rotations set from a frame handler, or
wrapped at 360 degrees, give wheels that never blur.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MODEL_EXT = {".glb": "import_scene.gltf", ".gltf": "import_scene.gltf", ".fbx": "import_scene.fbx", ".obj": "wm.obj_import"}


# ---------------------------------------------------------------- assets
def load(path):
    """Append every object of a .blend, or import glb/gltf/fbx/obj. Returns the new objects."""
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o and not o.users_collection:
                bpy.context.scene.collection.objects.link(o)
    else:
        mod, op = MODEL_EXT[ext].split(".")
        getattr(getattr(bpy.ops, mod), op)(filepath=path)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]


def bounds(objs):
    """World-space (min, max) of the meshes in objs."""
    bpy.context.view_layer.update()  # bound_box and matrix_world are stale right after an edit
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))


def inspect(path):
    if path.lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        objs = list(bpy.data.objects)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = load(path)
    drivers = sum(len(b.animation_data.drivers) for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.armatures)
                  for b in coll if b.animation_data)
    print(f"SAFETY  scripts={len(bpy.data.texts)} {[t.name for t in bpy.data.texts]}  drivers={drivers}  "
          f"libraries={[lib.filepath for lib in bpy.data.libraries]}")
    missing = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
    print(f"IMAGES  {len(bpy.data.images)}, missing: {missing}")
    meshes = [o for o in objs if o.type == "MESH"]
    if meshes:
        lo, hi = bounds(meshes)
        print("SIZE    x %.2f  y %.2f  z %.2f  (a sports car is about 4.4 x 1.9 x 1.2 m)" % tuple(hi - lo))
    print(f"MESHES  {len(meshes)}, {sum(len(o.data.polygons) for o in meshes):,} faces")
    for o in sorted(meshes, key=lambda o: -len(o.data.polygons))[:80]:
        a, b = bounds([o])
        print(f"  {o.name:40.40} {len(o.data.polygons):>8}  centre {tuple(round(v, 2) for v in (a + b) / 2)}"
              f"  size {tuple(round(v, 2) for v in b - a)}  {[m.name for m in o.data.materials if m][:4]}")


# ---------------------------------------------------------------- rig
def _empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.empty_display_size = parent, loc, 0.2
    return o


def _attach(objs, parent):
    bpy.context.view_layer.update()
    group = set(objs)
    for o in objs:
        if o.parent in group:
            continue  # keeps its place under an object that is being attached
        m = o.matrix_world.copy()
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.matrix_basis = parent.matrix_world.inverted() @ m


def rig_car(body, wheels, calipers=None):
    """root (path) > body (suspension) and root > steer > spin for each of FL FR RL RR.
    Calipers steer with the wheel but don't spin."""
    root = _empty("car_root")
    car = {"root": root, "body": _empty("car_body", root), "steer": {}, "spin": {}}
    _attach(body, car["body"])
    hubs = {}
    for k, objs in wheels.items():
        lo, hi = bounds(objs)
        hubs[k] = (lo + hi) / 2
        car["radius_" + k] = (hi.z - lo.z) / 2
        car["steer"][k] = _empty("steer_" + k, root, hubs[k])
        car["spin"][k] = _empty("spin_" + k, car["steer"][k])
        _attach(objs, car["spin"][k])
        _attach((calipers or {}).get(k, []), car["steer"][k])
    car["wheelbase"] = abs(hubs["FL"].x - hubs["RL"].x)
    return car


# ---------------------------------------------------------------- driving
def _resample(points, step=0.1):
    """Catmull-Rom through the points, then evenly spaced by distance."""
    p = [Vector((*q, 0.0)) if len(q) == 2 else Vector(q) for q in points]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    fine = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        n = max(2, int((c - b).length / step * 2))
        for j in range(n):
            t = j / n
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(p[-2])
    out, carry = [fine[0]], 0.0
    for a, b in zip(fine, fine[1:]):
        seg = (b - a).length
        at = step - carry
        while at <= seg:
            out.append(a.lerp(b, at / seg))
            at += step
        carry = (carry + seg) % step
    return out


def drive(car, points, speed, frames, start=1, fps=None, offset=0.0, bounce=0.004, roll=0.006, pitch=0.004):
    """Keyframe the car along points. speed: m/s, or a function of seconds. offset: metres already driven.
    bounce (m) is road texture (gravel 0.02, tarmac 0.004); roll/pitch are radians per m/s2."""
    fps = fps or bpy.context.scene.render.fps
    step = 0.1
    path = _resample(points, step)
    fn = speed if callable(speed) else (lambda t: speed)
    length = (len(path) - 1) * step

    def at(s):
        s = min(max(s / step, 0), len(path) - 1.001)
        i = int(s)
        return path[i].lerp(path[i + 1], s - i)

    def heading(s):
        d = at(s + 0.5) - at(s - 0.5)
        return math.atan2(d.y, d.x), math.atan2(d.z, Vector((d.x, d.y)).length)

    dist, prev_yaw = offset, None
    objs = [car["root"], car["body"], *car["steer"].values(), *car["spin"].values()]
    for o in objs:
        o.rotation_mode = "XYZ"
    root, body = car["root"], car["body"]
    for i in range(frames + 1):  # one extra key so the last frame still has motion blur
        t, f = i / fps, start + i
        if dist > length - 0.5:
            raise ValueError(f"path is {length:.1f} m, the car runs off it at frame {f}: lengthen it or slow down")
        v = fn(t)
        acc = (fn(t + 0.05) - fn(max(0, t - 0.05))) / (0.1 if t >= 0.05 else 0.05 + t)
        yaw, slope = heading(dist)
        if prev_yaw is not None:  # unwrap, or a turn through 180 degrees spins the car for one frame
            yaw = prev_yaw + math.remainder(yaw - prev_yaw, math.tau)
        prev_yaw = yaw
        a, b = heading(dist - 1)[0], heading(dist + 1)[0]
        curv = math.remainder(b - a, math.tau) / 2
        root.location, root.rotation_euler = at(dist), (0, -slope, yaw)
        # ponytail: three sines, not real suspension; swap in sampled terrain heights for off-road close-ups
        body.location.z = bounce * (math.sin(dist * 1.9) + 0.6 * math.sin(dist * 4.3 + 1) + 0.3 * math.sin(dist * 9.1 + 2)) / 1.9
        body.rotation_euler = (roll * v * v * curv, -pitch * acc, 0)
        for k, o in car["steer"].items():
            o.rotation_euler.z = math.atan(car["wheelbase"] * curv) if k[0] == "F" else 0
            car["spin"][k].rotation_euler.y = dist / car["radius_" + k]
        for o in objs:
            o.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("location", frame=f)
        body.keyframe_insert("location", frame=f)
        dist += v / fps
    for o in objs:
        for fc in _fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return dist


def _fcurves(o):
    act = o.animation_data.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


# ---------------------------------------------------------------- cameras
def camera(name="cam", lens=35, fstop=None, focus=None):
    d = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    d.lens, d.clip_end = lens, 3000
    if fstop:
        d.dof.use_dof, d.dof.aperture_fstop, d.dof.focus_object = True, fstop, focus
    return o


def mounted_cam(car, loc, target, lens=20, on="root", **kw):
    """Bolted to the car (car-local metres, +X = nose, +Y = driver's left). on='root' keeps the horizon
    calm while the body moves; on='body' feels the bumps."""
    o = camera("mounted", lens, **kw)
    o.parent, o.location = car[on], loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def tracking_cam(target, loc, lens=50, **kw):
    """Fixed in the world and panning with the target: long-lens fly-bys, drone and canyon shots."""
    o = camera("tracking", lens, **kw)
    o.location = loc
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    return o


# ---------------------------------------------------------------- render
def cycles(w=1920, h=1080, pct=100, samples=128, fps=30, shutter=0.5):
    """Cycles on the GPU with denoising, motion blur and persistent data (scene stays in GPU memory)."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            print("cycles: GPU via", kind)
            break
    else:
        print("cycles: NO GPU found, rendering on the CPU")
    sc.cycles.samples, sc.cycles.use_adaptive_sampling = samples, True
    sc.cycles.use_denoising, sc.cycles.denoiser = True, "OPENIMAGEDENOISE"
    sc.cycles.max_bounces, sc.cycles.caustics_reflective, sc.cycles.caustics_refractive = 8, False, False
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, pct, fps
    r.use_motion_blur, r.motion_blur_shutter = shutter > 0, shutter or 0.5
    r.use_persistent_data = True
    return sc


def clay():
    """Grey Workbench render: check timing and framing of the whole clip in minutes before Cycles."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light, sc.display.shading.show_cavity = "STUDIO", True


def render_seq(out, frames):
    """PNG per frame, skipping finished ones: a crash or a stop costs one frame."""
    from blender_kit import render_frames
    render_frames(lambda t: None, os.path.abspath(out), frames, fps=bpy.context.scene.render.fps)


# ---------------------------------------------------------------- self-check
def toy_car():
    """Primitive stand-in with a real car's proportions, for blocking shots before the model is ready."""
    def prim(op, loc, **kw):
        getattr(bpy.ops.mesh, op)(location=loc, **kw)
        return bpy.context.object
    body = prim("primitive_cube_add", (0, 0, 0.6), size=1)
    body.scale = (4.4, 1.9, 0.8)
    wheels = {}
    for k, (x, y) in {"FL": (1.33, 0.85), "FR": (1.33, -0.85), "RL": (-1.32, 0.85), "RR": (-1.32, -0.85)}.items():
        wheels[k] = [prim("primitive_cylinder_add", (x, y, 0.34), radius=0.34, depth=0.25, rotation=(math.pi / 2, 0, 0))]
    return rig_car([body], wheels)


def selftest():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    car = toy_car()
    wheel = car["spin"]["FL"].children[0]
    # a left-hand circle of 30 m radius, past 180 degrees, so heading must unwrap
    pts = [(30 * math.sin(a), 30 - 30 * math.cos(a)) for a in [i * 0.2 for i in range(24)]]
    drive(car, pts, speed=12, frames=240)
    locs, yaws, spins = [], [], []
    for f in range(1, 241):
        sc.frame_set(f)
        locs.append(car["root"].matrix_world.translation.copy())
        yaws.append(car["root"].rotation_euler.z)
        spins.append(car["spin"]["FL"].rotation_euler.y)
        assert abs(wheel.matrix_world.translation.z - 0.34) < 0.01, "wheel left the road"
    dist = sum((b - a).length for a, b in zip(locs, locs[1:]))
    assert abs(dist - 12 * 239 / 30) < 0.3, f"drove {dist:.2f} m"
    assert abs((spins[-1] - spins[0]) * 0.34 - dist) < 0.3, "wheels slip against the road"
    assert all(b > a for a, b in zip(spins, spins[1:])), "wheel angle wraps: it would not blur"
    assert max(abs(b - a) for a, b in zip(yaws, yaws[1:])) < 0.05, "heading jumps"
    assert yaws[-1] > math.pi, "circle did not pass 180 degrees"
    steer = car["steer"]["FL"].rotation_euler.z
    assert abs(steer - math.atan(2.65 / 30)) < 0.01, f"steer {steer:.3f}"
    sc.frame_set(1)
    top = wheel.matrix_world @ Vector((0, 0.34, 0))
    side = 1 if top.z > 0.34 else -1
    sc.frame_set(1, subframe=0.2)
    moved = (wheel.matrix_world @ Vector((0, 0.34, 0)) - car["root"].matrix_world.translation) - (top - locs[0])
    assert moved.x * side > 0, "wheels spin backwards"
    assert car["body"].rotation_euler.x > 0, "body should lean out of a left turn"
    try:
        drive(car, pts, speed=60, frames=240)
        raise AssertionError("running off the path must raise")
    except ValueError:
        pass
    print("SELFTEST OK")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv[:1] == ["--inspect"] and len(argv) == 2:
        inspect(os.path.abspath(argv[1]))
    elif argv[:1] == ["--selftest"]:
        selftest()
    else:
        print(__doc__)
