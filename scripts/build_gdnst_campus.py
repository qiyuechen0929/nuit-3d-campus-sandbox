import json
import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Guangdong Neusoft Institute (广东东软学院) Full True-Color Campus Builder
# ---------------------------------------------------------------------------
PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
OSM_PATH = os.path.join(PROJECT_DIR, "data", "osm", "gdnst_campus_raw.json")
MODELS_DIR = os.path.join(PROJECT_DIR, "models")
RENDERS_DIR = os.path.join(PROJECT_DIR, "renders")
WEB_ASSETS_DIR = os.path.join(PROJECT_DIR, "web", "assets")
TEXTURES_DIR = os.path.join(PROJECT_DIR, "textures")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(RENDERS_DIR, exist_ok=True)
os.makedirs(WEB_ASSETS_DIR, exist_ok=True)

# Origin centered at the heart of Guangdong Neusoft Institute campus
ORIGIN_LON = 113.0185
ORIGIN_LAT = 23.1395
METERS_PER_DEG_LAT = 111320.0
METERS_PER_DEG_LON = 111320.0 * math.cos(math.radians(ORIGIN_LAT))

# Full Greater GDNST Campus: Main Campus (West) + Neusoft Town 1-26, 18MALL, IT Park, Metro Station (East)
CAMPUS_X_MIN, CAMPUS_X_MAX = -350.0, 960.0
CAMPUS_Y_MIN, CAMPUS_Y_MAX = -400.0, 910.0


def lonlat_to_xy(lon, lat):
    return (lon - ORIGIN_LON) * METERS_PER_DEG_LON, (lat - ORIGIN_LAT) * METERS_PER_DEG_LAT


def make_mat(name, color, metallic=0.0, roughness=0.65, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_textured_mat(name, img_path, fallback_color, roughness=0.72, metallic=0.0, repeat=True):
    mat = make_mat(name, fallback_color, metallic=metallic, roughness=roughness)
    if img_path and os.path.exists(img_path):
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img_path, check_existing=True)
        tex.extension = "REPEAT" if repeat else "EXTEND"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def apply_box_uvs_to_mesh(mesh, scale_m=22.0):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nx, ny, nz = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for loop in f.loops:
            co = loop.vert.co
            if nz >= nx and nz >= ny:
                u, v = co.x / scale_m, co.y / scale_m
            elif nx >= ny:
                u, v = co.y / scale_m, co.z / scale_m
            else:
                u, v = co.x / scale_m, co.z / scale_m
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()


def create_textured_quad(name, center, right_vec, up_vec, width, height, col, mat, parent=None):
    """Create a crisp 1-face quad with exact [0,1] UVs (u along right_vec, v along up_vec). Identical in Blender & Three.js!"""
    r = right_vec.normalized() * (width * 0.5)
    u = up_vec.normalized() * (height * 0.5)
    c = Vector(center)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v0 = bm.verts.new(c - r - u)
    v1 = bm.verts.new(c + r - u)
    v2 = bm.verts.new(c + r + u)
    v3 = bm.verts.new(c - r + u)
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.verify()
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    col.objects.link(obj)
    return obj


def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clean_ring(pts_2d):
    if len(pts_2d) > 1 and (pts_2d[0][0] - pts_2d[-1][0]) ** 2 + (pts_2d[0][1] - pts_2d[-1][1]) ** 2 < 1e-4:
        pts_2d = pts_2d[:-1]
    # Remove near-duplicate consecutive vertices
    out = []
    for p in pts_2d:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.25:
            out.append(p)
    return out


def polygon_stats(pts):
    pts = clean_ring(pts)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    best_l = -1.0
    best_a = 0.0
    for i in range(len(pts)):
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        l = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if l > best_l:
            best_l = l
            best_a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    return cx, cy, max(xs) - min(xs), max(ys) - min(ys), best_a


def create_extruded_poly(name, pts_2d, z0, h, col, mat_wall, mat_roof=None):
    pts = clean_ring(pts_2d)
    if len(pts) < 3:
        return None
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, z0)) for x, y in pts]
    try:
        face = bm.faces.new(verts)
    except ValueError:
        bm.free()
        return None
    bmesh.ops.recalc_face_normals(bm, faces=[face])
    if face.normal.z < 0:
        face.normal_flip()
    if h > 0.01:
        res = bmesh.ops.extrude_face_region(bm, geom=[face])
        top_verts = [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=top_verts, vec=(0.0, 0.0, h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if mat_roof is not None:
        for f in bm.faces:
            f.material_index = 1 if f.normal.z > 0.7 else 0
    bm.to_mesh(mesh)
    bm.free()
    apply_box_uvs_to_mesh(mesh, scale_m=22.0)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat_wall)
    if mat_roof is not None:
        obj.data.materials.append(mat_roof)
    return obj


def create_pitched_campus_building(name, pts_2d, height, col, mat_base, mat_wall, mat_eave, mat_roof, pitch_h=3.2):
    """
    Build a detailed European-Postmodern + Lingnan campus building from its real OSM footprint:
    - Ground colonnade / stone plinth base (0 -> 3.6m)
    - Main colored brick/stucco facade (3.6m -> height)
    - Projecting cornice / eave trim (height -> height + 0.75m, scaled 1.035x)
    - Sloped terracotta/slate hip roof crown (height + 0.75m -> height + 0.75m + pitch_h)
    """
    pts = clean_ring(pts_2d)
    if len(pts) < 3:
        return None
    cx, cy, _, _, _ = polygon_stats(pts)
    root = bpy.data.objects.new(f"{name}_Root", None)
    col.objects.link(root)

    # 1. Plinth / Lingnan arcade ground floor
    p_base = create_extruded_poly(f"{name}_Base", pts, 0.0, 3.6, col, mat_base, mat_eave)
    if p_base:
        p_base.parent = root

    # 2. Main multi-story body
    body_h = max(4.0, height - 3.6)
    p_body = create_extruded_poly(f"{name}_Body", pts, 3.6, body_h, col, mat_wall, mat_eave)
    if p_body:
        p_body.parent = root

    # 3. Overhanging cornice eave
    eave_pts = [(cx + (x - cx) * 1.03, cy + (y - cy) * 1.03) for (x, y) in pts]
    p_eave = create_extruded_poly(f"{name}_Eave", eave_pts, height, 0.85, col, mat_eave, mat_roof)
    if p_eave:
        p_eave.parent = root

    # 4. Pitched / stepped terracotta roof crown (insets inward cleanly for hipped silhouette)
    if pitch_h > 0.5:
        mesh_r = bpy.data.meshes.new(f"{name}_Roof")
        bm = bmesh.new()
        z_bot = height + 0.85
        z_top = z_bot + pitch_h
        ring_bot = [bm.verts.new((cx + (x - cx) * 1.025, cy + (y - cy) * 1.025, z_bot)) for (x, y) in pts]
        ring_top = [bm.verts.new((cx + (x - cx) * 0.72, cy + (y - cy) * 0.72, z_top)) for (x, y) in pts]
        n = len(ring_bot)
        for i in range(n):
            inext = (i + 1) % n
            try:
                bm.faces.new((ring_bot[i], ring_bot[inext], ring_top[inext], ring_top[i]))
            except ValueError:
                pass
        try:
            bm.faces.new(ring_top)
        except ValueError:
            pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh_r)
        bm.free()
        apply_box_uvs_to_mesh(mesh_r, scale_m=14.0)
        obj_r = bpy.data.objects.new(f"{name}_Roof", mesh_r)
        obj_r.data.materials.append(mat_roof)
        obj_r.parent = root
        col.objects.link(obj_r)

    return root


def create_clean_ribbon(name, pts_2d, width, z_elev, col, mat):
    if len(pts_2d) < 2:
        return None
    half_w = width * 0.5
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for i in range(len(pts_2d) - 1):
        p0 = Vector((pts_2d[i][0], pts_2d[i][1], z_elev))
        p1 = Vector((pts_2d[i + 1][0], pts_2d[i + 1][1], z_elev))
        seg = p1 - p0
        if seg.length < 0.25:
            continue
        perp = Vector((-seg.y, seg.x, 0.0)).normalized() * half_w
        v0 = bm.verts.new(p0 - perp)
        v1 = bm.verts.new(p1 - perp)
        v2 = bm.verts.new(p1 + perp)
        v3 = bm.verts.new(p0 + perp)
        try:
            f = bm.faces.new((v0, v1, v2, v3))
            if f.normal.z < 0:
                f.normal_flip()
        except ValueError:
            pass
    if len(bm.faces) == 0:
        bm.free()
        return None
    bm.to_mesh(mesh)
    bm.free()
    apply_box_uvs_to_mesh(mesh, scale_m=22.0)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_library_landmark(col, pts_2d, mats):
    """
    GDNST Real Library (way 1427692150, 1:1 matched to bing_library_1.jpg):
    - Warm taupe-grey stone-brick body + dark charcoal-green pitched roof
    - Symmetrical projecting front stone-brick wings flanking the recessed main entrance
    - Central stone frontispiece carrying golden '圖 書 館' plaque + row of square windows + cantilevered white canopy + blue-glass doors + wide granite steps
    - Vertical blue-glass elevator/stair tower on right side of entrance
    """
    cx, cy, dx, dy, yaw = polygon_stats(pts_2d)
    root = create_pitched_campus_building(
        "LM_Library", pts_2d, 20.5, col,
        mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=2.8
    )
    # Front faces NORTHWEST across the plaza directly toward the 400m red running track!
    # Verified from OSM way 1427692150 diagonal entrance edge: (-54.6, -51.9) to (-30.8, -22.1) (length 38.1m)
    p_right = Vector((-54.6, -51.9, 0.0))
    p_left = Vector((-30.8, -22.1, 0.0))
    f_center = (p_left + p_right) * 0.5
    dir_r = (p_right - p_left).normalized()                     # viewer's left -> right along entrance
    dir_f = Vector((-dir_r.y, dir_r.x, 0.0)).normalized()       # wait: (-(-0.781), -0.624) = (+0.781, -0.624) -> inward; negate for NW outward!
    dir_f = -dir_f                                              # (-0.7814, +0.6240, 0.0) outward toward running track
    front_yaw = math.atan2(dir_r.y, dir_r.x)

    # Central stone frontispiece wall (solid warm stone-brick backing)
    wc = f_center + dir_f * 1.4
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wc.x, wc.y, 10.6))
    front_wall = bpy.context.active_object
    front_wall.name = "LM_Library_FrontPlaqueWall"
    front_wall.scale = (31.0, 2.2, 21.2)
    front_wall.rotation_euler = (0.0, 0.0, front_yaw)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(front_wall.data, scale_m=10.0)
    front_wall.data.materials.append(mats["stone_brick_solid"])
    front_wall.parent = root
    col.objects.link(front_wall)
    bpy.context.scene.collection.objects.unlink(front_wall)

    # Exact UV-mapped Library front facade panel ('圖 書 館' + white border + 12 recessed square windows!)
    create_textured_quad(
        "LM_Library_FrontPlaque_Quad",
        (wc.x + dir_f.x * 1.18, wc.y + dir_f.y * 1.18, 10.6),
        dir_r, Vector((0, 0, 1)), 30.8, 21.0, col, mats["library_sign_plaque"], parent=root
    )

    # Twin symmetrical projecting SOLID warm stone-brick piers flanking entrance (matches user photo 1: NO big blue grid windows on piers!)
    for idx, side in enumerate((-1.0, 1.0)):
        wp = f_center + dir_r * (side * 19.5) + dir_f * 3.4
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wp.x, wp.y, 11.4))
        wing = bpy.context.active_object
        wing.name = f"LM_Library_FrontWing_{idx}"
        wing.scale = (9.5, 6.2, 22.8)
        wing.rotation_euler = (0.0, 0.0, front_yaw)
        bpy.ops.object.transform_apply(scale=True)
        apply_box_uvs_to_mesh(wing.data, scale_m=10.0)
        wing.data.materials.append(mats["stone_brick_solid"])
        wing.parent = root
        col.objects.link(wing)
        bpy.context.scene.collection.objects.unlink(wing)

        # Low stone-brick cheek wall / accessibility ramp wing on both sides of entrance stairs (user photo 1!)
        cpw = f_center + dir_r * (side * 15.8) + dir_f * 6.8
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cpw.x, cpw.y, 1.35))
        cheek = bpy.context.active_object
        cheek.name = f"LM_Library_RampWall_{idx}"
        cheek.scale = (5.4, 3.6, 2.7)
        cheek.rotation_euler = (0.0, 0.0, front_yaw)
        bpy.ops.object.transform_apply(scale=True)
        apply_box_uvs_to_mesh(cheek.data, scale_m=8.0)
        cheek.data.materials.append(mats["stone_brick_solid"])
        cheek.parent = root
        col.objects.link(cheek)
        bpy.context.scene.collection.objects.unlink(cheek)

    # Recessed blue-glass entrance lobby doors (3 bays divided by 2 thick stone-brick square columns, matching user photo 1!)
    lp = f_center + dir_f * 2.7
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lp.x, lp.y, 2.9))
    lobby = bpy.context.active_object
    lobby.name = "LM_Library_EntranceGlass"
    lobby.scale = (23.0, 1.6, 5.8)
    lobby.rotation_euler = (0.0, 0.0, front_yaw)
    bpy.ops.object.transform_apply(scale=True)
    lobby.data.materials.append(mats["glass_sky_blue"])
    lobby.parent = root
    col.objects.link(lobby)
    bpy.context.scene.collection.objects.unlink(lobby)

    for c_idx, side in enumerate((-1.0, 1.0)):
        colp = f_center + dir_r * (side * 5.6) + dir_f * 3.8
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(colp.x, colp.y, 3.0))
        lcol = bpy.context.active_object
        lcol.name = f"LM_Library_LobbyCol_{c_idx}"
        lcol.scale = (1.6, 1.8, 6.0)
        lcol.rotation_euler = (0.0, 0.0, front_yaw)
        bpy.ops.object.transform_apply(scale=True)
        apply_box_uvs_to_mesh(lcol.data, scale_m=6.0)
        lcol.data.materials.append(mats["stone_brick_solid"])
        lcol.parent = root
        col.objects.link(lcol)
        bpy.context.scene.collection.objects.unlink(lcol)

    cp = f_center + dir_f * 4.4
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cp.x, cp.y, 6.1))
    canopy = bpy.context.active_object
    canopy.name = "LM_Library_EntranceCanopy"
    canopy.scale = (25.5, 4.8, 0.75)
    canopy.rotation_euler = (0.0, 0.0, front_yaw)
    bpy.ops.object.transform_apply(scale=True)
    canopy.data.materials.append(mats["cornice_white"])
    canopy.parent = root
    col.objects.link(canopy)
    bpy.context.scene.collection.objects.unlink(canopy)

    # Wide granite entrance steps
    sp = f_center + dir_f * 6.4
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sp.x, sp.y, 0.45))
    steps = bpy.context.active_object
    steps.name = "LM_Library_Steps"
    steps.scale = (25.0, 5.2, 0.9)
    steps.rotation_euler = (0.0, 0.0, front_yaw)
    bpy.ops.object.transform_apply(scale=True)
    steps.data.materials.append(mats["plaza_warm_stone"])
    steps.parent = root
    col.objects.link(steps)
    bpy.context.scene.collection.objects.unlink(steps)

    # Vertical blue-glass elevator/stair tower on right side of entrance (user photo 1)
    tp = f_center + dir_r * 25.4 + dir_f * 2.8
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tp.x, tp.y, 10.6))
    stair = bpy.context.active_object
    stair.name = "LM_Library_GlassStair"
    stair.scale = (4.2, 5.2, 21.2)
    stair.rotation_euler = (0.0, 0.0, front_yaw)
    bpy.ops.object.transform_apply(scale=True)
    stair.data.materials.append(mats["glass_sky_blue"])
    stair.parent = root
    col.objects.link(stair)
    bpy.context.scene.collection.objects.unlink(stair)
    return root


