"""Generate vector PDF and 300-dpi PNG figures from paper/metrics.json."""
from pathlib import Path
import json
import sys

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as fs

ROOT = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT / "paper" / "metrics.json"


def plot_fig1(metrics):
    fs.apply_style()
    fig = plt.figure(figsize=(6.5, 2.95))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.18], wspace=0.28)

    # Panel a: Bordered Goethals-Seidel schematic (non-linear visual border for legibility)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.set_xlim(-0.34, 1.20)
    ax_a.set_ylim(-0.18, 1.32)
    ax_a.set_aspect("equal")
    ax_a.axis("off")

    b = 0.19  # drawn border width (true proportion is 20/3452; labeled clearly)
    c = 1.0 - b
    s = c / 4.0

    # Corner C
    ax_a.add_patch(mpatches.Rectangle((0, c), b, b, facecolor=fs.PALE_GOLD, edgecolor=fs.GOLD, linewidth=1.0))
    ax_a.text(b / 2, c + b / 2, r"$C$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=fs.UMBER)

    # Border E (top) and D (left)
    ax_a.add_patch(mpatches.Rectangle((b, c), c, b, facecolor=fs.PALE_TERRA, edgecolor=fs.TERRACOTTA, linewidth=0.9))
    ax_a.text(b + c / 2, c + b / 2, r"$E$ (143 copies of $E_6$)", ha="center", va="center", fontsize=7.6, color=fs.UMBER)

    ax_a.add_patch(mpatches.Rectangle((0, 0), b, c, facecolor=fs.PALE_TERRA, edgecolor=fs.TERRACOTTA, linewidth=0.9))
    ax_a.text(b / 2, c / 2, r"$D$ (143 copies of $D_6$)", ha="center", va="center",
              fontsize=7.6, color=fs.UMBER, rotation=90)

    # Core K: 4x4 Goethals-Seidel blocks
    labels = [
        [r"$A_0$", r"$A_1 R$", r"$A_2 R$", r"$A_3 R$"],
        [r"$-A_1 R$", r"$A_0$", r"$A_3^{\mathsf{T}} R$", r"$-A_2^{\mathsf{T}} R$"],
        [r"$-A_2 R$", r"$-A_3^{\mathsf{T}} R$", r"$A_0$", r"$A_1^{\mathsf{T}} R$"],
        [r"$-A_3 R$", r"$A_2^{\mathsf{T}} R$", r"$-A_1^{\mathsf{T}} R$", r"$A_0$"],
    ]
    for r in range(4):
        for col in range(4):
            y0 = c - (r + 1) * s
            x0 = b + col * s
            fill = fs.PALE_BLUE if r == col else fs.PALE
            edge = fs.BLUE if r == col else "#B7B0A4"
            ax_a.add_patch(mpatches.Rectangle((x0, y0), s, s, facecolor=fill, edgecolor=edge, linewidth=0.65))
            ax_a.text(x0 + s / 2, y0 + s / 2, labels[r][col], ha="center", va="center",
                      fontsize=6.8, color=fs.INK)

    # Outer border
    ax_a.add_patch(mpatches.Rectangle((0, 0), 1.0, 1.0, facecolor="none", edgecolor=fs.INK, linewidth=1.1))

    # Top dimension ticks
    tick_y = 1.035
    ax_a.plot([0, b], [tick_y, tick_y], color=fs.ANNO, linewidth=0.7)
    ax_a.plot([0, 0], [tick_y - 0.018, tick_y + 0.018], color=fs.ANNO, linewidth=0.7)
    ax_a.plot([b, b], [tick_y - 0.018, tick_y + 0.018], color=fs.ANNO, linewidth=0.7)
    ax_a.text(b / 2, tick_y + 0.032, f"{metrics['border_width']}", ha="center", va="bottom", fontsize=7.6, color=fs.ANNO)

    ax_a.plot([b, 1.0], [tick_y, tick_y], color=fs.ANNO, linewidth=0.7)
    ax_a.plot([1.0, 1.0], [tick_y - 0.018, tick_y + 0.018], color=fs.ANNO, linewidth=0.7)
    ax_a.text(b + c / 2, tick_y + 0.032, f"{metrics['core_order']:,} (4 × {metrics['word_length']})",
              ha="center", va="bottom", fontsize=7.4, color=fs.ANNO)

    # Bottom total bracket
    by = -0.055
    ax_a.plot([0, 1.0], [by, by], color=fs.INK, linewidth=0.75)
    ax_a.plot([0, 0], [by - 0.018, by + 0.018], color=fs.INK, linewidth=0.75)
    ax_a.plot([1.0, 1.0], [by - 0.018, by + 0.018], color=fs.INK, linewidth=0.75)
    ax_a.text(0.5, by - 0.035, f"Total order {metrics['order']:,} (border not to scale)",
              ha="center", va="top", fontsize=7.4, color=fs.ANNO)

    # Right single-block bracket
    rx = 1.035
    ax_a.plot([rx, rx], [c - s, c], color=fs.BLUE, linewidth=0.75)
    ax_a.plot([rx - 0.018, rx + 0.018], [c - s, c - s], color=fs.BLUE, linewidth=0.75)
    ax_a.plot([rx - 0.018, rx + 0.018], [c, c], color=fs.BLUE, linewidth=0.75)
    ax_a.text(rx + 0.03, c - s / 2, f"{metrics['word_length']}", ha="left", va="center",
              fontsize=7.6, color=fs.BLUE)

    # Left height label
    lx = -0.045
    ax_a.plot([lx, lx], [0, c], color=fs.TERRACOTTA, linewidth=0.75)
    ax_a.plot([lx - 0.018, lx + 0.018], [0, 0], color=fs.TERRACOTTA, linewidth=0.75)
    ax_a.plot([lx - 0.018, lx + 0.018], [c, c], color=fs.TERRACOTTA, linewidth=0.75)
    ax_a.text(lx - 0.03, c / 2, f"Core $K$: {metrics['core_order']:,}", ha="right", va="center",
              fontsize=7.4, color=fs.TERRACOTTA, rotation=90)

    ax_a.text(-0.29, 1.28, "a", fontsize=10.5, fontweight="bold", va="top", ha="left", color=fs.INK)
    ax_a.text(-0.19, 1.28, "Bordered Goethals-Seidel structure", fontsize=8.4, fontweight="bold",
              va="top", ha="left", color=fs.INK)

    # Panel b: Periodic autocorrelation across all nonzero shifts h = 1..857
    ax_b = fig.add_subplot(gs[0, 1])
    ac = metrics["autocorrelations"]
    shifts_other = [h for h in range(1, metrics["word_length"]) if h % 6 != 0]
    vals_other = [ac[h] for h in shifts_other]
    shifts_div6 = [h for h in range(1, metrics["word_length"]) if h % 6 == 0]
    vals_div6 = [ac[h] for h in shifts_div6]

    ax_b.axhline(0, color=fs.ANNO, linewidth=0.6, zorder=1)
    ax_b.vlines(shifts_other, 0, vals_other, color=fs.BLUE, linewidth=0.45, alpha=0.55, zorder=2)
    ax_b.scatter(shifts_other, vals_other, s=3.5, color=fs.BLUE, linewidths=0, zorder=3)

    ax_b.vlines(shifts_div6, 0, vals_div6, color=fs.TERRACOTTA, linewidth=0.7, alpha=0.85, zorder=4)
    ax_b.scatter(shifts_div6, vals_div6, s=7.5, color=fs.TERRACOTTA, linewidths=0, zorder=5)

    # Annotate exact levels directly
    ax_b.text(858, 4.0 + 1.5, f"+4  ({metrics['shift_counts']['other']} shifts)",
              ha="right", va="bottom", fontsize=7.6, color=fs.BLUE, fontweight="bold")
    ax_b.text(858, -20.0 - 1.5, f"−20  ({metrics['shift_counts']['div6']} shifts)",
              ha="right", va="top", fontsize=7.6, color=fs.TERRACOTTA, fontweight="bold")

    # Compact h = 0 note box inside unused upper-left quadrant
    ax_b.text(
        18, 12.5,
        f"Shift $h = 0$: autocorrelation = {metrics['autocorr_zero']:,} (1 shift)",
        fontsize=7.3,
        color=fs.INK,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.3", facecolor=fs.PALE_GOLD, edgecolor=fs.GOLD, linewidth=0.7),
    )

    ax_b.set_xlim(-12, 870)
    ax_b.set_ylim(-27, 16)
    ax_b.set_xticks([1, 200, 400, 600, 857])
    ax_b.set_yticks([-20, -10, 0, 4, 10])
    ax_b.set_xlabel("Cyclic shift $h$ (positions mod 858)")
    ax_b.set_ylabel("Periodic autocorrelation")
    fs.despine(ax_b)

    ax_b.text(-0.16, 1.11, "b", transform=ax_b.transAxes, fontsize=10.5, fontweight="bold", va="top", ha="left")
    ax_b.text(-0.08, 1.11, "Three-level correlation spectrum", transform=ax_b.transAxes, fontsize=8.4,
              fontweight="bold", va="top", ha="left")

    legend_handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=fs.BLUE, markersize=5, label=r"$6 \nmid h$"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=fs.TERRACOTTA, markersize=5.5, label=r"$6 \mid h,\ h \neq 0$"),
        mpatches.Patch(facecolor=fs.PALE_GOLD, edgecolor=fs.GOLD, linewidth=0.7, label=r"$h = 0$ (off-scale)"),
    ]
    ax_b.legend(handles=legend_handles, loc="upper center", bbox_to_anchor=(0.48, -0.22),
                ncol=3, frameon=False, handletextpad=0.4, columnspacing=1.2)

    fs.save_fig(fig, "fig1_construction")


