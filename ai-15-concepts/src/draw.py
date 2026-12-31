# 본문 데이터에서 인라인 SVG 다이어그램을 만드는 도형 생성기
import unicodedata
from html import escape

W = 960
_seq = [0]


def text_width(s, size):
    return sum(.92 if unicodedata.east_asian_width(c) in 'WF' else .57 for c in s) * size


def wrap(s, w, size):
    out = []
    for para in str(s).split('|'):
        cur = ''
        for word in para.split(' '):
            nxt = f'{cur} {word}'.strip()
            if text_width(nxt, size) <= w:
                cur = nxt
                continue
            if cur:
                out.append(cur)
            if text_width(word, size) > w:
                raise ValueError(f'단어가 폭 {w}을 넘음: {word!r}')
            cur = word
        out.append(cur)
    return [x for x in out if x]


def need(w, t, d='', ts=15, ds=13, pad=12):
    """제목과 설명이 들어갈 상자 높이."""
    n = len(wrap(t, w - 2 * pad, ts)) * (ts + 5)
    m = len(wrap(d, w - 2 * pad, ds)) * (ds + 5) if d else 0
    return n + m + (4 if m and n else 0) + 2 * pad


class Fig:
    def __init__(self, title, desc):
        _seq[0] += 1
        self.id, self.title, self.desc = f'fig{_seq[0]}', title, desc
        self.back, self.lines, self.front, self.labels = [], [], [], []
        self.rects = []

    def zone(self, x, y, w, h, t='', k=''):
        self.back.append(f'<rect class="z {k}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
        if t:
            self.back.append(f'<text class="zt" x="{x+14}" y="{y+22}">{escape(t)}</text>')

    def text(self, x, y, s, c='d', a='middle', size=13):
        self.front.append(f'<text class="{c}" x="{x:g}" y="{y:g}" text-anchor="{a}" font-size="{size}">{escape(s)}</text>')

    def para(self, x, y, w, s, c='d', a='start', size=13):
        for i, ln in enumerate(wrap(s, w, size)):
            self.text(x, y + i * (size + 5), ln, c, a, size)

    def box(self, x, y, w, h, t, d='', k='', a='middle', ts=15, ds=13, href=None, pad=12):
        req = need(w, t, d, ts, ds, pad=0) + 8
        if req > h:
            raise ValueError(f'상자 높이 부족 {h}<{req}: {t!r}')
        for (X, Y, WW, H, n) in self.rects:
            if x < X + WW and X < x + w and y < Y + H and Y < y + h:
                raise ValueError(f'상자 겹침: {t!r} / {n!r}')
        self.rects.append((x, y, w, h, t))
        tl = wrap(t, w - 2 * pad, ts) if t else []
        dl = wrap(d, w - 2 * pad, ds) if d else []
        total = len(tl) * (ts + 5) + (4 if tl and dl else 0) + len(dl) * (ds + 5)
        cy = y + (h - total) / 2
        tx = x + w / 2 if a == 'middle' else x + pad
        g = [f'<rect class="b {k}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6"/>']
        for ln in tl:
            cy += ts + 5
            g.append(f'<text class="t {k}" x="{tx:g}" y="{cy-5:g}" text-anchor="{a}" font-size="{ts}">{escape(ln)}</text>')
        cy += 4 if tl and dl else 0
        for ln in dl:
            cy += ds + 5
            g.append(f'<text class="d {k}" x="{tx:g}" y="{cy-4:g}" text-anchor="{a}" font-size="{ds}">{escape(ln)}</text>')
        s = ''.join(g)
        self.front.append(f'<a href="{href}">{s}</a>' if href else s)

    def arrow(self, pts, k='', label='', at=None, both=False, head=True):
        for (a, b), (c, d) in zip(pts, pts[1:]):
            if a != c and b != d:
                raise ValueError(f'사선 연결 금지: {pts}')
        p = f'M{pts[0][0]:g} {pts[0][1]:g}'
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1:i + 2]
            l0, l1 = abs(x1 - x0) + abs(y1 - y0), abs(x2 - x1) + abs(y2 - y1)
            r = min(8, l0 / 2, l1 / 2)
            sg = lambda v: (v > 0) - (v < 0)
            p += (f'L{x1-sg(x1-x0)*r:g} {y1-sg(y1-y0)*r:g}'
                  f'Q{x1:g} {y1:g} {x1+sg(x2-x1)*r:g} {y1+sg(y2-y1)*r:g}')
        p += f'L{pts[-1][0]:g} {pts[-1][1]:g}'
        m = ('-f' if 'f' in k.split() else '')
        e = f' marker-end="url(#ar{m})"' if head else ''
        s = f' marker-start="url(#ar{m})"' if both else ''
        self.lines.append(f'<path class="l {k}" d="{p}"{e}{s}/>')
        if label:
            x, y = at
            w = text_width(label, 13) + 12
            self.labels.append(f'<rect class="mask" x="{x-w/2:g}" y="{y-13:g}" width="{w:g}" height="19"/>'
                               f'<text class="d" x="{x:g}" y="{y+1:g}" text-anchor="middle" font-size="13">{escape(label)}</text>')

    def svg(self, h, w=W):
        for (x, y, ww, hh, n) in self.rects:
            if x < 0 or y < 0 or x + ww > w + .1 or y + hh > h + .1:
                raise ValueError(f'화면 밖 상자: {n!r}')
        i = self.id
        return (f'<svg viewBox="-2 -2 {w+4} {h+4:g}" role="img" aria-labelledby="{i}-title {i}-desc">'
                f'<title id="{i}-title">{escape(self.title)}</title><desc id="{i}-desc">{escape(self.desc)}</desc>'
                + ''.join(self.back + self.lines + self.labels + self.front) + '</svg>')


