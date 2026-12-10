"""Generate the README benchmark SVG from the archived aggregate CSV."""
import csv
from pathlib import Path
from html import escape

root = Path(__file__).resolve().parents[1]
with (root / "results/classical_benchmarks.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
best = min(float(r["p75_m"]) for r in rows)
lines = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="680" viewBox="0 0 1000 680" role="img" aria-labelledby="title desc">',
    '<title id="title">CoMap-Fusion versus established classical localization methods</title>',
    '<desc id="desc">P75 combined error in metres, all methods evaluated on the same 148 development waypoints. CoMap-Fusion 6.601, inverse-variance fusion 6.615. Lower is better.</desc>',
    '<rect width="1000" height="680" rx="12" fill="#ffffff"/>',
    '<g font-family="Arial, Helvetica, sans-serif">',
    '<text x="30" y="38" font-size="25" font-weight="700" fill="#0f172a">CoMap-Fusion vs. classical baselines</text>',
    '<text x="30" y="64" font-size="15" fill="#475569">IPIN 2026 development · 4 recordings · 148 reference waypoints · Combined P75 error (m)</text>',
]
for i in range(7):
    x = 340 + i * 90
    lines.append(f'<line x1="{x}" x2="{x}" y1="91" y2="603" stroke="#e2e8f0"/><text x="{x}" y="84" text-anchor="middle" font-size="12" fill="#64748b">{i*2}</text>')
for i, row in enumerate(rows):
    y = 104 + i * 39
    name = row["method"]
    v = float(row["p75_m"])
    ours = name == "CoMap-Fusion v1.0"
    is_best = v == best
    if ours:
        lines.append(f'<rect x="18" y="{y-5}" width="964" height="36" rx="5" fill="#fff7ed"/>')
    label_color = "#c2410c" if ours else "#334155"
    bar_color = "#f97316" if ours else "#94a3b8"
    value_color = "#15803d" if is_best else "#334155"
    suffix = "  • best" if is_best else ""
    lines.extend([
        f'<text x="30" y="{y+17}" font-size="15" font-weight="{700 if ours else 400}" fill="{label_color}">{escape(name)}</text>',
        f'<rect x="340" y="{y}" width="{v*45:.3f}" height="23" rx="3" fill="{bar_color}"/>',
        f'<text x="{350+v*45:.3f}" y="{y+17}" font-size="15" font-weight="{700 if is_best else 400}" fill="{value_color}">{v:.3f}{suffix}</text>',
    ])
lines.extend([
    '<rect x="30" y="630" width="12" height="12" fill="#f97316"/><text x="49" y="640" font-size="13" fill="#475569">CoMap-Fusion</text><rect x="200" y="630" width="12" height="12" fill="#94a3b8"/><text x="219" y="640" font-size="13" fill="#475569">Classical implementations</text><text x="430" y="640" font-size="13" font-weight="700" fill="#15803d">Green value: best P75</text>',
    '<text x="30" y="663" font-size="13" fill="#475569">Lower is better. The 0.014 m advantage over inverse-variance fusion is not statistically established.</text>',
    '</g></svg>',
])
(root / "results/benchmark.svg").write_text("\n".join(lines)+"\n", encoding="utf-8")
