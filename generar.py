"""Generate the preliminary, unvalidated tamper prototype in millimetres."""

import math
from pathlib import Path

import manifold3d as m
import numpy as np
import trimesh


OUT = Path(__file__).parent / "stl"
N = 72
HELIX_ANGLE = 15
GEAR_RADIUS = 15.0
GEAR_WIDTH = 8.0


def box(size, pos):
    return m.Manifold.cube(size, True).translate(pos)


def cylinder(radius, height, pos, axis="z"):
    shape = m.Manifold.cylinder(height, radius, quality=N, center=True)
    if axis == "x":
        shape = shape.rotate((0, 90, 0))
    elif axis == "y":
        shape = shape.rotate((90, 0, 0))
    return shape.translate(pos)


def rounded_box(width, depth, height, radius):
    shapes = [
        box((width - 2 * radius, depth, height), (0, 0, height / 2)),
        box((width, depth - 2 * radius, height), (0, 0, height / 2)),
    ]
    for x in (-width / 2 + radius, width / 2 - radius):
        for y in (-depth / 2 + radius, depth / 2 - radius):
            shapes.append(cylinder(radius, height, (x, y, height / 2)))
    return merge(shapes)


def nut_pocket(pos, axis="z"):
    pocket = m.Manifold.cylinder(2.8, 5.8 / math.sqrt(3), quality=6, center=True)
    pocket = pocket.rotate((0, 0, 30))
    if axis == "x":
        pocket = pocket.rotate((0, 90, 0))
    elif axis == "y":
        pocket = pocket.rotate((90, 0, 0))
    return pocket.translate(pos)


def merge(shapes):
    result = shapes[0]
    for shape in shapes[1:]:
        result += shape
    return result


def save(name, shape):
    if shape.is_empty() or shape.status() != m.Error.NoError:
        raise RuntimeError(f"Invalid solid: {name}: {shape.status()}")
    mesh = shape.to_mesh()
    result = trimesh.Trimesh(
        vertices=np.asarray(mesh.vert_properties)[:, :3],
        faces=np.asarray(mesh.tri_verts),
        process=True,
    )
    if not result.is_watertight or not result.is_volume:
        raise RuntimeError(f"Invalid STL: {name}")
    result.export(OUT / f"{name}.stl")
    print(f"{name}: {result.extents.round(1)} mm, {result.volume:.0f} mm3")


def base():
    solid = rounded_box(170, 200, 34, 12)
    solid -= box((144, 114, 25), (0, 0, 22.5))
    for x in (-45, 45):
        solid -= cylinder(23, 3, (x, 0, 9))
    for x in (-62, 62):
        for y in (-44, 44):
            solid -= cylinder(1.7, 12, (x, y, 5))
            solid -= cylinder(3.2, 4, (x, y, 1))
    for x in (-70, 70):
        for y in (-75, 83):
            for dx in (-5, 5):
                solid -= cylinder(1.7, 36, (x + dx, y, 17))
                solid -= cylinder(3.2, 4, (x + dx, y, 1))
    for x in (-46, 46):
        solid -= cylinder(1.7, 36, (x, 90, 17))
        solid -= cylinder(3.2, 4, (x, 90, 1))
    for x in (-45, 45):
        solid -= cylinder(5, 26, (x, 67, 23), "y")
        solid -= cylinder(5, 12, (x, 74, 29))
    return solid


def column():
    solid = rounded_box(28, 28, 176, 6)
    for x in (-5, 5):
        for hole_z, nut_z in ((8, 12), (168, 164)):
            solid -= cylinder(1.7, 18, (x, 0, hole_z))
            solid -= nut_pocket((x, 0, nut_z))
            solid -= box((6, 16, 2.8), (x, 7, nut_z))
    return solid


def bridge():
    solid = rounded_box(170, 190, 12, 12).translate((0, 5, 0))
    for x in (-49, 49):
        solid -= box((44, 60, 14), (x, -18, 6))
    solid -= box((35.6, 18, 14), (0, -1, 6))
    for x in (-70, 70):
        for y in (-75, 83):
            for dx in (-5, 5):
                solid -= cylinder(1.7, 14, (x + dx, y, 6))
                solid -= cylinder(3.2, 4, (x + dx, y, 10.5))
    for x in (-50, 50):
        for y in (26, 42):
            solid -= cylinder(1.7, 14, (x, y, 6))
            solid -= cylinder(3.2, 4, (x, y, 10.5))
    for x in (-23.5, 23.5):
        solid -= cylinder(1.7, 14, (x, -1, 6))
        solid -= nut_pocket((x, -1, 1.4))
        solid -= box((7, 6, 2.8), (math.copysign(20.5, x), -1, 1.4))
    for x in (-40, 40):
        solid -= cylinder(4.5, 14, (x, 82, 6))
    for x in (-48, 48):
        solid -= cylinder(1.7, 14, (x, 60, 6))
        solid -= nut_pocket((x, 60, 1.4))
    for sign in (-1, 1):
        for x_abs, y in ((79, -60), (55, 94)):
            x = sign * x_abs
            solid -= cylinder(1.7, 14, (x, y, 6))
            solid -= nut_pocket((x, y, 1.4))
            solid -= box((87 - x_abs, 6, 2.8), (sign * (x_abs + (85 - x_abs) / 2), y, 1.4))
    return solid