def figure(title, svg, note=''):
    n = f'<p class="note">{escape(note)}</p>' if note else ''
    return f'<figure><figcaption>{escape(title)}</figcaption><div class="scroll" tabindex="0" role="region" aria-label="{escape(title)}">{svg}</div>{n}</figure>'


def flow(title, nodes, per=4, note='', loop='', gap=36):
    """nodes=(제목, 설명, 종류). 행이 바뀌면 아래 행 첫 칸으로 꺾어 잇는다."""
    f = Fig(title, ' → '.join(n[0] for n in nodes))
    left = 30 if loop else 0
    w = (W - left - gap * (per - 1)) / per
    rows = [nodes[i:i + per] for i in range(0, len(nodes), per)]
    y, first = 0, None
    for r, row in enumerate(rows):
        h = max(need(w, n[0], n[1]) for n in row)
        h = max(h, 60)
        for i, n in enumerate(row):
            x = left + i * (w + gap)
            f.box(x, y, w, h, n[0], n[1], n[2] if len(n) > 2 else '')
            if i:
                f.arrow([(x - gap, y + h / 2), (x - 2, y + h / 2)])
        if r == 0:
            first = y + h / 2
        lx = left + (len(row) - 1) * (w + gap) + w / 2
        if r < len(rows) - 1:
            f.arrow([(lx, y + h), (lx, y + h + 20), (left + w / 2, y + h + 20), (left + w / 2, y + h + 38)])
            y += h + 40
        else:
            y += h
    if loop:
        f.arrow([(lx, y), (lx, y + 26), (6, y + 26), (6, first), (left - 2, first)], 'dash')
        tw = text_width(loop, 13)
        if lx - 40 < tw:
            raise ValueError(f'되돌림 이름이 김: {loop}')
        f.text((lx + 6) / 2, y + 45, loop)
        y += 50
    return figure(title, f.svg(y), note)


