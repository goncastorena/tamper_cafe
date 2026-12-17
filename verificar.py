"""Numerical checks of the preliminary meshes; not a physical validation."""

import math
from pathlib import Path

import manifold3d as m
import trimesh

import generar as g


def no_intersection(a, b, label):
    volume = (a ^ b).volume()
    if volume > 0.0001:
        raise AssertionError(f"{label}: intersection volume {volume:.3f} mm3")


def m3_nut(pos, axis="z"):
    shape = m.Manifold.cylinder(2.4, 5.5 / math.sqrt(3), quality=6, center=True)
    shape = shape.rotate((0, 0, 30))
    if axis == "x":
        shape = shape.rotate((0, 90, 0))
    elif axis == "y":
        shape = shape.rotate((90, 0, 0))
    return shape.translate(pos)


def cable_segment(a, b, radius=1.2):
    sphere = m.Manifold.sphere(radius, quality=12)
    return m.Manifold.batch_hull((sphere.translate(a), sphere.translate(b)))


def check_corner_bands(solid, width, depth, center_y, radius, z, height, label):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * (width / 2 - radius)
            y = center_y + sy * (depth / 2 - radius)
            outer = g.cylinder(radius - 0.1, height, (x, y, z))
            inner = g.cylinder(radius - 2.9, height + 2, (x, y, z))
            quadrant = g.box((radius, radius, height + 2),
                             (x + sx * radius / 2, y + sy * radius / 2, z))
            probe = (outer - inner) ^ quadrant
            missing = (probe - solid).volume()
            if missing > 0.01:
                raise AssertionError(f"{label} corner {sx},{sy}: {missing:.2f} mm3 missing")


def check_cover_installation(bracket, support, retainer, rack, wall, bridge, base):
    # Conservative vertical sweep: holes in the front and sides are ignored.
    parts = [g.rounded_box(128, 67, 3, 6).rotate((90, 0, 0)).translate((0, -24, 176.5))]
    parts += [g.box((4, 92, 67), (x, 22, 176.5)) for x in (-62, 62)]
    parts += [g.box((42, 95, 3), (x, 20.5, 144.5)) for x in (-43, 43)]
    parts += [g.box((44, 12, 3), (0, -21, 144.5)),
              g.box((44, 55, 3), (0, 40.5, 144.5))]
    swept = g.merge([m.Manifold.batch_hull((part, part.translate((0, 0, -80)))) for part in parts])
    obstacles = [("base", base), ("platform", g.platform().translate((0, 0, 28))),
                 ("centering ring", g.centering_ring().translate((0, 0, 34))),
                 ("wall", wall), ("bridge", bridge), ("bracket", bracket),
                 ("bearing support", support), ("bearing retainer", retainer),
                 ("rack", rack.translate((0, 0, 150)))]
    for x in (-70, 70):
        for y in (-75, 83):
            obstacles.append((f"column {x},{y}", g.column().translate((x, y, 34))))
    for x, angle, hand in ((-31, 10, 1), (31, 2, -1)):
        obstacles.append((f"servo {x}", g.servo_reference(x)))
        obstacles.append((f"pinion {x}", g.gear(hand).rotate((0, 0, angle))
                          .rotate((90, 0, 0)).translate((x, 7, 185))))
        obstacles.append((f"bearing {x}", g.cylinder(11, 7, (x, -17.5, 185), "y")
                          - g.cylinder(4, 9, (x, -17.5, 185), "y")))
    for label, obstacle in obstacles:
        no_intersection(swept, obstacle, f"cover vertical installation/{label}")


