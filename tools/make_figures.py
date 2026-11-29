#!/usr/bin/env python3
"""Generate paper figures from swarm ledgers.

Reads swarm/agents.jsonl in each pilot repo (last record per agent wins),
plots best-score-so-far trajectories and mechanism-family counts.
Outputs PDF+PNG into paper/figures/.

Design notes (scientific-visualization): Okabe-Ito colorblind-safe palette,
redundant encoding (color + marker + linestyle), direct end-labels instead
of legend-only decoding, labeled wave boundaries, no data alteration.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "figure.dpi": 150,
})

# Okabe-Ito colorblind-safe palette; each arm also gets a distinct
# marker/linestyle so identity survives grayscale printing.
ARMS = [
    ("pilot2-fixed", "fixedw3 (explorer-only)", "#D55E00", "o", "-"),
    ("pilot4-serial", "fixedw3-serial (typing only)", "#E69F00", "s", "--"),
    ("pilot5-steered", "fixedw3-steered (steering only)", "#009E73", "^", "-."),
    ("pilot2-repo", "adaptive bundle", "#0072B2", "D", ":"),
]


def load_arm(repo: str):
    agents = {}
    path = ROOT / repo / "swarm" / "agents.jsonl"
    if not path.exists():
        return []
    for line in path.read_text().splitlines():
        try:
            a = json.loads(line)
        except json.JSONDecodeError:
            continue
        agents[a["agent_id"]] = a  # last record wins
    rows = []
    for aid in sorted(agents, key=lambda x: int(x.split("-")[1])):
        a = agents[aid]
        if a.get("status") not in {"done", "dirty"} or a.get("score") is None:
            continue
        if a.get("invalid"):
            continue
        rows.append({
            "id": aid,
            "score": float(a["score"]),
            "wave": a.get("wave") or 0,
            "depth": a.get("depth") or 1,
            "type": a.get("type", "?"),
        })
    rows.sort(key=lambda r: int(r["id"].split("-")[1]))
    return rows


def fig_trajectories():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for repo, label, color, marker, ls in ARMS:
        rows = load_arm(repo)
        if not rows:
            continue
        xs, best, cur = [], [], -1e9
        for i, r in enumerate(rows, 1):
            cur = max(cur, r["score"])
            xs.append(i)
            best.append(cur)
        ax.plot(xs, best, ls, color=color, marker=marker, label=label,
                markersize=4.5, lw=1.6, markevery=3)
        # direct end-label: final best score next to the line's end
        ax.annotate(f"{cur:.4f}", (xs[-1], cur), textcoords="offset points",
                    xytext=(6, -3), fontsize=7.5, color=color)
    ymin, ymax = ax.get_ylim()
    for boundary in (3.5, 6.5):
        ax.axvline(boundary, color="0.55", lw=0.7, ls=":", alpha=0.8)
    # wave labels sit just above the bottom spine, clear of the data
    for x, txt in ((2.0, "wave 1"), (5.0, "wave 2"), (8.0, "wave 3")):
        ax.text(x, ymin + 0.04 * (ymax - ymin), txt, ha="center",
                fontsize=7, color="0.45", style="italic")
    ax.set_xlabel("agent index (waves of 3 agents)")
    ax.set_ylabel("best valid score so far")
    ax.set_title("Compression task: score trajectories by scheduling arm")
    ax.legend(fontsize=7.5, loc="lower right", framealpha=0.9)
    ax.grid(alpha=0.25, lw=0.5)
    ax.margins(x=0.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig_scores.pdf")
    fig.savefig(OUT / "fig_scores.png", dpi=150)
    plt.close(fig)


def fig_families():
    # Blind-taxonomy family counts (preregistered, independent relabel).
    data = [
        ("fixedw3", "explorer-only", 1, "#D55E00"),
        ("fixedw3-serial", "typing only", 1, "#E69F00"),
        ("fixedw3-steered", "steering only", 2, "#009E73"),
        ("adaptive bundle", "typing+steering", 3, "#0072B2"),
    ]
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    names = [d[0] for d in data]
    vals = [d[2] for d in data]
    colors = [d[3] for d in data]
    bars = ax.bar(names, vals, color=colors, width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.06, str(v),
                ha="center", fontsize=9, fontweight="bold")
    # arm composition caption under each bar
    for i, d in enumerate(data):
        ax.text(i, -0.45, d[1], ha="center", fontsize=7, color="0.35",
                transform=ax.get_xaxis_transform())
    ax.set_ylabel("mechanism families (blind taxonomy)")
    ax.set_title("Compression task: mechanism diversity by arm")
    ax.set_ylim(0, 3.6)
    ax.set_yticks(range(0, 4))
    ax.grid(axis="y", alpha=0.25, lw=0.5)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fig_families.pdf")
    fig.savefig(OUT / "fig_families.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_trajectories()
    fig_families()
    print("wrote", OUT)
