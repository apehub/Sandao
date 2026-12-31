"""Build game/Sandao_Feel.html from src/, assets/ and tools/.

Everything is inlined into one self-contained HTML so the game opens by
double-click with no server and no external requests.

  src/page/feel.html     page skeleton with /*SPRITES*/ /*SHARED*/ /*ENGINE*/ /*SFX*/ /*PLAY*/ slots
  assets/sprites/        base sprite table (28 WebP pieces) + the V2 line-art sheet cut into 8 more
  assets/audio/          5 CC0 impact SFX, embedded as data URLs
  src/shared/fight.js    drawing + synth primitives inherited from the MoDou build
  src/shared/scene.js    particle primitives

Run from anywhere:  python tools/pack.py
Requires numpy, opencv, Pillow on sys.path (see ARENA_LIB below).
"""
from pathlib import Path
import io, json, base64, sys, re

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
ASSETS = ROOT / 'assets'
OUT = ROOT / 'game' / 'Sandao_Feel.html'

# numpy / cv2 live in a side-loaded lib dir on the original dev machine so the
# system Python stays clean. Anywhere else, install them with:
#   pip install -r tools/requirements.txt
ARENA_LIB = ROOT / '.workbuddy' / 'arena_lib'
sys.path.insert(0, str(ARENA_LIB))
try:
    import numpy as np, cv2  # noqa: E402
    from PIL import Image  # noqa: E402
except ImportError as e:
    raise SystemExit(
        f'{e.name} is not installed. pack.py needs numpy, opencv-python and Pillow:\n'
        f'    pip install -r tools/requirements.txt') from None

read = lambda rel: (SRC / rel).read_text(encoding='utf8')


def between(text, a, b):
    assert text.count(a) == 1 and text.count(b) == 1, (a, b)
    return text[text.index(a):text.index(b)]


# ---- sprites ---------------------------------------------------------------
assets = json.loads((ASSETS / 'sprites' / 'sandao_base.json').read_text(encoding='utf8'))

