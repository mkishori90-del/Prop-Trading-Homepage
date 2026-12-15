"""Chess hero: pieces, board, candles, layout and CSS generators (pure python, no deps)."""
import math, random

W, H = 1200, 620           # logical stage size
F, HC, YH, CX = 980.0, 1.7, 150.0, 600.0   # focal, camera height, horizon y, centre x
T = 2.2                    # impact time (s)
DROP = 1.0                 # king drop duration (s)


def proj(X, Z):
    return CX + F * X / Z, YH + F * HC / Z


# ---------------------------------------------------------------- piece art
def chaikin(pts):
    n = len(pts)
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    d = "M%.1f,%.1f" % mids[-1]
    for i in range(n):
        d += " Q%.1f,%.1f %.1f,%.1f" % (pts[i][0], pts[i][1], mids[i][0], mids[i][1])
    return d + "Z"


def lathe(profile, cx=50):
    right = [(cx + hw, y) for hw, y in profile]
    left = [(cx - hw, y) for hw, y in reversed(profile)]
    pts = [right[0]] + right + [right[-1]] + [left[0]] + left + [left[-1]]
    return chaikin(pts)


def shade(shape, fill):
    """a part drawn twice: horizontal metal gradient, then a vertical falloff overlay"""
    return shape.replace("/>", ' fill="url(#%s)"/>' % fill) + shape.replace("/>", ' fill="url(#czv)"/>')


def rrect(x, y, w, h, r):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (x, y, w, h, r)


def path(d):
    return '<path d="%s"/>' % d


def circ(cx, cy, r):
    return '<circle cx="%g" cy="%g" r="%g"/>' % (cx, cy, r)


def hl(x1, x2, y, o=.5):
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="rgba(255,255,255,%g)" stroke-width="1.1" stroke-linecap="round"/>' % (x1, y, x2, y, o)


def sym(name, vbh, parts, fill):
    body = "".join(shade(p, fill) for p in parts[0]) + "".join(parts[1])
    return ('<symbol id="czy-%s" viewBox="0 0 100 %d"><g stroke="rgba(0,0,0,.6)" stroke-width=".9" stroke-linejoin="round">%s</g></symbol>'
            % (name, vbh, body))


def pawn(fill):
    parts = [rrect(14, 130, 72, 20, 9), rrect(23, 118, 54, 16, 7), path(lathe([(8, 76), (9, 86), (13, 100), (18, 114), (20, 122)])),
             rrect(30, 68, 40, 11, 5.5), rrect(37, 61, 26, 9, 4), circ(50, 43, 20)]
    hls = [hl(22, 78, 131), hl(30, 70, 69.5), hl(36, 64, 62), '<path d="M38 36 Q42 28 50 26" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="2.2" stroke-linecap="round"/>']
    return sym("pawn", 152, (parts, hls), fill)


def rook(fill):
    crown = "M23 56 L23 24 L37 24 L37 34 L44 34 L44 24 L56 24 L56 34 L63 34 L63 24 L77 24 L77 56 Z"
    parts = [rrect(14, 143, 72, 18, 8), rrect(23, 130, 54, 17, 6),
             path("M33 62 C33 62 31 96 26 132 L74 132 C69 96 67 62 67 62 Z"), rrect(22, 54, 56, 11, 4), path(crown)]
    hls = [hl(22, 78, 144), hl(30, 70, 55), hl(26, 36, 25, .6), hl(45, 55, 25, .6), hl(64, 74, 25, .6)]
    return sym("rook", 162, (parts, hls), fill)


def bishop(fill):
    head = "M50 12 C68 30 74 54 66 78 C63 88 58 94 56 98 L44 98 C42 94 37 88 34 78 C26 54 32 30 50 12 Z"
    parts = [rrect(14, 182, 72, 20, 9), rrect(23, 170, 54, 16, 7), path(lathe([(7, 104), (9, 132), (14, 158), (19, 174)])),
             rrect(27, 94, 46, 11, 5.5), path(head), circ(50, 9, 6.5)]
    hls = [hl(22, 78, 183), hl(29, 71, 95.5), '<path d="M45 38 L63 58" stroke="#050506" stroke-width="3.4" stroke-linecap="round"/>',
           '<path d="M47 36 L65 56" stroke="rgba(255,255,255,.35)" stroke-width="1" stroke-linecap="round"/>',
           '<path d="M40 44 Q42 32 49 24" fill="none" stroke="rgba(255,255,255,.5)" stroke-width="2.2" stroke-linecap="round"/>']
    return sym("bishop", 204, (parts, hls), fill)


