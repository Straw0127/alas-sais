# The kitchen and the living room as builders, so one house holds every room (every POV shows the same place).
import math, bpy
from lib import *
from pinoy import *

def build_kitchen(KAL=False, LIT=False, KALIN=False):
    """Built at the origin exactly as the old standalone scene; house.py places it."""
    W = D = H = None
    W, D, H = 4.4, 4.0, 2.7
    pass
    plaster = mat_sawali()
    ceil = mat_plywood('plyKit')
    floor = mat_cement('cementKit')
    room(W, D, H, plaster, floor, ceil)
    tiles = mat_planks('wallTile', (0.32, 0.38, 0.33), (0.36, 0.42, 0.36), mortar=(0.12, 0.12, 0.1), scale=2.2, rough=0.15)
    gi_roof(W, D, H)
    galon(1.95, 2.6); galon(1.95, 2.95)
    asin_jar(-1.15, D - 0.35, 0.9)
    for _k, (_my, _mz, _c) in enumerate(((1.6, 1.3, (0.6, 0.1, 0.1)), (1.85, 1.45, (0.1, 0.3, 0.6)), (2.0, 1.2, (0.7, 0.6, 0.1)))):
        box('magnet%d' % _k, (0.01, 0.1, 0.07), (W / 2 - 0.76, _my, _mz), mat_basic('mag%d' % _k, _c, 0.4))
    batya(-1.9, 1.2)
    monobloc(0.5, 0.7, rotz=math.radians(15))

    wood = mat_planks('cab', (0.12, 0.07, 0.03), (0.16, 0.09, 0.04), scale=3, rough=0.5)
    counter = mat_noise('counter', (0.25, 0.25, 0.23), (0.35, 0.35, 0.32), scale=12, rough=0.4)

    # lower cabinets + counter along back wall (left part)
    box('lowerCab', (2.6, 0.6, 0.85), (-0.9, D - 0.3, 0.425), wood, bevel=0.01)
    box('counter', (2.7, 0.65, 0.05), (-0.9, D - 0.32, 0.875), counter)
    brass = mat_basic('handle', (0.5, 0.4, 0.2), 0.35, metal=1)
    for i, x in enumerate((-1.95, -1.35, -0.75, -0.15)):
        box('door%d' % i, (0.56, 0.02, 0.75), (x + 0.3, D - 0.61, 0.43), wood, bevel=0.005)
        box('h%d' % i, (0.015, 0.02, 0.1), (x + 0.52, D - 0.63, 0.65), brass)
    # stove + kettle
    iron = mat_basic('iron', (0.06, 0.06, 0.06), 0.5, metal=0.7)
    box('stove', (0.6, 0.45, 0.1), (-1.6, D - 0.35, 0.95), iron, bevel=0.01)
    alum = mat_basic('alum', (0.6, 0.6, 0.58), 0.35, metal=1)
    k = sphere('kettle', 0.13, (-1.6, D - 0.35, 1.1), alum, scale=(1, 1, 0.8))
    cyl('spout', 0.015, 0.16, (-1.47, D - 0.35, 1.15), alum, rot=(0, math.radians(55), 0), verts=10)
    # sink + faucet
    box('sink', (0.6, 0.45, 0.06), (-0.4, D - 0.35, 0.88), mat_basic('sinkM', (0.5, 0.5, 0.5), 0.2, metal=1))
    cyl('faucet', 0.015, 0.3, (-0.4, D - 0.1, 1.05), alum, verts=10)
    cyl('faucetArm', 0.013, 0.2, (-0.4, D - 0.2, 1.2), alum, rot=(math.radians(90), 0, 0), verts=10)
    # hanging rail with EMPTY hooks
    cyl('rail', 0.01, 1.8, (-0.9, D - 0.05, 1.85), alum, rot=(0, math.radians(90), 0), verts=10)
    for i in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.004, location=(-1.7 + i * 0.27, D - 0.06, 1.81), rotation=(math.radians(90), 0, 0))
        bpy.context.active_object.data.materials.append(alum)
    # one ladle left on the rail
    cyl('ladle', 0.006, 0.3, (-0.35, D - 0.07, 1.65), alum, verts=8)
    sphere('ladleCup', 0.04, (-0.35, D - 0.07, 1.48), alum, scale=(1, 1, 0.6))

    # doorway (back wall right) to dark hall
    wall = bpy.data.objects['WallBack']
    c = box('c', (0.9, 0.5, 2.1), (1.3, D, 1.05)); cut(wall, c)
    dark = mat_noise('dark', (0.02, 0.02, 0.02), (0.05, 0.05, 0.05), scale=3)

    # fridge right wall, door ajar with interior light
    fr = mat_noise('fridge', (0.25, 0.3, 0.25), (0.4, 0.45, 0.38), scale=6, rough=0.4)
    box('fridge', (0.7, 0.7, 1.6), (W / 2 - 0.4, 1.8, 0.8), fr, bevel=0.04)
    bpy.ops.object.empty_add(location=(W / 2 - 0.75, 1.45, 0)); hg = bpy.context.active_object
    fd = box('fridgeDoor', (0.05, 0.7, 1.55), (W / 2 - 0.775, 1.8, 0.8), fr, bevel=0.02)
    fd.parent = hg; fd.matrix_parent_inverse = hg.matrix_world.inverted(); hg.rotation_euler = (0, 0, math.radians(-28))
    if LIT: point('fridgeLight', (W / 2 - 0.5, 1.8, 1.2), 12, color=(0.75, 1.0, 0.75), radius=0.2)
    # breaker box
    box('breaker', (0.04, 0.3, 0.4), (W / 2 - 0.02, 3.0, 1.6), mat_basic('brk', (0.3, 0.33, 0.3), 0.5, metal=0.4), bevel=0.01)
    # table with plastic cover, foreground left
    cover = mat_floral('tablecloth', (0.4, 0.35, 0.28), (0.55, 0.1, 0.08), (0.2, 0.35, 0.15), scale=7)
    box('table', (1.1, 0.8, 0.04), (-0.2, 1.2, 0.76), cover, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('leg', (0.05, 0.05, 0.74), (-0.2 + sx * 0.48, 1.2 + sy * 0.33, 0.37), wood)
    cyl('bottle', 0.035, 0.24, (0.0, 1.25, 0.9), mat_basic('bottleG', (0.1, 0.35, 0.15), 0.05, trans=0.9), verts=16)
    cyl('cap', 0.016, 0.01, (0.0, 1.25, 1.025), alum, verts=12)
    # the hiding cupboard (paminggalan): tall, against the left wall beside the counter, slatted doors facing the room;
    # from inside you see over the counter to the hall door on your left
    PX, PY = -1.95, 2.55
    box('pamBack', (0.03, 0.95, 1.75), (PX - 0.24, PY, 0.875), wood); box('pamTop', (0.52, 1.0, 0.04), (PX, PY, 1.77), wood, bevel=0.005)
    box('pamBottom', (0.5, 0.95, 0.03), (PX, PY, 0.05), wood)
    for sy_ in (-1, 1): box('pamSide%d' % sy_, (0.5, 0.03, 1.75), (PX, PY + sy_ * 0.475, 0.875), wood)
    for j_ in range(13): box('pamSlat%d' % j_, (0.012, 0.9, 0.04), (PX + 0.24, PY, 0.14 + j_ * 0.12), wood, rot=(0, math.radians(-25), 0))
    box('pamMid', (0.02, 0.03, 1.7), (PX + 0.25, PY, 0.88), wood)
    cyl('pamKnob', 0.012, 0.03, (PX + 0.27, PY + 0.06, 0.95), brass, rot=(0, math.radians(90), 0), verts=10)

    # bare bulb
    gl = mat_basic('kbulb', (1, 1, 0.9), 0.1, emit=(0.95, 1.0, 0.8), emit_str=8 if LIT else 0)
    b = sphere('bulb', 0.05, (-0.3, 2.2, H - 0.45), gl); b.visible_shadow = False
    cyl('cord', 0.005, 0.4, (-0.3, 2.2, H - 0.2), mat_basic('cord', (0.02, 0.02, 0.02), 0.6))
    if LIT: point('bulbL', (-0.3, 2.2, H - 0.47), 30, color=(0.95, 1.0, 0.82), radius=0.04)

    grime(W, D, H, seed=7, n=11, color=(0.04, 0.035, 0.02))
    from entities import build_kalansing, add_aswang_tongue
    if KALIN:   # inside the kitchen, searching beside the table (seen from the hiding cabinet)
        build_kalansing(-0.9, 2.35); add_aswang_tongue(-0.9, 2.35)   # clear of the table
    elif KAL:   # in the doorway from the hall
        build_kalansing(1.3, D + 0.45); add_aswang_tongue(1.3, D + 0.45)
        import mathutils as _mu   # a tight rim on her only: the kitchen itself must not brighten when she arrives
        _src = _mu.Vector((1.3, D - 0.6, 2.2)); _tg = _mu.Vector((1.3, D + 0.45, 0.9))
        spot('kalRim', tuple(_src), (_tg - _src).to_track_quat('-Z', 'Y').to_euler(), 30, angle=math.radians(28), color=(0.7, 0.8, 0.7), blend=0.5)

    return W, D, H


def build_efan(pre, FX, FY, FZ, rotz):
    """A proper stand e-fan: weighted round base with buttons, telescopic pole, motor housing, wire grille with rings
    and spokes, blue rim and badge. The blades are drawn and spun by the game."""
    fbody = mat_basic(pre + 'FanBody', (0.62, 0.62, 0.58), 0.38); fblue = mat_basic(pre + 'FanBlue', (0.06, 0.16, 0.36), 0.3)
    chrome = mat_basic(pre + 'FanChrome', (0.55, 0.55, 0.55), 0.18, metal=1); grill = mat_basic(pre + 'FanGrill', (0.5, 0.5, 0.5), 0.3, metal=0.8)
    FX0, FY0 = FX, FY; FX, FY = FX + 0.12 * math.sin(math.radians(rotz)), FY - 0.12 * math.cos(math.radians(rotz))   # the stand sits under the motor, behind the grille
    cyl(pre + 'fanBase', 0.21, 0.035, (FX, FY, 0.018), fbody, verts=48); sphere(pre + 'fanBaseDome', 0.13, (FX, FY, 0.035), fbody, scale=(1, 1, 0.32))
    for k in range(4): box(pre + 'fanBtn%d' % k, (0.03, 0.02, 0.012), (FX - 0.045 + k * 0.03, FY - 0.125, 0.06), fblue if k == 0 else fbody)
    cyl(pre + 'fanPole', 0.024, 0.62, (FX, FY, 0.36), fbody, verts=20); cyl(pre + 'fanCollar', 0.032, 0.045, (FX, FY, 0.68), fblue, verts=20)
    cyl(pre + 'fanPoleUp', 0.016, 0.44, (FX, FY, 0.92), chrome, verts=16)
    import mathutils
    piv = bpy.data.objects.new(pre + 'fanHead', None); bpy.context.collection.objects.link(piv); piv.location = (FX0, FY0, FZ); piv.rotation_euler = (math.radians(90), 0, math.radians(rotz))
    def _p(o): o.parent = piv; return o
    def _torus(name, R, r, z, mat):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(0, 0, z), major_segments=64, minor_segments=8)
        t = bpy.context.active_object; t.name = name; t.data.materials.append(mat); return _p(t)
    _p(sphere(pre + 'fanMotor', 0.085, (0, 0, -0.12), fbody, scale=(1, 1, 1.15))); _p(cyl(pre + 'fanNeck', 0.03, 0.12, (0, -0.07, -0.12), fbody, rot=(math.radians(90), 0, 0)))
    _torus(pre + 'fanRim', 0.245, 0.012, 0.0, fblue)
    for side, z in ((0, 0.06), (1, -0.06)):
        for R in (0.06, 0.12, 0.18, 0.225): _torus(pre + 'fanRing%d%d' % (side, int(R * 1000)), R, 0.0025, z * (1 - 0.15 * (R < 0.1)), grill)
        for k in range(18):
            a_ = k * 2 * math.pi / 18; m = (0.04 + 0.24) / 2
            _p(cyl(pre + 'fanSpoke%d%d' % (side, k), 0.0018, 0.2, (m * math.cos(a_), m * math.sin(a_), z), grill, rot=(0, math.radians(90), a_), verts=5))
    _p(cyl(pre + 'fanBadge', 0.04, 0.012, (0, 0, 0.068), fblue, verts=32)); _p(cyl(pre + 'fanBadgeIn', 0.022, 0.014, (0, 0, 0.07), chrome, verts=24))