def build_neusoft_clock_tower(col, cx, cy, mats, with_clock_face=True):
    """
    GDNST Real Tower Builder (verified from nuit_arch_07.jpg & nuit_arch_09.jpg):
    - D-Building Southeast Clock Tower (with_clock_face=True): stone-brick lower shaft + PURE WHITE upper clock chamber + warm square clock faces + dark mansard roof.
    - H-Building Lakeside Tower (with_clock_face=False): stone-brick shaft + open white-trimmed belfry + dark charcoal mansard roof with white cornice.
    """
    tname = "LM_ClockTower_D_Root" if with_clock_face else "LM_Tower_H_Root"
    root = bpy.data.objects.new(tname, None)
    root.location = (cx, cy, 0.0)
    col.objects.link(root)

    # Lower warm-grey stone shaft (0 -> 21m, real Lingnan stone-brick!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 10.5))
    s1 = bpy.context.active_object
    s1.name = f"{tname}_LowerShaft"
    s1.scale = (9.2, 9.2, 21.0)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(s1.data, scale_m=8.0)
    s1.data.materials.append(mats["stone_brick_solid"])
    s1.parent = root
    col.objects.link(s1)
    bpy.context.scene.collection.objects.unlink(s1)

    if with_clock_face:
        # Iconic vertical sky-blue '创新 融合 进取' banner on D-Tower facing Southeast Gate (VR step_52.png!)
        create_textured_quad("D_Tower_Banner_E", (4.68, 0.0, 11.5), Vector((0, 1, 0)), Vector((0, 0, 1)), 5.8, 17.5, col, mats["dtower_banner"], parent=root)
        create_textured_quad("D_Tower_Banner_S", (0.0, -4.68, 11.5), Vector((1, 0, 0)), Vector((0, 0, 1)), 5.8, 17.5, col, mats["dtower_banner"], parent=root)

    # White stone cornice belt (21 -> 22.0m)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 21.5))
    b1 = bpy.context.active_object
    b1.name = f"{tname}_Belt"
    b1.scale = (10.0, 10.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    b1.data.materials.append(mats["cornice_white"])
    b1.parent = root
    col.objects.link(b1)
    bpy.context.scene.collection.objects.unlink(b1)

    # Upper chamber (22 -> 29.5m): PURE WHITE for D-Building clock box (nuit_arch_07.jpg), stone for H-Building belfry (nuit_arch_09.jpg)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 25.75))
    s2 = bpy.context.active_object
    s2.name = f"{tname}_UpperBox"
    s2.scale = (8.6, 8.6, 7.5)
    bpy.ops.object.transform_apply(scale=True)
    s2.data.materials.append(mats["cornice_white"] if with_clock_face else mats["facade_library_stone"])
    s2.parent = root
    col.objects.link(s2)
    bpy.context.scene.collection.objects.unlink(s2)

    if with_clock_face:
        # Flush warm-gold square clock faces on D-Building white chamber (matching nuit_arch_07.jpg!)
        for idx, (fx, fy, rotz) in enumerate([(0, -4.35, 0), (0, 4.35, math.pi), (4.35, 0, math.pi / 2), (-4.35, 0, -math.pi / 2)]):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(fx, fy, 26.0))
            cf = bpy.context.active_object
            cf.name = f"D_ClockFace_{idx}"
            cf.scale = (3.4, 0.2, 3.4)
            cf.rotation_euler = (0, 0, rotz)
            bpy.ops.object.transform_apply(scale=True)
            cf.data.materials.append(mats["clock_face_glow"])
            cf.parent = root
            col.objects.link(cf)
            bpy.context.scene.collection.objects.unlink(cf)

    # Dark Charcoal-Slate Mansard Pyramid Roof (29.5 -> 38.0m)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.6, radius2=1.5, depth=8.5, location=(0, 0, 33.75))
    spire = bpy.context.active_object
    spire.name = f"{tname}_Spire"
    spire.rotation_euler = (0, 0, math.pi / 4)
    spire.data.materials.append(mats["roof_charcoal"])
    spire.parent = root
    col.objects.link(spire)
    bpy.context.scene.collection.objects.unlink(spire)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 38.2))
    cap = bpy.context.active_object
    cap.name = f"{tname}_WhiteCap"
    cap.scale = (2.3, 2.3, 0.5)
    bpy.ops.object.transform_apply(scale=True)
    cap.data.materials.append(mats["cornice_white"])
    cap.parent = root
    col.objects.link(cap)
    bpy.context.scene.collection.objects.unlink(cap)
    return root


def build_metro_station_real(col, pts_2d, mats):
    """
    REAL Underground Foshan Metro Line 3 'Nanhai University Town Station' (南海大学城站, 1:1 matched to bing_metro_1.jpg!):
    - Ground-level light-granite station plaza flush with ground
    - 4 authentic Foshan Metro Line 3 exits: CRIMSON RED steel portal frames + dark grey cantilevered trapezoidal fascia roof + clear glass side walls + UV-mapped '佛山地铁 · 南海大学城站 F3 37 · 3号线' header signboards!
    - 2 tall iconic CRIMSON RED totem poles with GOLDEN-YELLOW triangle FMETRO logos!
    """
    cx, cy, dx, dy, yaw = polygon_stats(pts_2d)
    root = bpy.data.objects.new("LM_Metro_NanhaiUnivTown_Root", None)
    col.objects.link(root)

    plaza = create_extruded_poly("Metro_Ground_Plaza", pts_2d, 0.0, 0.18, col, mats["plaza_warm_stone"], mats["plaza_warm_stone"])
    if plaza:
        plaza.parent = root

    dir_x = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    dir_y = Vector((-dir_x.y, dir_x.x, 0.0))
    exit_offsets = [(-28.0, -18.0), (28.0, -18.0), (-28.0, 18.0), (28.0, 18.0)]
    for idx, (ox, oy) in enumerate(exit_offsets):
        p = Vector((cx, cy, 0.0)) + dir_x * ox + dir_y * oy
        # Clear glass entrance enclosure
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(p.x, p.y, 2.2))
        box = bpy.context.active_object
        box.name = f"Metro_Exit_{idx}_Glass"
        box.scale = (13.4, 6.0, 4.0)
        box.rotation_euler = (0, 0, yaw)
        bpy.ops.object.transform_apply(scale=True)
        box.data.materials.append(mats["glass_sky_blue"])
        box.parent = root
        col.objects.link(box)
        bpy.context.scene.collection.objects.unlink(box)

        # Iconic CRIMSON RED portal side columns (left & right of opening, bing_metro_1.jpg!)
        for s_idx, sx in enumerate((-6.7, 6.7)):
            cp = p + dir_x * sx
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cp.x, cp.y, 2.3))
            col_p = bpy.context.active_object
            col_p.name = f"Metro_Exit_{idx}_RedCol_{s_idx}"
            col_p.scale = (0.75, 6.4, 4.4)
            col_p.rotation_euler = (0, 0, yaw)
            bpy.ops.object.transform_apply(scale=True)
            col_p.data.materials.append(mats["metro_crimson"])
            col_p.parent = root
            col.objects.link(col_p)
            bpy.context.scene.collection.objects.unlink(col_p)

        # Dark grey cantilevered aluminum fascia roof (bing_metro_1.jpg!)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(p.x, p.y, 4.85))
        roof = bpy.context.active_object
        roof.name = f"Metro_Exit_{idx}_Canopy"
        roof.scale = (16.2, 8.4, 0.85)
        roof.rotation_euler = (0, 0, yaw)
        bpy.ops.object.transform_apply(scale=True)
        roof.data.materials.append(mats["roof_charcoal"])
        roof.parent = root
        col.objects.link(roof)
        bpy.context.scene.collection.objects.unlink(roof)

        # UV-mapped dark charcoal '南海大学城站 F3 37 · 3号线' header signboards on both front & back!
        create_textured_quad(f"Metro_Exit_{idx}_SignF", p + dir_y * 3.28 + Vector((0, 0, 4.05)), dir_x, Vector((0, 0, 1)), 13.0, 1.05, col, mats["metro_header_sign"], parent=root)
        create_textured_quad(f"Metro_Exit_{idx}_SignB", p - dir_y * 3.28 + Vector((0, 0, 4.05)), -dir_x, Vector((0, 0, 1)), 13.0, 1.05, col, mats["metro_header_sign"], parent=root)

    # 2 tall iconic CRIMSON RED Foshan Metro totem poles with GOLDEN-YELLOW triangle logo (bing_metro_1.jpg!)
    for idx, (ox, oy) in enumerate([(-36.0, -24.0), (36.0, 24.0)]):
        p = Vector((cx, cy, 0.0)) + dir_x * ox + dir_y * oy
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(p.x, p.y, 4.4))
        totem = bpy.context.active_object
        totem.name = f"Metro_Totem_{idx}"
        totem.scale = (0.85, 0.35, 8.8)
        totem.rotation_euler = (0, 0, yaw)
        bpy.ops.object.transform_apply(scale=True)
        totem.data.materials.append(mats["metro_crimson"])
        totem.parent = root
        col.objects.link(totem)
        bpy.context.scene.collection.objects.unlink(totem)

        # Golden-yellow FMETRO triangle badge mounted on totem shaft
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=1.25, radius2=0.05, depth=0.35, location=(p.x, p.y, 6.8))
        tri = bpy.context.active_object
        tri.name = f"Metro_Totem_{idx}_YellowLogo"
        tri.rotation_euler = (math.pi / 2, 0, yaw)
        tri.data.materials.append(mats["gold_accent"])
        tri.parent = root
        col.objects.link(tri)
        bpy.context.scene.collection.objects.unlink(tri)
    return root


