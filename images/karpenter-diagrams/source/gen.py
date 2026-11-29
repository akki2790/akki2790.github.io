"""Generate 5 style/layout options for the Karpenter scale-up diagram as SVG (1400x1000)."""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1400, 1000


class S:
    def __init__(s, t):
        s.t = t; s.p = []

    def add(s, x): s.p.append(x)

    def text(s, x, y, txt, size=None, fill=None, anchor='start', weight=None, italic=False, font=None, lh=None, halo=None):
        t = s.t; size = size or t['fs']; fill = fill or t['ink']
        lines = txt.split('\n'); lh = lh or size * 1.3
        y0 = y - (len(lines) - 1) * lh / 2
        a = f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-family="{font or t["font"]}"'
        if weight: a += f' font-weight="{weight}"'
        if italic: a += ' font-style="italic"'
        if halo: a += f' stroke="{halo}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"'
        for i, l in enumerate(lines):
            s.add(f'<text x="{x}" y="{y0 + i*lh:.1f}" dominant-baseline="central" {a}>{esc(l)}</text>')

    def rect(s, x, y, w, h, fill='none', stroke='none', sw=2, rx=0, dash=None, extra=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')

    def box(s, cx, cy, w, h, label, kind, sub=None):
        st = s.t[kind]
        s.rect(cx - w/2, cy - h/2, w, h, st['fill'], st['stroke'], st.get('sw', 2), s.t['rx'], extra=st.get('extra', ''))
        if sub:
            s.text(cx, cy - 11, label, st.get('fs', s.t['fs']), st['ink'], 'middle', st.get('weight', 600))
            s.text(cx, cy + 14, sub, s.t['fs'] - 3, st.get('sub', st['ink']), 'middle')
        else:
            s.text(cx, cy, label, st.get('fs', s.t['fs']), st['ink'], 'middle', st.get('weight', 600))

    def path(s, d, color=None, dash=None, arrow=True, sw=None, start=False):
        c = color or s.t['line']; mid = s.t['marker_ids'].setdefault(c, f'm{len(s.t["marker_ids"])}')
        a = f' marker-end="url(#{mid})"' if arrow else ''
        if start: a += f' marker-start="url(#{mid})"'
        dd = f' stroke-dasharray="{dash}"' if dash else ''
        s.add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw or s.t["lw"]}" stroke-linecap="round" stroke-linejoin="round"{dd}{a}/>')

    def badge(s, x, y, n):
        t = s.t['badge']
        if t.get('shape') == 'square':
            s.rect(x - 14, y - 14, 28, 28, t['fill'], t.get('stroke', 'none'), 2, 3)
        else:
            s.add(f'<circle cx="{x}" cy="{y}" r="15" fill="{t["fill"]}" stroke="{t.get("stroke","none")}" stroke-width="2"/>')
        s.text(x, y + 1, str(n), 15, t['ink'], 'middle', 700, font=t.get('font'))

    def render(s, name):
        t = s.t
        markers = ''.join(
            f'<marker id="{mid}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="12" markerHeight="12" '
            f'orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
            + (f'<path d="M1 1 L11 6 L1 11 Z" fill="{c}"/>' if t.get('solid_head') else
               f'<path d="M2 1.5 L10 6 L2 10.5" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
            + '</marker>' for c, mid in t['marker_ids'].items())
        body = '\n'.join(s.p)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 {-(W-H)//2} {W} {W}">'
               f'<defs>{markers}{t.get("defs","")}</defs>'
               f'<rect x="0" y="{-(W-H)//2}" width="{W}" height="{W}" fill="{t["page"]}"/>'
               f'<g {t.get("gattr","")}>{body}</g></svg>')
        open(os.path.join(OUT, name + '.svg'), 'w').write(svg)


# ---------------------------------------------------------------- layouts

def swimlanes(t, name, title):
    s = S(t)
    s.rect(0, 0, W, H, t['bg'])
    t.get('backdrop', lambda s: None)(s)
    s.text(40, 50, title, 30, t['title'], weight=700, font=t.get('tfont'))
    s.text(40, 84, 'Karpenter talks to two APIs, Kubernetes and EC2, with nothing in between', 17, t['muted'])
    lanes = [('Kubernetes\nAPI', 115, 360, 'lane1'), ('Karpenter', 365, 615, 'lane2'), ('AWS\nEC2 API', 620, 870, 'lane3')]
    for lbl, y0, y1, k in lanes:
        s.rect(30, y0, W - 60, y1 - y0, t[k], t['lane_stroke'], 1.5, t['rx'])
        s.text(110, (y0 + y1) / 2, lbl, 20, t['lane_ink'], 'middle', 700, font=t.get('tfont'))
    s.add(f'<line x1="190" y1="115" x2="190" y2="870" stroke="{t["lane_stroke"]}" stroke-width="1.5"/>')
    c = [None] + [268 + i * 170 for i in range(7)]
    K, P, A = 240, 490, 745
    bw, bh = 142, 78
    # K8s lane
    s.box(c[1], K, bw, bh, 'Pending\nPods', 'k8s')
    s.box(c[3], K, bw, bh, 'NodeClaim', 'k8s', 'created')
    s.box(c[4], K, bw, 54, 'Launched', 'chip')
    s.box(c[5], K, bw, bh, 'Node', 'k8s', 'Registered')
    s.box(c[6], K, bw, 54, 'Initialized', 'chip')
    s.box(c[7], K, bw, bh, 'Pods placed', 'k8s', 'by scheduler')
    # Karpenter lane
    steps = ['Watch &\nbatch 1–10 s', 'Pick types\nthat fit', 'Create\nNodeClaim', 'Call\nCreateFleet', 'Sync labels\n& taints', 'Mark\nInitialized']
    for i, lbl in enumerate(steps, 1):
        s.box(c[i], P, bw, 92, lbl, 'karp')
    s.text(c[2], P + 70, 'pod needs ∩ NodePool', 14, t['muted'], 'middle')
    for i in range(1, 6):
        s.path(f'M{c[i]+bw/2+2} {P} L{c[i+1]-bw/2-4} {P}', t['flow'])
    # AWS lane
    s.box(c[4], A, bw, bh, 'EC2 Fleet API', 'aws', 'many types × AZs')
    s.box(c[5], A, bw, bh, 'EC2 Instance', 'aws', 'launched by Fleet')
    # vertical links
    s.path(f'M{c[1]} {K+bh/2+2} L{c[1]} {P-48}', label_color(t))
    s.path(f'M{c[3]} {P-48} L{c[3]} {K+bh/2+4}', label_color(t))
    s.path(f'M{c[4]} {P-48} L{c[4]} {K+29}', label_color(t))
    s.path(f'M{c[5]} {P-48} L{c[5]} {K+bh/2+4}', label_color(t))
    s.path(f'M{c[6]} {P-48} L{c[6]} {K+29}', label_color(t))
    s.path(f'M{c[6]+bw/2+2} {K} L{c[7]-bw/2-4} {K}', label_color(t))
    # the direct EC2 call
    s.path(f'M{c[4]-18} {P+48} L{c[4]-18} {A-bh/2-4}', t['accent'], sw=t['lw'] + 1)
    s.path(f'M{c[4]+18} {A-bh/2-2} L{c[4]+18} {P+50}', t['accent'], dash='6 6', sw=t['lw'] + 1)
    s.text(c[4] - 28, 572, 'request', 14, t['accent'], 'end', 600)
    s.text(c[4] + 28, 572, 'reply:\ninstance ID', 14, t['accent'], 'start', 600)
    s.path(f'M{c[4]+bw/2+2} {A} L{c[5]-bw/2-4} {A}', label_color(t))
    # kubelet registers Node
    x = c[5] + bw/2 + 14
    s.path(f'M{c[5]+bw/2+2} {A+18} L{x-6} {A+18} Q{x} {A+18} {x} {A+12} L{x} {K+6} Q{x} {K} {x-6} {K} L{c[5]+bw/2+4} {K}', t['flow'], dash='2 7')
    s.text(x + 10, A + 40, 'kubelet registers\nthe Node', 14, t['muted'])
    # badges
    for i in range(1, 7):
        s.badge(c[i] - bw/2 + 4, P - 46, i)
    s.badge(c[7] - bw/2 + 4, K - bh/2 - 2, 7)
    s.text(40, 925, 'Solid arrows: Karpenter calling an API.   Dashed: the reply to CreateFleet, and the kubelet joining the cluster.', 15, t['muted'])
    s.text(40, 955, 'NodeClaim status moves Launched → Registered → Initialized as steps 4–6 complete.', 15, t['muted'])
    s.render(name)


def label_color(t):
    return t['line']


def sequence(t, name, title):
    s = S(t)
    s.rect(0, 0, W, H, t['bg'])
    t.get('backdrop', lambda s: None)(s)
    s.text(40, 48, title, 30, t['title'], weight=700, font=t.get('tfont'))
    cols = [('kube-scheduler', 150, 'k8s'), ('Kubernetes API', 420, 'k8s'), ('Karpenter', 710, 'karp'),
            ('EC2 Fleet API', 1000, 'aws'), ('EC2 Instance', 1260, 'aws')]
    X = {n: x for n, x, _ in cols}
    for n, x, k in cols:
        s.box(x, 120, 200 if n != 'kube-scheduler' else 180, 58, n, k)
        s.add(f'<line x1="{x}" y1="150" x2="{x}" y2="960" stroke="{t["lifeline"]}" stroke-width="1.5" stroke-dasharray="4 6"/>')
    # highlight band for the direct EC2 call
    s.rect(560, 368, 600, 146, t['band'], t['band_stroke'], 1.5, t['rx'], dash='5 5')
    s.text(1148, 496, 'one direct, synchronous call: no Auto Scaling Group in between', 14, t['accent'], 'end', 600, halo=t['band_halo'])

    def msg(y, a, b, lbl, n=None, dash=None, color=None, above=True):
        xa, xb = X[a], X[b]
        d = 1 if xb > xa else -1
        s.path(f'M{xa + d*4} {y} L{xb - d*6} {y}', color or t['line'], dash=dash)
        mx = (xa + xb) / 2
        off = 16 + (lbl.count('\n')) * 10
        s.text(mx, y - off, lbl, 15, t['ink'], 'middle', halo=t['bg'])
        if n:
            s.badge(xa - d * 26, y, n)

    msg(205, 'Karpenter', 'Kubernetes API', 'watch pending pods, batch 1–10 s', 1)
    # self loop
    x = X['Karpenter']
    s.path(f'M{x+4} 255 L{x+60} 255 L{x+60} 295 L{x+8} 295', t['line'])
    s.badge(x + 84, 275, 2)
    s.text(x + 108, 275, 'pod needs ∩ NodePool → instance types that fit', 15, t['ink'])
    msg(345, 'Karpenter', 'Kubernetes API', 'create NodeClaim', 3)
    msg(405, 'Karpenter', 'EC2 Fleet API', 'CreateFleet (many types × AZs)', 4, color=t['accent'])
    msg(460, 'EC2 Fleet API', 'Karpenter', 'instance ID, in the same reply', dash='7 6', color=t['accent'])
    msg(545, 'EC2 Fleet API', 'EC2 Instance', 'launch')
    msg(600, 'Karpenter', 'Kubernetes API', 'NodeClaim → Launched')
    msg(675, 'EC2 Instance', 'Kubernetes API', 'kubelet registers the Node', 5)
    msg(760, 'Karpenter', 'Kubernetes API', 'copy labels & taints, remove\n“unregistered” taint;\nNodeClaim → Registered')
    msg(845, 'Karpenter', 'Kubernetes API', 'Node Ready:\nNodeClaim → Initialized', 6)
    msg(920, 'kube-scheduler', 'Kubernetes API', 'bind the pending pods to the Node', 7)
    s.render(name)


def hub(t, name, title):
    s = S(t)
    s.rect(0, 0, W, H, t['bg'])
    s.text(W / 2, 48, title, 32, t['title'], 'middle', 700, font=t.get('tfont'))
    s.rect(40, 100, 400, 860, t['lane1'], t['lane_stroke'], 2.5, t['rx'])
    s.rect(960, 100, 400, 860, t['lane3'], t['lane_stroke'], 2.5, t['rx'])
    s.text(240, 140, 'Kubernetes API', 24, t['lane_ink'], 'middle', 700, font=t.get('tfont'))
    s.text(1160, 140, 'AWS EC2 API', 24, t['lane_ink'], 'middle', 700, font=t.get('tfont'))
    cx, cy, r = 700, 500, 115
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["karp"]["fill"]}" stroke="{t["karp"]["stroke"]}" stroke-width="3"/>')
    s.badge(cx, cy - 78, 2)
    s.text(cx, cy - 30, 'Karpenter', 30, t['karp']['ink'], 'middle', 700, font=t.get('tfont'))
    s.text(cx, cy + 28, 'pod needs ∩ NodePool\n→ instance types\nthat fit', 15, t['karp']['ink'], 'middle')
    s.box(240, 240, 300, 80, 'Pending Pods', 'k8s')
    s.box(240, 500, 300, 110, 'NodeClaim', 'k8s', 'Launched → Registered → Initialized')
    s.box(240, 760, 300, 80, 'Node', 'k8s')
    s.box(1160, 425, 300, 90, 'EC2 Fleet API', 'aws', 'many types × AZs')
    s.box(1160, 720, 300, 80, 'EC2 Instance', 'aws')
    # 1 watch
    s.path('M622 414 L394 252', t['line'])
    s.badge(508, 333, 1); s.text(455, 405, 'watch,\nbatch 1–10 s', 15, t['ink'])
    # 3 create / status
    s.path(f'M{cx-r-2} {cy} L394 {cy}', t['line'])
    s.badge(512, cy, 3); s.text(512, cy - 44, 'create, then\nupdate status', 15, t['ink'], 'middle')
    s.text(512, cy + 34, 'steps 4 · 5 · 6', 14, t['muted'], 'middle')
    # 5 node metadata
    s.path('M622 586 L394 748', t['line'])
    s.badge(508, 667, 5); s.text(455, 600, 'copy labels\n& taints', 15, t['ink'])
    # 4 CreateFleet
    s.path('M808 462 L1006 412', t['accent'], sw=t['lw'] + 1.5)
    s.path('M1006 446 L813 494', t['accent'], dash='6 6', sw=t['lw'] + 1.5)
    s.badge(836, 398, 4); s.text(858, 390, 'CreateFleet', 17, t['accent'], 'start', 700)
    s.text(890, 532, 'instance ID,\nsame reply', 15, t['accent'], 'middle')
    s.path('M1160 472 L1160 678', t['line'])
    s.text(1176, 575, 'launches', 15, t['muted'])
    # 5 kubelet
    s.path('M1160 762 L1160 905 Q1160 915 1150 915 L250 915 Q240 915 240 905 L240 802', t['line'], dash='3 8')
    s.badge(560, 915, 5); s.text(584, 890, 'kubelet registers the Node', 15, t['ink'])
    # 7 scheduler
    s.path('M80 262 Q50 500 80 740', t['line'], dash='3 8')
    s.badge(66, 500, 7); s.text(100, 600, 'scheduler places\nthe pods on it', 14, t['muted'])
    s.render(name)