def versus(title, lt, rt, rows, note='', focus='r'):
    """축 하나를 가운데 두고 좌우를 맞대는 대비 도식."""
    f = Fig(title, f'{lt} 대 {rt}. ' + ', '.join(r[0] for r in rows))
    pw, ax, aw = 380, 400, 160
    f.box(0, 0, pw, 44, lt, '', 'f' if focus == 'l' else 'h')
    f.box(580, 0, pw, 44, rt, '', 'f' if focus == 'r' else 'h')
    y = 58
    for a, l, r in rows:
        h = max(need(pw, '', l), need(pw, '', r), need(aw, a, '', 14), 44)
        f.box(0, y, pw, h, '', l, 'ft' if focus == 'l' else '', ds=14)
        f.box(ax, y, aw, h, a, '', 'g', ts=14)
        f.box(580, y, pw, h, '', r, 'ft' if focus == 'r' else '', ds=14)
        f.arrow([(pw, y + h / 2), (ax, y + h / 2)], head=False)
        f.arrow([(560, y + h / 2), (580, y + h / 2)], head=False)
        y += h + 10
    return figure(title, f.svg(y - 10), note)


def tree(title, root, kids, note='', gap=16):
    f = Fig(title, f'{root[0]} 아래 ' + ', '.join(k[0] for k in kids))
    n = len(kids)
    w = (W - gap * (n - 1)) / n
    rw = 420
    rh = max(need(rw, *root[:2]), 52)
    f.box((W - rw) / 2, 0, rw, rh, root[0], root[1], root[2] if len(root) > 2 else 'h')
    h = max(need(w, k[0], k[1]) for k in kids)
    bus, top = rh + 22, rh + 44
    f.arrow([(W / 2, rh), (W / 2, bus)], head=False)
    f.arrow([(w / 2, bus), (W - w / 2, bus)], head=False)
    for i, k in enumerate(kids):
        x = i * (w + gap)
        f.arrow([(x + w / 2, bus), (x + w / 2, top - 2)])
        f.box(x, top, w, h, k[0], k[1], k[2] if len(k) > 2 else '')
    return figure(title, f.svg(top + h), note)


def stack(title, layers, note='', taper=0, tw=250, side=None):
    """layers=(이름, 설명, 종류). taper>0이면 위로 갈수록 좁아지는 피라미드."""
    f = Fig(title, ', '.join(l[0] for l in layers))
    y, n = 0, len(layers)
    x0 = 40 if side else 0
    for i, l in enumerate(layers):
        ins = (n - 1 - i) * taper
        w = W - x0 - 2 * ins
        k = l[2] if len(l) > 2 else ''
        dw = w - tw - 28
        h = max(need(dw, '', l[1], ds=14), need(tw, l[0], ''), 48)
        f.box(x0 + ins, y, w, h, '', '', k)
        tl = wrap(l[0], tw - 16, 15)
        for j, ln in enumerate(tl):
            f.text(x0 + ins + 16, y + h / 2 - len(tl) * 10 + j * 20 + 15, ln, f't {k}', 'start', 15)
        dl = wrap(l[1], dw, 14)
        for j, ln in enumerate(dl):
            f.text(x0 + ins + tw + 12, y + h / 2 - len(dl) * 9.5 + j * 19 + 14, ln, f'd {k}', 'start', 14)
        y += h + 8
    if side:
        f.arrow([(14, y - 10), (14, 24)])
        f.text(14, 14, side)
    return figure(title, f.svg(y - 8), note)


def seq(title, actors, msgs, note=''):
    f = Fig(title, ' / '.join(m[2] for m in msgs))
    n = len(actors)
    cw = W / n
    cx = [cw * (i + .5) for i in range(n)]
    for i, a in enumerate(actors):
        f.box(cx[i] - (cw - 30) / 2, 0, cw - 30, 54, a[0], a[1], a[2] if len(a) > 2 else 'h')
    y = 90
    for a, b, s, *k in msgs:
        k = k[0] if k else ''
        if a == b:
            bw = cw - 36
            h = need(bw, '', s)
            f.box(cx[a] - bw / 2, y - 14, bw, h, '', s, 'g')
            y += h + 18
            continue
        span = abs(cx[a] - cx[b])
        mid = (cx[a] + cx[b]) / 2
        ls = wrap(s, span - 24, 13)
        for j, ln in enumerate(ls):
            tw = text_width(ln, 13) + 8
            f.labels.append(f'<rect class="mask" x="{mid-tw/2:g}" y="{y+j*18-13:g}" width="{tw:g}" height="18"/>')
            f.text(mid, y + j * 18, ln)
        yy = y + (len(ls) - 1) * 18 + 10
        s1 = 1 if cx[b] > cx[a] else -1
        f.arrow([(cx[a] + s1, yy), (cx[b] - 3 * s1, yy)], k)
        y = yy + 32
    for x in cx:
        f.back.append(f'<path class="life" d="M{x:g} 54V{y-14:g}"/>')
    return figure(title, f.svg(y - 10), note)


