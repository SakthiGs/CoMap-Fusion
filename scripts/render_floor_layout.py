"""Render a training-derived IPIN navigation graph as a five-floor SVG.

Inputs are generated locally by CoMap-Fusion's prepare stage. No raw sensor
signals or reference coordinates are written to the figure. Development counts
come from the archived aggregate metrics (not the reference positions).
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from html import escape
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True,
                        help="Directory containing locally generated nodes.csv and edges.csv")
    parser.add_argument("--metrics", type=Path,
                        default=Path(__file__).resolve().parents[1] / "results/metrics.csv")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "docs/floor_layout.svg")
    args = parser.parse_args()
    with (args.cache / "nodes.csv").open(newline="", encoding="utf-8") as f:
        nodes = [(float(r["x"]), float(r["y"]), int(float(r["floor"])))
                 for r in csv.DictReader(f)]
    with (args.cache / "edges.csv").open(newline="", encoding="utf-8") as f:
        edges = [(int(r["from"]), int(r["to"])) for r in csv.DictReader(f)]
    with args.metrics.open(newline="", encoding="utf-8") as f:
        counts = {int(r["scope"][5:]): int(float(r["n"])) for r in csv.DictReader(f)
                  if r["scenario"] == "natural" and r["scope"].startswith("floor")}
    floors = sorted({n[2] for n in nodes})
    if floors != [2, 3, 4, 5, 6] or set(counts) != set(floors):
        raise ValueError("This figure is intended for the IPIN Track 3 floors 2–6.")
    if any(i < 0 or j < 0 or i >= len(nodes) or j >= len(nodes) for i, j in edges):
        raise ValueError("Navigation edge references a missing node.")
    n_per = Counter(n[2] for n in nodes)
    pairs = [(i, j) for i, j in edges if nodes[i][2] != nodes[j][2]]
    transitions = set(k for ij in pairs for k in ij)

    W, H = 1530, 1050
    navy, muted, blue, teal, amber = "#102A43", "#52677D", "#17658A", "#127D87", "#EA7A21"
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        '<title id="title">IPIN 2026 Track 3 dataset — five-floor navigation graph</title>',
        '<desc id="desc">Training-derived graph for floors 2 through 6; each panel uses the same metric scale and local orientation. Counts refer to sparse development references, not plotted ground truth. Not a surveyed floor plan.</desc>',
        '<rect width="100%" height="100%" fill="#F4F7FA"/>',
        '<rect width="100%" height="8" fill="#127D87"/>',
    ]

    def rect(x, y, w, h, fill, stroke="none", r=0, sw=1):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def txt(x, y, value, size=17, fill=navy, weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def line(x1, y1, x2, y2, stroke, width=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"{d}/>')

    def circle(x, y, r, color, stroke="none", width=1):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}" stroke="{stroke}" stroke-width="{width}"/>')

    txt(36, 44, "COMAP-FUSION  /  DATASET OVERVIEW", 15, teal, 700)
    txt(36, 84, "IPIN 2026 Track 3 — dataset floor layout", 36, navy, 700)
    txt(36, 117, "Learned navigation graph from training routes; not an architectural floor plan.", 19, muted)

    chips = [(len(floors), "floors"), (len(nodes), "training nodes"),
             (len(edges), "candidate edges"), (sum(counts.values()), "development references")]
    for col, (num, label) in enumerate(chips):
        x = 36 + col * 369
        rect(x, 137, 351, 66, "#FFFFFF", "#D5E0E7", 9)
        txt(x+18, 179, f"{num:,}", 28, navy, 700)
        txt(x+18+18*len(f"{num:,}")+14, 178, label, 16, muted)

    # All panels use the same local XY bounds and physical scale. No floor
    # outlines are inferred, no geographic origin or test coordinates shown.
    minx = min(n[0] for n in nodes) - 6
    maxx = max(n[0] for n in nodes) + 6
    miny = min(n[1] for n in nodes) - 6
    maxy = max(n[1] for n in nodes) + 6
    scale = min(320 / (maxx-minx), 278 / (maxy-miny))
    pw, ph = (maxx-minx)*scale, (maxy-miny)*scale
    card_w, card_h = 470, 380
    grid_top = 218

    for idx, floor in enumerate(floors):
        x = 36 + idx % 3 * 494
        y = grid_top + idx // 3 * 394
        rect(x, y, card_w, card_h, "#FFFFFF", "#D5E0E7", 11)
        txt(x+20, y+33, f"Floor {floor}", 25, navy, 700)
        txt(x+20, y+59, f"{n_per[floor]} nodes  ·  {counts[floor]} development references", 16, muted)
        plot_x = x + (card_w - pw) / 2
        plot_y = y + 77
        rect(plot_x, plot_y, pw, ph, "#F9FBFC", "#DCE6ED", 2)
        def project(p):
            xx, yy, _ = p
            return plot_x+(xx-minx)*scale, plot_y+(maxy-yy)*scale
        # 20 m local grid lines, identical across floors.
        for gx in range(int(minx//20)*20+20, int(maxx)+1, 20):
            xx, _ = project((gx, 0, 0))
            line(xx, plot_y, xx, plot_y+ph, "#E4ECF2", 0.9)
        for gy in range(int(miny//20)*20+20, int(maxy)+1, 20):
            _, yy = project((0, gy, 0))
            line(plot_x, yy, plot_x+pw, yy, "#E4ECF2", 0.9)
        # One continuous SVG path for all same-floor edge segments.
        commands = []
        for i, j in edges:
            if nodes[i][2] == nodes[j][2] == floor:
                ax, ay = project(nodes[i]); bx, by = project(nodes[j])
                commands.append(f"M{ax:.2f},{ay:.2f}L{bx:.2f},{by:.2f}")
        svg.append(f'<path d="{" ".join(commands)}" fill="none" stroke="{blue}" stroke-width="1.85" stroke-linecap="round" stroke-opacity="0.76"/>')
        dots = []
        for n in nodes:
            if n[2] == floor:
                xx, yy = project(n)
                dots.append(f"M{xx:.2f},{yy:.2f}h.01")
        svg.append(f'<path d="{" ".join(dots)}" fill="none" stroke="{teal}" stroke-width="3.3" stroke-linecap="round"/>')
        for k in sorted(transitions):
            if nodes[k][2] == floor:
                xx, yy = project(nodes[k])
                circle(xx, yy, 4.7, "#FFFFFF", amber, 2.4)

    # Sixth panel: explain symbology and common scale.
    x, y = 36 + 2*494, grid_top + 394
    rect(x, y, card_w, card_h, "#EAF4F5", "#B6D7DB", 11)
    txt(x+20, y+33, "How to read this map", 24, navy, 700)
    txt(x+20, y+58, "Same local XY scale and orientation on all floors.", 15, muted)
    line(x+24, y+101, x+67, y+101, blue, 2.6)
    circle(x+46, y+101, 2.5, teal)
    txt(x+83, y+107, "Training nodes and same-floor connections", 15, navy)
    circle(x+46, y+141, 5.2, "#FFFFFF", amber, 2.7)
    txt(x+83, y+147, "Candidate floor-transition endpoints", 15, navy)
    txt(x+20, y+190, "Scale", 17, navy, 700)
    sx, sy = x+24, y+222
    line(sx, sy, sx+20*scale, sy, navy, 2)
    line(sx, sy-5, sx, sy+5, navy, 1.5)
    line(sx+20*scale, sy-5, sx+20*scale, sy+5, navy, 1.5)
    txt(sx, sy+23, "0", 13, muted)
    txt(sx+20*scale, sy+23, "20 m", 13, muted, anchor="middle")
    tx, ty = x+275, y+240
    line(tx, ty, tx+34, ty, muted, 1.5); line(tx, ty, tx, ty-34, muted, 1.5)
    txt(tx+38, ty+4, "+X", 13, muted); txt(tx-9, ty-39, "+Y", 13, muted)
    txt(x+20, y+278, "Edges indicate learned candidate connections,", 15, muted)
    txt(x+20, y+301, "not walls or verified accessible corridors.", 15, muted)
    txt(x+20, y+338, "Reference counts are shown; reference positions", 15, muted)
    txt(x+20, y+361, "and raw measurements are not plotted.", 15, muted)

    txt(36, 1026, "Source: IPIN 2026 Track 3 (Zenodo 23037701)  ·  CoMap-Fusion v1.0 training-derived graph and aggregate evaluation counts", 15, muted)
    svg.append("</svg>")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(svg)+"\n", encoding="utf-8")
    print(f"Rendered {len(nodes)} nodes, {len(edges)} edges ({len(pairs)} cross-floor), "
          f"{sum(counts.values())} reference observations across {len(floors)} floors.")


if __name__ == "__main__":
    main()