def bracket():
    # Local z=0 corresponds to z=150 in the assembly.
    solid = box((116, 8, 64), (0, 12, 28))
    solid += box((116, 30, 6), (0, 23, 57))
    for x in (-50, 50):
        solid += box((16, 28, 12), (x, 32, 54))
        solid += box((8, 20, 42), (x, 24, 39))
    solid -= box((38, 8, 14), (0, 11, 2))
    for x in (-31, 31):
        solid -= box((21, 10, 35), (x, 11, 26))
        for dx in (-5, 5):
            for z in (2, 50):
                solid -= cylinder(1.7, 10, (x + dx, 11, z), "y")
                solid -= nut_pocket((x + dx, 9.4, z), "y")
    for x in (-52, 52):
        for z in (16, 46):
            solid -= cylinder(1.7, 10, (x, 11, z), "y")
            solid -= nut_pocket((x, 12.6, z), "y")
            solid -= box((8, 2.8, 6.8), (x + math.copysign(4, x), 12.6, z))
    for x in (-50, 50):
        for y in (26, 42):
            solid -= cylinder(1.7, 24, (x, y, 49))
            solid -= nut_pocket((x, y, 49.4))
            solid -= box((6.8, 46 - y + 6, 2.8), (x, (y + 46 + 6) / 2, 49.4))
    for x in (-52, 52):
        solid -= cylinder(1.7, 22, (x, 24, 46), "y")
    return solid


def bearing_support():
    solid = box((114, 10, 40), (0, -16, 180))
    for x in (-53, 53):
        solid += box((8, 19, 40), (x, -1.5, 180))
    for x in (-52, 52):
        for z in (166, 196):
            solid -= cylinder(1.7, 40, (x, -4, z), "y")
    for x in (-31, 31):
        solid -= cylinder(10.55, 12, (x, -16, 185), "y")
        solid -= cylinder(11.15, 7.2, (x, -17.4, 185), "y")
    return solid


def bearing_retainer():
    solid = box((114, 2, 40), (0, -22, 180))
    for x in (-31, 31):
        solid -= cylinder(10.55, 4, (x, -22, 185), "y")
    for x in (-52, 52):
        for z in (166, 196):
            solid -= cylinder(1.7, 4, (x, -22, z), "y")
    return solid


def platform():
    solid = box((140, 110, 6), (0, 0, 3))
    for x in (-62, 62):
        for y in (-44, 44):
            solid -= cylinder(3.4, 8, (x, y, 3))
    for x in (-30.76, 30.76):
        for y in (-30.76, 30.76):
            solid -= cylinder(1.7, 8, (x, y, 3))
            solid -= nut_pocket((x, y, 1.4))
    return solid


def platform_guide():
    solid = cylinder(5, 10, (0, 0, 5))
    solid += cylinder(2.9, 24, (0, 0, 12))
    solid -= cylinder(1.7, 12, (0, 0, 5))
    solid -= nut_pocket((0, 0, 4.4))
    solid -= box((10, 6.8, 2.8), (5, 0, 4.4))
    return solid


def centering_ring():
    solid = cylinder(48, 12, (0, 0, 6))
    solid -= cylinder(39, 14, (0, 0, 6))
    solid -= box((25, 30, 14), (0, -46, 6))
    for x in (-30.76, 30.76):
        for y in (-30.76, 30.76):
            solid -= cylinder(1.7, 14, (x, y, 6))
    for x in (-45, 45):
        solid -= cylinder(1.7, 22, (x, 0, 6), "x")
        solid -= nut_pocket((x, 0, 6), "x")
        solid -= box((2.8, 6, 6.2), (x, 0, 9))
    solid -= cylinder(1.7, 22, (0, 45, 6), "y")
    solid -= nut_pocket((0, 45, 6), "y")
    solid -= box((6, 2.8, 6.2), (0, 45, 9))
    return solid