def queen(fill):
    crown = "M30 102 L22 40 L29 66 L36 30 L43 58 L50 24 L57 58 L64 30 L71 66 L78 40 L70 102 Z"
    parts = [rrect(14, 196, 72, 20, 9), rrect(23, 184, 54, 16, 7), path(lathe([(8, 112), (10, 136), (15, 168), (20, 188)])),
             rrect(26, 100, 48, 12, 6), path(crown), circ(22, 38, 5), circ(36, 28, 5), circ(50, 22, 5.5), circ(64, 28, 5), circ(78, 38, 5)]
    hls = [hl(22, 78, 197), hl(29, 71, 101.5), '<path d="M34 90 Q36 70 40 62" fill="none" stroke="rgba(255,255,255,.45)" stroke-width="2.2" stroke-linecap="round"/>']
    return sym("queen", 218, (parts, hls), fill)


def king(fill):
    dome = "M29 100 C27 78 34 58 50 52 C66 58 73 78 71 100 Z"
    parts = [rrect(12, 214, 76, 22, 10), rrect(21, 200, 58, 18, 8), path(lathe([(9, 112), (11, 140), (17, 172), (23, 204)])),
             rrect(24, 98, 52, 14, 7), path(dome), rrect(33, 44, 34, 11, 5), rrect(45.5, 2, 9, 40, 3), rrect(36, 12, 28, 9, 3)]
    hls = [hl(20, 80, 215), hl(28, 72, 99.5), hl(36, 64, 45.5), '<path d="M36 94 Q35 74 43 62" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="2.6" stroke-linecap="round"/>',
           '<path d="M47.5 6 L47.5 36" stroke="rgba(255,255,255,.55)" stroke-width="1.6" stroke-linecap="round"/>']
    return sym("king", 240, (parts, hls), fill)


# vb height, world height (squares)
import json as _j, os as _o
META = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "assets", "meta.json")))
_WH = {"pawn": 1.25, "rook": 1.45, "bishop": 1.90, "knight": 1.72, "queen": 2.15, "king": 2.45}
SPEC = {k: (round(100.0 * META[k]["h"] / META[k]["w"], 2), _WH[k]) for k in _WH}


def defs():
    syms = "".join('<symbol id="czy-%s" viewBox="0 0 100 %s"><image href="data:image/webp;base64,%s" x="0" y="0" width="100" height="%s" preserveAspectRatio="none"/></symbol>'
                   % (k, SPEC[k][0], META[k]["b64"], SPEC[k][0]) for k in _WH)
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">%s</svg>' % syms


# ---------------------------------------------------------------- board
def board():
    out = []
    zs = [3.0 + i for i in range(0, 20)]           # 3..22
    cols = list(range(-13, 13))
    for zi in range(len(zs) - 1):
        z0, z1 = zs[zi], zs[zi + 1]
        for ci in cols:
            if (ci + zi) % 2:
                continue
            pts = [proj(ci, z0), proj(ci + 1, z0), proj(ci + 1, z1), proj(ci, z1)]
            out.append('<path d="M%s Z"/>' % " L".join("%.0f,%.0f" % p for p in pts))
    # whole board slab (light squares) as one trapezoid
    a, b = proj(-13, 3.0), proj(13, 3.0)
    c, d = proj(13, 22.0), proj(-13, 22.0)
    slab = '<path d="M%.0f,%.0f L%.0f,%.0f L%.0f,%.0f L%.0f,%.0f Z" fill="url(#czb1)"/>' % (a + b + c + d)
    svg = ('<svg class="cz-board" viewBox="-600 0 2400 620" preserveAspectRatio="none" aria-hidden="true">'
           '<defs><linearGradient id="czb1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2a2f"/><stop offset="1" stop-color="#53535b"/></linearGradient>'
           '<linearGradient id="czb2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050506"/><stop offset="1" stop-color="#0d0d0f"/></linearGradient></defs>'
           '%s<g fill="url(#czb2)">%s</g></svg>') % (slab, "".join(out))
    return svg


