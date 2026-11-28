#!/usr/bin/env python3
"""Generate paper figures from swarm ledgers.

Reads swarm/agents.jsonl in each pilot repo (last record per agent wins),
plots best-score-so-far trajectories and mechanism-family counts.
Outputs PDF+PNG into paper/figures/.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

ARMS = [
    ("pilot2-fixed", "fixedw3 (explorer-only)", "#d62728"),
    ("pilot4-serial", "fixedw3-serial (typing only)", "#ff7f0e"),
    ("pilot5-steered", "fixedw3-steered (steering only)", "#2ca02c"),
    ("pilot2-repo", "adaptive bundle", "#1f77b4"),
]
WAVE_BOUNDARIES = {1: 3, 2: 6, 3: 9}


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
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for repo, label, color in ARMS:
        rows = load_arm(repo)
        if not rows:
            continue
        xs, best, cur = [], [], -1e9
        for i, r in enumerate(rows, 1):
            cur = max(cur, r["score"])
            xs.append(i)
            best.append(cur)
        ax.plot(xs, best, "-o", color=color, label=label, markersize=4, lw=1.6)
        for w in (3, 6):
            ax.axvline(w + 0.5, color="gray", lw=0.5, ls=":", alpha=0.6)
    ax.set_xlabel("agent index (waves of 3)")
    ax.set_ylabel("best valid score so far")
    ax.set_title("Pilot-2 compression task: score trajectories by scheduling arm")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "fig_scores.pdf")
    fig.savefig(OUT / "fig_scores.png", dpi=150)
    plt.close(fig)


def fig_families():
    # Blind-taxonomy family counts (preregistered, independent relabel).
    data = [
        ("fixedw3", 1, "#d62728"),
        ("fixedw3-serial", 1, "#ff7f0e"),
        ("fixedw3-steered", None, "#2ca02c"),  # filled after blind relabel
        ("adaptive", 3, "#1f77b4"),
    ]
    fig, ax = plt.subplots(figsize=(5.4, 3.6))
    names = [d[0] for d in data]
    vals = [d[1] if d[1] is not None else 0 for d in data]
    colors = [d[2] for d in data]
    bars = ax.bar(names, vals, color=colors)
    for b, d in zip(bars, data):
        if d[1] is None:
            ax.text(b.get_x() + b.get_width() / 2, 0.15, "pending", ha="center", fontsize=8, rotation=90)
    ax.set_ylabel("mechanism families (blind taxonomy)")
    ax.set_title("Pilot-2: mechanism diversity by arm")
    ax.set_ylim(0, 4)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "fig_families.pdf")
    fig.savefig(OUT / "fig_families.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_trajectories()
    fig_families()
    print("wrote", OUT)
