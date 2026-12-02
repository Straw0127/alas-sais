"""Organic entity builders for ALAS-SAIS (skin-modifier bodies, cloth, props)."""
import bpy, bmesh, math, random
from mathutils import Vector
from lib import *

def skin_body(name, verts, edges, radii, mat, sub=2, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(v) for v in verts], edges, [])
    o = bpy.data.objects.new(name, me); o.location = loc
    bpy.context.collection.objects.link(o)
    sk = o.modifiers.new('skin', 'SKIN')
    for i, r in enumerate(radii):
        rr = r if isinstance(r, (tuple, list)) else (r, r)
        me.skin_vertices[0].data[i].radius = rr
    me.skin_vertices[0].data[0].use_root = True
    sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = sub; sb.render_levels = sub
    for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    o.data.materials.append(mat) if mat and not me.materials else None
    return o

def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)

def mat_skin(name, c1, c2, sss=0.15, rough=0.55):
    m = mat_noise(name, c1, c2, scale=25, rough=rough, bump=0.25)
    b = m.node_tree.nodes['Principled BSDF']
    try:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.6, 0.25, 0.15)
        b.inputs['Subsurface Scale'].default_value = 0.02
    except Exception: pass
    return m

def emission(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def drape_cloth(name, body_objs, size, loc, mat, frames=45, subdiv=46, thick=0.012):
    """Drop a square cloth onto collision objects and bake the result."""
    for b in body_objs:
        b.modifiers.new('col', 'COLLISION')
        b.collision.thickness_outer = 0.02
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=subdiv, y_subdivisions=subdiv, size=size, location=loc)
    c = bpy.context.active_object; c.name = name
    cl = c.modifiers.new('cloth', 'CLOTH')
    cl.settings.quality = 6; cl.settings.mass = 0.4
    cl.settings.tension_stiffness = 12; cl.settings.compression_stiffness = 12; cl.settings.bending_stiffness = 0.6
    cl.collision_settings.use_self_collision = False
    cl.collision_settings.distance_min = 0.008
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    cl.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.modifier_apply(modifier=cl.name)
    so = c.modifiers.new('sol', 'SOLIDIFY'); so.thickness = thick
    sb = c.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
    bpy.ops.object.shade_smooth()
    c.data.materials.append(mat)
    for b in body_objs:
        for m in list(b.modifiers):
            if m.type == 'COLLISION': b.modifiers.remove(m)
    sc.frame_set(frames)
    return c

# ---------------------------------------------------------------- KUMOT
def build_kumot(x=0, y=0, cloth_frames=70, peer=False):
    """2.3 m figure under a stained flower-print blanket, grey fingers, one eye in a moth hole."""
    skin = mat_skin('kSkin', (0.28, 0.27, 0.25), (0.42, 0.4, 0.37), sss=0.1)
    # skeleton: hunched spine, long neck bent forward, backward knees
    v = [(0, 0, 1.15), (0, 0.02, 1.55), (0, 0.06, 1.9), (0, -0.05, 2.12), (0, -0.2, 2.22),  # 0-4 spine/neck/head
    ] if not peer else [(0, 0, 1.15), (0, 0.02, 1.5), (0, 0.04, 1.82), (0, -0.12, 1.98), (0, -0.3, 1.9)]
    v += [
         (-0.12, 0.0, 1.1), (-0.13, 0.12, 0.62), (-0.12, -0.02, 0.08),
         (0.12, 0.0, 1.1), (0.13, 0.12, 0.62), (0.12, -0.02, 0.08),                      # 8-10 right leg
         (-0.2, 0.05, 1.85), (-0.3, -0.05, 1.45), (-0.26, -0.28, 1.2),                    # 11-13 left arm
         (0.2, 0.05, 1.85), (0.3, -0.05, 1.45), (0.24, -0.3, 1.25)]                       # 14-16 right arm
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10),
         (2, 11), (11, 12), (12, 13), (2, 14), (14, 15), (15, 16)]
    r = [0.17, 0.15, 0.13, 0.05, 0.12, 0.07, 0.05, 0.045, 0.07, 0.05, 0.045, 0.05, 0.035, 0.03, 0.05, 0.035, 0.03]
    body = skin_body('kumotBody', v, e, r, skin, loc=(x, y, 0))
    apply_mods(body)
    # blanket: draped from above
    blanket = mat_floral('kumotBlanket', (0.17, 0.05, 0.04), (0.33, 0.22, 0.09), (0.1, 0.11, 0.05), scale=7)
    nt = blanket.node_tree; b = nt.nodes['Principled BSDF']
    link = [l for l in nt.links if l.to_socket == b.inputs['Base Color']][0]; src = link.from_socket; nt.links.remove(link)
    tc = nt.nodes.new('ShaderNodeTexCoord'); st = nt.nodes.new('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 2.2; st.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], st.inputs['Vector'])
    sr = nt.nodes.new('ShaderNodeValToRGB'); sr.color_ramp.elements[0].position = 0.45; sr.color_ramp.elements[0].color = (0.12, 0.08, 0.05, 1); sr.color_ramp.elements[1].position = 0.6
    nt.links.new(st.outputs['Fac'], sr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    nt.links.new(src, mx.inputs['A']); nt.links.new(sr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    cloth = drape_cloth('kumotCloth', [body], 3.4, (x, y - 0.1, 2.42), blanket, frames=cloth_frames, subdiv=56)
    hp = (x, y - 0.22, 2.2) if not peer else (x, y - 0.33, 1.88)
    wrap = sphere('kHeadWrap', 0.15, hp, blanket, scale=(1.0, 1.1, 1.25))
    if peer: wrap.rotation_euler = (math.radians(20), math.radians(70), 0)
    dmw = wrap.modifiers.new('d', 'DISPLACE'); tw = bpy.data.textures.new('wrapT', 'CLOUDS'); tw.noise_scale = 0.035; dmw.texture = tw; dmw.strength = 0.07
    wrap.modifiers.new('sub', 'SUBSURF').levels = 2
    # moth hole eye + lid
    eyeM = mat_basic('kEye', (0.55, 0.45, 0.36), 0.12, emit=(0.6, 0.45, 0.35), emit_str=0.12)   # wet, not glowing
    ez = 2.15 if not peer else 1.86; ey = -0.405 if not peer else -0.5
    sphere('kEyeBall', 0.02, (x - 0.02, y + ey, ez), eyeM)
    pupil = mat_basic('kPupil', (0, 0, 0), 0.2)
    sphere('kPupil', 0.006, (x - 0.025, y + ey - 0.019, ez + 0.002), pupil)
    # (v3) her hands slip out of the shroud: a thin wrist, a bony palm, five long knuckled fingers hanging and curling,
    # dark nails (named kFinger* so the shroud pass gives them the dead grey skin)
    import entities2
    for s in (-1, 1):
        wx_, wy_ = x + s * 0.28, y - 0.33
        skin_body('kFingerWrist%d' % s, [(wx_, wy_ + 0.04, 1.4), (wx_, wy_, 1.31), (wx_ + s * 0.005, wy_ - 0.01, 1.25)], [(0, 1), (1, 2)], [0.03, 0.024, (0.034, 0.016)], skin, sub=2)   # wrist into a flat bony back of the hand
        before_ = set(o.name for o in bpy.data.objects)
        entities2._claws('kHand%d' % s, (wx_, wy_ - 0.012, 1.24), (s * 0.05, -0.2, -1.0), skin, n=4, L=0.19, spread=0.013, curl=0.035, splay=0.07, palm=1.3)   # hanging, fingers together, gnarled
        for o_ in bpy.data.objects:
            if o_.name not in before_ and not o_.name.endswith(tuple('N%d' % k for k in range(5))): o_.name = 'kFinger' + o_.name
    return body, cloth

# ---------------------------------------------------------------- MALIKMATA
def mat_static(name, flecks=0.66, color=(0.55, 0.95, 1.0), strength=1.6, scale=320):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = flecks; cr.color_ramp.elements[1].position = flecks + 0.06
    cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    nt.links.new(cr.outputs['Color'], em.inputs['Color'])
    # thin glossy layer so the TV light rims the silhouette
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value = (0.05, 0.07, 0.08, 1); gl.inputs['Roughness'].default_value = 0.35
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(gl.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m

def build_malikmata(x=0, y=0, rotz=0.0):
    st = mat_static('malikStatic')
    v = [(0, 0, 1.05), (0, 0.01, 1.4), (0, 0.03, 1.72), (0.03, 0.0, 1.88), (0.07, -0.02, 2.02),     # 0-4
         (-0.1, 0, 1.0), (-0.11, 0.02, 0.55), (-0.1, 0.0, 0.05),                                    # 5-7
         (0.1, 0, 1.0), (0.12, -0.03, 0.55), (0.13, 0.0, 0.05),                                    # 8-10
         (-0.21, 0.03, 1.7), (-0.33, 0.0, 1.25), (-0.38, -0.08, 0.82), (-0.4, -0.12, 0.5),          # 11-14 long arm
         (0.21, 0.03, 1.7), (0.3, -0.06, 1.3), (0.35, -0.18, 0.92), (0.33, -0.24, 0.62)]            # 15-18
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10),
         (2, 11), (11, 12), (12, 13), (13, 14), (2, 15), (15, 16), (16, 17), (17, 18)]
    r = [0.14, 0.15, 0.14, 0.05, (0.13, 0.15), 0.07, 0.05, 0.04, 0.07, 0.05, 0.04,
         0.045, 0.035, 0.028, 0.02, 0.045, 0.035, 0.028, 0.02]
    body = skin_body('malikBody', v, e, r, st, loc=(x, y, 0))
    body.rotation_euler = (0, 0, rotz)
    # smile: wide thin emissive arc, too wide for the face
    sm = emission('malikSmile', (0.7, 0.98, 1.0), 4.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.005, location=(x + 0.07, y - 0.125, 2.0), rotation=(math.radians(90), 0, 0))
    smile = bpy.context.active_object; smile.scale = (1.4, 1, 0.45); smile.data.materials.append(sm)
    cb = box('smCut', (0.5, 0.4, 0.25), (x + 0.07, y - 0.125, 2.1)); cut(smile, cb)
    # teeth ticks
    for i in range(9):
        t = box('tooth%d' % i, (0.005, 0.004, 0.018), (x + 0.07 - 0.1 + i * 0.025, y - 0.128, 1.99 - 0.03 * math.sin(i / 8 * math.pi)), sm)
    # loose VHS tape ribbons hanging from arms
    tape = mat_basic('tape', (0.03, 0.02, 0.015), 0.25)
    random.seed(11)
    for i in range(7):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x + random.uniform(-0.4, 0.4), y + random.uniform(-0.1, 0.1), random.uniform(0.6, 1.5)))
        p = bpy.context.active_object; p.scale = (0.012, 1, 1); p.scale.z = 1
        p.dimensions = (0.012, 0.001, random.uniform(0.4, 0.9)) if False else p.dimensions
        p.rotation_euler = (math.radians(90), random.uniform(-0.3, 0.3), random.uniform(-1, 1))
        p.scale = (0.012, random.uniform(0.35, 0.8), 1)
        tw = p.modifiers.new('tw', 'SIMPLE_DEFORM'); tw.deform_method = 'TWIST'; tw.angle = random.uniform(1, 3)
        p.data.materials.append(tape)
    eyeS = emission('malikEyes', (0.6, 0.95, 1.0), 3.0)
    for ex in (-0.035, 0.045):
        sphere('mEye%d' % int(ex * 1000), 0.009, (x + 0.07 + ex, y - 0.125, 2.06), eyeS)
    return body