def main():
    rack = g.rack()
    pinions = {-31: g.gear(1), 31: g.gear(-1)}
    base = g.base()
    platform = g.platform().translate((0, 0, 28))
    bridge = g.bridge().translate((0, 0, 210))
    bracket = g.bracket().translate((0, 0, 150))
    guard = g.rack_cover().translate((0, 0, 222))
    cover = g.motor_cover()
    wall = g.back_wall().translate((0, 82, 34))
    wall_lid = g.back_lid().rotate((90, 0, 0)).translate((0, 99, 122))
    case = g.upper_case().translate((0, 0, 222))
    lid = g.upper_lid().translate((0, 0, 292))
    tray = g.electronics_tray().translate((0, 60, 225))
    support = g.bearing_support()
    retainer = g.bearing_retainer()
    for label, solid in (("base", base), ("column", g.column()), ("bridge", bridge),
                         ("servo bracket", bracket), ("upper case", case), ("upper lid", lid),
                         ("motor cover", cover), ("rear wall", wall), ("bearing support", support),
                         ("bearing retainer", retainer), ("piston adapter", g.piston_adapter())):
        if len(solid.decompose()) != 1:
            raise AssertionError(f"{label} is not a single connected solid")
    check_corner_bands(case, 170, 190, 5, 12, 258, 50, "upper case")
    check_corner_bands(bridge, 170, 190, 5, 12, 217, 6, "bridge")
    check_corner_bands(base, 170, 200, 0, 12, 17, 18, "base")
    check_corner_bands(lid, 170, 190, 5, 12, 294, 2, "upper lid")
    base_bounds = base.bounding_box()
    if not math.isclose(base_bounds[3] - base_bounds[0], 170, abs_tol=0.01):
        raise AssertionError("Unexpected base width")
    if wall.bounding_box()[4] > base_bounds[4] or wall_lid.bounding_box()[4] > base_bounds[4]:
        raise AssertionError("Rear wall extends beyond the base")
    if not math.isclose(case.bounding_box()[4], base_bounds[4], abs_tol=0.01):
        raise AssertionError("Upper case is not aligned with the rear of the base")
    no_intersection(base, platform, "platform/base")
    for x in (-62, 62):
        for y in (-44, 44):
            guide = g.platform_guide().translate((x, y, 10))
            no_intersection(guide, base, f"printed guide/base {x},{y}")
            no_intersection(guide, platform, f"printed guide/platform {x},{y}")
            screw = g.cylinder(1.5, 17, (x, y, 10.5))
            no_intersection(screw, base, f"printed guide screw/base {x},{y}")
            no_intersection(screw, guide, f"printed guide screw/guide {x},{y}")
            no_intersection(g.cylinder(2.8, 2, (x, y, 2)), base,
                            f"printed guide countersunk head/base {x},{y}")
            for offset in range(0, 9):
                no_intersection(m3_nut((x + offset, y, 14.4)), guide,
                                f"printed guide nut insertion {x},{y},{offset}")
    no_intersection(base, wall, "back wall/base")
    no_intersection(wall, wall_lid, "back wall/lid")
    no_intersection(wall, cover, "back wall/motor box")
    no_intersection(case, bridge, "upper case/bridge")
    no_intersection(case, tray, "upper case/electronics tray")
    no_intersection(case, guard, "upper case/rack guard")
    no_intersection(lid, guard, "upper lid/rack guard")
    no_intersection(lid, case, "upper lid/case")
    no_intersection(cover, bracket, "motor cover/bracket")
    panel = g.front_panel().rotate((90, 0, 0)).translate((0, -90, 257))
    no_intersection(case, panel, "front panel/upper case")
    no_intersection(case, g.box((55, 1.6, 32), (0, -88, 257)), "display board/upper case")
    no_intersection(case, g.box((55, 27, 1.8), (-18, 60, 228.9)), "NodeMCU/upper case")
    no_intersection(case, g.box((35, 20, 1.8), (31, 60, 228.9)), "HX711/upper case")
    no_intersection(support, bracket, "bearing support/bracket")
    no_intersection(support, cover, "bearing support/servo case")
    no_intersection(retainer, support, "bearing retainer/support")
    no_intersection(retainer, cover, "bearing retainer/servo case")
    check_cover_installation(bracket, support, retainer, rack, wall, bridge, base)
    for x in (-31, 31):
        bearing = g.cylinder(11, 7, (x, -17.5, 185), "y")
        bearing -= g.cylinder(4, 9, (x, -17.5, 185), "y")
        no_intersection(bearing, support, f"608 bearing/support {x}")
        no_intersection(bearing, retainer, f"608 bearing/retainer {x}")
    for x in (-31, 31):
        motor = g.servo_reference(x)
        no_intersection(cover, motor, f"vertical motor/cover {x}")
        no_intersection(bracket, motor, f"vertical motor/bracket {x}")
        for z in (157, 195):
            probe = g.box((21, 6, 2.8), (x, 11, z))
            if (probe - bracket).volume() > 0.01:
                raise AssertionError(f"servo bracket ligament missing at {x},{z}")
        for dx in (-5, 5):
            for z in (152, 200):
                screw = g.cylinder(1.5, 12, (x + dx, 11, z), "y")
                no_intersection(bracket, screw, f"vertical servo mounting/bracket {x},{dx},{z}")
                no_intersection(motor, screw, f"vertical servo mounting/flange {x},{dx},{z}")
                no_intersection(bracket, m3_nut((x + dx, 9.4, z), "y"), f"vertical servo M3 nut {x},{dx},{z}")
                for y in (5, 6, 7, 8, 9, 9.4):
                    no_intersection(bracket, m3_nut((x + dx, y, z), "y"),
                                    f"vertical servo M3 nut insertion {x},{dx},{z},{y}")
                head = g.cylinder(2.75, 2, (x + dx, 17, z), "y")
                no_intersection(head, motor, f"vertical servo screw head/motor {x},{dx},{z}")
                no_intersection(head, bracket, f"vertical servo screw head/bracket {x},{dx},{z}")
                tool = g.cylinder(2.5, 42, (x + dx, 40, z), "y")
                no_intersection(tool, motor, f"vertical servo tool/motor {x},{dx},{z}")
        probe = g.cylinder(2.5, 32, (x, 67, 185), "y")
        no_intersection(cover, probe, f"motor cable/box {x}")
        no_intersection(wall, probe, f"motor cable/wall {x}")
    for x in (-45, 45):
        cell = g.cylinder(21, 20, (x, 0, 18))
        no_intersection(cell, base, f"cell/base {x}")
        no_intersection(cell, platform, f"cell/platform {x}")
        no_intersection(base, g.cylinder(2.5, 24, (x, 67, 23), "y"), f"cell cable/base horizontal {x}")
        no_intersection(base, g.cylinder(2.5, 12, (x, 74, 29)), f"cell cable/base vertical {x}")
        no_intersection(wall, g.cylinder(2.5, 15, (x, 74, 41)), f"cell cable/wall {x}")
    for x in (-40, 40):
        probe = g.cylinder(3, 20, (x, 82, 216))
        no_intersection(wall, probe, f"upper cable/wall {x}")
        no_intersection(bridge, probe, f"upper cable/bridge {x}")
        no_intersection(case, probe, f"upper cable/case {x}")
    for x in (-70, 70):
        for y in (-75, 83):
            column = g.column().translate((x, y, 34))
            no_intersection(column, base, f"column/base {x},{y}")
            no_intersection(column, bridge, f"column/bridge {x},{y}")
            no_intersection(column, cover, f"column/cover {x},{y}")
            for dx in (-5, 5):
                for z, height in ((23.5, 49), (210, 26)):
                    screw = g.cylinder(1.5, height, (x + dx, y, z))
                    no_intersection(screw, column, f"column M3/column {x},{y},{dx},{z}")
                    no_intersection(screw, base if z < 100 else bridge, f"column M3/frame {x},{y},{dx},{z}")
                for z in (46, 198):
                    for offset in range(0, 17, 2):
                        no_intersection(m3_nut((x + dx, y + offset, z)), column, f"rear column M3 nut insertion {x},{y},{dx},{z},{offset}")
                head = g.cylinder(2.75, 3, (x + dx, y, 220.5))
                no_intersection(head, bridge, f"column screw head/bridge {x},{y},{dx}")
    for x in (-50, 50):
        for y in (26, 42):
            screw = g.cylinder(1.5, 24, (x, y, 208))
            no_intersection(screw, bridge, f"bracket screw/bridge {x},{y}")
            no_intersection(screw, bracket, f"bracket screw/bracket {x},{y}")
            no_intersection(g.cylinder(2.8, 2, (x, y, 220.5)), bridge,
                            f"bracket screw head/bridge {x},{y}")
            for offset in range(0, 27):
                no_intersection(m3_nut((x, y + offset, 199.4)), bracket,
                                f"bracket nut insertion {x},{y},{offset}")
    for sign in (-1, 1):
        for x_abs, y in ((79, -60), (55, 94)):
            x = sign * x_abs
            screw = g.cylinder(1.5, 16, (x, y, 217.5))
            no_intersection(screw, bridge, f"upper case screw/bridge {x},{y}")
            no_intersection(screw, case, f"upper case screw/case {x},{y}")
            no_intersection(m3_nut((x, y, 211.4)), bridge, f"upper case M3 nut {x},{y}")
    for x in (-73, 73):
        for y in (-82, 92):
            screw = g.cylinder(1.5, 18, (x, y, 285))
            no_intersection(screw, case, f"lid screw/case {x},{y}")
            no_intersection(screw, lid, f"lid screw/lid {x},{y}")
            no_intersection(m3_nut((x, y, 285)), case, f"lid M3 nut {x},{y}")
    for x in (-46, 46):
        screw = g.cylinder(1.5, 49, (x, 90, 23.5))
        no_intersection(screw, base, f"wall screw/base {x}")
        no_intersection(screw, wall, f"wall screw/wall {x}")
        no_intersection(m3_nut((x, 90, 46)), wall, f"wall M3 nut {x}")
    for x in (-52, 52):
        for z in (166, 196):
            screw = g.cylinder(1.5, 45, (x, -4.5, z), "y")
            for shape, label in ((cover, "cover"), (support, "support"),
                                 (retainer, "retainer"), (bracket, "bracket")):
                no_intersection(screw, shape, f"bearing support M3/{label} {x},{z}")
            for offset in range(0, 7):
                nut = m3_nut((x + math.copysign(offset, x), 12.6, z), "y")
                no_intersection(nut, bracket, f"bearing support nut insertion {x},{z},{offset}")
            tool = g.cylinder(2.8, 73, (x, -63.5, z), "y")
            no_intersection(tool, cover, f"cover screw head and screwdriver insertion/cover {x},{z}")
            no_intersection(screw, g.servo_reference(math.copysign(31, x)),
                            f"cover screw/servo {x},{z}")
            for y in (-75, 83):
                no_intersection(tool, g.column().translate((math.copysign(70, x), y, 34)),
                                f"cover screw head and screwdriver insertion/column {x},{y},{z}")
    for x in (-49, 49):
        for z in (59, 185):
            screw = g.cylinder(1.5, 19, (x, 89.75, z), "y")
            no_intersection(screw, wall, f"wall cover M3/wall {x},{z}")
            no_intersection(screw, wall_lid, f"wall cover M3/lid {x},{z}")
            no_intersection(m3_nut((x, 82, z), "y"), wall, f"wall cover M3 nut {x},{z}")
    for x in (-34, 34):
        for z in (245, 269):
            screw = g.cylinder(1.5, 14, (x, -88, z), "y")
            no_intersection(screw, case, f"display M3/case {x},{z}")
            no_intersection(screw, panel, f"display M3/panel {x},{z}")
            no_intersection(m3_nut((x, -85, z), "y"), case, f"display M3 nut {x},{z}")
    for x in (-48, 48):
        screw = g.cylinder(1.5, 20, (x, 60, 219))
        for shape, label in ((bridge, "bridge"), (case, "case"), (tray, "tray")):
            no_intersection(screw, shape, f"electronics tray M3/{label} {x}")
        no_intersection(m3_nut((x, 60, 211.4)), bridge, f"electronics tray M3 nut {x}")
    for x in (-23.5, 23.5):
        screw = g.cylinder(1.5, 104, (x, -1, 261))
        no_intersection(screw, bridge, f"rack guard M3/bridge {x}")
        no_intersection(screw, guard, f"rack guard M3/guard {x}")
        no_intersection(m3_nut((x, -1, 211.4)), bridge, f"rack guard M3 nut {x}")
    ring = g.centering_ring().translate((0, 0, 34))
    for x in (-30.76, 30.76):
        for y in (-30.76, 30.76):
            screw = g.cylinder(1.5, 20, (x, y, 37))
            no_intersection(screw, ring, f"centering ring M3/ring {x},{y}")
            no_intersection(screw, platform, f"centering ring M3/platform {x},{y}")
            no_intersection(m3_nut((x, y, 29.4)), platform, f"centering ring M3 nut {x},{y}")
    for x in (-45, 45):
        no_intersection(m3_nut((x, 0, 40), "x"), ring, f"radial centering M3 nut {x}")
    no_intersection(m3_nut((0, 45, 40), "y"), ring, "rear centering M3 nut")
    for x in (-10, 10):
        adapter = g.piston_adapter().translate((0, 0, 126))
        rack_at_rest = rack.translate((0, 0, 150))
        no_intersection(adapter, rack_at_rest, f"piston/rack {x}")
        screw = g.cylinder(1.5, 25, (x, -1, 154), "y")
        no_intersection(screw, adapter, f"piston M3/adapter {x}")
        no_intersection(screw, rack_at_rest, f"piston M3/rack {x}")
        for z in range(154, 161):
            no_intersection(m3_nut((x, 9, z), "y"), adapter, f"piston M3 nut insertion {x},{z}")
        no_intersection(g.cylinder(3.2, 20, (x, -22, 154), "y"), cover, f"piston tool access/cover {x}")
        for pinion in pinions.values():
            no_intersection(m3_nut((x, 0, 6.6)), pinion, f"pinion horn M3 nut {x}")
    for offset in range(-65, 1):
        adapter = g.piston_adapter().translate((0, 0, 126 + offset))
        for shape, label in ((cover, "cover"), (support, "support"),
                             (bracket, "bracket"), (rack.translate((0, 0, 150)), "rack")):
            no_intersection(adapter, shape, f"piston installation/{label} {offset}")
    for sign in (-1, 1):
        x = sign * 43
        route = [(sign * 45, 56, 23), (x, 74, 23), (x, 74, 40), (x, 78, 46),
                 (x, 80, 50), (x, 80, 202), (sign * 40, 82, 206), (sign * 40, 82, 226)]
        for a, b in zip(route, route[1:]):
            segment = cable_segment(a, b)
            for shape, label in ((base, "base"), (wall, "wall"), (bridge, "bridge"), (case, "case"), (platform, "platform")):
                no_intersection(segment, shape, f"cell cable route/{label} {sign}: {a} -> {b}")
        route = [(sign * 31, 54, 185), (sign * 31, 80, 185),
                 (sign * 31, 80, 202), (sign * 40, 82, 206), (sign * 40, 82, 226)]
        for a, b in zip(route, route[1:]):
            segment = cable_segment(a, b)
            for shape, label in ((cover, "servo case"), (wall, "wall"), (bridge, "bridge"), (case, "case")):
                no_intersection(segment, shape, f"servo cable route/{label} {sign}: {a} -> {b}")
    no_intersection(cable_segment((60, 93, 252), (60, 105, 252), 2), case, "power cable/upper case")
    no_intersection(cable_segment((20, -88, 257), (20, -77, 257)), case, "display cable/upper case")
    for travel in range(0, 71, 5):
        shifted_rack = rack.translate((0, 0, 150 - travel))
        no_intersection(shifted_rack, bridge, f"rack/bridge at {travel} mm")
        no_intersection(shifted_rack, bracket, f"rack/bracket at {travel} mm")
        no_intersection(shifted_rack, guard, f"rack/guard at {travel} mm")
        no_intersection(shifted_rack, cover, f"rack/cover at {travel} mm")
        moving_piston = g.piston_adapter().translate((0, 0, 126 - travel))
        no_intersection(moving_piston, cover, f"piston/cover at {travel} mm")
        no_intersection(moving_piston, support, f"piston/support at {travel} mm")
        no_intersection(moving_piston, bracket, f"piston/bracket at {travel} mm")
        for x, angle in (
            (-31, 10 - travel * 180 / (15 * math.pi)),
            (31, 2 + travel * 180 / (15 * math.pi)),
        ):
            gear = pinions[x].rotate((0, 0, angle)).rotate((90, 0, 0))
            gear = gear.translate((x, 7, 185))
            no_intersection(gear, shifted_rack, f"pinion/rack at {travel} mm")
            no_intersection(gear, bracket, f"pinion/bracket at {travel} mm")
            no_intersection(gear, support, f"pinion/bearing support at {travel} mm")
            no_intersection(gear, g.servo_reference(x), f"pinion/vertical motor at {travel} mm")
            for dx in (-5, 5):
                for z in (152, 200):
                    head = g.cylinder(2.75, 2, (x + dx, 17, z), "y")
                    no_intersection(gear, head, f"pinion/servo screw at {travel} mm")
            bearing = g.cylinder(11, 7, (x, -17.5, 185), "y")
            bearing -= g.cylinder(4, 9, (x, -17.5, 185), "y")
            no_intersection(gear, bearing, f"pinion/608 bearing at {travel} mm")
            toward_rack = gear.translate((0.3 if x < 0 else -0.3, 0, 0))
            if (toward_rack ^ shifted_rack).volume() <= 0.01:
                raise AssertionError(f"Pinion too far from rack at {travel} mm, x={x}")

    files = sorted((Path(__file__).parent / "stl").glob("*.stl"))
    if len(files) != 21:
        raise AssertionError(f"Expected 21 STL files, found {len(files)}")
    for path in files:
        mesh = trimesh.load_mesh(path)
        if not mesh.is_watertight or not mesh.is_volume:
            raise AssertionError(f"Invalid volume: {path.name}")
        if any(size > limit for size, limit in zip(mesh.extents, (330, 320, 325))):
            raise AssertionError(f"Exceeds printer volume: {path.name}")
    scene = trimesh.load_scene(Path(__file__).parent / "conjunto_referencia.glb")
    if len(scene.geometry) < 20:
        raise AssertionError("Assembly preview is incomplete")
    print("OK: connected structural solids; corner bands; cover insertion sweep; screw access; printed guides; sampled fit and travel; 21 STL; GLB.")
    print("These checks do not validate engagement, strength, force or safety.")


if __name__ == "__main__":
    main()