# ---------------------------------------------------------------- candles
def candles():
    r = random.Random(9)
    n = 17
    out = []
    for k in range(n):
        t = k / (n - 1)
        mid = 345 - 170 * t + 22 * math.sin(k * 1.7) + r.gauss(0, 10)
        body = r.uniform(18, 52)
        up = r.random() < .62 or k == n - 1
        o = mid + (body / 2 if up else -body / 2)
        c = mid - (body / 2 if up else -body / 2)
        hi = min(o, c) - r.uniform(14, 46)
        lo = max(o, c) + r.uniform(12, 40)
        x = 326 + k * 34
        col = "#ececec" if up else "#F02B42"
        glow = "rgba(236,236,236,.10)" if up else "rgba(240,43,66,.16)"
        top, hgt = min(o, c), max(3, abs(o - c))
        g = ('<g class="cz-c1" style="animation-delay:%.2fs"><g class="cz-c2" style="animation-delay:%.2fs"><g class="cz-c3" style="animation-delay:%.2fs">'
             '<rect x="%d" y="%.0f" width="22" height="%.0f" rx="6" fill="%s"/>'
             '<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>'
             '<rect x="%d" y="%.0f" width="12" height="%.0f" rx="1.5" fill="%s"/></g></g></g>'
             % (.25 + k * .045, T, k * .21, x - 11, hi - 4, lo - hi + 8, glow,
                x, hi, x, lo, col, x - 6, top, hgt, col))
        out.append(g)
    return ('<svg class="cz-candles" viewBox="0 0 1200 620" aria-hidden="true"><line x1="250" y1="396" x2="950" y2="396" stroke="rgba(255,255,255,.07)" stroke-dasharray="3 7"/>'
            '<line x1="250" y1="300" x2="950" y2="300" stroke="rgba(255,255,255,.05)" stroke-dasharray="3 7"/>%s</svg>' % "".join(out))


# ---------------------------------------------------------------- layout
# kind, X, Z, onyx?, rz (deg, +cw), rx (toward camera, deg), slide x %, slide y %, fall dur, slide dur
PIECES = [
    ("bishop", 1.0, 10.5, 0, 96, 0, 26, 0, 1.20, 1.5),
    ("pawn", -1.4, 9.5, 0, -100, 10, -30, 2, 1.05, 1.4),
    ("knight", 5.5, 9.0, 0, -84, 0, -30, 2, 1.10, 1.4),
    ("pawn", -3.8, 9.0, 0, -92, -8, -34, 0, 1.00, 1.4),
    ("bishop", -2.6, 8.4, 0, -104, 0, -28, 4, 1.25, 1.6),
    ("queen", 2.5, 8.0, 0, 100, 0, 30, 3, 1.30, 1.7),
    ("rook", 3.6, 7.0, 0, 80, 16, 24, 6, 1.12, 1.5),
    ("king", 0.0, 6.9, 0, 0, 0, 0, 0, 0, 0),
    ("bishop", -2.1, 5.7, 0, 104, 4, 0, 0, 1.2, 1.4),
    ("pawn", 1.9, 5.5, 0, -96, 8, 0, 0, 1.05, 1.4),
    ("pawn", -0.3, 4.9, 0, 118, 6, 0, 0, 1.02, 1.4),
    ("rook", -3.0, 6.3, 0, -78, 18, -26, 8, 1.08, 1.5),
    ("pawn", -0.9, 6.2, 0, -94, 6, -24, 3, 1.02, 1.5),
]


def geometry(kind, X, Z):
    vbh, hw = SPEC[kind]
    wworld = hw * 100.0 / vbh
    x, y = proj(X, Z)
    s = F / Z
    return x, y, wworld * s, hw * s, vbh


