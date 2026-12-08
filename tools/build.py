"""Builds the zen GitHub profile art: header, values and footer, day and night.

Text is set in Kaisei Tokumin and turned into paths, so it renders the same
everywhere GitHub shows the image. Animation is CSS inside each SVG; with
reduced motion every element simply sits in its final state.
"""
import base64, io, os, random, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from glyphs import text_path

SITE = os.environ.get('PAINTINGS', '../porfolio-26/public/images/home/footer')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'assets')

THEMES = {
    'day': dict(ink='#1C1A17', soft='#1C1A17', seal='#C3412F', mist='#FFFFFF', shimmer='#FFFFFF',
                stone='#6E6A62', stone2='#9A958B', water='#8FA3A6', gold='#B8913A', paint='garden-day.webp'),
    'night': dict(ink='#EDEBE6', soft='#EDEBE6', seal='#DE5A42', mist='#9FB0C8', shimmer='#E9E2C4',
                  stone='#8D8A83', stone2='#5D5A54', water='#6F8597', gold='#D9B45A', paint='garden-night.webp'),
}

SEAL = ("M3.2 3.3 Q12 2.7 20.6 3.2 Q21.5 3.3 21.4 4.3 Q21.8 12 21.3 19.9 Q21.3 21 20.2 21 "
        "Q12.2 21.5 3.9 20.9 Q2.8 20.8 2.9 19.7 Q2.5 12 3 4.2 Q3 3.3 3.2 3.3 Z")