# Cut the V2 line-art sheet into body parts. Each polygon is in half-res coords
# of a 2160x1206 LANCZOS upscale; the matte keeps strokes that cross the edge.
sheet = ASSETS / 'characters' / '刘三刀·极简线条人 V2-2.png'
shade = np.asarray(Image.open(sheet).convert('L').resize((2160, 1206), Image.Resampling.LANCZOS))
ink = cv2.morphologyEx((shade < 201).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
matte = np.zeros_like(shade)
for c in cv2.findContours(ink, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
    if cv2.contourArea(c) > 20:
        cv2.drawContours(matte, [c], 0, 255, -1)


def cut(name, pts):
    shape = np.zeros_like(shade)
    cv2.fillPoly(shape, [np.array(pts, np.int32).reshape(-1, 2) * 2], 255)
    m = cv2.GaussianBlur(cv2.bitwise_and(shape, matte), (3, 3), .48)
    x, y, w, h = cv2.boundingRect(m)
    assert w and h
    rg = np.s_[y:y + h, x:x + w]
    piece = Image.fromarray(np.dstack((shade[rg], shade[rg], shade[rg], m[rg])))
    buf = io.BytesIO()
    piece.save(buf, 'WEBP', quality=96, method=5)
    assets[name] = [x / 2, y / 2, w / 2, h / 2, 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()]


cut('vHead', [146, 84, 327, 84, 327, 217, 274, 216, 263, 204, 245, 216, 232, 224, 197, 223, 155, 203])
cut('vSide', [748, 70, 930, 70, 930, 221, 868, 221, 850, 209, 842, 211, 822, 223, 780, 229])
cut('vCoat', [249, 217, 267, 216, 282, 232, 274, 253, 278, 288, 268, 302, 272, 320, 256, 315, 244, 324, 229, 320, 213, 308, 225, 291, 235, 253])
cut('vArm', [281, 231, 296, 246, 311, 283, 308, 306, 282, 303, 269, 296, 277, 280, 272, 254])
cut('vHand', [270, 324, 280, 324, 292, 329, 287, 340, 281, 348, 271, 348, 261, 343, 260, 334])
cut('vPants', [226, 311, 242, 319, 245, 384, 252, 392, 262, 448, 253, 460, 237, 465, 215, 451, 211, 403, 214, 364])
cut('vCalf', [232, 459, 250, 458, 254, 487, 239, 489])
cut('vFoot', [235, 485, 252, 482, 258, 501, 201, 505, 204, 489])

# ---- shared primitives -----------------------------------------------------
base = read('shared/fight.js')
scene = read('shared/scene.js')
# Port drawing code and synth primitives without importing MoDou's gameplay globals.
prims = between(base, 'const $=', 'let gentle=')
prims = prims[:prims.index(',rand=')] + ';\n'
prims += between(base, 'const keyFont=', 'function size()') + between(base, 'function at(', '// Sound is')
prims += between(base, 'let ac,bus,noise;', '// Independent contact') \
    .replace('Math.random()', 'noiseRand()').replace('rand(.86,1.12)', '(.86+.26*audioRand())')
# smack() was written for the synth-only build. Its vocal-ish sweeps (a 510→98Hz
# "low ah", a 7550→1150Hz "high ah" and a 3-voice sine glide) fight with the
# recorded cries, so strip them and keep only the impact body. The guard/else-if
# chain is rewritten so 铁头/挑拳 keep their own colour.
for fragment in ["snd(510,98,.216*w,.81*w,d,'air',.009,.004,.6);"]:
    assert fragment in prims, 'smack() changed upstream: ' + fragment
    prims = prims.replace(fragment, '')
old_tail = "if(b||guard){for(let i=0;i<3;i++)snd([1387,2311,3680][i]*f,[1050,1890,3420][i]*f,.31-i*.048,.16-i*.03,d,'sine',.006);snd(7550,1150,.21,.42,d,'air',0,.003,3)}else if(a.name==='铁头')"
assert old_tail in prims, 'smack() branch changed upstream'
prims = prims.replace(old_tail, "if(a.name==='铁头')")
prims += between(base, 'const P={', 'const moves=') + between(base, 'function tween(', 'function arm(') + between(base, 'const rigs=', 'function pose()')
prims += between(scene, 'function star(', 'function marker(')

# ---- audio -----------------------------------------------------------------
# Five CC0 clips (see assets/audio/LICENSE.txt). Names must match feel-sfx.js.
sfx_map = {'hit': 'hit.wav', 'splat': 'splat.wav', 'flick': 'flick.wav', 'thud': 'thud.wav', 'miss': 'miss.wav'}
sfx_data, sfx_missing = {}, []
for key, fn in sfx_map.items():
    p = ASSETS / 'audio' / fn
    if not p.exists():
        sfx_missing.append(fn)
        continue
    mime = 'audio/mpeg' if fn.endswith('.mp3') else 'audio/wav'
    sfx_data[key] = 'data:%s;base64,%s' % (mime, base64.b64encode(p.read_bytes()).decode())
if sfx_missing:
    print(f'WARNING: {len(sfx_missing)} audio clips missing; building a SILENT build.')
    print('  rebuild with: python tools/audio/build_cc0.py <kenney dirs>  (see README)')
    print('  missing:', ', '.join(sfx_missing))
else:
    print('sfx embedded:', len(sfx_data), 'clips', sum(len(v) for v in sfx_data.values()) // 1024, 'KB')
sfx_js = 'const SFX_DATA=' + json.dumps(sfx_data, separators=(',', ':')) + ';\n'

# ---- assemble --------------------------------------------------------------
core, view, sfx, page_src = read('core/feel-core.js'), read('view/feel-view.js'), read('audio/feel-sfx.js'), read('page/feel.html')
for code in [prims, core, view, sfx]:
    assert 'Math.random' not in re.sub(r'//[^\n]*', '', code), 'Math.random found in code'

page = page_src \
    .replace('/*SPRITES*/', json.dumps(assets, separators=(',', ':'))) \
    .replace('/*SHARED*/', prims) \
    .replace('/*ENGINE*/', '/*CORE*/\n' + core + '\n/*CORE*/') \
    .replace('/*SFX*/', sfx_js + sfx) \
    .replace('/*PLAY*/', view)
for slot in ('/*PLAY*/', '/*SPRITES*/', '/*SFX*/', '/*ENGINE*/', '/*SHARED*/'):
    assert slot not in page, 'unfilled slot ' + slot

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(page, encoding='utf8')
print(OUT.relative_to(ROOT), len(assets), 'pieces', OUT.stat().st_size, 'bytes')