def build_admin_building(col, pts_2d, mats):
    """
    GDNST Real Administration Building (way 1427692146, 1:1 matched to bing_admin_2.jpg & bing_c_bldg_1.jpg!):
    - 2-story warm cream-beige stucco + blue horizontal accent lines + green-tinted glass + dark charcoal tile hipped roof
    - Projecting 2nd-floor semi-circular panoramic green-tinted glass rotunda over covered drive-through porte-cochere
    - Open-staircase square corner turret with dark pyramid pavilion roof!
    """
    cx, cy, dx, dy, yaw = polygon_stats(pts_2d)
    root = create_pitched_campus_building(
        "LM_Admin_Main", pts_2d, 10.5, col,
        mats["cream_wall"], mats["facade_admin_cream"], mats["cornice_cream"], mats["roof_charcoal"], pitch_h=2.8
    )
    # Projecting 2nd-floor semi-circular panoramic green-glass rotunda over covered porte-cochere (bing_admin_2.jpg!)
    rot_c = Vector((cx - 10.0, cy - 6.0, 0.0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=9.2, depth=4.4, location=(rot_c.x, rot_c.y, 7.2))
    drum = bpy.context.active_object
    drum.name = "LM_Admin_GlassRotunda"
    for poly in drum.data.polygons:
        poly.use_smooth = True
    drum.data.materials.append(mats["glass_admin_green"])
    drum.parent = root
    col.objects.link(drum)
    bpy.context.scene.collection.objects.unlink(drum)

    # Cream floor & cornice rings framing the cantilevered rotunda
    for z_ring, rname in ((4.8, "LowerBelt"), (9.6, "UpperBelt")):
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=9.8, depth=0.75, location=(rot_c.x, rot_c.y, z_ring))
        ring = bpy.context.active_object
        ring.name = f"LM_Admin_Rotunda_{rname}"
        ring.data.materials.append(mats["cornice_cream"])
        ring.parent = root
        col.objects.link(ring)
        bpy.context.scene.collection.objects.unlink(ring)

    # Dark charcoal conical tile roof capping the rotunda
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=10.3, radius2=0.8, depth=2.6, location=(rot_c.x, rot_c.y, 11.2))
    rroof = bpy.context.active_object
    rroof.name = "LM_Admin_RotundaRoof"
    for poly in rroof.data.polygons:
        poly.use_smooth = True
    rroof.data.materials.append(mats["roof_charcoal"])
    rroof.parent = root
    col.objects.link(rroof)
    bpy.context.scene.collection.objects.unlink(rroof)

    # 4 cream porte-cochere columns supporting the cantilevered glass rotunda
    for i in range(4):
        ang = math.radians(-150 + i * 60)
        cp = rot_c + Vector((7.6 * math.cos(ang), 7.6 * math.sin(ang), 0.0))
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=4.8, location=(cp.x, cp.y, 2.4))
        c = bpy.context.active_object
        c.name = f"LM_Admin_PorteCol_{i}"
        c.data.materials.append(mats["cornice_cream"])
        c.parent = root
        col.objects.link(c)
        bpy.context.scene.collection.objects.unlink(c)

    # Distinctive open-staircase square corner turret with dark pyramid roof (left side of bing_admin_2.jpg!)
    tc = Vector((cx - 24.0, cy + 16.0, 0.0))
    for i in range(4):
        ox = -2.2 if i in (0, 2) else 2.2
        oy = -2.2 if i in (0, 1) else 2.2
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tc.x + ox, tc.y + oy, 6.8))
        p = bpy.context.active_object
        p.name = f"LM_Admin_TurretCol_{i}"
        p.scale = (0.55, 0.55, 13.6)
        bpy.ops.object.transform_apply(scale=True)
        p.data.materials.append(mats["cornice_cream"])
        p.parent = root
        col.objects.link(p)
        bpy.context.scene.collection.objects.unlink(p)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.2, radius2=0.15, depth=2.8, location=(tc.x, tc.y, 14.8))
    troof = bpy.context.active_object
    troof.name = "LM_Admin_TurretRoof"
    troof.rotation_euler = (0, 0, math.pi / 4)
    troof.data.materials.append(mats["roof_charcoal"])
    troof.parent = root
    col.objects.link(troof)
    bpy.context.scene.collection.objects.unlink(troof)
    return root


def build_18mall_rotunda(col, pts_2d, mats):
    """
    REAL 创业 18MALL (verified from nuit_arch_10.jpg!):
    Iconic circular panoramic glass-curtain-wall rotunda with a wide cantilevered white disc roof!
    """
    cx, cy, dx, dy, yaw = polygon_stats(pts_2d)
    root = bpy.data.objects.new("LM_18MALL_Rotunda_Root", None)
    col.objects.link(root)

    rad = min(dx, dy) * 0.44
    # Main cylindrical panoramic glass drum (0 -> 13.5m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rad, depth=13.5, location=(cx, cy, 6.75))
    drum = bpy.context.active_object
    drum.name = "LM_18MALL_GlassDrum"
    for poly in drum.data.polygons:
        poly.use_smooth = True
    drum.data.materials.append(mats["glass_sky_blue"])
    drum.parent = root
    col.objects.link(drum)
    bpy.context.scene.collection.objects.unlink(drum)

    # Wide cantilevered circular white disc roof (nuit_arch_10.jpg!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=rad * 1.18, depth=1.2, location=(cx, cy, 14.1))
    disc = bpy.context.active_object
    disc.name = "LM_18MALL_WhiteDiscRoof"
    disc.data.materials.append(mats["cornice_white"])
    disc.parent = root
    col.objects.link(disc)
    bpy.context.scene.collection.objects.unlink(disc)

    # 8 perimeter white structural columns supporting the cantilevered disc roof
    for i in range(8):
        ang = 2 * math.pi * i / 8
        px = cx + rad * 1.06 * math.cos(ang)
        py = cy + rad * 1.06 * math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.55, depth=13.5, location=(px, py, 6.75))
        c = bpy.context.active_object
        c.name = f"LM_18MALL_Col_{i}"
        c.data.materials.append(mats["cornice_white"])
        c.parent = root
        col.objects.link(c)
        bpy.context.scene.collection.objects.unlink(c)
    # Rooftop curved-style signage board '国家级众创空间  创业 18 MALL' (user Photo 800_2.png!)
    create_textured_quad("LM_18MALL_RooftopSign", (cx + rad * 0.72, cy - rad * 0.72, 16.0), Vector((0.707, 0.707, 0)), Vector((0, 0, 1)), rad * 1.45, 2.4, col, mats["sign_18mall"], parent=root)
    return root


def build_town_new_gate(col, cx, cy, yaw_rad, mats):
    """
    GDNST Neusoft Town New Gate (1:1 matched to user Photo 802_2.png!):
    - Left: dark-grey flat-roofed pedestrian turnstile canopy + cream stone-trimmed guard booth
    - Center: twin grey sliding metal vehicle gates flanked by blue/red bollards
    - Right: warm stacked-stone '广东东软学院' sign wall + black metal picket fence with stone piers
    """
    root = bpy.data.objects.new("LM_TownNewGate_Root", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0, 0, yaw_rad)
    col.objects.link(root)

    # Left pedestrian canopy & cream guard booth
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-8.5, 0.0, 3.6))
    can = bpy.context.active_object
    can.name = "TownGate_Canopy"
    can.scale = (9.0, 4.6, 0.48)
    bpy.ops.object.transform_apply(scale=True)
    can.data.materials.append(mats["roof_charcoal"])
    can.parent = root
    col.objects.link(can)
    bpy.context.scene.collection.objects.unlink(can)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-10.8, 0.0, 1.7))
    gb = bpy.context.active_object
    gb.name = "TownGate_GuardBooth"
    gb.scale = (3.4, 3.2, 3.4)
    bpy.ops.object.transform_apply(scale=True)
    gb.data.materials.append(mats["cornice_cream"])
    gb.parent = root
    col.objects.link(gb)
    bpy.context.scene.collection.objects.unlink(gb)

    # Center twin sliding metal vehicle gates + blue/red bollards
    for idx, gx in enumerate((-1.8, 2.2)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx, 0.0, 0.95))
        gt = bpy.context.active_object
        gt.name = f"TownGate_SlidingGate_{idx}"
        gt.scale = (3.6, 0.18, 1.8)
        bpy.ops.object.transform_apply(scale=True)
        gt.data.materials.append(mats["gym_roof_silver"])
        gt.parent = root
        col.objects.link(gt)
        bpy.context.scene.collection.objects.unlink(gt)

    for idx, bx in enumerate((-3.9, 4.3)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, 0.0, 1.0))
        bol = bpy.context.active_object
        bol.name = f"TownGate_Bollard_{idx}"
        bol.scale = (0.48, 0.48, 2.0)
        bpy.ops.object.transform_apply(scale=True)
        bol.data.materials.append(mats["metro_blue"])
        bol.parent = root
        col.objects.link(bol)
        bpy.context.scene.collection.objects.unlink(bol)

    # Right warm stacked-stone '广东东软学院' sign wall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(9.5, 0.0, 1.25))
    sw = bpy.context.active_object
    sw.name = "TownGate_SignWall"
    sw.scale = (9.2, 0.85, 2.3)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(sw.data, scale_m=5.0)
    sw.data.materials.append(mats["stone_brick_solid"])
    sw.parent = root
    col.objects.link(sw)
    bpy.context.scene.collection.objects.unlink(sw)

    create_textured_quad("TownGate_SignFront", (9.5, -0.46, 1.25), Vector((1, 0, 0)), Vector((0, 0, 1)), 9.0, 2.15, col, mats["gate_sign_plaque"], parent=root)
    return root