def gear_profile():
    teeth = 30
    rp = 15.0
    rb = rp * math.cos(math.radians(20))
    root = 13.75
    tip = 16.0
    backlash = 0.15

    def involute(radius):
        t = math.sqrt(max(0.0, (radius / rb) ** 2 - 1))
        return t - math.atan(t)

    half = math.pi / (2 * teeth) - backlash / (2 * rp)
    base_half = half + involute(rp)
    points = []
    for tooth in range(teeth):
        angle = 2 * math.pi * tooth / teeth

        def append(r, a):
            points.append((r * math.cos(angle + a), r * math.sin(angle + a)))

        append(root, -base_half)
        append(rb, -base_half)
        radii = [rb + (tip - rb) * i / 6 for i in range(1, 7)]
        for r in radii:
            append(r, -(base_half - involute(r)))
        top_half = base_half - involute(tip)
        for i in range(1, 5):
            append(tip, -top_half + 2 * top_half * i / 4)
        for r in reversed([rb] + radii[:-1]):
            append(r, base_half - involute(r))
        append(root, base_half)
    return m.CrossSection([points])


def gear(hand):
    twist = math.degrees(GEAR_WIDTH * math.tan(math.radians(HELIX_ANGLE)) / GEAR_RADIUS)
    solid = m.Manifold.extrude(gear_profile(), GEAR_WIDTH, n_divisions=12, twist_degrees=hand * twist)
    solid += cylinder(3.9, 20, (0, 0, 18))
    solid += cylinder(5.1, 1.4, (0, 0, 20.1))
    solid -= cylinder(3.8, 5, (0, 0, 2))
    solid -= cylinder(1.7, 30, (0, 0, 14))
    for x in (-10, 10):
        solid -= cylinder(1.7, 10, (x, 0, 4))
        solid -= nut_pocket((x, 0, 6.6))
    return solid


def rack():
    length = 150
    # Profile is drawn in X/Z, extruded along Y, then rotated into place.
    solid = box((29.5, 16, length), (0, -1, length / 2))
    pitch = math.pi
    slope = math.tan(math.radians(HELIX_ANGLE))
    for i in range(-2, 50):
        z = 1.6 + i * pitch
        for side in (-1, 1):
            points = [
                (side * 14.70, z - 1.18),
                (side * 17.0, z - 0.37),
                (side * 17.0, z + 0.37),
                (side * 14.70, z + 1.18),
            ]
            if side < 0:
                points.reverse()
            tooth = m.Manifold.extrude(m.CrossSection([points]), 16)
            tooth = tooth.rotate((90, 0, 0)).translate((0, 7, 0))
            tooth = tooth.transform(((1, 0, 0, 0), (0, 1, 0, 0), (0, -slope, 1, 7 * slope)))
            tooth ^= box((40, 16.2, length), (0, -1, length / 2))
            solid += tooth
    # Coupling is intentionally separate from the food-contact surface.
    solid += box((30, 16, 8), (0, -1, 4))
    for x in (-10, 10):
        solid -= cylinder(1.7, 20, (x, -1, 4), "y")
    return solid


def piston_adapter():
    solid = cylinder(26.65, 5, (0, 0, 2.5))
    solid += cylinder(11, 12, (0, 0, 10))
    solid += box((30, 16, 8), (0, -1, 20))
    solid += box((34, 26, 2), (0, -1, 23))
    for y in (-11, 9):
        solid += box((34, 3, 8), (0, y, 28))
    for x in (-10, 10):
        solid -= cylinder(1.7, 28, (x, -1, 28), "y")
        solid -= nut_pocket((x, 9, 28), "y")
        solid -= box((6, 2.8, 4.5), (x, 9, 30))
    return solid


def electronics_tray():
    solid = box((102, 32, 3), (0, 0, 1.5))
    for x in (-50, 50):
        for y in (-15, 15):
            solid -= cylinder(4.4, 5, (x, y, 1.5))
    for x in (-38, -5):
        for y in (-13, 13):
            solid -= box((4, 4, 5), (x, y, 1.5))
    for x in (22, 40):
        for y in (-11, 11):
            solid -= box((4, 4, 5), (x, y, 1.5))
    for x in (-48, 48):
        solid -= cylinder(1.7, 5, (x, 0, 1.5))
    return solid