# ---------------------------------------------------------------- KALANSING
def build_kalansing_old(x=0, y=0):
    skin = mat_skin('kalSkin', (0.07, 0.055, 0.045), (0.14, 0.1, 0.08), sss=0.05, rough=0.75)
    # crawling: torso low and long, limbs splayed like a spider, head pushed forward
    v = [(0, 0.25, 0.75), (0, 0.0, 0.85), (0, -0.25, 0.9), (0, -0.42, 0.98), (0, -0.55, 1.02),      # 0-4 spine->neck
         (-0.18, -0.2, 0.85), (-0.45, -0.38, 0.6), (-0.55, -0.62, 0.05),                             # 5-7 front L
         (0.18, -0.2, 0.85), (0.45, -0.38, 0.6), (0.55, -0.62, 0.05),                                # 8-10 front R
         (-0.16, 0.25, 0.72), (-0.42, 0.35, 0.75), (-0.5, 0.42, 0.05),                               # 11-13 back L
         (0.16, 0.25, 0.72), (0.42, 0.35, 0.75), (0.5, 0.42, 0.05)]                                  # 14-16 back R
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 7), (2, 8), (8, 9), (9, 10),
         (0, 11), (11, 12), (12, 13), (0, 14), (14, 15), (15, 16)]
    r = [0.24, 0.26, 0.23, 0.1, 0.08, 0.075, 0.055, 0.025, 0.075, 0.055, 0.025, 0.075, 0.06, 0.03, 0.075, 0.06, 0.03]
    body = skin_body('kalBody', v, e, r, skin, loc=(x, y, 0))
    # rice-sack head with stitched mouth
    sack = mat_noise('sack', (0.13, 0.1, 0.06), (0.24, 0.19, 0.12), scale=90, bump=0.8, rough=0.95)
    head = sphere('kalHead', 0.22, (x, y - 0.66, 1.0), sack, scale=(1.0, 1.05, 0.8)); head.rotation_euler = (math.radians(15), math.radians(12), 0)
    dm = head.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('sackT', 'CLOUDS'); t.noise_scale = 0.08; dm.texture = t; dm.strength = 0.03
    tie = mat_basic('twine', (0.35, 0.28, 0.15), 0.9)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.012, location=(x, y - 0.52, 1.03), rotation=(math.radians(80), 0, 0))
    bpy.context.active_object.data.materials.append(tie)
    thread = mat_basic('thread', (0.12, 0.05, 0.04), 0.8)
    wire = mat_basic('wire', (0.25, 0.25, 0.24), 0.4, metal=1)
    for i in range(7):
        box('stitch%d' % i, (0.008, 0.016, 0.08), (x - 0.09 + i * 0.03, y - 0.875, 0.99), thread, rot=(0, math.radians(8 * (i - 3)), 0))
    box('mouthSeam', (0.21, 0.012, 0.008), (x, y - 0.877, 0.99), thread)
    tooth = mat_basic('tooth', (0.62, 0.55, 0.4), 0.35)
    for i in range(9):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.009, radius2=0.0, depth=0.04, location=(x - 0.09 + i * 0.022, y - 0.88, 0.99 + (0.012 if i % 2 else -0.012)), rotation=(math.radians(180 if i % 2 else 0), 0, 0))
        bpy.context.active_object.data.materials.append(tooth)
    blade = mat_basic('blade', (0.55, 0.55, 0.53), 0.18, metal=1)
    for k, (kx, kz) in enumerate(((-0.2, 0.7), (0.18, 0.66), (0.05, 0.62), (-0.08, 0.68))):
        cyl('knifeW%d' % k, 0.0025, 0.2, (x + kx, y - 0.3 - k * 0.08, kz + 0.25), wire, verts=6)
        box('knifeH%d' % k, (0.02, 0.012, 0.1), (x + kx, y - 0.3 - k * 0.08, kz + 0.1), mat_basic('kh%d' % k, (0.05, 0.03, 0.02), 0.6))
        box('knifeB%d' % k, (0.035, 0.003, 0.2), (x + kx, y - 0.3 - k * 0.08, kz - 0.05), blade)
    metal = mat_noise('tin', (0.35, 0.35, 0.33), (0.6, 0.6, 0.57), scale=30, rough=0.3, bump=0.1)
    metal.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    rust = mat_noise('rust', (0.18, 0.07, 0.03), (0.35, 0.16, 0.06), scale=25, rough=0.8)
    wire = mat_basic('wire', (0.25, 0.25, 0.24), 0.4, metal=1)
    random.seed(5)
    for i in range(70):
        t = random.uniform(0, 1); side = random.choice((-1, 1))
        py = y + 0.25 - t * 0.7; pz = 0.98 + random.uniform(-0.05, 0.1)
        px = x + side * random.uniform(0.05, 0.32)
        L = random.uniform(0.1, 0.42)
        cyl('wire%d' % i, 0.0025, L, (px, py, pz - L / 2), wire, verts=6)
        z = pz - L; kind = i % 4
        m = metal if random.random() > 0.3 else rust
        if kind == 0:
            cyl('can%d' % i, 0.05, 0.1, (px, py, z - 0.035), m, verts=18)
        elif kind == 1:
            cyl('ladleH%d' % i, 0.006, 0.22, (px, py, z - 0.11), m, verts=8)
            sphere('ladleC%d' % i, 0.06, (px, py, z - 0.24), m, scale=(1, 1, 0.55))
        elif kind == 2:
            box('spoon%d' % i, (0.012, 0.004, 0.13), (px, py, z - 0.065), m, rot=(0, random.uniform(-0.3, 0.3), 0))
            sphere('spoonB%d' % i, 0.02, (px, py, z - 0.14), m, scale=(0.7, 0.3, 1.2))
        else:
            cyl('cup%d' % i, 0.055, 0.1, (px, py, z - 0.04), m, verts=18)
    # spoon-tipped fingers on front limbs
    for s in (-1, 1):
        for k in range(3):
            box('fspoon%d%d' % (s, k), (0.012, 0.004, 0.1), (x + s * (0.55 + 0.03 * (k - 1)), y - 0.7, 0.04), metal, rot=(math.radians(70), 0, 0))
    return body


