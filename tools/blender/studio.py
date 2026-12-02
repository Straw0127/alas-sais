"""Entity look-dev: one entity alone in a dark corner, warm key + cold rim, front and 3/4 views.
usage: python3 studio.py -- out.png SAMPLES --who=silip|kumot|barang [--ang=0]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
sc = reset()
A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; sc.cycles.samples = int(A[1])
OPT = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in A if a.startswith('--'))
import entities, entities2
floor = mat_planks('sFloor', (0.06, 0.03, 0.015), (0.09, 0.045, 0.02), scale=3)
wall = mat_noise('sWall', (0.09, 0.085, 0.07), (0.13, 0.12, 0.1), scale=4)
plane('sFl', (8, 8), (0, 0, 0), mat=floor); plane('sWl', (8, 4), (0, 1.2, 2), rot=(math.radians(90), 0, 0), mat=wall)
who = OPT.get('who', 'silip'); z = 1.55
if who == 'silip': entities.build_manananggal(0, 0, 1.0, wing=1.0); tz = 1.55
elif who == 'kumot': entities.build_kumot_batibat(0, 0); tz = 1.2
elif who == 'kal': entities.build_kalansing(0, 0); entities.add_aswang_tongue(0, 0); tz = 0.75
else: entities2.build_barang((0, 0, 0), 0.0, stage=4, glow=1.0); tz = 1.25
a = math.radians(float(OPT.get('ang', 0))); d = 2.2 if who == 'kal' else 3.6 if who == 'kumot' else 1.6 if who == 'barang' else 2.6
camera((d * math.sin(a), -d * math.cos(a), tz), (0, 0, tz - 0.1), lens=float(OPT.get('lens', 40)))
if OPT.get('close') and who == 'kal': camera((0.15, -1.75, 0.95), (0, -0.72, 0.92), lens=45)
elif OPT.get('close'): camera((0.2, -1.5, 1.95), (0, -0.25, 1.8), lens=38)
spot('key', (-1.2, -1.6, 2.6), (0, 0, 0), 260, angle=0.7, color=(1.0, 0.72, 0.45))
bpy.data.objects['key'].rotation_euler = look_rot(Vector((-1.2, -1.6, 2.6)), Vector((0, 0, tz)))
point('rim', (1.0, 0.9, 2.0), 60, color=(0.5, 0.62, 1.0), radius=0.1)
sc.render.resolution_x, sc.render.resolution_y = 900, 900
render(out)
