#!/usr/bin/env python3
# Generates triton.svg (plate-triton). Run: python3 triton.py > ../../_includes/plates/triton.svg
# Numbers are from triton-evo-agent's README: share of spec peak memory bandwidth reached
# by the compiler (XLA / torch.compile) and by the evolved kernel, at the same shape.
H = 240
X0, X1 = 212, 448          # 0% and 100% of peak bandwidth
SPD = 516                  # right edge of the speedup column
x = lambda pct: X0 + (X1 - X0) * pct / 100

groups = [
    ("TPU v5e", "vs XLA", 50, [
        ("4-bit matmul", 21.3, 61.8, "2.9×", True),
        ("RMSNorm",      57.7, 78.7, "1.36×", False),
        ("SwiGLU",       81.8, 81.3, "0.99×", False),
    ]),
    ("NVIDIA T4", "vs torch.compile", 148, [
        ("4-bit matmul",  4.0, 48.3, "12×", True),
        ("RMSNorm",      70.5, 71.0, "1.01×", False),
        ("SwiGLU",       75.7, 75.8, "1.00×", False),
    ]),
]

o = []
A = o.append
A(f'<svg class="plate-triton" viewBox="0 0 540 {H}" role="img" aria-label="Share of peak memory bandwidth reached on a TPU v5e and an NVIDIA T4. '
  'TPU: 4-bit matmul goes from 21% under XLA to 62% evolved, 2.9 times faster; RMSNorm 58% to 79%, 1.36 times; SwiGLU stays at 81%. '
  'T4: 4-bit matmul goes from 4% under torch.compile to 48%, 12 times faster; RMSNorm and SwiGLU stay level at 71% and 76%.">')
A('''<style>
.plate-triton .base{fill:var(--paper);stroke:var(--ink);stroke-width:1}
.plate-triton .evo{fill:var(--ink)}
.plate-triton .evo-r{fill:var(--red)}
.plate-triton .bar{fill:none;stroke:var(--ink);stroke-width:1.2}
.plate-triton .bar-r{fill:none;stroke:var(--red);stroke-width:1.4}
.plate-triton .roof{fill:none;stroke:var(--ink);stroke-width:1}
.plate-triton .spd{text-anchor:end}
.plate-triton .mid{text-anchor:middle}
.plate-triton .grow{animation:triton-grow 6s ease-out infinite}
@keyframes triton-grow{0%,8%{stroke-dashoffset:var(--len)}45%,100%{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.plate-triton .grow{animation:none;stroke-dashoffset:0}}
</style>''')

# legend + column heads
A(f'<circle class="base" cx="20" cy="18" r="4"/><text class="sm" x="30" y="22">compiler</text>')
A(f'<circle class="evo" cx="92" cy="18" r="4"/><text class="sm" x="102" y="22">evolved</text>')
for p in (0, 25, 50, 75):
    A(f'<text class="sm mid" x="{x(p):.1f}" y="22">{p}</text>')
A(f'<text class="sm mid" x="{X1}" y="22">100%</text>')
A(f'<text class="sm spd" x="{SPD}" y="22">speedup</text>')

# guides and the roofline
top, bot = 32, H - 14
for p in (25, 50, 75):
    A(f'<path class="guide" d="M {x(p):.1f} {top} V {bot}"/>')
A(f'<path class="tick" d="M {X0} {top} V {bot}"/>')
A(f'<path class="roof" d="M {X1} {top} V {bot}"/>')

for name, vs, gy, rows in groups:
    A(f'<text class="name" x="16" y="{gy}">{name}</text>')
    A(f'<text class="sm" x="{16 + 9.6 * len(name) + 6:.0f}" y="{gy}">{vs}</text>')
    for i, (op, b, e, s, hot) in enumerate(rows):
        y = gy + 22 + i * 22
        A(f'<text x="28" y="{y + 4.5}">{op}</text>')
        A(f'<path class="grid" d="M {X0} {y} H {X1}"/>')
        xb, xe = x(b), x(e)
        if abs(xe - xb) > 6:
            ln = xe - xb - 8
            cls = "bar-r" if hot else "bar"
            A(f'<path class="{cls} grow" style="--len:{ln:.1f};stroke-dasharray:{ln:.1f}" d="M {xb + 4:.1f} {y} H {xe - 4:.1f}"/>')
        A(f'<circle class="base" cx="{xb:.1f}" cy="{y}" r="4"/>')
        A(f'<circle class="{"evo-r" if hot else "evo"}" cx="{xe:.1f}" cy="{y}" r="{3.6 if abs(xe - xb) < 6 else 4}"/>')
        A(f'<text class="spd{" red" if hot else ""}" x="{SPD}" y="{y + 4.5}">{s}</text>')

A('</svg>')
print("\n".join(o))
