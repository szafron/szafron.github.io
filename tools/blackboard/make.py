#!/usr/bin/env python3
"""Draws the chalkboard pictures shown for talks given at a blackboard.

    python3 tools/blackboard/make.py

writes one SVG per talk into tools/blackboard/. The pictures on the site
(assets/img/talks/blackboard-*.webp) are these SVGs rendered in a browser at
960 x 600 with the site's fonts.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from build import curly, wavy  # noqa: E402

CHALK, AMBER, BLUE = "#f4f1e6", "#f3c15c", "#9cc0ff"


def frame(inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 600" width="960" height="600">
<defs>
  <filter id="chalk" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="1" seed="9" result="g"/>
    <feColorMatrix in="g" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -1.25 0 0 0 1.32" result="m"/>
    <feComposite in="d" in2="m" operator="in"/>
  </filter>
  <filter id="dust" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.004 0.016" numOctaves="3" seed="12"/>
    <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0.3 0 0 0 -0.09"/>
  </filter>
  <radialGradient id="light" cx="42%" cy="38%" r="75%">
    <stop offset="0" stop-color="#2c403a"/><stop offset="1" stop-color="#17231f"/>
  </radialGradient>
  <style>
    .c {{ fill: none; stroke: {CHALK}; stroke-width: 3.4; stroke-linecap: round; stroke-linejoin: round; }}
    .a {{ stroke: {AMBER}; }} .b {{ stroke: {BLUE}; }} .thin {{ stroke-width: 2.4; }}
    text {{ font-family: "STIX Two Text", "STIX Two", "Times New Roman", serif; font-style: italic; fill: {CHALK}; }}
    .ta {{ fill: {AMBER}; }} .tb {{ fill: {BLUE}; }} .up {{ font-style: normal; }}
  </style>
</defs>
<rect width="960" height="600" fill="url(#light)"/>
<rect width="960" height="600" filter="url(#dust)"/>
<g filter="url(#chalk)">{inner}</g>
</svg>
'''


def line(x1, y1, x2, y2, cls="c"):
    return f'<path class="{cls}" d="M{x1},{y1} L{x2},{y2}"/>'


def restyle(path, cls):
    """build.py's helpers carry the page's class names; swap in chalk ones."""
    return path.replace('class="d-ink"', f'class="{cls}"')


def jet(x, y, angle, length, n=5, spread=0.11, cls="c a"):
    out = ""
    for i in range(n):
        a = angle + (i - (n - 1) / 2) * spread / (n - 1) * 2
        l = length * (0.82 + 0.18 * math.cos(i * 2.1))
        out += line(x, y, round(x + l * math.cos(a), 1), round(y - l * math.sin(a), 1), cls)
    return out


def text(x, y, s, size=40, cls="", anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" class="{cls}">{s}</text>'


def blob(cx, cy, rx, ry):
    hatch = "".join(line(cx - rx + 8 + i * 13, cy + ry * 0.75, cx - rx + 8 + i * 13 + ry * 0.9, cy - ry * 0.75, "c thin")
                    for i in range(-2, int(2 * rx / 13)) if abs((cx - rx + 8 + i * 13 + ry * 0.45) - cx) < rx * 0.72)
    return f'<ellipse class="c" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>' + hatch


def dis():
    """Deep-inelastic scattering near threshold (KITP, 2026)."""
    s = line(110, 110, 330, 170) + line(330, 170, 560, 96)                      # lepton
    s += restyle(wavy(330, 170, 430, 318, amp=9, wl=26), "c")                   # virtual photon
    s += blob(150, 380, 34, 62)
    s += line(180, 340, 430, 318) + line(184, 384, 600, 400) + line(180, 420, 600, 440)
    s += jet(430, 318, 0.36, 330, n=6, spread=0.13)                             # struck quark: a narrow jet
    s += restyle(curly(470, 392, 610, 330, amp=9, pitch=17, side=-1), "c b")    # soft radiation
    s += text(84, 104, "e", 38) + text(118, 480, "p", 40) + text(338, 262, "γ*", 38, anchor="end")
    s += text(742, 196, "jet", 34, "ta up") + text(622, 352, "soft", 32, "tb up")
    s += text(120, 556, "F<tspan dy='9' font-size='26'>2</tspan><tspan dy='-9'> ≃ H · J ⊗ f</tspan>", 46)
    s += text(412, 556, "+ O(1 − x)", 46, "ta") + text(770, 470, "x → 1", 50)
    s += '<path class="c thin" d="M764,486 Q830,498 900,484"/>'
    return frame(s)


def jets():
    """Two jets with soft radiation (Vienna, 2023)."""
    cx, cy = 400, 270
    s = line(70, cy, cx - 16, cy) + line(cx + 16, cy, 730, cy)                   # beams
    s += '<path class="c thin" d="M225,258 L245,270 L225,282 M575,258 L555,270 L575,282"/>'
    s += jet(cx, cy, 1.02, 235, n=6, spread=0.14) + jet(cx, cy, 1.02 + math.pi, 235, n=6, spread=0.14)
    s += restyle(curly(cx + 30, cy - 34, cx + 190, cy - 150, amp=8, pitch=16, side=1), "c b")
    s += restyle(curly(cx - 34, cy + 30, cx - 200, cy + 118, amp=8, pitch=16, side=1), "c b")
    s += restyle(curly(cx - 26, cy - 32, cx - 150, cy - 140, amp=8, pitch=16, side=-1), "c b")
    s += f'<circle cx="{cx}" cy="{cy}" r="15" fill="{CHALK}"/>'
    s += text(550, 44, "jet", 34, "ta up") + text(614, 118, "soft", 32, "tb up") + text(432, 322, "H", 40)
    op = "<tspan font-style='normal' font-size='34' dy='-4'> ⊗ </tspan><tspan dy='4'>"
    s += text(84, 548, f"dσ ≃ H · J{op}J</tspan>{op}S</tspan>", 48)
    s += text(520, 548, "+ O(λ)", 48, "ta")
    s += text(770, 300, "λ ≪ 1", 46) + '<path class="c thin" d="M764,316 Q830,328 900,314"/>'
    return frame(s)


def graviton():
    """Soft graviton emission (IAS, 2023)."""
    cx, cy = 290, 270
    s = ""
    for a in (2.65, 3.5, 0.62, -0.5, 1.35, -1.45):
        s += line(round(cx + 58 * math.cos(a), 1), round(cy - 58 * math.sin(a), 1),
                  round(cx + 230 * math.cos(a), 1), round(cy - 230 * math.sin(a), 1))
    s += blob(cx, cy, 58, 58)
    x0, y0 = cx + 150 * math.cos(0.62), cy - 150 * math.sin(0.62)               # emission point on one leg
    for off in (-5, 5):                                                          # a graviton: doubled wavy line
        s += restyle(wavy(round(x0, 1), round(y0 + off, 1), 660, round(188 + off, 1), amp=9, wl=30), "c b")
    s += text(672, 170, "soft graviton", 32, "tb up")
    s += text(96, 552, "𝒜<tspan dy='10' font-size='27'>n+1</tspan><tspan dy='-10'> = </tspan>", 48)
    s += text(248, 552, "( S<tspan dy='-18' font-size='26'>(0)</tspan><tspan dy='18'> + S</tspan><tspan dy='-18' font-size='26'>(1)</tspan><tspan dy='18'> + S</tspan><tspan dy='-18' font-size='26'>(2)</tspan><tspan dy='18'> )</tspan>", 48, "tb")
    s += text(600, 552, "𝒜<tspan dy='10' font-size='27'>n</tspan>", 48)
    s += text(600, 400, "ω → 0", 46) + '<path class="c thin" d="M594,416 Q660,428 734,414"/>'
    return frame(s)


if __name__ == "__main__":
    for name, fn in (("2026-kitp-quark-gluon-matter", dis), ("2023-esi-vienna", jets), ("2023-ias-seminar", graviton)):
        open(os.path.join(HERE, f"blackboard-{name}.svg"), "w", encoding="utf-8").write(fn())
        print("wrote", name)