def pieces_html():
    html, css = [], []
    k = 0
    for tup in sorted(PIECES, key=lambda t: -t[2]):
        kind, X, Z, onyx, rz, rx, sx, sy, fd, sd = tup[:10]
        static = len(tup) > 10
        x, y, wpx, hpx, vbh = geometry(kind, X, Z)
        left, top, wid = x / W * 100, y / H * 100, wpx / W * 100
        if kind == "king":
            html.append(king_html(left, top, wid, vbh))
            continue
        k += 1
        cls = "cz-p%d" % k + (" cz-on" if onyx else "")
        # shadow: lying length / base width
        ratio = hpx / wpx
        lie = abs(math.sin(math.radians(rz))) * ratio + abs(math.sin(math.radians(rx))) * 0.25 * ratio
        ss = max(1.0, lie / 1.24)
        shx = (1 if rz > 0 else -1) * lie / 2 / 1.24 * 100 * .9 + sx / 1.24
        shy = sy / 0.24
        cssrx = -rx
        html.append(
            '<div class="cz-pos cz-t-%s %s" style="left:%.2f%%;top:%.2f%%;width:%.2f%%">'
            '<div class="cz-sh"></div><div class="cz-pc"><div class="cz-pr"><svg viewBox="0 0 100 %s"><use href="#czy-%s"></use></svg></div>'
            '<div class="cz-rf"><div class="cz-rr"><svg viewBox="0 0 100 %s"><use href="#czy-%s"></use></svg></div></div></div></div>'
            % (kind, cls, left, top, wid, vbh, kind, vbh, kind))
        css.append(static_piece_css(k, rz, cssrx, ss, shx, shy) if static else per_piece_css(k, rz, cssrx, sx, sy, fd, sd, ss, shx, shy))
    return "\n".join(html), "\n".join(css)


def static_piece_css(k, a, b, ss, shx, shy):
    """foreground piece that already lies on the board (no animation)"""
    P = ".cz-p%d" % k
    return ("@P@ .cz-pr{transform:perspective(900px) rotateX(@B@deg) rotate(@A@deg)}\n"
            "@P@ .cz-rr{transform:perspective(900px) rotateX(@NB@deg) rotate(@NA@deg)}\n"
            "@P@ .cz-sh{transform:translate(@SH@%,@SHY@%) scaleX(@SS@);opacity:.85}\n"
            ).replace("@P@", P).replace("@A@", "%.1f" % a).replace("@B@", "%.1f" % b).replace("@NA@", "%.1f" % -a).replace("@NB@", "%.1f" % -b) \
             .replace("@SH@", "%.1f" % shx).replace("@SHY@", "%.1f" % shy).replace("@SS@", "%.2f" % ss)


def per_piece_css(k, a, b, tx, ty, fd, sd, ss, shx, shy):
    P = ".cz-p%d" % k
    r = ("@keyframes czr@K@{\n"
         "0%{transform:perspective(900px) rotateX(0deg) rotate(0deg);animation-timing-function:cubic-bezier(.5,.02,.8,.45)}\n"
         "52%{transform:perspective(900px) rotateX(@B@deg) rotate(@A@deg);animation-timing-function:cubic-bezier(.2,.65,.35,1)}\n"
         "68%{transform:perspective(900px) rotateX(@B2@deg) rotate(@A2@deg);animation-timing-function:cubic-bezier(.55,0,.8,.5)}\n"
         "82%{transform:perspective(900px) rotateX(@B@deg) rotate(@A@deg);animation-timing-function:cubic-bezier(.2,.65,.35,1)}\n"
         "91%{transform:perspective(900px) rotateX(@B3@deg) rotate(@A3@deg);animation-timing-function:cubic-bezier(.55,0,.8,.5)}\n"
         "100%{transform:perspective(900px) rotateX(@B@deg) rotate(@A@deg)}\n}\n"
         "@keyframes czx@K@{\n"
         "0%{transform:perspective(900px) rotateX(0deg) rotate(0deg);animation-timing-function:cubic-bezier(.5,.02,.8,.45)}\n"
         "52%{transform:perspective(900px) rotateX(@NB@deg) rotate(@NA@deg);animation-timing-function:cubic-bezier(.2,.65,.35,1)}\n"
         "68%{transform:perspective(900px) rotateX(@NB2@deg) rotate(@NA2@deg);animation-timing-function:cubic-bezier(.55,0,.8,.5)}\n"
         "82%{transform:perspective(900px) rotateX(@NB@deg) rotate(@NA@deg);animation-timing-function:cubic-bezier(.2,.65,.35,1)}\n"
         "91%{transform:perspective(900px) rotateX(@NB3@deg) rotate(@NA3@deg);animation-timing-function:cubic-bezier(.55,0,.8,.5)}\n"
         "100%{transform:perspective(900px) rotateX(@NB@deg) rotate(@NA@deg)}\n}\n"
         "@keyframes czs@K@{\n0%{transform:translate(0,0)}\n100%{transform:translate(@TX@%,@TY@%)}\n}\n"
         "@keyframes czh@K@{\n0%{transform:translate(0,0) scaleX(1);opacity:.9}\n100%{transform:translate(@SH@%,@SHY@%) scaleX(@SS@);opacity:.75}\n}\n"
         "@P@ .cz-pr{transform:perspective(900px) rotateX(@B@deg) rotate(@A@deg);animation:czr@K@ @FD@s linear @T@s both}\n"
         "@P@ .cz-rr{transform:perspective(900px) rotateX(@NB@deg) rotate(@NA@deg);animation:czx@K@ @FD@s linear @T@s both}\n"
         "@P@ .cz-pc{transform:translate(@TX@%,@TY@%);animation:czs@K@ @SD@s cubic-bezier(.3,0,.12,1) @T@s both}\n"
         "@P@ .cz-sh{transform:translate(@SH@%,@SHY@%) scaleX(@SS@);animation:czh@K@ @SD@s cubic-bezier(.3,0,.12,1) @T@s both}\n")
    rep = {"@K@": str(k), "@P@": P, "@A@": "%.1f" % a, "@B@": "%.1f" % b, "@A2@": "%.1f" % (a * .93), "@B2@": "%.1f" % (b * .88),
           "@A3@": "%.1f" % (a * .985), "@B3@": "%.1f" % (b * .97),
           "@NA@": "%.1f" % -a, "@NB@": "%.1f" % -b, "@NA2@": "%.1f" % (-a * .93), "@NB2@": "%.1f" % (-b * .88),
           "@NA3@": "%.1f" % (-a * .985), "@NB3@": "%.1f" % (-b * .97),
           "@SHY@": "%.1f" % shy, "@TX@": "%.1f" % tx, "@TY@": "%.1f" % ty, "@SH@": "%.1f" % shx, "@SS@": "%.2f" % ss,
           "@FD@": "%.2f" % (fd * 1.12), "@SD@": "%.2f" % (sd * 1.1), "@T@": "%.2f" % T}
    for kk, v in rep.items():
        r = r.replace(kk, v)
    return r