# ================================================================ REVAMP: Kalansing as an aswang (look-dev v2)
def build_kalansing(x=0, y=0):
    """Kalansing, the aswang: a gaunt woman crawling on all fours like a dog, wet sallow skin over ribs and spine, long black
    hair hanging to the floor around her face, black eye sockets with pin-point glints, the jaw hanging open; tin cans,
    spoons and a knife tied around her waist on wire, so she clinks when she moves."""
    import random as _r; _r.seed(23)
    import entities2
    skin = mat_skin('kalSkin2', (0.12, 0.105, 0.08), (0.2, 0.17, 0.13), sss=0.12, rough=0.62)
    v = [(0, 0.3, 0.74), (0, 0.05, 0.8), (0, -0.2, 0.86), (0, -0.4, 0.92), (0, -0.56, 0.96),      # 0-4 hips -> neck
         (-0.17, -0.25, 0.86), (-0.36, -0.42, 0.5), (-0.34, -0.66, 0.06),                           # 5-7 front L (shoulder, elbow out, hand)
         (0.17, -0.25, 0.86), (0.38, -0.36, 0.52), (0.36, -0.58, 0.06),                             # 8-10 front R
         (-0.15, 0.32, 0.7), (-0.36, 0.12, 0.42), (-0.3, 0.42, 0.05),                               # 11-13 back L (knee forward, foot back)
         (0.15, 0.32, 0.7), (0.36, 0.14, 0.4), (0.3, 0.44, 0.05)]                                   # 14-16 back R
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (5, 6), (6, 7), (3, 8), (8, 9), (9, 10),
         (0, 11), (11, 12), (12, 13), (0, 14), (14, 15), (15, 16)]
    r = [(0.13, 0.1), (0.09, 0.075), (0.12, 0.085), (0.12, 0.08), 0.042, 0.045, 0.03, 0.02, 0.045, 0.03, 0.02, 0.07, 0.045, 0.03, 0.07, 0.045, 0.03]
    body = skin_body('kalBody', v, e, r, skin, sub=3, loc=(x, y, 0))
    rib = body.modifiers.new('ribs', 'DISPLACE'); t = bpy.data.textures.new('kalRibT', 'WOOD'); t.wood_type = 'BANDS'; t.noise_basis_2 = 'SIN'; t.noise_scale = 0.04
    rib.texture = t; rib.strength = 0.014; rib.texture_coords = 'OBJECT'
    lm = body.modifiers.new('lumps', 'DISPLACE'); t2 = bpy.data.textures.new('kalLumpT', 'CLOUDS'); t2.noise_scale = 0.05; lm.texture = t2; lm.strength = 0.012
    for k in range(11): sphere('kalVert%d' % k, 0.02, (x, y + 0.3 - k * 0.083, 0.84 + 0.02 * min(k, 6) + (0.012 if k % 2 else 0)), skin, scale=(1, 1, 0.7))   # spine knuckles
    for s_, hand, d_ in ((-1, (x - 0.34, y - 0.66, 0.06), (-0.15, -1, -0.05)), (1, (x + 0.36, y - 0.58, 0.06), (0.15, -1, -0.05))):
        entities2._claws('kalH%d' % s_, hand, d_, skin, n=4, L=0.17, spread=0.035, curl=-0.03, splay=0.3)   # long fingers splayed on the floor
    # head: low, pushed forward; long skull, sunken black sockets, jaw hanging open
    hx, hy, hz = x, y - 0.72, 1.0
    sphere('kalSkull', 0.115, (hx, hy + 0.02, hz + 0.02), skin, scale=(0.78, 1.0, 1.2))
    sphere('kalJaw', 0.062, (hx, hy - 0.05, hz - 0.15), skin, scale=(0.95, 1.0, 1.35))
    dark = mat_basic('kalMouth', (0.025, 0.004, 0.004), 0.45)
    sphere('kalMouthIn', 0.045, (hx, hy - 0.1, hz - 0.1), dark, scale=(0.9, 0.5, 1.6))
    tooth = mat_basic('kalTooth', (0.6, 0.53, 0.38), 0.3)
    for row, zz, flip in ((0, hz - 0.035, 180), (1, hz - 0.17, 0)):
        for k in range(9):
            a_ = (k - 4) * 0.22
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.006, depth=0.034 + 0.01 * (k % 2), location=(hx + 0.04 * math.sin(a_), hy - 0.115 + 0.012 * abs(a_), zz))
            tt = bpy.context.active_object; tt.name = 'kalTooth%d%d' % (row, k); tt.rotation_euler = (math.radians(flip), 0, 0); tt.data.materials.append(tooth)
    sock = mat_basic('kalSock', (0.005, 0.004, 0.004), 0.6)
    glint = emission('kalGlint', (1.0, 0.92, 0.7), 4.0)
    for s_ in (-1, 1):
        sphere('kalSock%d' % s_, 0.03, (hx + s_ * 0.038, hy - 0.072, hz + 0.045), sock, scale=(1.05, 0.45, 0.8))
        sphere('kalGlint%d' % s_, 0.0028, (hx + s_ * 0.036, hy - 0.086, hz + 0.042), glint)
    # long wet black hair from the crown, hanging down to the floor around the face; a few strands across it
    hair = mat_basic('kalHair', (0.003, 0.003, 0.0035), 0.82)
    try:
        hb = hair.node_tree.nodes['Principled BSDF']; hb.inputs['Specular IOR Level'].default_value = 0.08
    except Exception: pass
    sk = (0.092, 0.118, 0.14); C = (hx, hy + 0.02, hz + 0.02)
    def scalp(th, ph, lift=1.07):   # a point on the skull surface (th from the crown, ph around; ph=pi is the face), lifted a little
        return (C[0] + sk[0] * lift * math.sin(th) * math.sin(ph), C[1] + sk[1] * lift * math.sin(th) * math.cos(ph), C[2] + sk[2] * lift * math.cos(th))
    cap = sphere('kalHairCap', 0.112, (hx, hy + 0.035, hz + 0.05), hair, scale=(0.84, 1.0, 1.12))   # dark under-layer so no scalp shows between strands
    for i in range(320):   # strands lie over the scalp from the parting down to the hairline, then hang to the floor
        ph = _r.uniform(-math.pi, math.pi); th0 = _r.uniform(0.05, 0.6)
        face = math.cos(ph) < -0.45
        pts = [scalp(th0, ph, 1.05)]
        for th in (0.9, 1.3, 1.65): pts.append(scalp(max(th0 + 0.1, th), ph, 1.08 + 0.04 * (th - 0.9)))
        ex, ey, ez = pts[-1]
        L = max(0.05, ez - 0.01)
        if face:   # the curtain of hair in front of her face
            ey = min(ey, hy - 0.1) - 0.015
        for k in range(1, 4):
            f_ = k / 3
            pts.append((ex + (ex - hx) * 0.5 * f_ + _r.uniform(-0.03, 0.03), ey + ((ey - hy) * 0.4 * f_ if not face else -0.02 * f_) + _r.uniform(-0.02, 0.02), ez - L * f_ * _r.uniform(0.75, 1.0)))
        _curve_tube('kalHairS%d' % i, pts, _r.uniform(0.0014, 0.003), 0.4, hair, res=6)   # uneven, wet clumps
    # the clinking: wires round the waist with tin cans, spoons, a ladle, a kitchen knife
    wire = mat_basic('kalWire', (0.25, 0.25, 0.24), 0.4, metal=1)
    tin = mat_noise('kalTin', (0.32, 0.32, 0.3), (0.55, 0.55, 0.52), scale=30, rough=0.32, bump=0.1); tin.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    rust = mat_noise('kalRust', (0.18, 0.07, 0.03), (0.35, 0.16, 0.06), scale=25, rough=0.8)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.005, location=(x, y + 0.12, 0.76), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.scale = (1.0, 1.25, 1.0); bpy.context.active_object.data.materials.append(wire)
    for i in range(22):
        a_ = _r.uniform(0, 2 * math.pi); px, py = x + 0.13 * math.cos(a_), y + 0.12 + _r.uniform(-0.12, 0.12)
        pz = 0.76 + 0.1 * math.sin(a_)
        if pz > 0.8: continue
        L = _r.uniform(0.1, 0.32); z_ = pz - L; m = tin if _r.random() > 0.35 else rust
        cyl('kalW%d' % i, 0.0022, L, (px, py, pz - L / 2), wire, verts=6)
        kind = i % 4
        if kind == 0: cyl('kalCan%d' % i, 0.04, 0.085, (px, py, z_ - 0.03), m, verts=18)
        elif kind == 1: box('kalSpoon%d' % i, (0.011, 0.004, 0.12), (px, py, z_ - 0.06), m, rot=(0, _r.uniform(-0.3, 0.3), 0)); sphere('kalSpB%d' % i, 0.018, (px, py, z_ - 0.13), m, scale=(0.7, 0.3, 1.2))
        elif kind == 2: cyl('kalLadle%d' % i, 0.005, 0.18, (px, py, z_ - 0.09), m, verts=8); sphere('kalLadC%d' % i, 0.045, (px, py, z_ - 0.19), m, scale=(1, 1, 0.55))
        else: box('kalKnifeH%d' % i, (0.018, 0.012, 0.08), (px, py, z_ - 0.04), mat_basic('kalKh', (0.05, 0.03, 0.02), 0.6)); box('kalKnifeB%d' % i, (0.03, 0.003, 0.17), (px, py, z_ - 0.16), mat_basic('kalBlade', (0.55, 0.55, 0.53), 0.18, metal=1))
    return body

