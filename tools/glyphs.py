import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
_cache = {}
def font(w):
    if w not in _cache: _cache[w] = TTFont(os.path.join(os.environ.get('KAISEI_DIR', 'fonts'), f'KaiseiTokumin-{w}.ttf'))
    return _cache[w]
def text_path(text, weight, size, x, y, anchor='start', tracking=0.0):
    f = font(weight); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    s = size/upm
    names = [cmap[ord(c)] for c in text]
    adv = [gs[n].width*s + tracking*size for n in names]
    total = sum(adv) - (tracking*size if names else 0)
    if anchor == 'middle': x -= total/2
    elif anchor == 'end': x -= total
    pen = SVGPathPen(gs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.')); cx = x
    for n, a in zip(names, adv):
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y)); gs[n].draw(tp); cx += a
    return pen.getCommands(), total, x