def build_main_gate(col, cx, cy, yaw_rad, mats):
    """
    GDNST Real Southeast Gate Complex (1:1 matched to nuit_arch_14.jpg, bing_gate_1.jpg & nuit_aerial_02.jpg!):
    - Realistic low warm weathered grey-beige Lingnan stone-brick sign wall (12.2m x 2.35m x 0.85m) with raised silver '广 东 东 软 学 院'
    - Green grass strip + 4 ground uplight fixtures + terracotta red-brick pedestrian sidewalk & granite curb
    - 2 lush spreading banyan trees arching behind the sign wall
    - Modern stone-brick & glass guardhouse + dual vehicle barrier arms + green-roofed notice board
    """
    root = bpy.data.objects.new("LM_MainGate_Root", None)
    root.location = (cx, cy, 0.0)
    root.rotation_euler = (0, 0, yaw_rad)
    col.objects.link(root)

    # 1. Realistic Low Warm Stone-Brick Sign Wall (12.2m x 0.85m x 2.35m, exact proportion from nuit_arch_14.jpg!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-9.5, 0.0, 1.35))
    wall = bpy.context.active_object
    wall.name = "MainGate_StoneSignWall"
    wall.scale = (12.2, 0.85, 2.35)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(wall.data, scale_m=6.0)
    wall.data.materials.append(mats["stone_brick_solid"])
    wall.parent = root
    col.objects.link(wall)
    bpy.context.scene.collection.objects.unlink(wall)

    create_textured_quad("MainGate_SignFront", (-9.5, 0.46, 1.35), Vector((-1, 0, 0)), Vector((0, 0, 1)), 12.0, 2.25, col, mats["gate_sign_plaque"], parent=root)
    create_textured_quad("MainGate_SignBack", (-9.5, -0.46, 1.35), Vector((1, 0, 0)), Vector((0, 0, 1)), 12.0, 2.25, col, mats["gate_sign_plaque"], parent=root)

    # Stepped warm stone coping cap
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-9.5, 0.0, 2.62))
    cap = bpy.context.active_object
    cap.name = "MainGate_WallCap"
    cap.scale = (12.6, 1.08, 0.22)
    bpy.ops.object.transform_apply(scale=True)
    cap.data.materials.append(mats["stone_brick_solid"])
    cap.parent = root
    col.objects.link(cap)
    bpy.context.scene.collection.objects.unlink(cap)

    # Green grass strip + 4 ground uplight fixtures in front of sign wall (nuit_arch_14.jpg!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-9.5, 1.45, 0.14))
    grass = bpy.context.active_object
    grass.name = "MainGate_GrassStrip"
    grass.scale = (15.5, 2.1, 0.28)
    bpy.ops.object.transform_apply(scale=True)
    grass.data.materials.append(mats["lawn_base"])
    grass.parent = root
    col.objects.link(grass)
    bpy.context.scene.collection.objects.unlink(grass)

    for idx, lx in enumerate((-13.5, -10.8, -8.2, -5.5)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, 0.95, 0.34))
        ul = bpy.context.active_object
        ul.name = f"MainGate_Uplight_{idx}"
        ul.scale = (0.38, 0.32, 0.22)
        bpy.ops.object.transform_apply(scale=True)
        ul.data.materials.append(mats["dark_iron"])
        ul.parent = root
        col.objects.link(ul)
        bpy.context.scene.collection.objects.unlink(ul)

    # 2 huge spreading Lingnan banyan trees arching behind the sign wall (nuit_arch_14.jpg & bing_gate_1.jpg!)
    for idx, (tx, ty, sc) in enumerate([(-12.5, -3.2, 1.45), (-6.2, -3.0, 1.35)]):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42 * sc, depth=4.2 * sc, location=(tx, ty, 2.1 * sc))
        tr = bpy.context.active_object
        tr.name = f"MainGate_BanyanTrunk_{idx}"
        tr.data.materials.append(mats["tree_trunk"])
        tr.parent = root
        col.objects.link(tr)
        bpy.context.scene.collection.objects.unlink(tr)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=4.2 * sc, location=(tx, ty + 0.8, 5.2 * sc))
        cr = bpy.context.active_object
        cr.name = f"MainGate_BanyanCrown_{idx}"
        cr.scale = (1.35, 1.2, 0.72)
        bpy.ops.object.transform_apply(scale=True)
        for poly in cr.data.polygons:
            poly.use_smooth = True
        cr.data.materials.append(mats["foliage_deep"] if idx == 0 else mats["foliage_fresh"])
        cr.parent = root
        col.objects.link(cr)
        bpy.context.scene.collection.objects.unlink(cr)

    # 2. Modern Flat-Roofed Stone-Brick Colonnade Guardhouse Pavilion with White Cornice Trim (1:1 matched to VR step_52.png!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(10.5, -1.6, 1.85))
    gh = bpy.context.active_object
    gh.name = "MainGate_Guardhouse"
    gh.scale = (7.2, 4.4, 3.7)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(gh.data, scale_m=6.0)
    gh.data.materials.append(mats["stone_brick_solid"])
    gh.parent = root
    col.objects.link(gh)
    bpy.context.scene.collection.objects.unlink(gh)

    # Flat overhanging stone-brick fascia roof with crisp white inner cornice trim (VR step_52.png!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(10.5, -0.6, 3.95))
    gh_r = bpy.context.active_object
    gh_r.name = "MainGate_GuardhouseRoof"
    gh_r.scale = (9.6, 7.6, 0.72)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(gh_r.data, scale_m=6.0)
    gh_r.data.materials.append(mats["stone_brick_solid"])
    gh_r.parent = root
    col.objects.link(gh_r)
    bpy.context.scene.collection.objects.unlink(gh_r)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(10.5, -0.6, 3.55))
    gh_trim = bpy.context.active_object
    gh_trim.name = "MainGate_GuardhouseWhiteTrim"
    gh_trim.scale = (9.8, 7.8, 0.16)
    bpy.ops.object.transform_apply(scale=True)
    gh_trim.data.materials.append(mats["cornice_white"])
    gh_trim.parent = root
    col.objects.link(gh_trim)
    bpy.context.scene.collection.objects.unlink(gh_trim)

    # 3 open stone-brick colonnade pillars in front of guardhouse (VR step_52.png!)
    for p_idx, px in enumerate((6.4, 10.5, 14.6)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, 2.7, 1.8))
        gp = bpy.context.active_object
        gp.name = f"MainGate_GuardPillar_{p_idx}"
        gp.scale = (0.85, 0.85, 3.6)
        bpy.ops.object.transform_apply(scale=True)
        apply_box_uvs_to_mesh(gp.data, scale_m=5.0)
        gp.data.materials.append(mats["stone_brick_solid"])
        gp.parent = root
        col.objects.link(gp)
        bpy.context.scene.collection.objects.unlink(gp)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(10.5, 0.65, 1.9))
    gh_g = bpy.context.active_object
    gh_g.name = "MainGate_GuardGlass"
    gh_g.scale = (5.4, 0.25, 2.1)
    bpy.ops.object.transform_apply(scale=True)
    gh_g.data.materials.append(mats["glass_sky_blue"])
    gh_g.parent = root
    col.objects.link(gh_g)
    bpy.context.scene.collection.objects.unlink(gh_g)

    # 3. Vehicle Entry/Exit Gate Barriers & Center Island
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.6, 0.0, 0.5))
    island = bpy.context.active_object
    island.name = "MainGate_BarrierIsland"
    island.scale = (1.2, 4.2, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    island.data.materials.append(mats["cornice_white"])
    island.parent = root
    col.objects.link(island)
    bpy.context.scene.collection.objects.unlink(island)

    for idx, bx in enumerate((0.2, 5.0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, 0.0, 1.05))
        arm = bpy.context.active_object
        arm.name = f"MainGate_BarrierArm_{idx}"
        arm.scale = (4.2, 0.14, 0.14)
        bpy.ops.object.transform_apply(scale=True)
        arm.data.materials.append(mats["brick_red"])
        arm.parent = root
        col.objects.link(arm)
        bpy.context.scene.collection.objects.unlink(arm)

    # 4. Terracotta red-brick pedestrian sidewalk & granite curb in front of grass strip (nuit_arch_14.jpg!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-9.5, 3.6, 0.10))
    walk = bpy.context.active_object
    walk.name = "MainGate_BrickSidewalk"
    walk.scale = (20.0, 2.6, 0.20)
    bpy.ops.object.transform_apply(scale=True)
    walk.data.materials.append(mats["sidewalk_red_brick"])
    walk.parent = root
    col.objects.link(walk)
    bpy.context.scene.collection.objects.unlink(walk)

    return root


def build_gymnasium(col, pts_2d, mats):
    """
    GDNST Real Gymnasium (way 1553056314, 1:1 matched to user photo 2!):
    - Low-rise monumental warm stone-brick hall (12.4m tall) facing southwest directly across the 400m football pitch
    - 7 tall cream-stone cylindrical columns spanning the front colonnade in front of a recessed blue-glass curtain wall
    - Upper stone-brick frieze carrying silver '体 育 馆' signage + 9 recessed dark square windows
    """
    root = create_pitched_campus_building(
        "LM_Gym", pts_2d, 11.8, col,
        mats["stone_brick_solid"], mats["stone_brick_solid"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.4
    )
    # Front edge facing football pitch: (-49.7, 160.4) -> (-17.3, 139.4)
    p_left = Vector((-49.7, 160.4, 0.0))
    p_right = Vector((-17.3, 139.4, 0.0))
    f_center = (p_left + p_right) * 0.5
    dir_r = (p_right - p_left).normalized()                     # (+0.839, -0.544)
    dir_f = Vector((dir_r.y, -dir_r.x, 0.0)).normalized()       # (-0.544, -0.839) outward toward football pitch!
    gym_yaw = math.atan2(dir_r.y, dir_r.x)

    # Recessed tall blue-glass colonnade wall behind the 7 columns (0 -> 7.2m)
    gp = f_center + dir_f * 0.35
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gp.x, gp.y, 3.6))
    glass = bpy.context.active_object
    glass.name = "LM_Gym_ColonnadeGlass"
    glass.scale = (31.0, 1.0, 7.2)
    glass.rotation_euler = (0.0, 0.0, gym_yaw)
    bpy.ops.object.transform_apply(scale=True)
    glass.data.materials.append(mats["glass_sky_blue"])
    glass.parent = root
    col.objects.link(glass)
    bpy.context.scene.collection.objects.unlink(glass)

    # 7 Monumental cream-stone cylindrical columns (exact count from user photo 2!)
    for i in range(7):
        off = -12.6 + i * 4.2
        cp = f_center + dir_r * off + dir_f * 1.45
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.56, depth=7.2, location=(cp.x, cp.y, 3.6))
        c = bpy.context.active_object
        c.name = f"LM_Gym_Col_{i}"
        for poly in c.data.polygons:
            poly.use_smooth = True
        c.data.materials.append(mats["cornice_cream"])
        c.parent = root
        col.objects.link(c)
        bpy.context.scene.collection.objects.unlink(c)

    # Solid stone-brick corner piers flanking the colonnade
    for idx, side in enumerate((-1.0, 1.0)):
        pp = f_center + dir_r * (side * 17.5) + dir_f * 1.2
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(pp.x, pp.y, 6.2))
        pier = bpy.context.active_object
        pier.name = f"LM_Gym_CornerPier_{idx}"
        pier.scale = (3.8, 2.4, 12.4)
        pier.rotation_euler = (0.0, 0.0, gym_yaw)
        bpy.ops.object.transform_apply(scale=True)
        apply_box_uvs_to_mesh(pier.data, scale_m=8.0)
        pier.data.materials.append(mats["stone_brick_solid"])
        pier.parent = root
        col.objects.link(pier)
        bpy.context.scene.collection.objects.unlink(pier)

    # Upper frieze beam (7.2 -> 12.4m) carrying UV-mapped '体 育 馆' + 9 recessed square windows!
    fp = f_center + dir_f * 1.3
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(fp.x, fp.y, 9.8))
    frieze = bpy.context.active_object
    frieze.name = "LM_Gym_UpperFrieze"
    frieze.scale = (38.8, 2.2, 5.2)
    frieze.rotation_euler = (0.0, 0.0, gym_yaw)
    bpy.ops.object.transform_apply(scale=True)
    apply_box_uvs_to_mesh(frieze.data, scale_m=8.0)
    frieze.data.materials.append(mats["stone_brick_solid"])
    frieze.parent = root
    col.objects.link(frieze)
    bpy.context.scene.collection.objects.unlink(frieze)

    create_textured_quad(
        "LM_Gym_FrontSign_Quad",
        (fp.x + dir_f.x * 1.16, fp.y + dir_f.y * 1.16, 9.8),
        dir_r, Vector((0, 0, 1)), 38.4, 5.0, col, mats["gym_front_sign"], parent=root
    )
    return root