def build_living(MALIK=False, LIGHTS=False, TVOFF=True, LIT=False):
    """Built at the origin exactly as the old standalone scene; house.py places it."""
    W = D = H = None
    W, D, H = 5.0, 4.6, 2.8
    pass
    plaster = mat_hollowblock()
    ceil = mat_plywood('plyLiv')
    tile = mat_cement()
    room(W, D, H, plaster, tile, ceil)
    wood = mat_planks('wood', (0.08, 0.04, 0.018), (0.11, 0.055, 0.025), scale=3, rough=0.4)

    # TV cabinet + CRT
    box('tvCab', (1.3, 0.5, 0.6), (0, D - 0.3, 0.3), wood, bevel=0.01)
    crt = mat_basic('crt', (0.04, 0.035, 0.03), 0.45)
    box('crtBody', (0.74, 0.55, 0.56), (0, D - 0.33, 0.88), crt, bevel=0.04)
    m = bpy.data.materials.new('static'); m.use_nodes = True; nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 2
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.12, 0.14, 1); cr.color_ramp.elements[1].color = (0.75, 1.0, 1.0, 1)
    cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[1].position = 0.6
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 0.0 if TVOFF else 1.1
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    scr = box('screen', (0.58, 0.01, 0.44), (0, D - 0.605, 0.9), m, bevel=0.03)
    area('tvLight', (0, D - 0.7, 0.9), (math.radians(90), 0, 0), 0 if TVOFF else 40, size=(0.55, 0.42), color=(0.55, 0.9, 1.0))
    knob = mat_basic('knob', (0.2, 0.2, 0.19), 0.4, metal=0.5)
    for i, z in enumerate((1.02, 0.9)):
        cyl('knob%d' % i, 0.03, 0.03, (0.33, D - 0.61, z), knob, rot=(math.radians(90), 0, 0))
    ant = mat_basic('ant', (0.5, 0.5, 0.5), 0.3, metal=1)
    cyl('antL', 0.005, 0.6, (-0.12, D - 0.33, 1.38), ant, rot=(0, math.radians(-30), 0), verts=8)
    cyl('antR', 0.005, 0.6, (0.12, D - 0.33, 1.38), ant, rot=(0, math.radians(30), 0), verts=8)

    # glass cabinet with santo figures (left)
    box('cabinet', (1.0, 0.45, 1.9), (-1.8, D - 0.25, 0.95), wood, bevel=0.01)
    glass = mat_basic('glass', (0.9, 0.95, 0.95), 0.02, trans=1.0)
    box('cabGlass', (0.9, 0.01, 1.2), (-1.8, D - 0.48, 1.2), glass)
    santo = mat_noise('santo', (0.55, 0.45, 0.35), (0.7, 0.6, 0.48), scale=10)
    robe = mat_basic('robe', (0.25, 0.05, 0.05), 0.6)
    for i, x in enumerate((-2.1, -1.8, -1.5)):
        cyl('robe%d' % i, 0.07, 0.32, (x, D - 0.25, 1.2 + 0.16), robe, verts=16)
        sphere('santoHead%d' % i, 0.045, (x, D - 0.25, 1.58), santo)
        cyl('robeB%d' % i, 0.06, 0.26, (x + 0.05, D - 0.3, 0.72 + 0.13), robe, verts=16)
    for z in (0.6, 1.15, 1.75):
        box('shelf%.2f' % z, (0.9, 0.4, 0.02), (-1.8, D - 0.25, z), wood)

    # wall clock
    cyl('clock', 0.17, 0.05, (1.2, D - 0.03, 2.0), wood, rot=(math.radians(90), 0, 0))
    face = mat_basic('face', (0.75, 0.7, 0.6), 0.6)
    cyl('clockFace', 0.14, 0.01, (1.2, D - 0.06, 2.0), face, rot=(math.radians(90), 0, 0))
    hand = mat_basic('hand', (0.02, 0.02, 0.02), 0.5)
    box('hand1', (0.01, 0.005, 0.1), (1.2, D - 0.07, 2.04), hand)
    box('hand2', (0.07, 0.005, 0.01), (1.23, D - 0.07, 2.0), hand)

    # jalousie window, right wall
    wr = bpy.data.objects['WallR']
    c = box('c', (0.5, 1.5, 1.2), (W / 2, 2.6, 1.6)); cut(wr, c)
    jal = mat_basic('jal', (0.6, 0.65, 0.65), 0.15, trans=0.6)
    for j in range(10):
        box('slat%d' % j, (0.02, 1.48, 0.11), (W / 2, 2.6, 1.06 + j * 0.12), jal, rot=(math.radians(25), 0, 0))
    if LIT: area('moon', (W / 2 + 1.0, 2.6, 2.0), (0, math.radians(75), 0), 90, size=(1.5, 1.2), color=(0.4, 0.55, 1.0))

    # light switch on back wall + fluorescent tube
    box('switch', (0.08, 0.02, 0.12), (0.95, D - 0.01, 1.3), mat_basic('sw', (0.7, 0.68, 0.6), 0.5), bevel=0.005)
    tube_on = LIGHTS
    tm = mat_basic('tube', (0.9, 0.95, 0.9), 0.3, emit=(0.85, 1.0, 0.9), emit_str=12 if tube_on else 0)
    cyl('tube', 0.02, 1.2, (0, 2.6, H - 0.06), tm, rot=(0, math.radians(90), 0))
    if tube_on:
        area('tubeL', (0, 2.6, H - 0.1), (0, 0, 0), 120, size=(1.2, 0.1), color=(0.85, 1.0, 0.9))
    else:   # lights off: the street light through the jalousie keeps the room just readable (you have to see the sofa and the TV)
        area('streetFill', (W / 2 - 0.3, 2.6, 2.3), (0, math.radians(-70), 0), 28, size=(1.4, 1.2), color=(0.45, 0.55, 0.85))

    # plastic-covered sofa in foreground right (we stand beside it)
    fabric = mat_floral('sofa', (0.2, 0.16, 0.08), (0.3, 0.22, 0.1), (0.12, 0.1, 0.05), scale=6)
    plastic = mat_basic('plastic', (0.95, 0.95, 0.95), 0.05, trans=0.9)
    s1 = box('sofaSeat', (1.9, 0.8, 0.45), (1.3, 1.2, 0.25), fabric, bevel=0.06)
    s2 = box('sofaBack', (1.9, 0.22, 0.85), (1.3, 0.78, 0.45), fabric, bevel=0.06)
    box('sofaArm', (0.22, 0.8, 0.6), (0.36, 1.2, 0.32), fabric, bevel=0.06)
    pc = box('sofaPlastic', (1.96, 0.86, 0.5), (1.3, 1.2, 0.26), plastic, bevel=0.06)

    # rug
    rug = mat_floral('rug', (0.18, 0.06, 0.04), (0.3, 0.2, 0.1), (0.08, 0.1, 0.12), scale=5)
    box('rug', (2.0, 1.4, 0.01), (-0.2, 2.6, 0.005), rug)

    grime(W, D, H, seed=5, n=11, color=(0.03, 0.04, 0.035))
    gi_roof(W, D, H)
    framed('lastSupperLiv', (1.85, D - 0.01, 2.15), (0.9, 0.45), '-y', mat_last_supper('ls2'))
    plastic_wardrobe(-2.05, 1.4, color=(0.12, 0.08, 0.06), rotz=math.radians(-90))
    doily(0, D - 0.33, 1.165, 0.2)
    monobloc(-0.9, 1.6, rotz=math.radians(160)); monobloc(-1.5, 2.2, rotz=math.radians(120))
    santo_nino(-1.8, D - 0.25, 1.9)
    galon(2.1, D - 0.4)
    wire_run([(0.95, D - 0.02, 1.36), (0.95, D - 0.02, H - 0.02), (0, D - 0.02, H - 0.02), (0, 2.6, H - 0.02)])
    build_efan('l', -0.3, 1.5, 1.2, -60)   # between the sofa and the chairs
    if MALIK:
        from entities import build_tiyanak
        build_tiyanak(0.15, D - 0.75, 0.0, crawl=True)
        point('tyKey', (0.15, D - 1.6, 0.6), 4, color=(0.55, 0.9, 1.0), radius=0.2)


    return W, D, H
