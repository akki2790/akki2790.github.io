"""Generate the aws-auth and access-entries sequence diagrams as SVG (1400x1000).

Same blueprint look as images/karpenter-diagrams. Usage:
    python3 gen.py [svg-output-dir]
The SVG is padded to a 1400x1400 square (Quick Look renders square thumbnails).
Render and crop each one to 2800x2000 on macOS:
    qlmanage -t -s 2800 -o OUT file.svg
    sips --cropToHeightWidth 2000 2800 OUT/file.svg.png --out file.png
"""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
W, H = 1400, 1000

FONT = 'Menlo, Monaco, monospace'
BG, INK, MUTED, LIFE = '#0b3a82', '#e8f0ff', '#9db8e8', '#9db8e8'
WHITE, YELLOW = '#ffffff', '#ffd60a'
BAND, BAND_HALO = '#1a4a8a', '#1a4a8a'

STYLES = {
    'outline': dict(fill='none', stroke=INK, ink=WHITE, sub=MUTED, sw=1.5),
    'store_k8s': dict(fill=WHITE, stroke=WHITE, ink=BG, sub=BG, sw=1.5),
    'aws': dict(fill='none', stroke=YELLOW, ink=YELLOW, sub=YELLOW, sw=2),
    'store_aws': dict(fill=YELLOW, stroke=YELLOW, ink=BG, sub=BG, sw=2),
}


class S:
    def __init__(s):
        s.p = []; s.markers = {}

    def add(s, x): s.p.append(x)

    def text(s, x, y, txt, size=15, fill=INK, anchor='start', weight=None, halo=None, lh=None):
        lines = txt.split('\n'); lh = lh or size * 1.35
        y0 = y - (len(lines) - 1) * lh / 2
        a = f'font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-family="{FONT}"'
        if weight: a += f' font-weight="{weight}"'
        # Halo: a solid box behind each line, so lifelines and grid never show through the label.
        # Menlo glyphs are 0.602 em wide.
        for i, l in enumerate(lines):
            yy = y0 + i*lh
            if halo:
                w = len(l) * 0.602 * size
                x0 = x - (w if anchor == 'end' else w / 2 if anchor == 'middle' else 0)
                s.add(f'<rect x="{x0 - 5:.1f}" y="{yy - size*0.7:.1f}" width="{w + 10:.1f}" '
                      f'height="{size*1.4:.1f}" fill="{halo}"/>')
            s.add(f'<text x="{x}" y="{yy:.1f}" dominant-baseline="central" {a}>{esc(l)}</text>')

    def rect(s, x, y, w, h, fill='none', stroke='none', sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def box(s, cx, cy, w, h, label, kind, sub=None):
        st = STYLES[kind]
        s.rect(cx - w/2, cy - h/2, w, h, st['fill'], st['stroke'], st['sw'])
        if sub:
            s.text(cx, cy - 11, label, 15, st['ink'], 'middle', 700)
            s.text(cx, cy + 13, sub, 13, st['sub'], 'middle')
        else:
            s.text(cx, cy, label, 15, st['ink'], 'middle', 700)

    def path(s, d, color=INK, dash=None, sw=2.2):
        mid = s.markers.setdefault(color, f'm{len(s.markers)}')
        dd = f' stroke-dasharray="{dash}"' if dash else ''
        s.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
              f'stroke-linejoin="round"{dd} marker-end="url(#{mid})"/>')

    def badge(s, x, y, n):
        s.rect(x - 14, y - 14, 28, 28, YELLOW, 'none')
        s.text(x, y + 1, str(n), 15, BG, 'middle', 700)

    def render(s, name):
        markers = ''.join(
            f'<marker id="{mid}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="12" markerHeight="12" '
            f'orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
            f'<path d="M2 1.5 L10 6 L2 10.5" fill="none" stroke="{c}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round"/></marker>' for c, mid in s.markers.items())
        grid = ('<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
                '<path d="M40 0 L0 0 0 40" fill="none" stroke="#ffffff" stroke-opacity=".08" stroke-width="1"/></pattern>')
        pad = (W - H) // 2
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 {-pad} {W} {W}">'
               f'<defs>{markers}{grid}</defs>'
               f'<rect y="{-pad}" width="{W}" height="{W}" fill="{BG}"/>'
               f'<rect width="{W}" height="{H}" fill="url(#grid)"/>'
               + '\n'.join(s.p) + '</svg>')
        with open(os.path.join(OUT, name + '.svg'), 'w') as f:
            f.write(svg)


# Four lifelines shared by both diagrams; only column 3 (the mapping store) changes.
X1, X2, X3, X4 = 150, 470, 850, 1230
COL_W = 240