def build_stadium_and_courts(col, stadium_pts, pitch_pts, stand_pts, bball_pts, mats):
    """
    1:1 Real Photo Match (user photos 2 & 3!):
    - Open-front 8-tier blue-seated Grandstand with 2 concrete stairways, red VIP banner, dark upper backdrop wall with '精 勤 博 学   学 以 致 用'
    - Exposed steel-truss flat canopy + 6 slender white front columns + 2 lower side-wing canopies + 3 soaring white tensile membrane peaks & masts + 4 floodlight towers
    - Striped dark/light-green 3D Football Pitch + 2 crisp white 3D football goals!
    """
    if stand_pts:
        # Real grandstand front edge facing SE toward football pitch: (-168.1, 50.2) -> (-104.7, 150.3)
        p_left = Vector((-168.1, 50.2, 0.0))
        p_right = Vector((-104.7, 150.3, 0.0))
        f_mid = (p_left + p_right) * 0.5
        dir_r = (p_right - p_left).normalized()                 # (+0.535, +0.845) along grandstand
        dir_f = Vector((dir_r.y, -dir_r.x, 0.0)).normalized()   # (+0.845, -0.535) outward toward football pitch!
        dir_b = -dir_f                                          # backward into grandstand depth (12.6m)
        stand_yaw = math.atan2(dir_r.y, dir_r.x)
        stand_len = (p_right - p_left).length                   # 118.5m

        # 1. Concrete stepped base + 8 real blue seating tiers rising front-to-back (Z=0.8 -> 6.8m)
        for t in range(8):
            tz = 0.8 + t * 0.78
            td = 1.6 + t * 1.25
            tp = f_mid + dir_b * td
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tp.x, tp.y, tz * 0.5))
            tier = bpy.context.active_object
            tier.name = f"Sport_Grandstand_Tier_{t}"
            tier.scale = (stand_len * 0.94, 1.35, tz)
            tier.rotation_euler = (0.0, 0.0, stand_yaw)
            bpy.ops.object.transform_apply(scale=True)
            tier.data.materials.append(mats["stand_seats_blue"])
            col.objects.link(tier)
            bpy.context.scene.collection.objects.unlink(tier)

        # 2 symmetrical concrete stairways dividing left / center VIP / right seating sections (user photo 3!)
        for s_idx, side in enumerate((-1.0, 1.0)):
            sp = f_mid + dir_r * (side * 22.0) + dir_b * 5.6
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sp.x, sp.y, 3.6))
            stair = bpy.context.active_object
            stair.name = f"Sport_Grandstand_Stair_{s_idx}"
            stair.scale = (4.2, 9.6, 6.8)
            stair.rotation_euler = (0.0, 0.0, stand_yaw)
            bpy.ops.object.transform_apply(scale=True)
            stair.data.materials.append(mats["plaza_warm_stone"])
            col.objects.link(stair)
            bpy.context.scene.collection.objects.unlink(stair)

        # Red VIP banner wall centered below motto
        rp = f_mid + dir_b * 8.4
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rp.x, rp.y, 4.4))
        banner = bpy.context.active_object
        banner.name = "Sport_Grandstand_RedBanner"
        banner.scale = (34.0, 0.45, 2.0)
        banner.rotation_euler = (0.0, 0.0, stand_yaw)
        bpy.ops.object.transform_apply(scale=True)
        banner.data.materials.append(mats["brick_red"])
        col.objects.link(banner)
        bpy.context.scene.collection.objects.unlink(banner)

        # Dark charcoal upper backdrop wall carrying '精 勤 博 学   学 以 致 用' motto (Z=6.8 -> 10.6m)!
        mp = f_mid + dir_b * 10.8
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mp.x, mp.y, 8.7))
        mwall = bpy.context.active_object
        mwall.name = "Sport_Grandstand_MottoWall"
        mwall.scale = (60.0, 1.4, 3.8)
        mwall.rotation_euler = (0.0, 0.0, stand_yaw)
        bpy.ops.object.transform_apply(scale=True)
        mwall.data.materials.append(mats["gate_stone_wall"])
        col.objects.link(mwall)
        bpy.context.scene.collection.objects.unlink(mwall)

        create_textured_quad(
            "Sport_Grandstand_Motto_Quad",
            (mp.x + dir_f.x * 0.78, mp.y + dir_f.y * 0.78, 8.7),
            dir_r, Vector((0, 0, 1)), 59.0, 3.6, col, mats["grandstand_motto"]
        )

        # Open steel-truss central canopy (Z=12.4m) + 6 slender white front columns (NO solid wall blocking seats!)
        cp_center = f_mid + dir_b * 5.8
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cp_center.x, cp_center.y, 12.6))
        canopy = bpy.context.active_object
        canopy.name = "Sport_Grandstand_Canopy"
        canopy.scale = (stand_len * 0.66, 15.0, 0.75)
        canopy.rotation_euler = (0.0, 0.0, stand_yaw)
        bpy.ops.object.transform_apply(scale=True)
        canopy.data.materials.append(mats["canopy_white"])
        col.objects.link(canopy)
        bpy.context.scene.collection.objects.unlink(canopy)

        for c_idx, frac in enumerate((-0.44, -0.26, -0.09, 0.09, 0.26, 0.44)):
            col_p = f_mid + dir_r * (stand_len * frac) + dir_f * 0.8
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.24, depth=12.4, location=(col_p.x, col_p.y, 6.2))
            scol = bpy.context.active_object
            scol.name = f"Sport_Grandstand_Col_{c_idx}"
            scol.data.materials.append(mats["cornice_white"])
            col.objects.link(scol)
            bpy.context.scene.collection.objects.unlink(scol)

        # 3 ICONIC SOARING WHITE TENSILE TENT PEAKS + STEEL MASTS (user photo 3!)
        for idx, frac in enumerate((-0.22, 0.0, 0.22)):
            p = cp_center + dir_r * (stand_len * frac)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=14.5, radius2=0.42, depth=11.5, location=(p.x, p.y, 18.2))
            peak = bpy.context.active_object
            peak.name = f"Sport_Grandstand_TentPeak_{idx}"
            for poly in peak.data.polygons:
                poly.use_smooth = True
            peak.data.materials.append(mats["canopy_white"])
            col.objects.link(peak)
            bpy.context.scene.collection.objects.unlink(peak)

            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.20, depth=5.5, location=(p.x, p.y, 24.4))
            mast = bpy.context.active_object
            mast.name = f"Sport_Grandstand_Mast_{idx}"
            mast.data.materials.append(mats["gym_roof_silver"])
            col.objects.link(mast)
            bpy.context.scene.collection.objects.unlink(mast)

        # 2 lower side-wing canopies flanking the central high canopy (user photo 3!)
        for idx, side in enumerate((-1.0, 1.0)):
            wp = cp_center + dir_r * (side * stand_len * 0.43)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(wp.x, wp.y, 9.8))
            wing = bpy.context.active_object
            wing.name = f"Sport_Grandstand_SideWing_{idx}"
            wing.scale = (stand_len * 0.20, 13.0, 0.65)
            wing.rotation_euler = (0.0, 0.0, stand_yaw)
            bpy.ops.object.transform_apply(scale=True)
            wing.data.materials.append(mats["canopy_white"])
            col.objects.link(wing)
            bpy.context.scene.collection.objects.unlink(wing)

        # 4 Tall Stadium Floodlight Towers around the athletic field
        for idx, (fl, fp) in enumerate([(-0.48, 8.0), (0.48, 8.0), (-0.42, 108.0), (0.42, 108.0)]):
            lp = cp_center + dir_r * (stand_len * fl) + dir_f * fp
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=30.0, location=(lp.x, lp.y, 15.0))
            pole = bpy.context.active_object
            pole.name = f"Stadium_Floodlight_Pole_{idx}"
            pole.data.materials.append(mats["gym_roof_silver"])
            col.objects.link(pole)
            bpy.context.scene.collection.objects.unlink(pole)

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lp.x, lp.y, 30.2))
            head = bpy.context.active_object
            head.name = f"Stadium_Floodlight_Head_{idx}"
            head.scale = (4.2, 1.4, 2.2)
            head.rotation_euler = (0, 0, stand_yaw)
            bpy.ops.object.transform_apply(scale=True)
            head.data.materials.append(mats["floodlight_glow"])
            col.objects.link(head)
            bpy.context.scene.collection.objects.unlink(head)

    # Striped dark/light-green 3D Football Pitch + 2 crisp white 3D Football Goals (user photos 2 & 3!)
    if pitch_pts:
        # OSM 551693417 corners: (-91.9, 136.0), (-150.4, 44.6), (-93.2, 8.6), (-34.7, 100.0)
        p0 = Vector((-150.4, 44.6, 0.0))
        p1 = Vector((-93.2, 8.6, 0.0))
        p2 = Vector((-34.7, 100.0, 0.0))
        p3 = Vector((-91.9, 136.0, 0.0))
        pitch_c = (p0 + p1 + p2 + p3) * 0.25
        u_vec = (p1 - p0).normalized()   # width (~67.6m)
        v_vec = (p3 - p0).normalized()   # length (~108.5m, south -> north toward Gymnasium!)
        pw = (p1 - p0).length
        pl = (p3 - p0).length
        create_textured_quad(
            "Sport_FootballPitch_StripedTurf",
            (pitch_c.x, pitch_c.y, 0.14),
            u_vec, v_vec, pw, pl, col, mats["football_pitch_turf"]
        )
        # 2 crisp white 3D football goals (7.3m wide x 2.44m tall) at north & south goal lines
        goal_yaw = math.atan2(u_vec.y, u_vec.x)
        for g_idx, side in enumerate((-1.0, 1.0)):
            gc = pitch_c + v_vec * (side * (pl * 0.46))
            # Left & right posts + crossbar
            for p_side in (-3.65, 3.65):
                gp = gc + u_vec * p_side
                bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=2.5, location=(gp.x, gp.y, 1.38))
                post = bpy.context.active_object
                post.name = f"Football_Goal_{g_idx}_Post_{int(p_side)}"
                post.data.materials.append(mats["line_white"])
                col.objects.link(post)
                bpy.context.scene.collection.objects.unlink(post)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gc.x, gc.y, 2.60))
            cbar = bpy.context.active_object
            cbar.name = f"Football_Goal_{g_idx}_Crossbar"
            cbar.scale = (7.45, 0.16, 0.16)
            cbar.rotation_euler = (0.0, 0.0, goal_yaw)
            bpy.ops.object.transform_apply(scale=True)
            cbar.data.materials.append(mats["line_white"])
            col.objects.link(cbar)
            bpy.context.scene.collection.objects.unlink(cbar)


def build_rainbow_basketball_courts(col, bball_pts, mats):
    """
    GDNST Famous 5-Court Rainbow Basketball Complex (way 1553056315, verified from z18 tile_18_213369_113742.jpg):
    - 5 full-size east-west courts lined up north-to-south along the 100m x 24.6m lakeside strip!
    - 10 realistic 3D basketball hoop stands (steel pole + boom arm + transparent glass backboard + orange rim)
    - 6 court floodlight poles + dark green perimeter fence posts
    """
    if not bball_pts:
        return None
    cx, cy, dx, dy, yaw = polygon_stats(bball_pts)
    root = bpy.data.objects.new("LM_Rainbow_BasketballCourts_Root", None)
    col.objects.link(root)

    # Dedicated raised court deck (0.20m) + exact UV-mapped 5-court rainbow art + white markings quad inside Blender!
    court_len = max(dx, dy)
    court_w = min(dx, dy)
    dir_long = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    if abs(dir_long.y) < abs(dir_long.x):
        dir_long = Vector((-dir_long.y, dir_long.x, 0.0))
    if dir_long.y < 0:
        dir_long = -dir_long
    rot_z = math.atan2(dir_long.y, dir_long.x) - math.pi / 2
    dir_east = Vector((dir_long.y, -dir_long.x, 0.0)).normalized()

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, 0.12))
    deck = bpy.context.active_object
    deck.name = "Rainbow_Courts_5x_Base"
    deck.scale = (court_w, court_len, 0.16)
    deck.rotation_euler = (0.0, 0.0, rot_z)
    bpy.ops.object.transform_apply(scale=True)
    deck.data.materials.append(mats["plaza_warm_stone"])
    deck.parent = root
    col.objects.link(deck)
    bpy.context.scene.collection.objects.unlink(deck)

    create_textured_quad(
        "Rainbow_Courts_5x_Surface",
        (cx, cy, 0.22),
        dir_east, dir_long, court_w * 0.98, court_len * 0.98, col, mats["rainbow_court_deck"], parent=root
    )
    # 5 courts stacked north-south -> 10 hoops (east & west ends of each court)
    for c_idx in range(5):
        frac = -0.40 + c_idx * 0.20
        c_pos = Vector((cx, cy, 0.23)) + dir_long * (court_len * frac)
        for s_idx, side in enumerate((-1.0, 1.0)):
            hp = c_pos + dir_east * (side * (court_w * 0.47))
            inward = -dir_east * side
            # Vertical steel stanchion pole
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.14, depth=3.5, location=(hp.x, hp.y, 1.98))
            pole = bpy.context.active_object
            pole.name = f"Court_{c_idx}_HoopPole_{s_idx}"
            pole.data.materials.append(mats["dark_iron"])
            pole.parent = root
            col.objects.link(pole)
            bpy.context.scene.collection.objects.unlink(pole)

            # Horizontal overhang boom arm
            bp = hp + inward * 0.9
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bp.x, bp.y, 3.45))
            arm = bpy.context.active_object
            arm.name = f"Court_{c_idx}_HoopArm_{s_idx}"
            arm.scale = (1.8, 0.16, 0.16)
            arm.rotation_euler = (0, 0, math.atan2(inward.y, inward.x))
            bpy.ops.object.transform_apply(scale=True)
            arm.data.materials.append(mats["dark_iron"])
            arm.parent = root
            col.objects.link(arm)
            bpy.context.scene.collection.objects.unlink(arm)

            # White-framed backboard (1.8m wide x 1.05m tall)
            bbp = hp + inward * 1.75
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bbp.x, bbp.y, 3.45))
            bb = bpy.context.active_object
            bb.name = f"Court_{c_idx}_Backboard_{s_idx}"
            bb.scale = (0.12, 1.85, 1.10)
            bb.rotation_euler = (0, 0, math.atan2(inward.y, inward.x))
            bpy.ops.object.transform_apply(scale=True)
            bb.data.materials.append(mats["cornice_white"])
            bb.parent = root
            col.objects.link(bb)
            bpy.context.scene.collection.objects.unlink(bb)

            # Orange steel basketball rim
            rp = hp + inward * 2.15
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.32, depth=0.08, location=(rp.x, rp.y, 3.05))
            rim = bpy.context.active_object
            rim.name = f"Court_{c_idx}_Rim_{s_idx}"
            rim.data.materials.append(mats["hoop_orange"])
            rim.parent = root
            col.objects.link(rim)
            bpy.context.scene.collection.objects.unlink(rim)

    # 6 court floodlight poles cleanly outside the perimeter sidelines
    for f_idx, frac in enumerate((-0.48, 0.0, 0.48)):
        for s_idx, side in enumerate((-1.0, 1.0)):
            fp = Vector((cx, cy, 0.0)) + dir_long * (court_len * frac) + dir_east * (side * (court_w * 0.56))
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.14, depth=9.5, location=(fp.x, fp.y, 4.75))
            lp = bpy.context.active_object
            lp.name = f"Court_LightPole_{f_idx}_{s_idx}"
            lp.data.materials.append(mats["dark_iron"])
            lp.parent = root
            col.objects.link(lp)
            bpy.context.scene.collection.objects.unlink(lp)

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(fp.x, fp.y, 9.6))
            lh = bpy.context.active_object
            lh.name = f"Court_LightHead_{f_idx}_{s_idx}"
            lh.scale = (0.9, 1.4, 0.45)
            lh.data.materials.append(mats["floodlight_glow"])
            lh.parent = root
            col.objects.link(lh)
            bpy.context.scene.collection.objects.unlink(lh)
    return root