def king_html(left, top, wid, vbh):
    svg = '<svg viewBox="0 0 100 %s"><use href="#czy-king"></use></svg>' % vbh
    return ('<div class="cz-pos cz-king cz-t-king" style="left:%.2f%%;top:%.2f%%;width:%.2f%%">'
            '<div class="cz-ksh"></div>'
            '<div class="cz-kp"><div class="cz-kd"><div class="cz-trail"></div><div class="cz-ks">%s</div></div></div>'
            '<div class="cz-krf"><div class="cz-kr">%s</div></div></div>' % (left, top, wid, svg, svg.replace("<svg ", '<svg style="transform:scaleY(-1)" ')))


def stage_css():
    kx, ky = proj(0, 6.9)
    return """
#top{--T:%(T)ss}
.cz-sw{position:relative;z-index:0;margin-top:6px}
.cz-stage{position:relative;width:100%%;aspect-ratio:1200 / 620;transform:translateZ(0);backface-visibility:hidden}
.cz-shake{animation:czshake 1.1s cubic-bezier(.45,.05,.55,.95) %(T)ss forwards;will-change:transform}
.cz-shake2{animation:czshake2 1.1s cubic-bezier(.45,.05,.55,.95) %(T)ss forwards;will-change:transform}
@keyframes czshake{
0%%{transform:translate3d(0,0,0) rotate(0deg)}
6%%{transform:translate3d(-12.2px,8.1px,0) rotate(-.28deg)}
14%%{transform:translate3d(10.8px,-8.1px,0) rotate(.22deg)}
24%%{transform:translate3d(-8.1px,5.4px,0) rotate(-.15deg)}
36%%{transform:translate3d(5.4px,-4.1px,0) rotate(.1deg)}
50%%{transform:translate3d(-3.4px,2.4px,0) rotate(-.05deg)}
66%%{transform:translate3d(1.9px,-1.2px,0)}
82%%{transform:translate3d(-0.8px,0.5px,0)}
100%%{transform:translate3d(0,0,0) rotate(0deg)}
}
@keyframes czshake2{
0%%{transform:translate3d(0,0,0)}
6%%{transform:translate3d(-4.5px,3px,0)}
14%%{transform:translate3d(4px,-3px,0)}
26%%{transform:translate3d(-3px,2px,0)}
42%%{transform:translate3d(1.8px,-1.2px,0)}
64%%{transform:translate3d(-.8px,.5px,0)}
100%%{transform:translate3d(0,0,0)}
}
.cz-board{position:absolute;left:-50%%;top:0;width:200%%;height:100%%;display:block;
-webkit-mask-image:linear-gradient(180deg,transparent 22%%,#000 56%%),linear-gradient(90deg,transparent 0,#000 24%%,#000 76%%,transparent 100%%);
-webkit-mask-composite:source-in;
mask-image:linear-gradient(180deg,transparent 22%%,#000 56%%),linear-gradient(90deg,transparent 0,#000 24%%,#000 76%%,transparent 100%%);
mask-composite:intersect;opacity:.95;animation:czfade 1.2s ease-out 0s both}
.cz-candles{position:absolute;left:0;top:-22%%;width:100%%;height:100%%;overflow:visible;animation:czfade 1s ease-out .1s both}
.cz-c1,.cz-c2,.cz-c3{transform-box:fill-box;transform-origin:50%% 100%%}
.cz-c1{animation:czgrow .9s cubic-bezier(.2,.8,.2,1) both}
.cz-c2{animation:czjolt 1s cubic-bezier(.33,0,.25,1) both}
.cz-c3{animation:czsway 4.5s ease-in-out infinite alternate}
@keyframes czgrow{from{transform:scaleY(0);opacity:0}to{transform:scaleY(1);opacity:1}
}
@keyframes czjolt{0%%{transform:scaleY(1)}16%%{transform:scaleY(1.14)}38%%{transform:scaleY(.985)}62%%{transform:scaleY(1.02)}100%%{transform:scaleY(1)}
}
@keyframes czsway{from{transform:scaleY(.95)}to{transform:scaleY(1.05)}
}
@keyframes czfade{from{opacity:0}to{opacity:1}
}
.cz-pos{position:absolute;transform:translate(-50%%,-100%%);animation:czfade .9s ease-out .15s both}
.cz-pos svg{display:block;width:100%%;height:auto;overflow:visible}
%(ASP)s
.cz-pc{position:relative;will-change:transform;backface-visibility:hidden}
.cz-pr{transform-origin:50%% 100%%;will-change:transform}
.cz-rr{transform-origin:50%% 0}
.cz-rf,.cz-krf{position:absolute;left:0;top:100%%;width:100%%;opacity:.3;pointer-events:none;
-webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,.9),transparent 55%%);mask-image:linear-gradient(180deg,rgba(0,0,0,.9),transparent 55%%)}
.cz-rf svg{transform:scaleY(-1)}
.cz-sh{position:absolute;left:-12%%;bottom:-5%%;width:124%%;height:24%%;background:radial-gradient(closest-side,rgba(0,0,0,.85),rgba(0,0,0,0));transform-origin:50%% 50%%}
.cz-ksh{position:absolute;left:-30%%;bottom:-6%%;width:160%%;height:22%%;background:radial-gradient(closest-side,rgba(0,0,0,.95),rgba(0,0,0,0));animation:czksh %(D)ss cubic-bezier(.45,0,.8,.4) %(DL)ss both}
@keyframes czksh{from{transform:scale(.3);opacity:0}to{transform:scale(1);opacity:1}
}
.cz-kp{animation:czfade .5s ease-out %(DL)ss both}
.cz-kd{will-change:transform;position:relative;animation:czdrop %(D)ss cubic-bezier(.45,0,.8,.4) %(DL)ss both}
@keyframes czdrop{from{transform:translateY(-290%%)}to{transform:translateY(0)}
}
.cz-ks{transform-origin:50%% 100%%;will-change:transform;animation:czstr %(D)ss cubic-bezier(.45,0,.8,.4) %(DL)ss both,czsq 1s cubic-bezier(.25,.6,.3,1) %(T)ss backwards}
@keyframes czstr{
0%%{scale:1 1}
100%%{scale:.985 1.025}
}
@keyframes czsq{
0%%{transform:scale(1,1)}
12%%{transform:scale(1.09,.88)}
34%%{transform:translateY(-1.6%%) scale(.99,1.03)}
56%%{transform:scale(1.02,.975)}
76%%{transform:translateY(-.3%%) scale(.997,1.006)}
100%%{transform:none}
}
.cz-trail{position:absolute;left:30%%;width:40%%;bottom:60%%;height:300%%;background:linear-gradient(0deg,rgba(255,255,255,.28),rgba(240,43,66,.18) 35%%,rgba(240,43,66,0));filter:blur(6px);opacity:0}
.cz-kd .cz-trail{animation:cztrail %(D)ss linear %(DL)ss both}
@keyframes cztrail{0%%{opacity:0}30%%{opacity:.55}92%%{opacity:.7}100%%{opacity:0}
}
.cz-krf{opacity:.38}
.cz-kr{transform-origin:50%% 0;animation:czkr %(D)ss cubic-bezier(.45,0,.8,.4) %(DL)ss both}
@keyframes czkr{from{transform:translateY(290%%)}to{transform:translateY(0)}
}
.cz-glow{position:absolute;left:%(gl).2f%%;top:%(gt).2f%%;width:78%%;height:46%%;background:radial-gradient(closest-side,rgba(240,43,66,.5),rgba(240,43,66,.14) 55%%,rgba(240,43,66,0));animation:czglow 2.4s ease-out %(T)ss backwards,czbreath 5s ease-in-out %(TB)ss infinite alternate;opacity:.55}
@keyframes czglow{0%%{transform:scale(.4);opacity:0}16%%{transform:scale(1.15);opacity:1}100%%{transform:scale(1);opacity:.55}
}
@keyframes czbreath{from{opacity:.55}to{opacity:.4}
}
.cz-ring{position:absolute;left:%(gx).2f%%;top:%(rt).2f%%;width:30%%;aspect-ratio:1 / .27;margin:-4%% 0 0 -15%%;border-radius:50%%;border:2px solid rgba(255,255,255,.8);box-shadow:0 0 26px rgba(240,43,66,.65),inset 0 0 26px rgba(240,43,66,.3);animation:czring 1.5s cubic-bezier(.1,.7,.2,1) %(T)ss both;pointer-events:none;z-index:3}
.cz-ring2{border-width:1px;border-color:rgba(240,43,66,.9);animation-delay:%(T2)ss;animation-duration:1.8s}
@keyframes czring{0%%{transform:scale(.12);opacity:0}8%%{opacity:1}100%%{transform:scale(3.3);opacity:0}
}
.cz-flash{position:absolute;inset:0;z-index:5;pointer-events:none;background:radial-gradient(ellipse 60%% 50%% at 50%% 75%%,rgba(255,255,255,.9),rgba(240,43,66,.4) 38%%,rgba(240,43,66,0) 72%%);opacity:0;animation:czflash .65s ease-out %(T)ss both}
@keyframes czflash{0%%{opacity:0}9%%{opacity:.85}100%%{opacity:0}
}
.cz-rp{position:absolute;left:0;bottom:6px;z-index:6;display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 12px;background:rgba(11,11,11,.5);color:#fff;border:1px solid rgba(255,255,255,.3);font-family:inherit;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:-.01em;cursor:pointer;transition:background .3s,color .3s,border-color .3s}
.cz-rp:hover{background:#fff;color:#000;border-color:#fff}
@media (max-width:900px){
.cz-sw{overflow:hidden}
.cz-stage{width:760px;margin-left:calc(50%% - 380px)}
}
@media (prefers-reduced-motion:reduce){
.cz-pos,.cz-board,.cz-candles,.cz-c1,.cz-c2,.cz-c3,.cz-kp,.cz-kd,.cz-ks,.cz-kr,.cz-ksh,.cz-trail,.cz-glow,.cz-ring,.cz-flash,.cz-shake,.cz-shake2,.cz-pr,.cz-rr,.cz-pc,.cz-sh{animation:none !important}
.cz-ring,.cz-flash,.cz-trail{display:none}
}
""" % dict(T=T, D=DROP, DL=T - DROP, TB=T + 2.4, T2=T + .14, ASP="".join('.cz-t-%s svg{aspect-ratio:100 / %s}' % (k, SPEC[k][0]) for k in SPEC), gx=kx / W * 100, gl=kx / W * 100 - 39, gt=ky / H * 100 - 23, rt=ky / H * 100)


def stage_html():
    pcs, css = pieces_html()
    stage = ('<div class="cz-sw"><div class="cz-stage cz-shake" role="img" aria-label="A chess king drops onto the board and every other piece topples at once, surrounded by candlestick charts">'
             '<div class="cz-glow"></div>%s%s%s<div class="cz-ring"></div><div class="cz-ring cz-ring2"></div></div>'
             '<button class="cz-rp" onClick="{{ replay }}" aria-label="Replay the animation"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M10 6a4 4 0 1 1-1.2-2.8M10 1.5V4H7.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>Replay</button></div>'
             % (board(), candles(), pcs))
    return stage, stage_css() + "\n" + css