def frame(title, store_label, store_sub, store_kind):
    s = S()
    s.text(40, 48, title, 30, WHITE, weight=700)
    cols = [(X1, 'IAM principal', 'kubectl / aws CLI', 'outline'),
            (X2, 'Kubernetes API', 'EKS control plane', 'outline'),
            (X3, store_label, store_sub, store_kind),
            (X4, 'AWS STS', 'AWS API', 'aws')]
    for x, lbl, sub, kind in cols:
        s.add(f'<line x1="{x}" y1="150" x2="{x}" y2="975" stroke="{LIFE}" stroke-width="1.5" stroke-dasharray="4 6"/>')
        s.box(x, 118, COL_W if x != X1 else 210, 62, lbl, kind, sub)
    return s


def msg(s, y, xa, xb, lbl, n=None, dash=None, color=INK, halo=BG):
    d = 1 if xb > xa else -1
    s.path(f'M{xa + d*4} {y} L{xb - d*6} {y}', color, dash=dash)
    off = 16 + lbl.count('\n') * 10
    s.text((xa + xb) / 2, y - off, lbl, 15, INK, 'middle', halo=halo)
    if n:
        s.badge(xa - d * 26, y, n)


def loop(s, x, y, n, lbl, halo=BG, color=INK):
    s.path(f'M{x+4} {y-18} L{x+56} {y-18} L{x+56} {y+18} L{x+8} {y+18}', color)
    if n:
        s.badge(x + 80, y, n)
    s.text(x + (104 if n else 72), y, lbl, 15, INK, halo=halo)


def phase(s, y, lbl):
    s.text(78, y, lbl, 13, MUTED, 'start', 700, halo=BG)


def request_path(s, start, store_reply):
    """Steps shared by both diagrams: get a token, send it, have STS confirm who signed it."""
    n = start
    loop(s, X1, 495, n, 'aws eks get-token:\npre-signed STS\nGetCallerIdentity')
    msg(s, 560, X1, X2, 'kubectl request + token', n + 1)
    msg(s, 625, X2, X4, 'verify the token (GetCallerIdentity)', n + 2)
    msg(s, 680, X4, X2, 'arn:aws:iam::…:role/team-payments', dash='7 6')
    return n + 3


def aws_auth():
    s = frame('HOW THE AWS-AUTH CONFIGMAP GRANTS ACCESS', 'aws-auth ConfigMap', 'in kube-system', 'store_k8s')
    # grant phase: highlighted, because this is what changes
    s.rect(60, 162, 1310, 242, BAND, YELLOW, 1.5, dash='5 5')
    s.text(78, 184, 'GRANT ACCESS · an admin edits one shared file', 13, YELLOW, weight=700, halo=BAND_HALO)
    msg(s, 252, X1, X2, 'kubectl edit configmap\naws-auth -n kube-system', 1, halo=BAND_HALO)
    loop(s, X2, 304, None, 'RBAC: can this user edit\nConfigMaps in kube-system?', halo=BAND_HALO)
    msg(s, 356, X2, X3, 'save the whole YAML file', 2, halo=BAND_HALO)
    s.text(1352, 384, 'guarded by Kubernetes RBAC, not IAM · no CloudTrail record · one typo can lock everyone out',
           13, YELLOW, 'end', 700, halo=BAND_HALO)
    phase(s, 432, 'EVERY REQUEST · how kubectl gets in')
    n = request_path(s, 3, None)
    msg(s, 760, X2, X3, 'find the ARN in mapRoles / mapUsers', n)
    msg(s, 835, X3, X2, 'username + groups\n(no match → Unauthorized)', dash='7 6')
    loop(s, X2, 915, n + 1, 'RBAC: what do the bindings for\nthose groups allow? → allow or deny')
    s.render('aws-auth-sequence')


def access_entries():
    s = frame('HOW EKS ACCESS ENTRIES GRANT ACCESS', 'EKS API', 'access entries', 'store_aws')
    s.rect(60, 162, 1310, 242, BAND, YELLOW, 1.5, dash='5 5')
    s.text(78, 184, 'GRANT ACCESS · an admin calls the AWS API', 13, YELLOW, weight=700, halo=BAND_HALO)
    msg(s, 252, X1, X3, 'aws eks create-access-entry\n+ associate-access-policy', 1, halo=BAND_HALO)
    loop(s, X3, 318, None, 'IAM: may this caller grant\nthat policy? CloudTrail\nrecords the call', halo=BAND_HALO)
    s.text(X2 + 14, 292, 'never touches\nthe cluster', 13, MUTED, halo=BAND_HALO)
    s.text(1352, 384, 'one AWS resource per principal · validated by the API · fixable with AWS credentials',
           13, YELLOW, 'end', 700, halo=BAND_HALO)
    phase(s, 432, 'EVERY REQUEST · how kubectl gets in')
    n = request_path(s, 2, None)
    msg(s, 760, X2, X3, 'find the access entry for the ARN', n)
    msg(s, 845, X3, X2, 'username, groups, access policies\nno entry: aws-auth (API_AND_CONFIG_MAP)\nor Unauthorized (API mode)', dash='7 6')
    loop(s, X2, 915, n + 1, 'access policies (EKS authorizer)\n+ group bindings (RBAC): either allows')
    s.render('access-entries-sequence')


aws_auth()
access_entries()
print('ok')