def bars(title, items, note='', lw=270, top=None):
    """items=(이름, 값, 표시, 강조여부) 0에서 시작하는 가로 막대."""
    f = Fig(title, ', '.join(f'{i[0]} {i[2]}' for i in items))
    mx = top or max(i[1] for i in items)
    vw = max(text_width(i[2], 15) for i in items) + 16
    bw = W - lw - vw
    y = 0
    for it in items:
        ls = wrap(it[0], lw - 14, 14)
        h = max(34, len(ls) * 19 + 6)
        for j, ln in enumerate(ls):
            f.text(0, y + h / 2 - len(ls) * 9.5 + j * 19 + 14, ln, 'd s', 'start', 14)
        L = max(2, bw * it[1] / mx)
        k = 'bar f' if len(it) > 3 and it[3] else 'bar'
        f.front.append(f'<rect class="{k}" x="{lw}" y="{y+(h-24)/2:g}" width="{L:g}" height="24"/>')
        f.text(lw + L + 10, y + h / 2 + 5, it[2], 't', 'start', 15)
        y += h + 10
    f.back.append(f'<path class="axis" d="M{lw} 0V{y-10:g}"/>')
    return figure(title, f.svg(y - 10), note)


def fanin(title, srcs, hub, out, note='', kout='h'):
    """여러 입력이 한곳에 모여 결과로 이어지는 도식."""
    f = Fig(title, ', '.join(s[0] for s in srcs) + f' → {hub[0]} → {out[0]}')
    sw, hw, ow = 400, 220, 180
    hs = [max(need(sw, s[0], s[1]), 56) for s in srcs]
    H = sum(hs) + 12 * (len(srcs) - 1)
    hh = max(need(hw, *hub[:2]), 20 * (len(srcs) + 1))
    hy = (H - hh) / 2
    f.box(490, hy, hw, hh, hub[0], hub[1], 'f')
    n, y = len(srcs), 0
    for i, s in enumerate(srcs):
        f.box(0, y, sw, hs[i], s[0], s[1], s[2] if len(s) > 2 else '')
        sy, ty = y + hs[i] / 2, hy + hh * (i + 1) / (n + 1)
        off = 440 + (min(i, n - 1 - i)) * 12
        f.arrow([(sw, sy), (488, sy)] if abs(sy - ty) < 1 else [(sw, sy), (off, sy), (off, ty), (488, ty)])
        y += hs[i] + 12
    oh = max(need(ow, *out[:2]), 64)
    f.box(W - ow, (H - oh) / 2, ow, oh, out[0], out[1], kout)
    f.arrow([(710, H / 2), (W - ow - 2, H / 2)], 'f')
    return figure(title, f.svg(H), note)


def table(title, head, rows, note=''):
    th = ''.join(f'<th scope="col">{escape(h)}</th>' for h in head)
    tr = ''.join('<tr><th scope="row">' + escape(r[0]) + '</th>' + ''.join(
        f'<td data-l="{escape(h)}">{escape(c)}</td>' for h, c in zip(head[1:], r[1:])) + '</tr>' for r in rows)
    n = f'<p class="note">{escape(note)}</p>' if note else ''
    return f'<figure><figcaption>{escape(title)}</figcaption><table class="stack"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>{n}</figure>'