# ---------------------------------------------------------------- SILIP
def build_silip(x=0, y=0):
    skin = mat_skin('silSkin', (0.5, 0.48, 0.44), (0.62, 0.6, 0.55), sss=0.25, rough=0.5)
    v = [(0, 0, 0.95), (0, 0.0, 1.25), (0, 0.02, 1.5), (0, 0.0, 1.62), (0, -0.03, 1.74),
         (-0.08, 0, 0.92), (-0.09, 0.02, 0.48), (-0.09, 0, 0.04),
         (0.08, 0, 0.92), (0.09, 0.02, 0.48), (0.09, 0, 0.04),
         (-0.16, 0.02, 1.47), (-0.22, 0.0, 1.05), (-0.25, -0.03, 0.62), (-0.26, -0.05, 0.3),
         (0.16, 0.02, 1.47), (0.22, 0.0, 1.05), (0.25, -0.03, 0.62), (0.26, -0.05, 0.3)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10),
         (2, 11), (11, 12), (12, 13), (13, 14), (2, 15), (15, 16), (16, 17), (17, 18)]
    r = [0.12, 0.11, 0.11, 0.04, 0.1, 0.055, 0.04, 0.03, 0.055, 0.04, 0.03, 0.035, 0.025, 0.02, 0.016, 0.035, 0.025, 0.02, 0.016]
    body = skin_body('silipBody', v, e, r, skin, loc=(x, y, 0))
    # raincoat: flared cone with folds, hood
    coat = mat_noise('raincoat', (0.6, 0.42, 0.06), (0.78, 0.6, 0.12), scale=6, rough=0.28, bump=0.15)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.36, radius2=0.14, depth=0.95, location=(x, y, 1.02))
    c = bpy.context.active_object; c.name = 'coat'
    c.modifiers.new('sol', 'SOLIDIFY').thickness = 0.01
    dm = c.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('coatT', 'WOOD'); t.wood_type = 'BANDS'; t.noise_scale = 0.06
    dm.texture = t; dm.strength = 0.025; dm.texture_coords = 'OBJECT'
    c.modifiers.new('sub', 'SUBSURF').levels = 2
    bpy.ops.object.shade_smooth(); c.data.materials.append(coat)
    hood = sphere('hood', 0.15, (x, y + 0.02, 1.76), coat, scale=(1.0, 1.05, 1.2))
    hc = box('hc', (0.3, 0.2, 0.36), (x, y - 0.14, 1.74)); cut(hood, hc)
    for s in (-1, 1):
        sl = cyl('sleeve%d' % s, 0.05, 0.5, (x + s * 0.2, y + 0.01, 1.25), coat, rot=(0, math.radians(s * 8), 0), verts=20)
    # capiz-shell face: translucent pearly pane with cracks, one eye behind
    m = bpy.data.materials.new('capizFace'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.85, 0.82, 0.74, 1); b.inputs['Roughness'].default_value = 0.25
    b.inputs['Transmission Weight'].default_value = 0.45
    b.inputs['Emission Color'].default_value = (0.9, 0.88, 0.8, 1); b.inputs['Emission Strength'].default_value = 0.15
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 9
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.03
    cr.color_ramp.elements[0].color = (0.05, 0.04, 0.03, 1)
    nt.links.new(vo.outputs['Distance'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    mx.inputs['A'].default_value = (0.85, 0.82, 0.74, 1)
    nt.links.new(cr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    face = box('capizFace', (0.17, 0.012, 0.21), (x, y - 0.1, 1.74), m, bevel=0.03)
    face.modifiers.new('sub', 'SUBSURF').levels = 2
    eye = mat_basic('silEye', (0.02, 0.02, 0.02), 0.1)
    white = mat_basic('silEyeW', (0.8, 0.78, 0.7), 0.3)
    sphere('silEyeW', 0.024, (x - 0.035, y - 0.085, 1.76), white)
    sphere('silEyeP', 0.011, (x - 0.035, y - 0.107, 1.76), eye)
    # long wet hair strands under the hood edge
    hair = mat_basic('hair', (0.01, 0.01, 0.01), 0.3)
    import random as _r; _r.seed(9)
    for i in range(26):
        L = _r.uniform(0.35, 0.75); hx = x - 0.11 + i * 0.0088 + _r.uniform(-0.004, 0.004)
        front = i % 3 == 0
        cyl('hair%d' % i, 0.0035, L, (hx, y - (0.12 if front else 0.07), 1.82 - L / 2), hair, verts=5)
    for s_ in (-1, 1):
        for f in range(4):
            cyl('sFinger%d%d' % (s_, f), 0.006, 0.16, (x + s_ * (0.26 + 0.012 * f), y - 0.05 + 0.01 * f, 0.22), skin, verts=6)
    return body

# ================================================================ FOLKLORE PASS
def build_kumot_batibat(x=0, y=0, peer=False):
    """Kumot as a Batibat: old woman under a white lamay shroud, long white hair, rosary in grey fingers."""
    body, cloth = build_kumot(x, y, peer=peer)
    shroud = mat_noise('shroud', (0.36, 0.34, 0.28), (0.55, 0.52, 0.45), scale=5, bump=0.25)
    nt = shroud.node_tree; b = nt.nodes['Principled BSDF']
    try: b.inputs['Sheen Weight'].default_value = 0.5; b.inputs['Sheen Tint'].default_value = (0.8, 0.75, 0.6, 1)
    except Exception: pass
    # (v3) old, yellowed lamay linen: a visible over-under weave, big damp tea-coloured blotches, grey mildew specks,
    # grime soaking up from the hem, and a slightly fuzzy sheen
    tc = nt.nodes.new('ShaderNodeTexCoord')
    def wave_(axis, scl):
        w_ = nt.nodes.new('ShaderNodeTexWave'); w_.wave_type = 'BANDS'; w_.bands_direction = axis; w_.inputs['Scale'].default_value = scl; w_.inputs['Distortion'].default_value = 0.6
        nt.links.new(tc.outputs['Object'], w_.inputs['Vector']); return w_
    wx, wz = wave_('X', 340), wave_('Z', 340)
    weave = nt.nodes.new('ShaderNodeMath'); weave.operation = 'MULTIPLY'; nt.links.new(wx.outputs['Fac'], weave.inputs[0]); nt.links.new(wz.outputs['Fac'], weave.inputs[1])
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.35; bm.inputs['Distance'].default_value = 0.002
    nt.links.new(weave.outputs[0], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    def noise_(scl, det=8): n_ = nt.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = scl; n_.inputs['Detail'].default_value = det; nt.links.new(tc.outputs['Object'], n_.inputs['Vector']); return n_
    def ramp_(src, p0, p1, c0, c1):
        r_ = nt.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position = p0; r_.color_ramp.elements[1].position = p1
        r_.color_ramp.elements[0].color = c0; r_.color_ramp.elements[1].color = c1; nt.links.new(src, r_.inputs['Fac']); return r_
    def mul_(a_, b_):
        m_ = nt.nodes.new('ShaderNodeMix'); m_.data_type = 'RGBA'; m_.blend_type = 'MULTIPLY'; m_.inputs['Factor'].default_value = 1
        nt.links.new(a_, m_.inputs['A']); nt.links.new(b_, m_.inputs['B']); return m_.outputs['Result']
    base_ = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    age = ramp_(noise_(1.4, 4).outputs['Fac'], 0.3, 0.7, (0.9, 0.86, 0.74, 1), (0.66, 0.56, 0.38, 1))          # uneven yellowing
    blot = ramp_(noise_(3.0).outputs['Fac'], 0.5, 0.57, (1, 1, 1, 1), (0.36, 0.25, 0.12, 1))                     # damp blotches, hard edged
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    mold = ramp_(vo.outputs['Distance'], 0.03, 0.09, (0.3, 0.32, 0.28, 1), (1, 1, 1, 1))                       # mildew specks
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    hem = nt.nodes.new('ShaderNodeMapRange'); hem.inputs['From Min'].default_value = 0.0; hem.inputs['From Max'].default_value = 0.8; hem.inputs['To Min'].default_value = 0.18; hem.inputs['To Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], hem.inputs['Value'])
    wv_c = ramp_(weave.outputs[0], 0.0, 0.6, (0.82, 0.8, 0.75, 1), (1, 1, 1, 1))                                  # the weave shows in the colour too
    c_ = mul_(base_, age.outputs['Color']) if base_ else age.outputs['Color']
    c_ = mul_(c_, blot.outputs['Color']); c_ = mul_(c_, mold.outputs['Color']); c_ = mul_(c_, wv_c.outputs['Color']); c_ = mul_(c_, hem.outputs['Result'])
    nt.links.new(c_, b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.75; rr.inputs['To Max'].default_value = 0.95; nt.links.new(blot.outputs['Color'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    # damp yellow-brown stains on the shroud
    st = mat_stain('shroudStain', (0.2, 0.14, 0.07), scale=3)
    cloth.data.materials.clear(); cloth.data.materials.append(shroud)
    wd = cloth.modifiers.new('wrinkle', 'DISPLACE'); wt = bpy.data.textures.new('kWrinkle', 'DISTORTED_NOISE'); wt.noise_scale = 0.06; wt.distortion = 1.0
    wd.texture = wt; wd.strength = 0.006   # creases in cloth, not lumps of clay
    # break up the flat panels where the cloth hangs between her arms: soft sags, then smooth the hard fold lines
    sg = cloth.modifiers.new('sag', 'DISPLACE'); stx = bpy.data.textures.new('kSag', 'CLOUDS'); stx.noise_scale = 0.22; stx.noise_depth = 2
    sg.texture = stx; sg.strength = 0.03; sg.texture_coords = 'OBJECT'
    sm = cloth.modifiers.new('soft', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 6; wd.texture_coords = 'OBJECT'
    # grey, clammy skin on her hands; long dark nails
    gsk = mat_wetskin('kSkinV2', (0.09, 0.09, 0.085), (0.15, 0.145, 0.135), vein=(0.05, 0.05, 0.07))   # dark grey dead fingers
    for o_ in bpy.data.objects:
        if o_.name.startswith('kFinger') or o_.name == 'kumotBody': o_.data.materials.clear(); o_.data.materials.append(gsk)
    w = bpy.data.objects.get('kHeadWrap')
    if w: w.data.materials.clear(); w.data.materials.append(shroud)
    # long white hair spilling from under the shroud at the face: many fine strands, each hanging with a slight wave
    hair = mat_basic('whiteHair', (0.55, 0.53, 0.5), 0.45)
    hx, hy, hz = (x, y - 0.33, 2.02) if not peer else (x, y - 0.42, 1.74)
    import random as _r; _r.seed(13)
    # (v3) hair that sits in the scene: grey-white and dirty, uneven lengths, clumps with gaps, waves, some strands
    # starting lower or curling to the side, so the dark shroud shows through instead of a flat white curtain
    hairs = [hair, mat_basic('whiteHairD', (0.3, 0.28, 0.24), 0.55), mat_basic('whiteHairY', (0.36, 0.33, 0.25), 0.6)]
    for h_ in hairs: h_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.55
    hair.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.41, 0.38, 1)
    for i in range(120):
        cl = _r.choice([-0.1, -0.06, -0.025, 0.02, 0.055, 0.095]); ox = cl + _r.gauss(0, 0.012); oy = _r.uniform(-0.035, 0.03)
        L = _r.uniform(0.3, 1.05) * (0.6 if _r.random() < 0.25 else 1.0); z0 = _r.uniform(-0.03, 0.02); amp = _r.uniform(0.006, 0.022); ph = _r.uniform(0, 6.3)
        pts = []
        for j in range(7):
            u = j / 6; w = amp * math.sin(u * _r.uniform(5, 9) + ph) * u
            pts.append((hx + ox + w + 0.02 * u * u * (1 if ox > 0 else -1), hy + oy - 0.015 * u + 0.01 * math.sin(u * 4 + ph) * u, hz + 0.1 + z0 - L * u))
        _curve_tube('wHair%d' % i, pts, _r.uniform(0.0007, 0.0012), 0.3, hairs[i % 3], res=6)
    # the cloth over her head: creased like the rest
    wr_ = bpy.data.objects.get('kHeadWrap')
    if wr_:
        wd2 = wr_.modifiers.new('wrinkle', 'DISPLACE'); wt2 = bpy.data.textures.new('kWrinkleH', 'DISTORTED_NOISE'); wt2.noise_scale = 0.11; wt2.distortion = 1.2
        wd2.texture = wt2; wd2.strength = 0.003   # soft creases, not lumps
    # a dark sunken socket around the eye
    eb_ = bpy.data.objects.get('kEyeBall')
    if eb_: sphere('kSocket', 0.032, tuple(eb_.location + Vector((0, 0.008, 0))), mat_basic('kSocketM', (0.02, 0.015, 0.012), 0.9), scale=(1.0, 0.5, 1.15))
    # black mourning ribbon (luksa) pinned on the shroud
    blk = mat_basic('luksa', (0.01, 0.01, 0.01), 0.5)
    box('luksa', (0.05, 0.01, 0.09), (x + 0.12, y - 0.28, 1.6 if not peer else 1.5), blk, rot=(0, 0, 0.3))
    # rosary hanging from the right fingers
    bead = mat_basic('rosBead', (0.06, 0.04, 0.03), 0.3)
    for i in range(18):
        a_ = i / 18 * math.pi
        sphere('rb%d' % i, 0.009, (x + 0.29 + 0.05 * math.sin(a_), y - 0.4, 0.88 - 0.2 * math.sin(a_ / 2) - 0.012 * i), bead)
    box('rosCrossV', (0.008, 0.006, 0.05), (x + 0.3, y - 0.4, 0.62), mat_basic('rosC', (0.5, 0.42, 0.25), 0.3, metal=1))
    box('rosCrossH', (0.03, 0.006, 0.008), (x + 0.3, y - 0.4, 0.635), mat_basic('rosC2', (0.5, 0.42, 0.25), 0.3, metal=1))
    return body, cloth

def build_tiyanak(x=0, y=0, z=0.0, crawl=True):
    """Malikmata as a Tiyanak: baby-sized, grey wrinkled old man's face, needle teeth, static flecks."""
    skin = mat_skin('tySkin', (0.26, 0.21, 0.17), (0.4, 0.32, 0.26), sss=0.25, rough=0.55)
    # add static flecks
    nt = skin.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.68; cr.color_ramp.elements[1].position = 0.72
    cr.color_ramp.elements[0].color = (0, 0, 0, 1); cr.color_ramp.elements[1].color = (0.5, 0.9, 1.0, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.5
    if crawl:   # on all fours, head up
        v = [(0, 0.15, 0.3), (0, -0.05, 0.33), (0, -0.2, 0.38), (0, -0.28, 0.5),
             (-0.09, -0.15, 0.32), (-0.14, -0.28, 0.16), (-0.13, -0.36, 0.02),
             (0.09, -0.15, 0.32), (0.14, -0.28, 0.16), (0.13, -0.36, 0.02),
             (-0.08, 0.15, 0.28), (-0.15, 0.05, 0.12), (-0.14, -0.02, 0.02),
             (0.08, 0.15, 0.28), (0.15, 0.05, 0.12), (0.14, -0.02, 0.02)]
        e = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 6), (1, 7), (7, 8), (8, 9), (0, 10), (10, 11), (11, 12), (0, 13), (13, 14), (14, 15)]
        r = [0.11, 0.12, 0.08, 0.05, 0.045, 0.035, 0.02, 0.045, 0.035, 0.02, 0.05, 0.04, 0.025, 0.05, 0.04, 0.025]
        head = (0, -0.34, 0.6)
    else:
        v = [(0, 0, 0.3), (0, 0, 0.5), (0, 0, 0.62), (-0.07, 0, 0.28), (-0.08, 0, 0.02), (0.07, 0, 0.28), (0.08, 0, 0.02),
             (-0.12, 0, 0.58), (-0.2, -0.05, 0.38), (0.12, 0, 0.58), (0.2, -0.05, 0.38)]
        e = [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5), (5, 6), (1, 7), (7, 8), (1, 9), (9, 10)]
        r = [0.12, 0.13, 0.05, 0.05, 0.03, 0.05, 0.03, 0.04, 0.025, 0.04, 0.025]
        head = (0, -0.02, 0.76)
    body = skin_body('tyBody', v, e, r, skin, loc=(x, y, z))
    hx, hy, hz = x + head[0], y + head[1], z + head[2]
    hd = sphere('tyHead', 0.12, (hx, hy, hz), skin, scale=(1.0, 0.95, 1.08))
    d = hd.modifiers.new('wr', 'DISPLACE'); t = bpy.data.textures.new('wrinkles', 'STUCCI'); t.noise_scale = 0.025; d.texture = t; d.strength = 0.022
    hd.modifiers.new('sub', 'SUBSURF').levels = 2
    eyeW = mat_basic('tyEyeW', (0.6, 0.55, 0.4), 0.15); pupil = emission('tyPupil', (0.6, 0.95, 1.0), 4)
    for s_ in (-1, 1):
        sphere('tyEye%d' % s_, 0.02, (hx + s_ * 0.045, hy - 0.1, hz + 0.02), eyeW)
        sphere('tyPup%d' % s_, 0.008, (hx + s_ * 0.045, hy - 0.118, hz + 0.02), pupil)
    # mouth: dark slit with needle teeth
    box('tyMouth', (0.13, 0.012, 0.035), (hx, hy - 0.112, hz - 0.055), mat_basic('tyMouthM', (0.02, 0.0, 0.0), 0.4))
    tooth = mat_basic('tyTooth', (0.8, 0.75, 0.6), 0.3)
    for i in range(10):
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.004, depth=0.028, location=(hx - 0.045 + i * 0.01, hy - 0.118, hz - 0.055 + (0.008 if i % 2 else -0.008)), rotation=(math.radians(180 if i % 2 else 0), 0, 0))
        bpy.context.active_object.data.materials.append(tooth)
    return body

def build_manananggal(x=0, y=0, z=1.35, wing=1.0):
    """Silip as a Manananggal: severed upper torso hovering, bat wings, entrails, long hair, cracked capiz-mask face."""
    skin = mat_skin('mnSkin', (0.24, 0.2, 0.17), (0.34, 0.28, 0.24), sss=0.3, rough=0.45)
    v = [(0, 0, 0), (0, 0.01, 0.28), (0, 0.0, 0.42), (0, -0.02, 0.52),
         (-0.17, 0.01, 0.38), (-0.32, -0.08, 0.12), (-0.38, -0.2, -0.18), (-0.36, -0.3, -0.36),
         (0.17, 0.01, 0.38), (0.32, -0.08, 0.12), (0.38, -0.2, -0.18), (0.36, -0.3, -0.36)]
    e = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (10, 11)]
    r = [0.12, 0.13, 0.05, 0.04, 0.045, 0.03, 0.022, 0.012, 0.045, 0.03, 0.022, 0.012]
    body = skin_body('mnBody', v, e, r, skin, loc=(x, y, z))
    # head with long wet hair and a cracked capiz mask (kept from the Silip design)
    hz = z + 0.66
    sphere('mnHead', 0.11, (x, y, hz), skin, scale=(0.9, 1.0, 1.15))
    m = bpy.data.materials.new('mnCapiz'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.8, 0.77, 0.68, 1); b.inputs['Roughness'].default_value = 0.25
    b.inputs['Emission Color'].default_value = (0.8, 0.78, 0.7, 1); b.inputs['Emission Strength'].default_value = 0.12
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[1].position = 0.03; cr.color_ramp.elements[0].color = (0.03, 0.02, 0.02, 1)
    nt.links.new(vo.outputs['Distance'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; mx.inputs['A'].default_value = (0.8, 0.77, 0.68, 1)
    nt.links.new(cr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    f = sphere('mnMask', 0.1, (x, y - 0.085, hz), m, scale=(0.78, 0.22, 1.0))
    sphere('mnEyeW', 0.02, (x - 0.03, y - 0.085, hz + 0.02), mat_basic('mnEW', (0.75, 0.2, 0.15), 0.3))
    sphere('mnEyeP', 0.009, (x - 0.03, y - 0.105, hz + 0.02), mat_basic('mnEP', (0, 0, 0), 0.2))
    hair = mat_basic('mnHair', (0.008, 0.008, 0.008), 0.25)
    import random as _r; _r.seed(17)
    for i in range(40):
        L = _r.uniform(0.5, 1.05); a_ = _r.uniform(-1.3, 1.3)
        hx = x + 0.1 * math.sin(a_); hy = y + 0.06 * math.cos(a_) - (0.05 if abs(a_) < 0.5 and i % 4 == 0 else 0)
        cyl('mnHairS%d' % i, 0.003, L, (hx, hy, hz + 0.08 - L / 2), hair, verts=5)
    # entrails hanging from the severed waist
    gut = mat_skin('mnGut', (0.25, 0.04, 0.035), (0.4, 0.08, 0.06), sss=0.4, rough=0.25)
    for i in range(7):
        px = x + _r.uniform(-0.08, 0.08); py = y + _r.uniform(-0.05, 0.05)
        L = _r.uniform(0.35, 0.9)
        pts = [(0, 0, 0)] + [(_r.uniform(-0.04, 0.04) * k, _r.uniform(-0.04, 0.04) * k, -L * k / 4) for k in range(1, 5)]
        skin_body('gut%d' % i, pts, [(k, k + 1) for k in range(4)], [0.03, 0.025, 0.022, 0.018, 0.012], gut, sub=2, loc=(px, py, z - 0.02))
    # bat wings: membrane planes stretched between finger bones
    bone = mat_basic('wingBone', (0.08, 0.06, 0.05), 0.5)
    mem = mat_skin('wingMem', (0.06, 0.04, 0.035), (0.12, 0.08, 0.06), sss=0.5, rough=0.5)
    mem.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.15
    for s_ in (-1, 1):
        root = Vector((x + s_ * 0.14, y + 0.06, z + 0.4))
        tips = [Vector((x + s_ * 1.0 * wing, y + 0.25, z + 0.95)), Vector((x + s_ * 1.25 * wing, y + 0.3, z + 0.45)), Vector((x + s_ * 1.05 * wing, y + 0.28, z - 0.05)), Vector((x + s_ * 0.55 * wing, y + 0.15, z - 0.25))]
        for k, tp in enumerate(tips):
            d = tp - root; o = cyl('wb%d%d' % (s_, k), 0.012 - k * 0.002, d.length, tuple((root + tp) / 2), bone, verts=8)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        me = bpy.data.meshes.new('wing%d' % s_)
        verts = [root] + tips + [Vector((x + s_ * 0.2, y + 0.05, z - 0.05))]
        faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
        me.from_pydata([tuple(p) for p in verts], [], faces)
        wo = bpy.data.objects.new('wing%d' % s_, me); bpy.context.collection.objects.link(wo)
        wo.modifiers.new('sol', 'SOLIDIFY').thickness = 0.004
        sb = wo.modifiers.new('sub', 'SUBSURF'); sb.levels = 2
        dm = wo.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('wingT%d' % s_, 'CLOUDS'); tx.noise_scale = 0.15; dm.texture = tx; dm.strength = 0.05
        me.materials.append(mem)
    return body

def add_aswang_tongue(x, y):
    """Long thin tongue through Kalansing's stitched mouth (aswang)."""
    tg = mat_skin('aswTongue', (0.13, 0.025, 0.03), (0.22, 0.05, 0.05), sss=0.3, rough=0.25)
    pts = [(0, 0, 0), (0.0, -0.035, -0.1), (0.012, -0.045, -0.3), (0.0, -0.04, -0.55), (-0.012, -0.03, -0.78)]
    return skin_body('aswTongue', pts, [(k, k + 1) for k in range(4)], [0.012, 0.011, 0.009, 0.007, 0.003], tg, sub=2, loc=(x, y - 0.81, 0.87))

# ================================================================ REVAMP: Silip as a real manananggal (look-dev v2)
def _curve_tube(name, pts, r0, r1, mat, res=12):
    """A smooth tube along points (hair strands, guts): bezier curve with a tapering bevel."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r0; cu.bevel_resolution = 3; cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp_ = sp.bezier_points[i]; bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
        bp_.radius = 1.0 + (r1 - 1.0) * i / max(1, len(pts) - 1)   # r1: end thickness as a fraction of the start
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); cu.materials.append(mat)
    # turn it into a mesh right away, so it bends and moves with the rest of the body (jumpscares, collision checks)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    mo = bpy.data.objects.new(name + 'M', me); bpy.context.collection.objects.link(mo); mo.matrix_world = o.matrix_world
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu); mo.name = name
    return mo

def mat_wetskin(name, c1, c2, vein=(0.18, 0.2, 0.26)):
    """Sallow, clammy skin: subsurface, a wet sheen, blotches and faint dark veins."""
    m = mat_skin(name, c1, c2, sss=0.35, rough=0.32)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    try: b.inputs['Coat Weight'].default_value = 0.35; b.inputs['Coat Roughness'].default_value = 0.2
    except Exception: pass
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.inputs['Scale'].default_value = 6; wv.inputs['Distortion'].default_value = 14; wv.inputs['Detail'].default_value = 6
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.08
    cr.color_ramp.elements[0].color = (*vein, 1); cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(wv.outputs['Fac'], cr.inputs['Fac'])
    base_link = b.inputs['Base Color'].links[0] if b.inputs['Base Color'].links else None
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.55
    if base_link: nt.links.new(base_link.from_socket, mx.inputs['A'])
    else: mx.inputs['A'].default_value = (*c1, 1)
    nt.links.new(cr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def build_manananggal(x=0, y=0, z=1.35, wing=1.0):
    """Silip, the manananggal: an emaciated upper body torn at the waist, hovering on leathery bat wings; ribs and spine
    under clammy grey skin, guts hanging wet, long black hair, and the cracked capiz mask with one red eye."""
    import random as _r; _r.seed(17)
    skin = mat_wetskin('mnSkin', (0.16, 0.17, 0.14), (0.27, 0.27, 0.22))   # grey-green, corpse-sallow
    # torso: hunched forward, ribs pushing through
    v = [(0, 0, 0), (0, 0.0, 0.12), (0, -0.01, 0.26), (0, -0.03, 0.4), (0, -0.06, 0.5),
         (-0.15, -0.02, 0.42), (-0.27, -0.3, 0.36), (-0.3, -0.62, 0.44),     # arms reaching out at you, about to grab
         (0.15, -0.02, 0.42), (0.27, -0.3, 0.36), (0.3, -0.62, 0.44)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (5, 6), (6, 7), (3, 8), (8, 9), (9, 10)]
    r = [(0.085, 0.07), (0.075, 0.06), (0.12, 0.085), (0.13, 0.09), 0.038, 0.042, 0.028, 0.02, 0.042, 0.028, 0.02]
    body = skin_body('mnBody', v, e, r, skin, sub=3, loc=(x, y, z))
    rib = body.modifiers.new('ribs', 'DISPLACE'); t = bpy.data.textures.new('mnRibT', 'WOOD'); t.wood_type = 'BANDS'; t.noise_basis_2 = 'SIN'; t.noise_scale = 0.035
    rib.texture = t; rib.strength = 0.016; rib.texture_coords = 'OBJECT'
    import entities2
    for s_ in (-1, 1):   # long hooked fingers
        entities2._claws('mnH%d' % s_, (x + s_ * 0.3, y - 0.62, z + 0.44), (s_ * 0.12, -1, 0.12), skin, n=4, L=0.2, spread=0.03, curl=-0.07)   # fingers splayed, hooked, open
    # spine knuckles down the back
    bonem = mat_basic('mnBoneM', (0.5, 0.46, 0.38), 0.45)
    for k in range(7): sphere('mnVert%d' % k, 0.017, (x, y + 0.075 - 0.004 * k, z + 0.08 + k * 0.058), skin, scale=(1, 0.8, 0.7))
    # the torn waist: a ragged rim of flesh, the spine stub sticking out, guts hanging
    flesh = mat_skin('mnFlesh', (0.22, 0.03, 0.03), (0.38, 0.06, 0.05), sss=0.5, rough=0.22)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.03, location=(x, y, z - 0.01)); rim = bpy.context.active_object; rim.name = 'mnRim'
    rim.scale = (1.15, 0.9, 0.7); dm = rim.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('mnRimT', 'CLOUDS'); tx.noise_scale = 0.03; dm.texture = tx; dm.strength = 0.03
    bpy.ops.object.shade_smooth(); rim.data.materials.append(flesh)
    _bone_ = cyl('mnSpineStub', 0.014, 0.12, (x, y + 0.05, z - 0.05), bonem, verts=10)
    gut = mat_skin('mnGut', (0.16, 0.025, 0.03), (0.3, 0.07, 0.07), sss=0.55, rough=0.12)
    try: gut.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.8
    except Exception: pass
    for i in range(9):
        L = _r.uniform(0.35, 1.0); px, py = x + _r.uniform(-0.06, 0.06), y + _r.uniform(-0.04, 0.05)
        pts = [(px, py, z - 0.01)]
        for k in range(1, 6): pts.append((px + _r.uniform(-0.07, 0.07), py + _r.uniform(-0.06, 0.06), z - 0.01 - L * k / 5))
        _curve_tube('mnGut%d' % i, pts, _r.uniform(0.016, 0.026), 0.4, gut)
    # head: long skull, jaw hanging open with teeth, the capiz mask over the eyes
    hz = z + 0.64
    sphere('mnHead', 0.1, (x, y - 0.02, hz), skin, scale=(0.82, 0.95, 1.22))
    sphere('mnJaw', 0.06, (x, y - 0.06, hz - 0.11), skin, scale=(1.0, 0.9, 1.3))
    mouth = mat_basic('mnMouth', (0.03, 0.005, 0.005), 0.4)
    sphere('mnMouthIn', 0.035, (x, y - 0.105, hz - 0.12), mouth, scale=(1.1, 0.5, 1.6))
    tooth = mat_basic('mnTooth', (0.62, 0.56, 0.42), 0.35)
    for k in range(7):
        a_ = (k - 3) * 0.28
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.006, depth=0.032, location=(x + 0.03 * math.sin(a_), y - 0.118 + 0.01 * abs(a_), hz - 0.085))
        tt = bpy.context.active_object; tt.name = 'mnTooth%d' % k; tt.rotation_euler = (math.radians(180), 0, 0); tt.data.materials.append(tooth)
    m = bpy.data.materials.new('mnCapiz'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.22
    b.inputs['Emission Color'].default_value = (0.8, 0.78, 0.7, 1); b.inputs['Emission Strength'].default_value = 0.08
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[1].position = 0.03; cr.color_ramp.elements[0].color = (0.03, 0.02, 0.02, 1)
    nt.links.new(vo.outputs['Distance'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; mx.inputs['A'].default_value = (0.72, 0.69, 0.6, 1)
    nt.links.new(cr.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    sphere('mnMask', 0.095, (x, y - 0.075, hz + 0.03), m, scale=(0.85, 0.3, 0.62))
    sphere('mnEyeW', 0.016, (x - 0.032, y - 0.1, hz + 0.035), emission('mnEyeG', (1.0, 0.12, 0.05), 3.0))
    sphere('mnEyeP', 0.007, (x - 0.032, y - 0.114, hz + 0.035), mat_basic('mnEP', (0, 0, 0), 0.2))
    # long wet black hair from the crown, some strands falling across the mask
    hair = mat_basic('mnHair', (0.006, 0.006, 0.007), 0.18)
    for i in range(70):
        a_ = _r.uniform(-math.pi, math.pi); L = _r.uniform(0.55, 1.1)
        sx, sy = x + 0.085 * math.sin(a_), y + 0.07 * math.cos(a_) - 0.01
        front = math.cos(a_) < -0.55 and i % 3 == 0
        pts = [(sx, sy, hz + 0.1)]
        for k in range(1, 5):
            out_ = 1 + 0.25 * k
            pts.append((x + (sx - x) * out_ + _r.uniform(-0.02, 0.02), (y + (sy - y) * out_ if not front else y - 0.12) + _r.uniform(-0.015, 0.015) + 0.03 * k * (0 if front else 1), hz + 0.1 - L * k / 4))
        _curve_tube('mnHairS%d' % i, pts, 0.0035, 0.3, hair, res=8)
    # bat wings: arm and finger bones from the shoulder blades, a scalloped leathery membrane with veins
    mem = mat_wetskin('wingMem', (0.03, 0.022, 0.02), (0.038, 0.028, 0.024), vein=(0.004, 0.002, 0.002))
    mb = mem.node_tree.nodes['Principled BSDF']
    wbone = mat_wetskin('mnWBone', (0.07, 0.055, 0.045), (0.11, 0.09, 0.07))
    try: mb.inputs['Transmission Weight'].default_value = 0.25
    except Exception: pass
    for s_ in (-1, 1):
        root = Vector((x + s_ * 0.07, y + 0.07, z + 0.42)); elbow = Vector((x + s_ * 0.42 * wing, y + 0.28, z + 0.72)); wrist = Vector((x + s_ * 0.78 * wing, y + 0.32, z + 0.98))
        tips = [Vector((x + s_ * 1.32 * wing, y + 0.38, z + 0.82)), Vector((x + s_ * 1.42 * wing, y + 0.36, z + 0.35)), Vector((x + s_ * 1.12 * wing, y + 0.3, z - 0.15)), Vector((x + s_ * 0.62 * wing, y + 0.2, z - 0.35))]
        chain = [root, elbow, wrist]
        skin_body('mnWArm%d' % s_, [tuple(p) for p in chain], [(0, 1), (1, 2)], [0.026, 0.018, 0.013], wbone, sub=2)
        for k, tp in enumerate(tips): skin_body('mnWF%d%d' % (s_, k), [tuple(wrist), tuple(tp)], [(0, 1)], [0.009, 0.003], wbone, sub=1)
        sphere('mnClaw%d' % s_, 0.01, tuple(wrist + Vector((0, -0.02, 0.04))), bonem, scale=(1, 1, 2.2))
        verts = [root, elbow, wrist]
        prev = elbow
        loop = [elbow] + tips + [Vector((x + s_ * 0.14, y + 0.08, z + 0.05))]
        faces_pts = []
        for k in range(len(loop) - 1):   # scallop: the membrane edge sags inward between each pair of fingers
            a1, a2 = loop[k], loop[k + 1]; mid = (a1 + a2) / 2; sag = (wrist - mid) * 0.22
            faces_pts += [a1, mid + sag]
        faces_pts.append(loop[-1])
        vs = [tuple(wrist)] + [tuple(p) for p in faces_pts] + [tuple(root)]
        fs = [(0, i, i + 1) for i in range(1, len(vs) - 1)]
        me = bpy.data.meshes.new('wing%d' % s_); me.from_pydata(vs, [], fs)
        wo = bpy.data.objects.new('wing%d' % s_, me); bpy.context.collection.objects.link(wo)
        wo.modifiers.new('sol', 'SOLIDIFY').thickness = 0.003; sb = wo.modifiers.new('sub', 'SUBSURF'); sb.levels = 3
        dm = wo.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('wingT%d' % s_, 'CLOUDS'); tx.noise_scale = 0.12; dm.texture = tx; dm.strength = 0.04
        me.materials.append(mem)
    return body