def upper_case():
    solid = rounded_box(170, 190, 70, 12).translate((0, 5, 0))
    solid -= rounded_box(164, 184, 68, 9).translate((0, 5, 3))
    solid -= box((58, 28, 5), (0, -1, 1.5))
    solid -= box((60, 10, 33), (0, -89, 35))
    for x in (-34, 34):
        for z in (23, 47):
            solid += cylinder(4.2, 8, (x, -86, z), "y")
            solid -= cylinder(1.7, 10, (x, -86, z), "y")
            solid -= nut_pocket((x, -85, z), "y")
            solid -= box((6, 2.8, 7), (x, -85, z + 4))
    for x in (-73, 73):
        for y in (-82, 92):
            solid += cylinder(6, 68, (x, y, 36))
            solid -= cylinder(1.7, 18, (x, y, 62))
            solid -= nut_pocket((x, y, 63))
            solid -= box((12, 6, 2.8), (x - math.copysign(5, x), y, 63))
    for x in (-40, 40):
        solid -= cylinder(4.5, 5, (x, 82, 1.5))
    for x in (-48, 48):
        solid -= cylinder(1.7, 5, (x, 60, 1.5))
    for sign in (-1, 1):
        for x_abs, y in ((79, -60), (55, 94)):
            solid -= cylinder(1.7, 5, (sign * x_abs, y, 1.5))
    solid -= cylinder(5, 8, (60, 98, 30), "y")
    return solid


def upper_lid():
    solid = rounded_box(170, 190, 4, 12).translate((0, 5, 0))
    solid -= box((58, 28, 6), (0, -1, 2))
    for x in (-73, 73):
        for y in (-82, 92):
            solid -= cylinder(1.7, 6, (x, y, 2))
    return solid


def back_wall():
    solid = box((108, 22, 176), (0, 3, 88))
    for x in (-48, 48):
        solid += box((12, 6, 56), (x, -11, 146))
    solid -= box((92, 20, 168), (0, 6, 94))
    for x in (-46, 46):
        solid -= cylinder(1.7, 18, (x, 8, 8))
        solid -= nut_pocket((x, 8, 12))
        solid -= box((6, 7, 2.8), (x, 11, 12))
    for x in (-49, 49):
        for z in (25, 151):
            solid -= cylinder(1.7, 18, (x, 7, z), "y")
            solid -= nut_pocket((x, 0, z), "y")
            solid -= box((12, 2.8, 6), (math.copysign(49, x), 0, z))
    for x in (-48, 48):
        for z in (126, 166):
            solid -= cylinder(1.7, 14, (x, -10, z), "y")
            solid -= nut_pocket((x, -5, z), "y")
            solid -= box((8, 2.8, 6), (math.copysign(45, x), -5, z))
    for x in (-31, 31):
        solid -= cylinder(4, 30, (x, 0, 151), "y")
    for x in (-45, 45):
        solid -= cylinder(6.5, 16, (x, -8, 7))
    return solid


def back_lid():
    solid = rounded_box(104, 168, 3, 4)
    for x in (-49, 49):
        for y in (-63, 63):
            solid -= cylinder(1.7, 5, (x, y, 1.5))
    return solid


def front_panel():
    solid = rounded_box(76, 34, 4, 4)
    solid -= box((36, 19, 6), (-8, 0, 2))
    for y in (-11, -4, 3, 10):
        solid -= cylinder(2.5, 6, (24, y, 2))
    for x in (-34, 34):
        for y in (-12, 12):
            solid -= cylinder(1.7, 6, (x, y, 2))
    return solid


def motor_cover():
    front = rounded_box(128, 67, 3, 6).rotate((90, 0, 0))
    solid = front.translate((0, -24, 176.5))
    for x in (-62, 62):
        solid += box((4, 92, 67), (x, 22, 176.5))
    solid += box((128, 95, 3), (0, 20.5, 144.5))
    solid -= box((44, 28, 5), (0, -1, 144.5))
    for x in (-10, 10):
        solid -= cylinder(3.5, 5, (x, -25.5, 154), "y")
    for x in (-52, 52):
        for z in (166, 196):
            solid -= cylinder(1.7, 5, (x, -25.5, z), "y")
    return solid


def rack_cover():
    solid = rounded_box(56, 26, 90, 4).translate((0, -1, 0))
    solid -= box((38, 20, 88), (0, -1, 43))
    for x in (-23.5, 23.5):
        solid -= cylinder(1.7, 92, (x, -1, 45))
    return solid


def servo_reference(x):
    solid = box((20, 40, 40), (x, 36, 176))
    solid += box((20, 2, 54), (x, 17, 176))
    solid += cylinder(3, 9, (x, 11.5, 185), "y")
    for dx in (-5, 5):
        for z in (152, 200):
            solid -= cylinder(1.7, 4, (x + dx, 17, z), "y")
    return solid