SEAL_CARVE = ["M7.3 7.6 H16.4 C15.2 12.4 11.6 15.6 6.9 17.4", "M12.6 12.9 C14.6 14 16.2 15.5 17.5 17.5"]

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def painting_b64(name, width=1600, q=78):
    im = Image.open(f'{SITE}/{name}').convert('RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()


LIFE = os.environ.get('LIFE', os.path.join(SITE, 'life.webp'))
_ATLAS = None


def sprite(name, w, frames=1, frame=0):
    """One creature from the site's painted atlas, as a webp data URI sized w wide."""
    global _ATLAS
    if _ATLAS is None:
        import re
        src = open(os.path.join(os.path.dirname(LIFE), '..', '..', '..', '..', 'components', 'home', 'garden-life.ts')).read()
        _ATLAS = {m.group(1): tuple(map(float, m.groups()[1:5]))
                  for m in re.finditer(r'"([a-z-]+)": \[([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), \d\]', src)}
    im = Image.open(LIFE); W, H = im.size
    u0, v0, u1, v1 = _ATLAS[name]
    x0, x1 = u0 * W, u1 * W; fw = (x1 - x0) / frames
    c = im.crop((round(x0 + fw * frame), round(v0 * H), round(x0 + fw * (frame + 1)), round(v1 * H)))
    c = c.crop(c.getbbox())
    h = c.height * w / c.width
    c = c.resize((round(w * 2), round(h * 2)), Image.LANCZOS)
    buf = io.BytesIO(); c.save(buf, 'WEBP', quality=82, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode(), h


def img(name, w, frames=1, frame=0, cls='', rot=0):
    uri, h = sprite(name, w, frames, frame)
    r = f' transform="rotate({rot})"' if rot else ''
    c = f' class="{cls}"' if cls else ''
    return f'<image{c}{r} x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w}" height="{h:.1f}" href="{uri}"/>'


def flipbook(name, w, frames, period):
    out = []
    for k in range(frames):
        d = -(frames - k) * period / frames
        out.append(f'<g class="fr{frames}" style="animation-duration:{period}s;animation-delay:{d:.2f}s">{img(name, w, frames, k)}</g>')
    return ''.join(out)


def mover(path, dur, inner, begin=0, keypoints=None, rotate=None):
    kp = ''
    if keypoints:
        kp = f' keyPoints="{keypoints[0]}" keyTimes="{keypoints[1]}" calcMode="linear"'
    rot = f' rotate="{rotate}"' if rotate else ''
    return (f'<g>{inner}<animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}"{kp}{rot}/></g>')


def creatures(theme, PY):
    o = []
    # koi, under the surface in the open water, slow loops
    koi_op = '.82' if theme == 'day' else '.6'
    o.append(f'<g opacity="{koi_op}">' + mover('M650 440 A92 13 0 1 0 466 440 A92 13 0 1 0 650 440', 28,
             f'<g class="swim">{img("koi-kohaku", 30, rot=90)}</g>', rotate='auto') + '</g>')
    o.append(f'<g opacity="{koi_op}">' + mover('M690 428 A70 9 0 1 1 830 428 A70 9 0 1 1 690 428', 22,
             f'<g class="swim" style="animation-delay:-.6s">{img("koi-gold", 26, rot=90)}</g>', begin=-7, rotate='auto') + '</g>')
    # a grey heron standing in the shallows by the left shore
    o.append(f'<g transform="translate(246 384)"><g class="perch" style="animation-duration:9s">{img("heron", 30)}</g></g>')
    rings = [(520, 441, 0), (760, 431, 4.5), (395, 446, 8)]
    o.append(''.join(f'<ellipse class="ring" cx="{x}" cy="{y}" rx="16" ry="3.2" style="animation-delay:{d}s"/>' for x, y, d in rings))
    if theme == 'day':
        # a red-crowned crane crosses the sky now and then
        o.append(mover('M1290 262 C 980 236 640 282 -110 246', 44, flipbook('crane-fly', 84, 3, 1.1),
                       begin=3, keypoints=('0;1;1', '0;.62;1')))
        # a mandarin duck drifting across the lake
        o.append(mover('M1250 414 C 900 420 500 412 -70 424', 80, f'<g class="bob">{img("duck", 46)}</g>', begin=-30))
        # swallows hooking low over the water
        o.append(mover('M1270 330 Q 860 450 560 372 T -90 336', 30, flipbook('swallows', 58, 2, .32),
                       begin=12, keypoints=('0;1;1', '0;.3;1')))
        # butterflies among the lotus, a dragonfly darting between pads
        o.append(mover('M300 474 C 352 426 262 404 226 452 S 282 508 300 474', 15,
                       f'<g class="flap">{img("butterfly-swallowtail", 38)}</g>'))
        o.append(mover('M962 486 C 1010 448 1050 470 1030 500 S 930 520 962 486', 18,
                       f'<g class="flap" style="animation-duration:.26s">{img("butterfly-white", 30)}</g>', begin=-5))
        o.append(mover('M520 470 L604 452 L566 502 L478 484 Z', 12, img('dragonfly-red', 42),
                       keypoints=('0;.25;.25;.5;.5;.75;.75;1;1', '0;.05;.25;.3;.5;.55;.75;.8;1')))
    else:
        o.append(mover('M1270 258 Q 900 330 700 252 T -90 270', 32, flipbook('bat', 56, 2, .22),
                       begin=4, keypoints=('0;1;1', '0;.45;1')))
        o.append(f'<g transform="translate(104 300)"><g class="perch">{img("owl", 26)}</g></g>')
        o.append(mover('M1079 352 C 1104 352 1104 376 1079 376 C 1054 376 1054 352 1079 352', 7,
                       f'<g class="flap" style="animation-duration:.34s">{img("moth", 30)}</g>'))
    return ''.join(o)


LIFE_CSS = """
.fr2,.fr3{animation:fr3 step-end infinite;opacity:0}.fr2{animation-name:fr2}
@keyframes fr3{0%{opacity:1}33.33%,100%{opacity:0}}
@keyframes fr2{0%{opacity:1}50%,100%{opacity:0}}
.flap{animation:flap .3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes flap{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.28)}}
.swim{animation:swim 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes swim{0%,100%{transform:skewY(-5deg)}50%{transform:skewY(5deg)}}
.bob{animation:bob 3.2s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(1.5px)}}
.perch{animation:perch 6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
@keyframes perch{0%,86%,100%{transform:none}90%{transform:rotate(-6deg)}95%{transform:rotate(4deg)}}
.ring{fill:none;stroke:var(--ringc);stroke-width:1;opacity:0;transform-box:fill-box;transform-origin:center;animation:ring 12s ease-out infinite}
@keyframes ring{0%{opacity:0;transform:scale(.3)}4%{opacity:.8}30%,100%{opacity:0;transform:scale(2.2)}}
"""


def seal_group(t, x, y, size, cls='seal'):
    k = size / 24
    carve = ''.join(f'<path d="{d}" fill="none" stroke="var(--bg)" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>' for d in SEAL_CARVE)
    # Carved strokes cut through to the page: use a mask so it works on any background.
    return (f'<g class="{cls}" transform="translate({x} {y}) scale({k:.4f})">'
            f'<mask id="sealcut-{cls}" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24">'
            f'<rect width="24" height="24" fill="#fff"/>'
            + ''.join(f'<path d="{d}" fill="none" stroke="#000" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>' for d in SEAL_CARVE) +
            f'</mask>'
            f'<path d="{SEAL}" fill="{t["seal"]}" mask="url(#sealcut-{cls})"/>'
            f'</g>')


def header(theme):
    t = THEMES[theme]; W, H = 1200, 640
    PY = 190  # painting top
    S = W / 1024  # painting coords (1024 wide reference) to svg
    img = painting_b64(t['paint'])
    name_d, name_w, name_x = text_path('Stav Fernandes', 'Bold', 66, W / 2 - 22, 96, 'middle')
    sub_d, _, _ = text_path('AI Product Engineer', 'Medium', 26, W / 2, 142, 'middle', tracking=0.02)
    tag_d, _, _ = text_path('Agentic systems with a human touch', 'Regular', 22, W / 2, 176, 'middle', tracking=0.01)
    seal_x = name_x + name_w + 16

    rnd = random.Random(7)
    lake = []  # shimmer lines on the lake
    for i in range(18):
        x = rnd.uniform(60, 1140); y = PY + S * rnd.uniform(182, 250)
        w = rnd.uniform(18, 70)
        lake.append(f'<line class="sh" x1="{x:.0f}" y1="{y:.0f}" x2="{x + w:.0f}" y2="{y:.0f}" '
                    f'style="animation-delay:{rnd.uniform(0, 9):.1f}s;animation-duration:{rnd.uniform(6, 10):.1f}s"/>')

    extra, css_extra = [], ''
    if theme == 'day':
        petals = []
        for i in range(6):
            x = rnd.uniform(120, 1100); d = rnd.uniform(0, 22); dur = rnd.uniform(16, 24)
            petals.append(f'<g class="petal" style="animation-delay:{d:.1f}s;animation-duration:{dur:.1f}s">'
                          f'<path transform="translate({x:.0f} {PY + 10})" d="M0 0 C4 -5 10 -4 11 0 C10 4 4 5 0 0Z" fill="#E7A9B4" opacity=".85"/></g>')
        extra.append(''.join(petals))
        css_extra = """
.petal{animation:fall linear infinite both;opacity:0}
@keyframes fall{0%{transform:translate(0,0) rotate(0);opacity:0}8%{opacity:.9}
70%{opacity:.8}100%{transform:translate(-140px,380px) rotate(320deg);opacity:0}}"""
    else:
        mx, my = PY and 163 * S, PY + 44 * S
        extra.append(f'<circle class="moon" cx="{mx:.0f}" cy="{my:.0f}" r="34" fill="url(#moonglow)"/>')
        lights = [(133, 150), (292, 155), (921, 150), (757, 163), (790, 163)]
        for i, (lx, ly) in enumerate(lights):
            extra.append(f'<circle class="lamp" cx="{lx * S:.0f}" cy="{PY + ly * S:.0f}" r="16" fill="url(#lamp)" '
                         f'style="animation-delay:{i * 0.7:.1f}s"/>')
        for i in range(16):
            x = rnd.uniform(40, 1160); y = PY + S * rnd.uniform(150, 360)
            extra.append(f'<g class="fly" style="animation-delay:{rnd.uniform(0, 8):.1f}s;animation-duration:{rnd.uniform(7, 12):.1f}s">'
                         f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.2" fill="#F6E7A1" filter="url(#glow)"/></g>')
        css_extra = """
.moon{animation:breathe 8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes breathe{0%,100%{opacity:.55;transform:scale(1)}50%{opacity:1;transform:scale(1.12)}}
.lamp{animation:flicker 3.4s ease-in-out infinite}
@keyframes flicker{0%,100%{opacity:.55}30%{opacity:.9}45%{opacity:.7}70%{opacity:1}}
.fly{animation:float ease-in-out infinite;opacity:0}
@keyframes float{0%{opacity:0;transform:translate(0,0)}30%{opacity:1}60%{opacity:.2}
80%{opacity:.9}100%{opacity:0;transform:translate(26px,-30px)}}"""

    mist = ''.join(
        f'<ellipse class="mist m{i}" cx="{cx}" cy="{PY + cy * S:.0f}" rx="{rx}" ry="{ry}" fill="{t["mist"]}" filter="url(#blur)"/>'
        for i, (cx, cy, rx, ry) in enumerate([(300, 112, 330, 26), (860, 120, 360, 22), (600, 176, 520, 14)]))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Stav Fernandes, AI Product Engineer. Agentic systems with a human touch. A painted Japanese garden with Mount Fuji, a lotus pond and bamboo.">
<style>
svg{{--bg:transparent;--ringc:{'#ffffff' if theme == 'day' else '#cfd8e6'}}}
.name{{animation:write 2.2s cubic-bezier(.6,.05,.3,1) .2s both}}
@keyframes write{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.sub{{animation:rise 1.4s ease-out 1.4s both}}
.tag{{animation:rise 1.4s ease-out 1.9s both}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
.seal{{animation:stamp .9s cubic-bezier(.3,1.6,.5,1) 2.6s both;transform-box:fill-box;transform-origin:center}}
@keyframes stamp{{0%{{opacity:0;transform:scale(1.6) rotate(-8deg)}}60%{{opacity:1}}100%{{opacity:1;transform:none}}}}
.paint{{animation:drift 60s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 60%}}
@keyframes drift{{from{{transform:scale(1)}}to{{transform:scale(1.045) translateX(-8px)}}}}
.reveal{{animation:fadein 2.6s ease-out both}}
@keyframes fadein{{from{{opacity:0}}to{{opacity:1}}}}
.mist{{opacity:{'.38' if theme == 'day' else '.22'};animation:mist 34s ease-in-out infinite alternate}}
.m1{{animation-duration:42s;animation-delay:-12s}}.m2{{animation-duration:28s;animation-delay:-6s}}
@keyframes mist{{from{{transform:translateX(-70px)}}to{{transform:translateX(70px)}}}}
.sh{{stroke:{t["shimmer"]};stroke-width:1.4;stroke-linecap:round;opacity:0;animation:shimmer ease-in-out infinite}}
@keyframes shimmer{{0%,100%{{opacity:0}}50%{{opacity:{'.75' if theme == 'day' else '.5'}}}}}
{css_extra}
{LIFE_CSS}
{REDUCED}
</style>
<defs>
<linearGradient id="fv" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".26" stop-color="#fff"/>
<stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="fh" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".07" stop-color="#fff"/>
<stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="mv" maskUnits="userSpaceOnUse" x="0" y="{PY}" width="{W}" height="{H - PY}"><rect x="0" y="{PY}" width="{W}" height="{H - PY}" fill="url(#fv)"/></mask>
<mask id="mh" maskUnits="userSpaceOnUse" x="0" y="{PY}" width="{W}" height="{H - PY}"><rect x="0" y="{PY}" width="{W}" height="{H - PY}" fill="url(#fh)"/></mask>
<filter id="blur" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="glow" x="-300%" y="-300%" width="700%" height="700%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="moonglow"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".55"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient>
<radialGradient id="lamp"><stop offset="0" stop-color="#FFD58A" stop-opacity=".7"/><stop offset="1" stop-color="#FFB45A" stop-opacity="0"/></radialGradient>
</defs>
<g mask="url(#mh)"><g mask="url(#mv)"><g class="reveal">
<g class="paint"><image x="0" y="{PY}" width="{W}" height="{W * 768 / 2048:.0f}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{img}"/></g>
{mist}
{''.join(lake)}
{creatures(theme, PY)}
{''.join(extra)}
</g></g></g>
<path class="name" fill="{t["ink"]}" d="{name_d}"/>
<g transform="translate({seal_x:.1f} 44)"><g class="seal">{seal_group(t, 0, 0, 46, 'sealmark')}</g></g>
<path class="sub" fill="{t["ink"]}" fill-opacity=".78" d="{sub_d}"/>
<path class="tag" fill="{t["ink"]}" fill-opacity=".55" d="{tag_d}"/>
</svg>'''


def values(theme):
    t = THEMES[theme]; W, H = 1200, 210
    words = ['creativity', 'teamwork', 'freedom', 'work ethic', 'embracing failure']
    xs = [130, 360, 600, 840, 1070]
    rnd = random.Random(3)
    parts = []
    # A thin line of water for the stones to sit in.
    parts.append(f'<path class="water" d="M40 104 C300 98 520 110 760 102 S1060 98 1160 104" fill="none" stroke="{t["water"]}" stroke-width="1.2" stroke-linecap="round" opacity=".5"/>')
    for i, (w, x) in enumerate(zip(words, xs)):
        rx = rnd.uniform(46, 58); ry = rnd.uniform(15, 19)
        # an irregular stone
        import math
        ph = [rnd.uniform(0, 6.3) for _ in range(3)]
        pts = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            r = 1 + .05 * math.sin(2 * a + ph[0]) + .035 * math.sin(3 * a + ph[1]) + .02 * math.sin(5 * a + ph[2])
            pts.append((x + math.cos(a) * rx * r, 98 + math.sin(a) * ry * r * (0.78 if math.sin(a) < 0 else 1)))
        d = 'M' + ' '.join(f'{px:.1f} {py:.1f}' for px, py in pts) + 'Z'
        delay = 0.5 + i * 0.45
        crack = ''
        if w == 'embracing failure':
            crack = (f'<path class="gold" d="M{x - 30} 92 L{x - 12} 99 L{x - 2} 93 L{x + 14} 102 L{x + 34} 97" fill="none" '
                     f'stroke="{t["gold"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="animation-delay:{delay + 1.2:.2f}s"/>')
        wd, _, _ = text_path(w, 'Medium', 24, x, 168, 'middle', tracking=0.01)
        parts.append(
            f'<g class="step" style="animation-delay:{delay:.2f}s">'
            f'<ellipse class="ring" cx="{x}" cy="104" rx="{rx + 10:.0f}" ry="{ry * .5:.0f}" fill="none" stroke="{t["water"]}" stroke-width="1" style="animation-delay:{delay + 0.3 + i * 1.7:.2f}s"/>'
            f'<path d="{d}" fill="{t["stone2"]}" transform="translate(3 5)" opacity=".28"/>'
            f'<path d="{d}" fill="url(#stone)"/>'
            f'<ellipse cx="{x - rx * .25:.0f}" cy="{92}" rx="{rx * .45:.0f}" ry="4" fill="#fff" opacity=".16"/>'
            f'{crack}'
            f'<path fill="{t["ink"]}" fill-opacity=".82" d="{wd}"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 50 {W} {H - 50}" width="{W}" height="{H - 50}" role="img" aria-label="What I value: creativity, teamwork, freedom, work ethic, embracing failure. Five stepping stones; the last is cracked and mended in gold.">
<style>
.step{{animation:settle 1.2s cubic-bezier(.2,.8,.2,1) both}}
@keyframes settle{{from{{opacity:0;transform:translateY(-10px)}}to{{opacity:1;transform:none}}}}
.ring{{opacity:0;transform-box:fill-box;transform-origin:center;animation:ripple 9s ease-out infinite}}
@keyframes ripple{{0%{{opacity:0;transform:scale(.7)}}6%{{opacity:.7}}40%,100%{{opacity:0;transform:scale(1.9)}}}}
.gold{{stroke-dasharray:90;animation:mend 1.6s ease-in-out both}}
@keyframes mend{{from{{stroke-dashoffset:90}}to{{stroke-dashoffset:0}}}}
{REDUCED}
</style>
<defs><radialGradient id="stone" cx=".38" cy=".25" r=".9"><stop offset="0" stop-color="{'#A8A398' if theme == 'day' else '#8E8A82'}"/><stop offset="1" stop-color="{'#5E5A53' if theme == 'day' else '#3F3C37'}"/></radialGradient></defs>
{''.join(parts)}
</svg>'''


def footer(theme):
    t = THEMES[theme]; W, H = 1200, 230
    cx, cy, r = 600, 92, 58
    import math
    # An enso: a brushed circle that does not quite close.
    def arc(r, a0, a1, wob):
        pts = []
        for k in range(61):
            a = a0 + (a1 - a0) * k / 60
            rr = r + wob * math.sin(a * 3.1)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    a0, a1 = math.radians(-60), math.radians(-60 + 335)
    rnd = random.Random(11)
    N = 140; outer, inner, mid = [], [], []
    for k in range(N + 1):
        u = k / N; a = a0 + (a1 - a0) * u
        w = 13 * (1 - u) ** 0.6 * (0.75 + 0.25 * math.sin(u * 9)) + 1.4 + (5 if u < .04 else 0) * (1 - u / .04)
        rr = r + 1.8 * math.sin(a * 2.3) + 1.2 * math.sin(a * 5.1)
        outer.append((cx + (rr + w / 2) * math.cos(a), cy + (rr + w / 2) * math.sin(a)))
        inner.append((cx + (rr - w / 2) * math.cos(a), cy + (rr - w / 2) * math.sin(a)))
        mid.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    shape = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in outer + inner[::-1]) + 'Z'
    reveal = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in mid)
    enso = (f'<defs><filter id="dry" x="-10%" y="-10%" width="120%" height="120%">'
            f'<feTurbulence type="fractalNoise" baseFrequency=".9 .08" numOctaves="2" seed="4"/>'
            f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.4 1.55"/>'
            f'<feComposite in="SourceGraphic" operator="in"/></filter>'
            f'<mask id="brushmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
            f'<path class="enso" pathLength="1" d="{reveal}" fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round"/></mask></defs>'
            f'<g mask="url(#brushmask)"><path d="{shape}" fill="{t["ink"]}" opacity=".88"/></g>')
    line_d, _, _ = text_path('Always open to good opportunities. Say hello.', 'Regular', 21, W / 2, 196, 'middle', tracking=0.01)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A brushed ensō circle with Stav's red ス seal inside. Always open to good opportunities. Say hello.">
<style>
.enso{{stroke-dasharray:1.02;animation:brush 2.2s cubic-bezier(.55,0,.25,1) .3s both}}
@keyframes brush{{from{{stroke-dashoffset:1.02}}to{{stroke-dashoffset:0}}}}
.stamp{{animation:stamp .8s cubic-bezier(.3,1.6,.5,1) 2.5s both}}
@keyframes stamp{{0%{{opacity:0;transform:scale(1.5) rotate(-8deg)}}60%{{opacity:1}}100%{{opacity:1;transform:none}}}}
.stampbox{{transform-box:fill-box;transform-origin:center}}
.line{{animation:rise 1.4s ease-out 3.1s both}}
@keyframes rise{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
{REDUCED}
</style>
{enso}
<g transform="translate({cx - 20} {cy - 20})"><g class="stamp stampbox">{seal_group(t, 0, 0, 40, 'footseal')}</g></g>
<path class="line" fill="{t["ink"]}" fill-opacity=".6" d="{line_d}"/>
</svg>'''


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for theme in THEMES:
        for name, fn in [('header', header), ('values', values), ('footer', footer)]:
            svg = fn(theme)
            p = f'{OUT}/{name}-{theme}.svg'
            open(p, 'w').write(svg)
            print(p, f'{len(svg) / 1024:.0f} KB')