def plot_fig2(metrics):
    fs.apply_style()
    rc = metrics["replay_counts"]
    stages = [
        "All 858 correlations",
        "Quadratic checks (j = 3)",
        "Quadratic checks (j = 0)",
        "Linear equations",
    ]
    values = [
        rc["final_solutions"],
        rc["after_quad_3"],
        rc["after_quad_0"],
        rc["after_linear"],
    ]
    ratios = [
        f"({rc['after_quad_3'] / rc['final_solutions']:.0f}× fewer)",
        f"({rc['after_quad_0'] / rc['after_quad_3']:.0f}× fewer)",
        f"({rc['after_linear'] / rc['after_quad_0']:.0f}× fewer)",
        "",
    ]
    colors = [fs.TERRACOTTA, fs.MOSS, fs.BLUE, fs.ANNO]

    fig, ax = plt.subplots(figsize=(6.1, 2.35))
    y = list(range(len(stages)))
    bars = ax.barh(y, values, height=0.56, color=colors, edgecolor="none", zorder=3)
    ax.set_xscale("log")
    ax.set_xlim(1, 5.5e9)
    ax.set_yticks(y)
    ax.set_yticklabels(stages, fontsize=8.2)
    ax.set_xticks([1, 1e2, 1e4, 1e6, 1e8])
    ax.set_xticklabels([r"$1$", r"$10^2$", r"$10^4$", r"$10^6$", r"$10^8$"])
    ax.set_xlabel("Surviving sign assignments (log scale)")
    ax.grid(axis="x", color=fs.GRID, linewidth=0.55, zorder=0)
    fs.despine(ax)

    for bar, val, ratio, col in zip(bars, values, ratios, colors):
        label = f"{val:,}" if not ratio else f"{val:,}  {ratio}"
        if val == rc["final_solutions"]:
            label = f"{val:,}  (1 orbit of 4 equivalent cores)"
        ax.text(
            val * 1.28, bar.get_y() + bar.get_height() / 2, label,
            va="center", ha="left", fontsize=7.9,
            fontweight="bold" if val == rc["final_solutions"] else "normal",
            color=col if val == rc["final_solutions"] else fs.INK,
            bbox=dict(facecolor=fs.WHITE, edgecolor="none", pad=1.2),
            zorder=4,
        )

    ax.text(
        0.0, 1.09,
        f"Parity-split lift on projection {rc['winning_projection_index']} of {rc['projections_total']} "
        f"({rc['real_transform_pairs']:,} compatible real-transform pairs)",
        transform=ax.transAxes, fontsize=8.2, fontweight="bold", va="bottom", ha="left", color=fs.INK,
    )

    fs.save_fig(fig, "fig2_search_funnel")


def main():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    plot_fig1(metrics)
    plot_fig2(metrics)


if __name__ == "__main__":
    main()