# ---------------------------------------------------------------- themes

def base(**kw):
    t = dict(rx=8, fs=17, lw=2.2, marker_ids={}, solid_head=False)
    t.update(kw); return t

light = base(
    font='Avenir Next, Helvetica Neue, sans-serif', tfont='Avenir Next, Helvetica Neue, sans-serif',
    page='#ffffff', bg='#f8fafc', title='#0f172a', ink='#1e293b', muted='#64748b',
    lane1='#ffffff', lane2='#f0fdfa', lane3='#ffffff', lane_stroke='#cbd5e1', lane_ink='#334155',
    line='#64748b', flow='#0f766e', accent='#0f766e',
    k8s=dict(fill='#ffffff', stroke='#334155', ink='#0f172a', sub='#64748b'),
    chip=dict(fill='#e2e8f0', stroke='none', ink='#334155', fs=15),
    karp=dict(fill='#0f766e', stroke='#0f766e', ink='#ffffff', fs=16),
    aws=dict(fill='#1e293b', stroke='#1e293b', ink='#ffffff', sub='#cbd5e1'),
    badge=dict(fill='#0f172a', ink='#ffffff'))

neon_defs = ('<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/>'
             '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
neon = base(
    font='Menlo, Monaco, monospace', tfont='Menlo, Monaco, monospace', fs=15, rx=2, defs=neon_defs,
    page='#05070d', bg='#05070d', title='#e6fbff', ink='#cfefff', muted='#6b8aa3',
    lane1='#07131f', lane2='#061a22', lane3='#140d06', lane_stroke='#12384d', lane_ink='#7fdcff',
    line='#3fb6e0', flow='#00e5ff', accent='#ff9f1c', solid_head=True,
    k8s=dict(fill='#05070d', stroke='#3fb6e0', ink='#cfefff', sub='#6b8aa3', fs=15, extra='filter="url(#glow)"'),
    chip=dict(fill='#0b2a3a', stroke='#3fb6e0', ink='#7fdcff', fs=14, sw=1),
    karp=dict(fill='#002b33', stroke='#00e5ff', ink='#e6fbff', fs=14, extra='filter="url(#glow)"'),
    aws=dict(fill='#1d1204', stroke='#ff9f1c', ink='#ffd9a8', sub='#b88a52', fs=15, extra='filter="url(#glow)"'),
    badge=dict(fill='#05070d', stroke='#00e5ff', ink='#00e5ff', shape='square', font='Menlo, monospace'))

editorial = base(
    font='Helvetica Neue, Helvetica, Arial, sans-serif', tfont='Georgia, serif', rx=0,
    page='#ffffff', bg='#ffffff', title='#111111', ink='#222222', muted='#666666', lifeline='#9a9a9a',
    line='#222222', accent='#d7263d', band='#fff1f2', band_stroke='#d7263d', band_halo='#fff1f2', solid_head=True,
    k8s=dict(fill='#ffffff', stroke='#111111', ink='#111111', fs=16),
    karp=dict(fill='#111111', stroke='#111111', ink='#ffffff', fs=16),
    aws=dict(fill='#ffffff', stroke='#d7263d', ink='#d7263d', fs=16, sw=2.5),
    badge=dict(fill='#d7263d', ink='#ffffff'))

bp_grid = ('<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
           '<path d="M40 0 L0 0 0 40" fill="none" stroke="#ffffff" stroke-opacity=".08" stroke-width="1"/></pattern>')
blueprint = base(
    font='Menlo, Monaco, monospace', tfont='Menlo, Monaco, monospace', fs=14, rx=0, defs=bp_grid,
    backdrop=lambda s: s.rect(0, 0, W, H, 'url(#grid)'),
    page='#0b3a82', bg='#0b3a82', title='#ffffff', ink='#e8f0ff', muted='#9db8e8', lifeline='#9db8e8',
    line='#e8f0ff', accent='#ffd60a', band='#1a4a8a', band_stroke='#ffd60a', band_halo='#1a4a8a',
    k8s=dict(fill='none', stroke='#e8f0ff', ink='#ffffff', fs=15, sw=1.5),
    karp=dict(fill='#ffffff', stroke='#ffffff', ink='#0b3a82', fs=15, weight=700),
    aws=dict(fill='none', stroke='#ffd60a', ink='#ffd60a', fs=15, sw=2),
    badge=dict(fill='#ffd60a', ink='#0b3a82', shape='square', font='Menlo, monospace'))

sketch_defs = ('<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="4"/>'
               '<feDisplacementMap in="SourceGraphic" scale="3.5"/></filter>')
sketch = base(
    font='Chalkboard SE, Comic Sans MS, sans-serif', tfont='Chalkboard SE, Comic Sans MS, sans-serif', rx=14,
    defs=sketch_defs, gattr='filter="url(#rough)"',
    page='#fbf6ea', bg='#fbf6ea', title='#2b2b2b', ink='#2b2b2b', muted='#6d6256',
    lane1='#e6f2ec', lane3='#f3e6f3', lane_stroke='#2b2b2b', lane_ink='#2b2b2b',
    line='#2b2b2b', accent='#c0392b',
    k8s=dict(fill='#ffffff', stroke='#2b2b2b', ink='#2b2b2b', sub='#6d6256', sw=2.5),
    karp=dict(fill='#ffe66d', stroke='#2b2b2b', ink='#2b2b2b'),
    aws=dict(fill='#ffffff', stroke='#2b2b2b', ink='#2b2b2b', sub='#6d6256', sw=2.5),
    badge=dict(fill='#2b2b2b', ink='#fbf6ea'))

swimlanes(light, 'option-1-swimlanes-clean', 'How Karpenter adds a node')
swimlanes(neon, 'option-2-swimlanes-neon', 'HOW KARPENTER ADDS A NODE')
sequence(editorial, 'option-3-sequence-editorial', 'How Karpenter adds a node')
sequence(blueprint, 'option-4-sequence-blueprint', 'HOW KARPENTER ADDS A NODE')
hub(sketch, 'option-5-hub-sketch', 'How Karpenter adds a node')
print('ok')


def sequence_ca(t, name, title):
    """Cluster Autoscaler + ASG scale-up, same look as sequence()."""
    s = S(t)
    s.rect(0, 0, W, H, t['bg'])
    t.get('backdrop', lambda s: None)(s)
    s.text(40, 48, title, 30, t['title'], weight=700, font=t.get('tfont'))
    cols = [('kube-scheduler', 150, 'k8s'), ('Kubernetes API', 420, 'k8s'), ('Cluster Autoscaler', 710, 'karp'),
            ('Auto Scaling Group', 1000, 'aws'), ('EC2 Instance', 1260, 'aws')]
    X = {n: x for n, x, _ in cols}
    for n, x, k in cols:
        s.box(x, 120, 200 if n != 'kube-scheduler' else 180, 58, n, k)
        s.add(f'<line x1="{x}" y1="150" x2="{x}" y2="960" stroke="{t["lifeline"]}" stroke-width="1.5" stroke-dasharray="4 6"/>')
    s.rect(560, 368, 760, 270, t['band'], t['band_stroke'], 1.5, t['rx'], dash='5 5')
    s.text(1308, 622, 'two separate control loops: the call only changes a number', 14, t['accent'], 'end', 600, halo=t['band_halo'])

    def msg(y, a, b, lbl, n=None, dash=None, color=None, halo=None):
        xa, xb = X[a], X[b]
        d = 1 if xb > xa else -1
        s.path(f'M{xa + d*4} {y} L{xb - d*6} {y}', color or t['line'], dash=dash)
        off = 16 + lbl.count('\n') * 10
        s.text((xa + xb) / 2, y - off, lbl, 15, t['ink'], 'middle', halo=halo or t['bg'])
        if n:
            s.badge(xa - d * 26, y, n)

    def loop(x, y, n, lbl, halo=None):
        s.path(f'M{x+4} {y-20} L{x+60} {y-20} L{x+60} {y+20} L{x+8} {y+20}', t['line'])
        s.badge(x + 84, y, n)
        s.text(x + 108, y, lbl, 15, t['ink'], halo=halo or t['bg'])

    msg(205, 'Cluster Autoscaler', 'Kubernetes API', 'list unschedulable pods, every 10 s', 1)
    loop(X['Cluster Autoscaler'], 285, 2, 'simulate a template node per group;\nexpander picks one group')
    hb = t['band_halo']
    msg(410, 'Cluster Autoscaler', 'Auto Scaling Group', 'SetDesiredCapacity (+1)', 3, color=t['accent'], halo=hb)
    msg(465, 'Auto Scaling Group', 'Cluster Autoscaler', 'accepted: no instance yet', dash='7 6', color=t['accent'], halo=hb)
    loop(X['Auto Scaling Group'], 530, 4, 'own scaling loop:\npicks type & AZ', halo=hb)
    msg(595, 'Auto Scaling Group', 'EC2 Instance', 'launch', halo=hb)
    msg(690, 'EC2 Instance', 'Kubernetes API', 'kubelet registers the Node', 5)
    msg(760, 'Cluster Autoscaler', 'Auto Scaling Group', 'poll the group:\ndesired vs. running', 6)
    msg(845, 'Cluster Autoscaler', 'Kubernetes API', 'sees the Node on a later loop;\nno Node in 15 min → back off group')
    msg(920, 'kube-scheduler', 'Kubernetes API', 'bind the pending pods to the Node', 7)
    s.render(name)


sequence_ca(dict(blueprint, marker_ids={}), 'ca-sequence-blueprint', 'HOW CLUSTER AUTOSCALER ADDS A NODE')
print('ca ok')