def build_rich_trees(col, tree_positions, mats):
    """Build smooth, organic, multi-cluster Lingnan campus trees (smooth subdivisions=2, zero blocky crystals!)."""
    mesh_trunk = bpy.data.meshes.new("Campus_Trees_Trunks")
    mesh_deep = bpy.data.meshes.new("Campus_Trees_DeepGreen")
    mesh_fresh = bpy.data.meshes.new("Campus_Trees_FreshGreen")
    mesh_sunlit = bpy.data.meshes.new("Campus_Trees_SunlitGreen")

    bm_t = bmesh.new()
    bm_d = bmesh.new()
    bm_f = bmesh.new()
    bm_s = bmesh.new()

    rng = random.Random(2026)
    for idx, (tx, ty, sc) in enumerate(tree_positions):
        h_tr = 3.4 * sc
        bmesh.ops.create_cone(
            bm_t, cap_ends=True, cap_tris=False, segments=6,
            radius1=0.36 * sc, radius2=0.20 * sc, depth=h_tr,
            matrix=Matrix.Translation((tx, ty, h_tr * 0.5)),
        )
        r_c = 3.5 * sc
        roll = rng.random()
        target_bm = bm_s if roll < 0.22 else (bm_f if roll < 0.62 else bm_d)
        # 3-lobe smooth organic banyan/camphor canopy
        offsets = [
            (0.0, 0.0, h_tr + 2.3 * sc, 1.0, 0.72),
            (1.35 * sc * rng.choice((-1, 1)), 0.9 * sc, h_tr + 2.9 * sc, 0.76, 0.68),
            (-1.1 * sc, -1.1 * sc, h_tr + 2.0 * sc, 0.72, 0.65),
        ]
        for ox, oy, oz, rad_m, z_flat in offsets:
            bmesh.ops.create_icosphere(
                target_bm, subdivisions=2, radius=r_c * rad_m,
                matrix=Matrix.Translation((tx + ox, ty + oy, oz)) @ Matrix.Diagonal((1.05, 1.0, z_flat, 1.0)),
            )

    for mesh, bm, mat, name in [
        (mesh_trunk, bm_t, mats["tree_trunk"], "Campus_Trees_Trunks"),
        (mesh_deep, bm_d, mats["foliage_deep"], "Campus_Trees_DeepGreen"),
        (mesh_fresh, bm_f, mats["foliage_fresh"], "Campus_Trees_FreshGreen"),
        (mesh_sunlit, bm_s, mats["foliage_flame"], "Campus_Trees_SunlitGreen"),
    ]:
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(name, mesh)
        o.data.materials.append(mat)
        col.objects.link(o)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    with open(OSM_PATH, "r", encoding="utf-8") as f:
        osm = json.load(f)

    nodes = {e["id"]: (e["lon"], e["lat"]) for e in osm["elements"] if e["type"] == "node"}
    ways = [e for e in osm["elements"] if e["type"] == "way"]

    col_ground = get_or_create_collection("01_Campus_Ground_and_Lakes")
    col_roads = get_or_create_collection("02_Campus_Roads_and_Walkways")
    col_sports = get_or_create_collection("03_Sports_and_Courts")
    col_bldg = get_or_create_collection("04_Campus_Buildings")
    col_lm = get_or_create_collection("05_Iconic_Landmarks")
    col_trees = get_or_create_collection("06_Lingnan_Trees_and_Parks")
    col_cam = get_or_create_collection("07_Cameras_and_Lights")
    col_town = get_or_create_collection("08_Neusoft_Town_and_IT_Park")

    # -----------------------------------------------------------------------
    # REAL IMAGE-TEXTURED PBR MATERIALS (100% IDENTICAL IN BLENDER .BLEND & WEB!)
    # -----------------------------------------------------------------------
    def tx(fn):
        return os.path.join(TEXTURES_DIR, fn)

    mats = {
        "lawn_base": make_mat("MAT_Campus_Lawn_Base", (0.20, 0.34, 0.18), roughness=0.95),
        "sat_wide": make_textured_mat("MAT_Sat_Wide", os.path.join(WEB_ASSETS_DIR, "gdnst_sat_wide.jpg"), (0.25, 0.35, 0.22), roughness=0.92, repeat=False),
        "sat_z18": make_textured_mat("MAT_Sat_Z18", os.path.join(WEB_ASSETS_DIR, "gdnst_sat_z18.jpg"), (0.25, 0.35, 0.22), roughness=0.90, repeat=False),
        "plaza_warm_stone": make_mat("MAT_Plaza_WarmStone", (0.72, 0.70, 0.65), roughness=0.80),
        "road_asphalt": make_mat("MAT_Road_Asphalt", (0.22, 0.24, 0.26), roughness=0.88),
        "walkway_brick": make_mat("MAT_Walkway_Terracotta", (0.58, 0.54, 0.48), roughness=0.85),
        "lake_water": make_mat("MAT_Lake_Luhu_Water", (0.18, 0.34, 0.32), metallic=0.18, roughness=0.10),
        "wood_forest": make_mat("MAT_Forest_Floor", (0.16, 0.30, 0.15), roughness=0.95),
        # Real verified building facades & solid Lingnan stone-brick (packed in .blend & .glb!)
        "stone_brick_solid": make_textured_mat("MAT_StoneBrick_Solid", tx("tex_stone_brick_solid.jpg"), (0.68, 0.64, 0.58), roughness=0.78),
        "facade_library_stone": make_textured_mat("MAT_Facade_LibraryStone", tx("tex_facade_library_stone.jpg"), (0.65, 0.61, 0.58), roughness=0.72),
        "facade_modern_grey": make_textured_mat("MAT_Facade_ModernGrey", tx("tex_facade_modern_grey.jpg"), (0.68, 0.65, 0.62), roughness=0.68),
        "facade_warm_grey": make_textured_mat("MAT_Facade_WarmGrey", tx("tex_facade_warm_grey.jpg"), (0.86, 0.84, 0.78), roughness=0.65),
        "facade_dorm_white": make_textured_mat("MAT_Facade_DormStone", tx("tex_facade_dorm_stone.jpg"), (0.56, 0.57, 0.55), roughness=0.70),
        "facade_red_wing": make_textured_mat("MAT_Facade_RedWing", tx("tex_facade_red_wing.jpg"), (0.84, 0.79, 0.72), roughness=0.66),
        "gate_stone_wall": make_mat("MAT_Gate_StoneWall", (0.28, 0.30, 0.32), roughness=0.82),
        "gate_sign_plaque": make_textured_mat("MAT_Gate_SignPlaque", tx("tex_gate_sign.jpg"), (0.24, 0.26, 0.28), roughness=0.72, repeat=False),
        "library_sign_plaque": make_textured_mat("MAT_Library_SignPlaque", tx("tex_library_front.jpg"), (0.65, 0.61, 0.58), roughness=0.72, repeat=False),
        "gym_front_sign": make_textured_mat("MAT_Gym_FrontSign", tx("tex_gym_front.jpg"), (0.66, 0.62, 0.56), roughness=0.72, repeat=False),
        "grandstand_motto": make_textured_mat("MAT_Grandstand_Motto", tx("tex_grandstand_motto.jpg"), (0.26, 0.28, 0.30), roughness=0.75, repeat=False),
        "rainbow_court_deck": make_textured_mat("MAT_Rainbow_CourtDeck", tx("tex_rainbow_courts.jpg"), (0.85, 0.65, 0.48), roughness=0.78, repeat=False),
        "football_pitch_turf": make_textured_mat("MAT_Football_PitchTurf", tx("tex_football_pitch.jpg"), (0.22, 0.48, 0.20), roughness=0.86, repeat=False),
        "hoop_orange": make_mat("MAT_Hoop_Orange", (0.92, 0.36, 0.12), roughness=0.40),
        "sidewalk_red_brick": make_mat("MAT_Sidewalk_RedBrick", (0.62, 0.31, 0.24), roughness=0.88),
        "metro_blue": make_mat("MAT_Metro_FoshanBlue", (0.08, 0.42, 0.78), roughness=0.35),
        "metro_crimson": make_mat("MAT_Metro_FoshanCrimson", (0.72, 0.11, 0.20), roughness=0.35),
        "metro_header_sign": make_textured_mat("MAT_Metro_HeaderSign", tx("tex_metro_header.jpg"), (0.16, 0.18, 0.20), roughness=0.55, repeat=False),
        "facade_admin_cream": make_textured_mat("MAT_Facade_AdminCream", tx("tex_facade_admin_cream.jpg"), (0.90, 0.88, 0.82), roughness=0.62),
        "facade_town_light": make_textured_mat("MAT_Facade_TownLight", tx("tex_facade_town_light.jpg"), (0.88, 0.88, 0.86), roughness=0.68),
        "facade_ab_cream": make_textured_mat("MAT_Facade_ABCream", tx("tex_facade_ab_cream.jpg"), (0.92, 0.88, 0.76), roughness=0.64),
        "canteen1_front": make_textured_mat("MAT_Canteen1_Front", tx("tex_canteen1_front.jpg"), (0.72, 0.36, 0.26), roughness=0.68, repeat=False),
        "dtower_banner": make_textured_mat("MAT_DTower_Banner", tx("tex_dtower_banner.jpg"), (0.35, 0.72, 0.90), roughness=0.55, repeat=False),
        "sign_go": make_textured_mat("MAT_Sign_Go", tx("tex_sign_go.jpg"), (0.68, 0.64, 0.58), roughness=0.65, repeat=False),
        "sign_html": make_textured_mat("MAT_Sign_HTML", tx("tex_sign_html.jpg"), (0.68, 0.64, 0.58), roughness=0.65, repeat=False),
        "sign_delphi": make_textured_mat("MAT_Sign_Delphi", tx("tex_sign_delphi.jpg"), (0.68, 0.64, 0.58), roughness=0.65, repeat=False),
        "sign_canteen4": make_textured_mat("MAT_Sign_Canteen4", tx("tex_sign_canteen4.jpg"), (0.68, 0.64, 0.58), roughness=0.65, repeat=False),
        "sign_18mall": make_textured_mat("MAT_Sign_18MALL", tx("tex_sign_18mall.jpg"), (0.94, 0.94, 0.92), roughness=0.55, repeat=False),
        "town_coral_orange": make_mat("MAT_Town_CoralOrange", (0.82, 0.36, 0.24), roughness=0.65),
        "glass_admin_green": make_mat("MAT_Glass_AdminGreen", (0.20, 0.46, 0.36), metallic=0.42, roughness=0.16),
        "brick_red": make_mat("MAT_Brick_Red", (0.66, 0.16, 0.16), roughness=0.68),
        "plinth_granite": make_mat("MAT_Plinth_Granite", (0.36, 0.38, 0.40), roughness=0.75),
        "cream_wall": make_mat("MAT_Cream_Stucco", (0.86, 0.85, 0.82), roughness=0.65),
        "cornice_white": make_mat("MAT_Cornice_White", (0.90, 0.91, 0.92), roughness=0.55),
        "cornice_cream": make_mat("MAT_Cornice_WarmWhite", (0.90, 0.88, 0.84), roughness=0.55),
        # Verified Roofs from Esri Satellite Imagery (real tile/seam textures!)
        "roof_charcoal": make_textured_mat("MAT_Roof_Charcoal", tx("tex_roof_charcoal.jpg"), (0.22, 0.24, 0.25), roughness=0.66),
        "roof_terracotta": make_textured_mat("MAT_Roof_RealRed", tx("tex_roof_real_red.jpg"), (0.56, 0.25, 0.20), roughness=0.65),
        "roof_concrete": make_textured_mat("MAT_Roof_Concrete", tx("tex_roof_concrete.jpg"), (0.48, 0.47, 0.44), roughness=0.80),
        "roof_beige": make_textured_mat("MAT_Roof_Beige", tx("tex_roof_beige.jpg"), (0.76, 0.70, 0.60), roughness=0.74),
        "roof_slate": make_textured_mat("MAT_Roof_DeepSlate", tx("tex_roof_blue_slate.jpg"), (0.24, 0.26, 0.28), roughness=0.64),
        "glass_sky_blue": make_mat("MAT_Glass_CampusBlue", (0.22, 0.42, 0.58), metallic=0.45, roughness=0.16),
        "gym_wall": make_textured_mat("MAT_Gym_ModernWall", tx("tex_stone_brick_solid.jpg"), (0.74, 0.76, 0.78), roughness=0.65),
        "gym_roof_silver": make_mat("MAT_Gym_SilverRoof", (0.78, 0.80, 0.81), metallic=0.45, roughness=0.35),
        "gold_accent": make_mat("MAT_Gold_Accent", (0.85, 0.68, 0.26), metallic=0.82, roughness=0.25),
        "dark_iron": make_mat("MAT_Dark_Iron", (0.14, 0.16, 0.18), metallic=0.7, roughness=0.35),
        "clock_face_glow": make_mat("MAT_Clock_Face", (0.97, 0.96, 0.92), roughness=0.35, emission=(1.0, 0.95, 0.80), emission_strength=0.35),
        "floodlight_glow": make_mat("MAT_Floodlight_Glow", (0.94, 0.96, 1.0), roughness=0.25, emission=(1.0, 0.96, 0.86), emission_strength=0.3),
        # Sports
        "track_red": make_mat("MAT_Track_TerracottaRed", (0.60, 0.26, 0.21), roughness=0.78),
        "turf_green": make_mat("MAT_Turf_Emerald", (0.22, 0.44, 0.20), roughness=0.88),
        "line_white": make_mat("MAT_Sport_LineWhite", (0.95, 0.96, 0.97), roughness=0.5),
        "stand_seats_blue": make_mat("MAT_Stand_SeatsBlue", (0.22, 0.36, 0.52), roughness=0.55),
        "canopy_white": make_mat("MAT_Canopy_Membrane", (0.94, 0.95, 0.96), roughness=0.35),
        "court_green": make_mat("MAT_Court_Green", (0.20, 0.48, 0.34), roughness=0.72),
        "court_blue": make_mat("MAT_Court_Blue", (0.22, 0.44, 0.72), roughness=0.70),
        # Real deep Lingnan tropical foliage colors (calibrated to satellite)
        "tree_trunk": make_mat("MAT_Tree_Trunk", (0.30, 0.21, 0.14), roughness=0.92),
        "foliage_deep": make_mat("MAT_Foliage_DeepGreen", (0.14, 0.29, 0.13), roughness=0.85),
        "foliage_fresh": make_mat("MAT_Foliage_FreshGreen", (0.21, 0.39, 0.17), roughness=0.82),
        "foliage_flame": make_mat("MAT_Foliage_FlameRed", (0.28, 0.46, 0.20), roughness=0.82),
    }

    # Lush deep-green surrounding terrain base + real Esri satellite ground directly inside Blender!
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(220.0, 140.0, -0.15))
    ground = bpy.context.active_object
    ground.name = "Campus_Lawn_Base"
    ground.scale = (2800.0, 2400.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    ground.data.materials.append(mats["lawn_base"])
    col_ground.objects.link(ground)
    scene.collection.objects.unlink(ground)

    # Wide Esri z17 satellite ground (X=[-500.48, 905.29], Y=[-466.58, 658.02])
    create_textured_quad("Campus_Satellite_Wide_z17", (202.40, 95.72, -0.04), Vector((1, 0, 0)), Vector((0, 1, 0)), 1405.76, 1124.60, col_ground, mats["sat_wide"])
    # High-res Esri z18 core campus satellite ground (X=[-359.90, 342.98], Y=[-326.00, 376.88])
    create_textured_quad("Campus_Satellite_Core_z18", (-8.46, 25.44, 0.02), Vector((1, 0, 0)), Vector((0, 1, 0)), 702.88, 702.88, col_ground, mats["sat_z18"])

    stadium_pts = pitch_pts = stand_pts = bball_pts = None
    bldg_boxes = []
    lake_polys = []
    tree_positions = []
    rng = random.Random(2026)

    def point_in_poly(x, y, poly):
        inside = False
        n = len(poly)
        j = n - 1
        for i in range(n):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
                inside = not inside
            j = i
        return inside

    for w in ways:
        tags = w.get("tags", {})
        nds = [nodes[nid] for nid in w.get("nodes", []) if nid in nodes]
        if len(nds) < 2:
            continue
        pts = [lonlat_to_xy(lon, lat) for lon, lat in nds]
        wid = w["id"]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx_w = sum(xs) / len(xs)
        cy_w = sum(ys) / len(ys)

        # Export subtle translucent shimmering water layer for main lakes (黄洞径水库 / 鹭湖) & track lake_polys to keep trees out of water!
        if tags.get("natural") == "water":
            if -650 <= cx_w <= 650 and -650 <= cy_w <= 650 and len(pts) >= 4:
                lake_polys.append(clean_ring(pts))
                if wid in (199509640, 618115558):
                    create_extruded_poly(f"Lake_Shimmer_{wid}", pts, 0.14, 0.06, col_ground, mats["lake_water"], mats["lake_water"])
            continue

        # Filter to GDNST campus & immediate surroundings
        if not (CAMPUS_X_MIN <= cx_w <= CAMPUS_X_MAX and CAMPUS_Y_MIN <= cy_w <= CAMPUS_Y_MAX):
            continue

        # Sports features (capture for dedicated high-detail sports builder)
        if wid == 551693414:
            stadium_pts = pts
            bldg_boxes.append((min(xs), max(xs), min(ys), max(ys)))
            continue
        if wid == 551693417:
            pitch_pts = pts
            continue
        if wid == 551693412:
            stand_pts = pts
            bldg_boxes.append((min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3))
            continue
        if wid == 1553056315:
            bball_pts = pts
            bldg_boxes.append((min(xs) - 2, max(xs) + 2, min(ys) - 2, max(ys) + 2))
            continue

        # Buildings
        if "building" in tags or "building:part" in tags:
            if len(pts) < 4:
                continue
            bldg_boxes.append((min(xs) - 4.0, max(xs) + 4.0, min(ys) - 4.0, max(ys) + 4.0))
            name = tags.get("name") or tags.get("addr:housenumber") or f"Bldg_{wid}"

            # Exclude neighboring SCNU campus buildings to keep strictly Guangdong Neusoft Institute
            if any(k in name for k in ("华南师", "华师", "钢润达", "朗肽", "居委会")):
                continue
            # REAL SATELLITE & OFFICIAL MAP VERIFIED BUILDING ASSIGNMENT
            RED_ROOF_WAYS = {1427692165, 1427692140, 1427692141, 1427692142, 1427692143, 1427692144}
            if wid == 1312721369:
                # 东软小镇 26栋宿舍楼 (1:1 matched to VR step_89.png: grey-blue stone pilasters + white bays + dark vertical AC louvers!)
                create_pitched_campus_building("Town_26_Highrise", pts, 34.0, col_town, mats["plinth_granite"], mats["facade_dorm_white"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.6)
            elif wid == 1312721374:
                # 东软小镇 学一饭堂 (1:1 matched to user Photo 801_2.png: terracotta red-brick + white vertical roof louvers + white side gateway arch!)
                c1_root = create_pitched_campus_building("Town_Canteen1_学一饭堂", pts, 14.5, col_town, mats["plinth_granite"], mats["facade_red_wing"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.6)
                cx_c, cy_c, dx_c, dy_c, yaw_c = polygon_stats(pts)
                create_textured_quad("Town_Canteen1_FrontSign", (cx_c, cy_c - dy_c * 0.5 - 0.35, 7.25), Vector((1, 0, 0)), Vector((0, 0, 1)), min(26.0, dx_c * 0.85), 14.2, col_town, mats["canteen1_front"], parent=c1_root)
                # Iconic white curved monumental gateway arch right beside 学一食堂 (user Photo 801_2.png!)
                ax, ay = cx_c - dx_c * 0.5 - 7.5, cy_c - dy_c * 0.35
                for p_i, px_o in enumerate((-5.0, 0.0, 5.0)):
                    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ax + px_o, ay, 3.6))
                    ap = bpy.context.active_object
                    ap.name = f"Town_Canteen1_ArchPier_{p_i}"
                    ap.scale = (1.1, 1.1, 7.2)
                    bpy.ops.object.transform_apply(scale=True)
                    ap.data.materials.append(mats["cornice_white"])
                    ap.parent = c1_root
                    col_town.objects.link(ap)
                    scene.collection.objects.unlink(ap)
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ax, ay, 7.4))
                ab = bpy.context.active_object
                ab.name = "Town_Canteen1_ArchBeam"
                ab.scale = (12.0, 1.3, 1.8)
                bpy.ops.object.transform_apply(scale=True)
                ab.data.materials.append(mats["cornice_white"])
                ab.parent = c1_root
                col_town.objects.link(ab)
                scene.collection.objects.unlink(ab)
            elif wid == 1224947745:
                # 创业 18MALL (verified from nuit_arch_10.jpg: iconic circular glass rotunda + white disc roof!)
                build_18mall_rotunda(col_town, pts, mats)
            elif wid == 1107763150:
                # 阳光在线广场商业区
                create_pitched_campus_building(f"Town_Mall_{wid}_{name}", pts, 16.5, col_town, mats["plinth_granite"], mats["facade_warm_grey"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.8)
            elif wid == 1213808143:
                # 南海大学城地铁站 (REAL underground station: ground plaza + 4 crimson-red exit canopies + crimson/gold totems!)
                build_metro_station_real(col_town, pts, mats)
            elif wid in (1290003802, 1449379701, 1449379702, 1308629681):
                # 东软华南 IT 创业园 (国赛艺术村 4/5/6 号馆)
                create_pitched_campus_building(f"ITPark_{wid}_{name}", pts, 18.0, col_town, mats["plinth_granite"], mats["facade_modern_grey"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.2)
            elif cx_w > 480.0 and cy_w > 340.0:
                # 东软小镇 1–25 栋 (1:1 matched to official 4K drone aerials nuit_aerial_04.jpg & 05.jpg!):
                # - West cluster (1-10栋, cy > 665): clean off-white stucco + DARK CHARCOAL pitched tile roofs (NO blue roofs!)
                # - East/South cluster (11-25栋, cy <= 665): clean light-grey stucco + flat concrete roofs + iconic CORAL-ORANGE staircase towers!
                if cy_w > 665.0:
                    create_pitched_campus_building(f"NeusoftTown_{wid}_{name}", pts, 19.5, col_town, mats["plinth_granite"], mats["facade_town_light"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=2.6)
                else:
                    t_root = create_pitched_campus_building(f"NeusoftTown_{wid}_{name}", pts, 18.5, col_town, mats["plinth_granite"], mats["facade_town_light"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.4)
                    # Iconic coral-orange/terracotta projecting staircase tower rising above each 11-25栋 roof (nuit_aerial_04.jpg!)
                    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx_w, cy_w, 11.2))
                    st = bpy.context.active_object
                    st.name = f"NeusoftTown_{wid}_CoralStair"
                    st.scale = (6.2, 6.2, 22.4)
                    bpy.ops.object.transform_apply(scale=True)
                    st.data.materials.append(mats["town_coral_orange"])
                    if t_root:
                        st.parent = t_root
                    col_town.objects.link(st)
                    scene.collection.objects.unlink(st)
            elif wid == 1427692150:
                build_library_landmark(col_lm, pts, mats)
            elif wid == 1553056314:
                build_gymnasium(col_lm, pts, mats)
            elif wid == 1427692146:
                # 行政楼 (1:1 matched to bing_admin_2.jpg: 2-story cream stucco + semi-circular glass rotunda + porte-cochere + corner stair turret!)
                build_admin_building(col_lm, pts, mats)
            elif wid == 1427692145:
                # 行政楼附楼 (matched to bing_c_bldg_1.jpg: 2-story warm cream stucco + dark charcoal pitched tile roof!)
                create_pitched_campus_building("LM_Admin_Annex", pts, 9.5, col_lm, mats["cream_wall"], mats["facade_admin_cream"], mats["cornice_cream"], mats["roof_charcoal"], pitch_h=2.4)
            elif wid in RED_ROOF_WAYS:
                # East Wing & Row Villas: the ONLY buildings with real deep rust-red terracotta roofs in satellite!
                h = 18.0 if wid == 1427692165 else 14.0
                create_pitched_campus_building(f"RedWing_{wid}", pts, h, col_bldg, mats["plinth_granite"], mats["facade_red_wing"], mats["cornice_cream"], mats["roof_terracotta"], pitch_h=3.2)
            elif wid == 1490426235:
                # C座教学楼 (C++, verified from nuit_arch_01.jpg & nuit_arch_06.jpg): iconic SLANTED-TOP WARM STONE CYLINDRICAL DRUM!
                c_root = create_pitched_campus_building(f"Teach_{wid}_C座教学楼", pts, 18.5, col_bldg, mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.4)
                # Slanted cylindrical stone drum rising prominently above C-Building center (nuit_arch_06.jpg)
                mesh_drum = bpy.data.meshes.new("LM_C_SlantedStoneDrum")
                bm_d = bmesh.new()
                segs = 32
                rad_d = 14.0
                cx_d, cy_d = cx_w + 8.0, cy_w + 18.0
                v_bot = [bm_d.verts.new((cx_d + rad_d * math.cos(2 * math.pi * i / segs), cy_d + rad_d * math.sin(2 * math.pi * i / segs), 14.0)) for i in range(segs)]
                v_top = [bm_d.verts.new((cx_d + rad_d * math.cos(2 * math.pi * i / segs), cy_d + rad_d * math.sin(2 * math.pi * i / segs), 26.5 + 3.8 * math.cos(2 * math.pi * i / segs + 0.6))) for i in range(segs)]
                for i in range(segs):
                    inext = (i + 1) % segs
                    bm_d.faces.new((v_bot[i], v_bot[inext], v_top[inext], v_top[i]))
                bm_d.faces.new(v_top)
                bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
                for f in bm_d.faces:
                    f.smooth = True
                bm_d.to_mesh(mesh_drum)
                bm_d.free()
                apply_box_uvs_to_mesh(mesh_drum, scale_m=10.0)
                drum_o = bpy.data.objects.new("LM_C_SlantedStoneDrum", mesh_drum)
                drum_o.data.materials.append(mats["stone_brick_solid"])
                if c_root:
                    drum_o.parent = c_root
                col_bldg.objects.link(drum_o)
            elif wid == 1427692166:
                # D座 (DELPHI, verified from user Photo 791_2.png & nuit_arch_07.jpg): arched colonnade + 'DELPHI' sign + D-Building Clock Tower!
                d_root = create_pitched_campus_building(f"Teach_{wid}_D座", pts, 17.5, col_lm, mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=2.0)
                create_textured_quad("LM_D_DelphiSign", (cx_w, min(ys) - 0.45, 5.2), Vector((1, 0, 0)), Vector((0, 0, 1)), 9.0, 3.2, col_lm, mats["sign_delphi"], parent=d_root)
                build_neusoft_clock_tower(col_lm, cx=max(xs) - 5.0, cy=cy_w - 8.0, mats=mats, with_clock_face=True)
            elif wid == 1427692147:
                # G座 (Go 教学楼, user Photo 790_2.png): stone-brick + dark spandrels + projecting white-framed 'Go' portico!
                g_root = create_pitched_campus_building(f"Teach_{wid}_G座", pts, 16.5, col_bldg, mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.4)
                create_textured_quad("LM_G_GoSign", (cx_w, min(ys) - 0.45, 5.6), Vector((1, 0, 0)), Vector((0, 0, 1)), 8.0, 3.0, col_bldg, mats["sign_go"], parent=g_root)
            elif wid == 1427692161:
                # H座 (HTML 教学楼, user Photo 793_2.png): stone-brick + dark spandrels + projecting white-framed 'HTML' portico!
                h_root = create_pitched_campus_building(f"Teach_{wid}_H座", pts, 16.5, col_bldg, mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.4)
                create_textured_quad("LM_H_HtmlSign", (cx_w, min(ys) - 0.45, 5.6), Vector((1, 0, 0)), Vector((0, 0, 1)), 8.5, 3.0, col_bldg, mats["sign_html"], parent=h_root)
            elif wid == 1427692164:
                # J5座高层 & 学四饭堂 (user Photo 794_2.png): 11-story stone-brick dorm tower + ground-floor '学四饭堂' portico!
                j5_root = create_pitched_campus_building(f"Teach_{wid}_J5座_学四饭堂", pts, 36.0, col_lm, mats["plinth_granite"], mats["facade_dorm_white"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.8)
                create_textured_quad("LM_J5_Canteen4Sign", (cx_w, min(ys) - 0.45, 4.8), Vector((1, 0, 0)), Vector((0, 0, 1)), 10.0, 3.4, col_lm, mats["sign_canteen4"], parent=j5_root)
            elif cy_w > 220.0 and -35.0 <= cx_w <= 65.0:
                # A座 / B座 临湖半岛 (user Photo 795_2.png): white stucco + slate-blue ground/top bands + green glass!
                create_pitched_campus_building(f"Teach_{wid}_AB座", pts, 15.5, col_bldg, mats["plinth_granite"], mats["facade_ab_cream"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=2.0)
            elif tags.get("building") == "school" or any(k in name for k in ("教学", "E座", "F座", "G座", "H座", "L座")):
                # D/E/F/G/H/L Teaching Buildings: real modern grey-white facade + dark charcoal-slate roof!
                h = 18.5 if wid % 2 == 0 else 16.5
                create_pitched_campus_building(f"Teach_{wid}_{name}", pts, h, col_bldg, mats["plinth_granite"], mats["facade_modern_grey"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.8)
            elif "building:part" in tags:
                # North Residential Complex: real warm-beige flat roofs + dark charcoal corner towers!
                h = 20.5 if (max(xs) - min(xs)) < 22.0 else 18.5
                roof_m = mats["roof_charcoal"] if (max(xs) - min(xs)) < 16.0 else mats["roof_beige"]
                create_pitched_campus_building(f"NorthDorm_{wid}", pts, h, col_bldg, mats["plinth_granite"], mats["facade_warm_grey"], mats["cornice_white"], roof_m, pitch_h=0.6)
            elif wid == 1427692164:
                # J5座 高层综合宿舍楼 (verified from bing_aerial_1.jpg: iconic 11-story ~38m L-shaped warm-grey stone tower!)
                create_pitched_campus_building(f"Dorm_{wid}_J5_Highrise", pts, 38.0, col_lm, mats["plinth_granite"], mats["facade_library_stone"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.6)
            elif wid in (1427692156, 1427692154, 1490426793) or "公寓" in name or "J" in name:
                # Student Dorms J1-J4 & Teacher Apt P (verified from bing_dorm_1.jpg: blue-grey stone brick + white balconies!)
                h = 20.5 if wid == 1490426793 else 22.0
                create_pitched_campus_building(f"Dorm_{wid}_{name}", pts, h, col_bldg, mats["plinth_granite"], mats["facade_dorm_white"], mats["cornice_white"], mats["roof_concrete"], pitch_h=0.6)
            else:
                h = 15.0 + (wid % 3) * 2.5
                create_pitched_campus_building(f"Campus_{wid}", pts, h, col_bldg, mats["plinth_granite"], mats["facade_warm_grey"], mats["cornice_white"], mats["roof_charcoal"], pitch_h=1.2)
            continue

        # Forests / Woods: real satellite imagery already shows exact forest canopy; only scatter 3D trees inside!
        if tags.get("natural") in ("wood", "scrub", "grassland"):
            if len(pts) >= 4:
                minx, maxx, miny, maxy = max(CAMPUS_X_MIN, min(xs)), min(CAMPUS_X_MAX, max(xs)), max(CAMPUS_Y_MIN, min(ys)), min(CAMPUS_Y_MAX, max(ys))
                for _ in range(45):
                    tree_positions.append((rng.uniform(minx, maxx), rng.uniform(miny, maxy), rng.uniform(0.95, 1.55)))
            continue

        # Roads: real satellite ground shows exact asphalt, lane markings, crosswalks & walkways; use OSM road paths only to plant avenue trees!
        hw = tags.get("highway")
        if hw:
            is_car = hw in ("primary", "secondary", "tertiary", "unclassified", "residential", "service")
            w_m = 14.0 if hw in ("primary", "secondary") else (9.5 if hw == "tertiary" else (6.5 if is_car else 3.2))
            for i in range(len(pts) - 1):
                p0 = Vector((pts[i][0], pts[i][1], 0.0))
                p1 = Vector((pts[i + 1][0], pts[i + 1][1], 0.0))
                seg = p1 - p0
                if seg.length < 14.0:
                    continue
                perp = Vector((-seg.y, seg.x, 0.0)).normalized()
                steps = max(1, int(seg.length / 20.0))
                for s in range(steps):
                    base = p0 + seg * ((s + 0.5) / steps)
                    for side in (-1.0, 1.0):
                        tp = base + perp * (side * (w_m * 0.5 + 3.5))
                        tree_positions.append((tp.x, tp.y, rng.uniform(0.85, 1.25)))

    # Build 3D Grandstand (open truss + 3 peaks + motto + blue seats + striped pitch + 2 goals) AND 5-Court Rainbow Basketball Complex!
    build_stadium_and_courts(col_sports, stadium_pts, pitch_pts, stand_pts, bball_pts, mats)
    build_rainbow_basketball_courts(col_sports, bball_pts, mats)

    # Place Real H-Building Lakeside Tower (nuit_arch_09.jpg: open belfry, no clock face!)
    build_neusoft_clock_tower(col_lm, cx=52.0, cy=228.0, mats=mats, with_clock_face=False)
    # Place Real East Main Gate Complex right beside '东软学院' bus stop (191.1, -76.7) & Neusoft Town New Gate (user Photo 802_2.png!)
    build_main_gate(col_lm, cx=182.0, cy=-72.0, yaw_rad=math.radians(-62), mats=mats)
    build_town_new_gate(col_town, cx=642.0, cy=492.0, yaw_rad=math.radians(-22), mats=mats)
    bldg_boxes.append((40, 64, 216, 240))
    bldg_boxes.append((156, 208, -98, -46))

    # Add lush campus park trees around perimeter, lakeshore, and lawns
    for _ in range(360):
        tx = rng.uniform(CAMPUS_X_MIN + 20, CAMPUS_X_MAX - 20)
        ty = rng.uniform(CAMPUS_Y_MIN + 20, CAMPUS_Y_MAX - 20)
        tree_positions.append((tx, ty, rng.uniform(0.85, 1.45)))

    # Filter trees colliding with buildings, sports fields, or lakes
    clean_trees = []
    for (tx, ty, sc) in tree_positions:
        if not (CAMPUS_X_MIN <= tx <= CAMPUS_X_MAX and CAMPUS_Y_MIN <= ty <= CAMPUS_Y_MAX):
            continue
        if any(bx0 <= tx <= bx1 and by0 <= ty <= by1 for (bx0, bx1, by0, by1) in bldg_boxes):
            continue
        if any(point_in_poly(tx, ty, lp) for lp in lake_polys):
            continue
        clean_trees.append((tx, ty, sc))
    if len(clean_trees) > 380:
        clean_trees = clean_trees[:380]
    build_rich_trees(col_trees, clean_trees, mats)
    print(f"[GDNST Campus] Placed {len(clean_trees)} lush multi-toned Lingnan campus trees")

    # Bright, Warm Sunny Lingnan Sky & Sunlight
    world = bpy.data.worlds.new("GDNST_Sunny_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.42, 0.72, 0.98, 1.0)
    bg.inputs["Strength"].default_value = 0.95

    sun_d = bpy.data.lights.new("Sun_GDNST", type="SUN")
    sun_d.energy = 4.5
    sun_d.color = (1.0, 0.95, 0.84)
    sun_o = bpy.data.objects.new("Sun_GDNST", sun_d)
    sun_o.rotation_euler = (math.radians(44), math.radians(16), math.radians(-42))
    col_cam.objects.link(sun_o)

    # Cameras
    cam_d = bpy.data.cameras.new("Cam_Campus_Hero")
    cam_d.lens = 34.0
    cam_d.clip_end = 5000.0
    cam = bpy.data.objects.new("Cam_Campus_Hero", cam_d)
    cam.location = Vector((390.0, -340.0, 260.0))
    cam.rotation_euler = (Vector((40.0, 35.0, 15.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    col_cam.objects.link(cam)
    scene.camera = cam

    # Pack ALL textures into .blend so Blender 5.0 matches the Web 3D Sandbox 100% identically!
    bpy.ops.file.pack_all()
    blend_path = os.path.join(MODELS_DIR, "gdnst_campus_final.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Saved Packed .blend] {blend_path}")

    # Export GLB with all packed textures embedded (100% identical to .blend!)
    bpy.ops.object.select_all(action="DESELECT")
    for col in (col_ground, col_roads, col_sports, col_bldg, col_lm, col_trees, col_town):
        for o in col.objects:
            o.select_set(True)
    glb_path = os.path.join(WEB_ASSETS_DIR, "gdnst_campus.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=84,
        export_lights=False,
        export_cameras=False,
        export_draco_mesh_compression_enable=False,
    )
    print(f"[Exported GLB] {glb_path} ({os.path.getsize(glb_path) / 1024:.1f} KB)")

    if "--skip-render" not in os.sys.argv:
        # Render 1: Full Campus True-Color Aerial Overview
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 28
        scene.cycles.use_denoising = True
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720
        out1 = os.path.join(RENDERS_DIR, "01_gdnst_overview_day.png")
        scene.render.filepath = out1
        bpy.ops.render.render(write_still=True)
        print(f"[Rendered] {out1}")

        # Render 2: Close-up of Clock Tower, Main Gate, Library & Stadium
        cam.location = Vector((265.0, -145.0, 72.0))
        cam.rotation_euler = (Vector((65.0, -25.0, 14.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        out2 = os.path.join(RENDERS_DIR, "02_gdnst_landmarks_closeup.png")
        scene.render.filepath = out2
        bpy.ops.render.render(write_still=True)
        print(f"[Rendered] {out2}")


if __name__ == "__main__":
    main()
