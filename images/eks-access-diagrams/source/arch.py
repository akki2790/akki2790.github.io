"""Generate the aws-auth and access-entries architecture diagrams as SVG (1400x1000).

Same blueprint look as images/karpenter-diagrams. Usage:
    python3 arch.py [svg-output-dir]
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


# Both diagrams share one map of who runs what; only the path that grants access changes.
CP = '#123f86'      # control plane fill
DP = '#0f4a6e'      # worker node fill
DIM = '#6f8fc8'


def region(s, x0, y0, x1, y1, lbl, stroke, fill='none', dash=None, end=False):
    s.rect(x0, y0, x1 - x0, y1 - y0, fill, stroke, 1.8, dash)
    s.text(x1 - 14 if end else x0 + 14, y0 + 18, lbl, 13, stroke, 'end' if end else 'start', 700)


def card(s, x0, y0, x1, y1, title, sub='', fill='none', stroke=INK, ink=WHITE, subink=INK, dash=None):
    s.rect(x0, y0, x1 - x0, y1 - y0, fill, stroke, 1.8, dash)
    n = sub.count('\n') + 1 if sub else 0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s.text(cx, cy - n * 8.5, title, 15, ink, 'middle', 700)
    if sub:
        s.text(cx, cy + 12, sub, 12, subink, 'middle')


def base(title, new):
    s = S()
    s.text(20, 40, title, 28, WHITE, weight=700)
    # legend
    s.path('M1010 32 L1050 32', YELLOW); s.text(1060, 32, 'granting access (A, B)', 13, YELLOW)
    s.path('M1010 56 L1050 56'); s.text(1060, 56, 'using the cluster (1-5)', 13, INK)

    s.rect(235, 78, 1145, 902, 'none', YELLOW, 2)
    s.text(249, 94, 'AWS CLOUD', 13, YELLOW, weight=700)
    region(s, 255, 108, 1360, 270, 'AWS SERVICES · outside the cluster', YELLOW, dash='6 5')
    region(s, 255, 325, 1360, 962, 'EKS CLUSTER', WHITE, end=True)
    region(s, 275, 362, 965, 944, 'CONTROL PLANE · run by AWS in its own account', MUTED, CP, end=True)
    region(s, 985, 362, 1340, 944, 'WORKER NODES · in your VPC', '#8fe0c8', DP)

    # control plane
    s.rect(300, 402, 640, 238, BG, INK, 1.8)
    s.text(926, 420, 'KUBERNETES API SERVER', 13, WHITE, 'end', 700)
    s.rect(300, 730, 640, 194, BG, INK, 1.8)
    s.text(926, 906, 'etcd · cluster state', 13, WHITE, 'end', 700)
    card(s, 320, 440, 580, 560, 'Authenticate', 'EKS IAM authenticator:\nIAM ARN → Kubernetes user')
    card(s, 690, 775, 920, 880, 'RBAC', 'Roles, ClusterRoles\nand their bindings')

    # worker nodes
    s.rect(1005, 402, 315, 390, BG, '#8fe0c8', 1.8)
    s.text(1019, 420, 'EC2 node', 13, '#8fe0c8', weight=700)
    card(s, 1025, 440, 1300, 560, 'kubelet', 'signs in with the node IAM role,\nthrough the same steps 1-5', stroke='#8fe0c8')
    card(s, 1025, 590, 1155, 680, 'Pod', 'your app', stroke='#8fe0c8')
    card(s, 1170, 590, 1300, 680, 'Pod', 'your app', stroke='#8fe0c8')
    s.text(1162, 736, 'Pods calling AWS use Pod Identity\nor IRSA, not this path', 12, MUTED, 'middle')
    s.text(1162, 866, 'No access mapping for the node role\n= the node never joins', 12, INK, 'middle')
    return s


def requests(s):
    card(s, 20, 460, 190, 540, 'User or CI', 'kubectl + IAM role')
    s.text(105, 572, 'sends a token: a\npre-signed STS request', 12, INK, 'middle')
    s.path('M190 500 L314 500'); s.badge(212, 500, 1)
    # STS: up through the gap between the services and the cluster
    s.path('M560 440 L560 297 L1160 297 L1160 262'); s.badge(560, 385, 2)
    s.text(860, 297, 'verify the token, get the caller\'s IAM ARN', 13, INK, 'middle', halo=BG)
    card(s, 1040, 148, 1280, 256, 'AWS STS', 'confirms who signed\nthe token', stroke=YELLOW, ink=YELLOW)
    # hand over to authorization
    s.path('M580 500 L684 500'); s.badge(635, 500, 4)
    s.text(635, 535, 'username\n+ groups', 12, INK, 'middle')
    s.path('M805 560 L805 769'); s.badge(805, 610, 5)
    s.text(818, 685, 'check bindings', 13, INK, halo=CP)
    # kubelet joins through the same door
    s.path('M1025 520 L946 520', '#8fe0c8')


def aws_auth():
    s = base('AWS-AUTH: ACCESS LIVES INSIDE THE CLUSTER', False)
    card(s, 290, 148, 550, 256, 'EKS API', 'creates the cluster,\nplays no part in access', stroke=DIM, ink=MUTED, subink=MUTED)
    card(s, 670, 142, 930, 196, 'IAM', 'cannot guard aws-auth edits', stroke=DIM, ink=MUTED, subink=MUTED)
    card(s, 670, 206, 930, 260, 'CloudTrail', 'no record of aws-auth edits', stroke=DIM, ink=MUTED, subink=MUTED)
    card(s, 690, 440, 920, 560, 'Authorize', 'RBAC only')
    card(s, 320, 775, 580, 880, 'aws-auth ConfigMap', 'kube-system namespace\nmapRoles + mapUsers', YELLOW, YELLOW, BG, BG)
    requests(s)
    s.path('M560 560 L560 769'); s.badge(560, 610, 3)
    s.text(572, 685, 'find the ARN', 13, INK, halo=CP)
    # grant path: through the API server, into etcd
    card(s, 20, 640, 190, 720, 'Admin', 'kubectl edit', stroke=YELLOW, ink=YELLOW)
    s.path('M190 680 L245 680 L245 604 L294 604', YELLOW); s.badge(212, 680, 'A')
    s.path('M345 640 L345 769', YELLOW); s.badge(345, 668, 'B')
    s.text(357, 708, 'save the whole file', 13, YELLOW, halo=CP)
    s.text(320, 604, 'RBAC checks the edit', 12, YELLOW)
    s.text(105, 800, 'Needs working access\nto the cluster first.\n\nOne bad edit can lock\neveryone out.', 12, YELLOW, 'middle')
    s.render('aws-auth-architecture')


def access_entries():
    s = base('ACCESS ENTRIES: ACCESS LIVES IN THE EKS API', True)
    s.rect(290, 142, 260, 118, BG, YELLOW, 2)
    s.text(420, 158, 'EKS API', 15, YELLOW, 'middle', 700)
    card(s, 302, 174, 538, 250, 'Access entries', 'one per IAM principal,\nplus its access policies', YELLOW, YELLOW, BG, BG)
    card(s, 670, 142, 930, 196, 'IAM', 'may this caller grant access?', stroke=YELLOW, ink=YELLOW)
    card(s, 670, 206, 930, 260, 'CloudTrail', 'records every change', stroke=YELLOW, ink=YELLOW)
    s.path('M550 169 L664 169', YELLOW); s.badge(607, 169, 'B')
    s.path('M550 233 L664 233', YELLOW)
    card(s, 690, 440, 920, 560, 'Authorize', 'access policies or RBAC:\neither one can allow')
    card(s, 320, 775, 580, 880, 'aws-auth ConfigMap', 'fallback, only in\nAPI_AND_CONFIG_MAP mode', stroke=DIM, ink=MUTED, subink=MUTED, dash='6 5')
    requests(s)
    s.path('M345 440 L345 256'); s.badge(345, 385, 3)
    s.text(357, 297, 'find the access entry', 13, INK, halo=BG)
    s.path('M450 560 L450 769', DIM, dash='6 6')
    s.text(462, 685, 'if no entry matches', 13, MUTED, halo=CP)
    card(s, 20, 160, 190, 240, 'Admin', 'AWS CLI, Terraform', stroke=YELLOW, ink=YELLOW)
    s.path('M190 200 L284 200', YELLOW); s.badge(212, 200, 'A')
    s.text(105, 310, 'create-access-entry\nassociate-access-policy\n\nNever goes through\nthe Kubernetes API.', 12, YELLOW, 'middle')
    s.render('access-entries-architecture')


aws_auth()
access_entries()
print('ok')