def preview():
    scene = trimesh.Scene()

    def add(name, solid, color):
        mesh = solid.to_mesh()
        item = trimesh.Trimesh(
            vertices=np.asarray(mesh.vert_properties)[:, :3],
            faces=np.asarray(mesh.tri_verts),
            process=True,
        )
        item.visual.vertex_colors = color
        scene.add_geometry(item, node_name=name, geom_name=name)

    gray = [170, 176, 175, 255]
    add("base", base(), gray)
    for x in (-70, 70):
        for y in (-75, 83):
            add(f"columna_{x}_{y}", column().translate((x, y, 34)), gray)
    add("puente", bridge().translate((0, 0, 210)), gray)
    add("soporte_servos", bracket().translate((0, 0, 150)), [90, 100, 110, 255])
    add("plataforma", platform().translate((0, 0, 28)), [180, 185, 190, 255])
    for x in (-62, 62):
        for y in (-44, 44):
            add(f"guia_{x}_{y}", platform_guide().translate((x, y, 10)), [100, 106, 105, 255])
    add("centrador", centering_ring().translate((0, 0, 34)), [55, 62, 63, 255])
    add("cremallera", rack().translate((0, 0, 150)), [195, 175, 130, 255])
    add("adaptador", piston_adapter().translate((0, 0, 126)), [195, 175, 130, 255])
    for x, angle, hand in ((-31, 10, 1), (31, 2, -1)):
        pinion = gear(hand).rotate((0, 0, angle)).rotate((90, 0, 0))
        add(f"pinon_{x}", pinion.translate((x, 7, 185)), [195, 175, 130, 255])
        bearing = cylinder(11, 7, (x, -17.5, 185), "y")
        bearing -= cylinder(4, 9, (x, -17.5, 185), "y")
        add(f"rodamiento_{x}", bearing, [180, 190, 185, 255])
    add("apoyo_delantero", bearing_support(), [100, 106, 105, 255])
    add("retencion_rodamientos", bearing_retainer(), [150, 155, 150, 255])
    # These are visual envelopes, not dimensions or printable parts.
    for x in (-45, 45):
        add(f"celda_referencia_{x}", cylinder(21, 20, (x, 0, 18)), [35, 35, 35, 255])
    for x in (-31, 31):
        add(f"servo_referencia_{x}", servo_reference(x), [50, 50, 50, 255])
    add("portafiltro_referencia", cylinder(33, 50, (0, 0, 59)), [180, 185, 190, 255])
    add("mango_referencia", box((20, 85, 20), (0, -70, 50)), [100, 65, 45, 255])
    add("pared_posterior", back_wall().translate((0, 82, 34)), gray)
    add("tapa_pared", back_lid().rotate((90, 0, 0)).translate((0, 99, 122)), [100, 106, 105, 255])
    add("panel_frontal", front_panel().rotate((90, 0, 0)).translate((0, -90, 257)), [40, 46, 47, 255])
    add("carcasa_superior", upper_case().translate((0, 0, 222)), gray)
    add("tapa_superior", upper_lid().translate((0, 0, 292)), [100, 106, 105, 255])
    add("bandeja_electronica", electronics_tray().translate((0, 60, 225)), [50, 57, 55, 255])
    add("cubierta_motores", motor_cover(), [60, 67, 67, 255])
    add("cubierta_cremallera", rack_cover().translate((0, 0, 222)), gray)
    scene.export(str(OUT.parent / "conjunto_referencia.glb"))


def main():
    OUT.mkdir(exist_ok=True)
    save("01_base", base())
    save("02_columna_x4", column())
    save("03_puente", bridge())
    save("04_soporte_servos", bracket())
    save("05_plataforma_celdas", platform())
    save("06_centrador", centering_ring())
    save("07_pinon_izquierdo", gear(1))
    save("07_pinon_derecho", gear(-1))
    save("08_cremallera", rack())
    save("09_adaptador_piston", piston_adapter())
    save("10_bandeja_electronica", electronics_tray())
    save("11_carcasa_superior", upper_case())
    save("12_tapa_superior", upper_lid())
    save("13_panel_frontal", front_panel())
    save("14_caja_servomotores", motor_cover())
    save("15_cubierta_cremallera", rack_cover())
    save("16_pared_posterior", back_wall())
    save("17_tapa_pared", back_lid())
    save("18_apoyo_rodamientos", bearing_support())
    save("19_retencion_rodamientos", bearing_retainer())
    save("20_guia_plataforma_x4", platform_guide())
    preview()


if __name__ == "__main__":
    main()
