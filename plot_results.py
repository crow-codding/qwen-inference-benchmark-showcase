"""Render the documented 64K aggregate comparison as an SVG."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


root = Path(__file__).resolve().parent
row = json.loads((root / "results/reported_64k_summary.json").read_text(encoding="utf-8-sig"))[0]
plt.rcParams.update({"font.size": 10, "svg.fonttype": "none", "font.family": "DejaVu Sans"})
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), layout="constrained")
colors = ["#64748b", "#0f766e"]
for ax, values, title, unit, change in [
    (axes[0], [row["baseline_ttft_ms"] / 1000, row["candidate_ttft_ms"] / 1000],
     "Time to first token", "seconds", "49.37% lower"),
    (axes[1], [row["baseline_output_tps"], row["candidate_output_tps"]],
     "Output throughput", "tokens/sec", "42.54% higher"),
]:
    bars = ax.barh(["Baseline", "Optimized"], values, color=colors, height=0.52)
    ax.invert_yaxis()
    ax.set_title(f"{title}\n{change}", loc="left", weight="bold", color="#0f766e")
    ax.set_xlabel(unit)
    ax.set_xlim(0, max(values) * 1.25)
    ax.bar_label(bars, fmt="%.3f" if unit == "seconds" else "%.2f", padding=4)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
fig.suptitle("64K input · historical reported comparison", weight="bold", fontsize=13)
target = root / "results/reported_64k.svg"
fig.savefig(target, format="svg", metadata={"Date": None})
