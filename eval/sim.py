#!/usr/bin/env python3
"""Deterministic SwarmResearch harness simulation.

Simulates explorer/optimizer search agents on synthetic multimodal landscapes
inside real git worktrees managed by swarmctl. This validates the control plane,
scheduler, ledgers, and metrics before spending live-agent budget.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SWARMCTL = PROJECT / "swarmctl.py"
RUNS = HERE / "runs"

MODES = ["baseline", "random", "pattern", "surrogate", "ensemble"]


def run(cmd: list[str], cwd: Path, check: bool = True, timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout, check=check)


def swarmctl(run_dir: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, str(SWARMCTL), *args], cwd=run_dir, check=check, timeout=180)


def swarmctl_json(run_dir: Path, *args: str) -> dict[str, Any]:
    res = swarmctl(run_dir, *args, check=True)
    text = res.stdout.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return json.loads(text.splitlines()[-1])


def git(run_dir: Path, *args: str) -> str:
    return run(["git", *args], cwd=run_dir, check=True).stdout.strip()


def commit_all(worktree: Path, message: str) -> str:
    run(["git", "add", "-A"], cwd=worktree, check=True)
    run(["git", "commit", "-m", message], cwd=worktree, check=True)
    return git(worktree, "rev-parse", "HEAD")


def load_json(path: Path, default: Any) -> Any:
    return json.loads(path.read_text()) if path.exists() else default


def dump_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


class Landscape:
    def __init__(self, task: dict[str, Any], seed: int):
        self.task = task
        self.rng = random.Random(seed)
        self.dim = int(task.get("dim", 6))
        self.noise = float(task.get("noise", 0.01))
        self.mode_params = {}
        for mode in MODES:
            opt = [self.rng.random() for _ in range(self.dim)]
            scale = self.rng.uniform(0.12, 0.28)
            base = self.rng.uniform(0.45, 0.82)
            if mode == "ensemble":
                base += 0.08
            if mode == "baseline":
                base -= 0.05
            self.mode_params[mode] = {"opt": opt, "scale": scale, "base": base}
        for mode, overrides in task.get("mode_overrides", {}).items():
            if mode in self.mode_params:
                for key in ("opt", "scale", "base"):
                    if key in overrides:
                        self.mode_params[mode][key] = overrides[key]

    def score_solution(self, sol: dict[str, Any]) -> float:
        mode = sol.get("mode", "baseline")
        x = sol.get("x", [0.5] * self.dim)
        p = self.mode_params.get(mode, self.mode_params["baseline"])
        dist2 = sum((a - b) ** 2 for a, b in zip(x, p["opt"]))
        quality = p["base"] + 0.22 * math.exp(-dist2 / (2 * p["scale"] ** 2))
        # Small penalty for overly large parameter jumps to mimic implementation risk.
        prev = sol.get("parent_x")
        if prev is not None:
            jump = sum((a - b) ** 2 for a, b in zip(x, prev)) ** 0.5
            quality -= 0.015 * jump
        return round(quality + self.rng.uniform(-self.noise, self.noise), 6)


def initial_solution(dim: int) -> dict[str, Any]:
    return {"mode": "baseline", "x": [0.5] * dim, "parent_x": None, "idea": "baseline"}


def explored_modes_from_context(context: str) -> set[str]:
    m = re.search(r"families[^:]*:\s*([^.]+)", context)
    if not m:
        return set()
    return {tok.strip() for tok in m.group(1).split(",") if tok.strip() in MODES}


def agent_experiment(sol: dict[str, Any], agent_type: str, rng: random.Random, landscape: Landscape, task: dict[str, Any], context: str = "") -> dict[str, Any]:
    dim = landscape.dim
    mode = sol.get("mode", "baseline")
    x = list(sol.get("x", [0.5] * dim))
    explore_prob = float(task.get("explore_prob", 0.75)) if agent_type == "explorer" else float(task.get("optimizer_explore_prob", 0.12))
    if rng.random() < explore_prob:
        choices = MODES
        if agent_type == "explorer":
            excluded = explored_modes_from_context(context)
            remaining = [m for m in MODES if m not in excluded]
            if remaining:
                choices = remaining
        mode = rng.choice(choices)
        x = [rng.random() for _ in range(dim)]
        idea = f"fresh {mode}"
    else:
        # Local mutation; optimizers use smaller steps.
        step = 0.18 if agent_type == "explorer" else 0.07
        x = [min(1.0, max(0.0, v + rng.gauss(0, step))) for v in x]
        if agent_type == "optimizer" and rng.random() < 0.08:
            mode = rng.choice([m for m in MODES if m != mode])
            idea = f"mode-switch {mode}"
        else:
            idea = f"refine {mode}"
    new = {"mode": mode, "x": x, "parent_x": sol.get("x"), "idea": idea}
    new["score"] = landscape.score_solution(new)
    return new


def init_run_dir(run_dir: Path, task: dict[str, Any], policy: str, seed: int, budget: int) -> None:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    run(["git", "init", "-b", "main"], cwd=run_dir, check=True)
    run(["git", "config", "user.email", "swarm-sim@example.com"], cwd=run_dir, check=True)
    run(["git", "config", "user.name", "swarm-sim"], cwd=run_dir, check=True)
    dim = int(task.get("dim", 6))
    (run_dir / "prompt.md").write_text(
        f"# Simulated open-ended optimization task\n\nImprove solution.json to maximize the hidden landscape score. "
        f"Family label should be the `mode` field. Budget: {budget} search agents. Policy under test: {policy}. Seed: {seed}.\n"
    )
    (run_dir / "solution.json").write_text(json.dumps(initial_solution(dim), indent=2) + "\n")
    (run_dir / "findings.md").write_text("# findings\n\n")
    (run_dir / ".gitignore").write_text(".worktrees/\nswarm/\n__pycache__/\n")
    commit_all(run_dir, "baseline")
    swarmctl(run_dir, "init", "--budget", str(budget), "--direction", "maximize")


def create_branch(run_dir: Path, name: str, parents: list[str]) -> dict[str, Any]:
    return swarmctl_json(run_dir, "branch", "--name", name, "--parents", *parents)


def spawn_sim_agent(
    run_dir: Path,
    counter: int,
    agent_type: str,
    branch: str,
    parents: list[str],
    parent_agent: str | None,
    family_hint: str | None,
    depth: int,
    wave: int,
    landscape: Landscape,
    rng: random.Random,
    context: str = "",
) -> dict[str, Any]:
    agent_id = f"researcher-{counter}"
    swarmctl_json(
        run_dir,
        "spawn",
        "--agent-id", agent_id,
        "--type", agent_type,
        "--branch", branch,
        "--parents", *parents,
        "--parent-agent", parent_agent or "",
        "--family", family_hint or "",
        "--depth", str(depth),
        "--wave", str(wave),
        "--runtime", "sim",
        "--context", context,
    )
    wt = Path(run_dir) / ".worktrees" / branch
    sol_path = wt / "solution.json"
    parent_sol = load_json(sol_path, initial_solution(landscape.dim))
    new_sol = agent_experiment(parent_sol, agent_type, rng, landscape, landscape.task, context=context)
    sol_path.write_text(json.dumps(new_sol, indent=2, sort_keys=True) + "\n")
    findings = wt / "findings.md"
    with findings.open("a") as f:
        f.write(f"\n## {agent_id} ({agent_type})\n- mode/family: {new_sol['mode']}\n- score: {new_sol['score']}\n- idea: {new_sol['idea']}\n")
    commit_all(wt, f"{new_sol['idea']} | score = {new_sol['score']}")
    # Family is derived from solution state, not the agent-writable findings file.
    rec = swarmctl_json(run_dir, "collect", "--agent-id", agent_id, "--family", new_sol["mode"])
    return rec


def latest_agents(run_dir: Path) -> dict[str, dict[str, Any]]:
    path = run_dir / "swarm" / "agents.jsonl"
    latest: dict[str, dict[str, Any]] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                latest[rec["agent_id"]] = rec
    return latest


def score_key(rec: dict[str, Any]) -> float:
    return float(rec.get("score") if rec.get("score") is not None else -1e9)


def top_agents(agents: dict[str, dict[str, Any]], n: int, exclude: set[str] | None = None) -> list[dict[str, Any]]:
    exclude = exclude or set()
    done = [a for a in agents.values() if a.get("status") in {"done", "dirty"} and a.get("score") is not None and a["agent_id"] not in exclude]
    return sorted(done, key=score_key, reverse=True)[:n]


def run_fixed(run_dir: Path, task: dict[str, Any], seed: int, budget: int, width: int, depth_count: int, landscape: Landscape) -> None:
    rng = random.Random(seed + 1000)
    counter = 1
    wave = 0
    for depth in range(1, depth_count + 1):
        wave += 1
        spawned = []
        agents = latest_agents(run_dir)
        if depth == 1:
            parents_for = [("main", None)] * width
        else:
            tops = top_agents(agents, width)
            while len(tops) < width:
                tops.append({"agent_id": None, "tip_commit": "main", "branch": "main"})
            parents_for = [(t.get("tip_commit") or "main", t.get("agent_id")) for t in tops]
        for i in range(width):
            parent_ref, parent_agent = parents_for[i]
            branch = f"researcher-{counter}"
            create_branch(run_dir, branch, [parent_ref])
            agent_type = "explorer" if depth == 1 else "optimizer"
            rec = spawn_sim_agent(
                run_dir, counter, agent_type, branch, [parent_ref], parent_agent,
                None, depth, wave, landscape, rng,
            )
            counter += 1
            spawned.append(rec)
        # Fixed scaling synchronizes each depth before the next.
        _ = spawned
    # Spend leftover budget (width*depth_count may be < budget) in one partial wave.
    remainder = budget - width * depth_count
    if remainder > 0:
        wave += 1
        agents = latest_agents(run_dir)
        tops = top_agents(agents, remainder)
        while len(tops) < remainder:
            tops.append({"agent_id": None, "tip_commit": "main", "branch": "main"})
        for i in range(remainder):
            t = tops[i]
            parent_ref = t.get("tip_commit") or "main"
            branch = f"researcher-{counter}"
            create_branch(run_dir, branch, [parent_ref])
            spawn_sim_agent(
                run_dir, counter, "optimizer", branch, [parent_ref], t.get("agent_id"),
                None, depth_count + 1, wave, landscape, rng,
            )
            counter += 1


def adaptive_width(competitive: int, plateau: bool, task: dict[str, Any]) -> int:
    lo = int(task.get("adaptive_min_width", 1))
    hi = int(task.get("adaptive_max_width", 8))
    w = 1 + competitive + (2 if plateau else 0)
    return max(lo, min(hi, w))


def context_for_explored(agents: dict[str, dict[str, Any]], limit: int = 12) -> str:
    fams = sorted({a.get("family") or "unknown" for a in agents.values() if a.get("status") in {"done", "dirty"}})
    if not fams:
        return ""
    return "Already explored families (do not repeat these exact approaches): " + ", ".join(fams[:limit]) + ". Explore a different mechanism."


def run_adaptive(run_dir: Path, task: dict[str, Any], seed: int, budget: int, landscape: Landscape) -> None:
    rng = random.Random(seed + 2000)
    counter = 1
    wave = 0
    spawned = 0
    patience = int(task.get("plateau_patience", 5))
    initial_width = int(task.get("initial_width", 4))
    explorer_budget_share = float(task.get("explorer_budget_share", 0.6))
    best_history: list[float] = []

    # Phase 1: diverse initial explorer population from baseline.
    wave += 1
    for _ in range(min(initial_width, budget)):
        branch = f"researcher-{counter}"
        create_branch(run_dir, branch, ["main"])
        spawn_sim_agent(run_dir, counter, "explorer", branch, ["main"], None, None, 1, wave, landscape, rng)
        counter += 1
        spawned += 1

    while spawned < budget:
        agents = latest_agents(run_dir)
        done = [a for a in agents.values() if a.get("status") in {"done", "dirty"} and a.get("score") is not None]
        if not done:
            break
        best = max(score_key(a) for a in done)
        best_history.append(best)
        plateau = len(best_history) > patience and all(b <= best_history[-patience - 1] + 1e-9 for b in best_history[-patience:])
        near_best = [a for a in done if score_key(a) >= best - 0.03]
        competitive = len({a.get("family") or "unknown" for a in near_best})
        fams = {a.get("family") or "unknown" for a in done}
        need_explorers = plateau or len(fams) < int(task.get("min_families", 3)) or (spawned < budget * explorer_budget_share and len(fams) < len(MODES))
        width = adaptive_width(competitive, plateau, task)
        width = min(width, budget - spawned)
        if width <= 0:
            break
        wave += 1
        # Choose parents: baseline for novelty, top diverse families for refinement.
        explorer_parents = ["main"] * max(1, width // 2)
        optimizer_parents = top_agents(agents, max(1, width - len(explorer_parents)))
        plan = []
        if need_explorers:
            for i in range(width):
                if i < len(explorer_parents):
                    plan.append(("explorer", explorer_parents[i % len(explorer_parents)], None, 1))
                else:
                    parent = optimizer_parents[(i - len(explorer_parents)) % len(optimizer_parents)] if optimizer_parents else None
                    plan.append(("explorer", parent.get("tip_commit") if parent else "main", parent.get("agent_id") if parent else None, (parent.get("depth") or 0) + 1 if parent else 1))
        else:
            for i in range(width):
                parent = optimizer_parents[i % len(optimizer_parents)] if optimizer_parents else None
                plan.append(("optimizer", parent.get("tip_commit") if parent else "main", parent.get("agent_id") if parent else None, (parent.get("depth") or 0) + 1 if parent else 1))
        for agent_type, parent_ref, parent_agent, depth in plan:
            if spawned >= budget:
                break
            branch = f"researcher-{counter}"
            create_branch(run_dir, branch, [parent_ref])
            context = context_for_explored(latest_agents(run_dir)) if agent_type == "explorer" else ""
            spawn_sim_agent(run_dir, counter, agent_type, branch, [parent_ref], parent_agent, None, depth, wave, landscape, rng, context=context)
            counter += 1
            spawned += 1


def finish_sim_agent(run_dir: Path, agent_id: str, branch: str, sol: dict[str, Any], landscape: Landscape) -> dict[str, Any]:
    wt = Path(run_dir) / ".worktrees" / branch
    (wt / "solution.json").write_text(json.dumps(sol, indent=2, sort_keys=True) + "\n")
    findings = wt / "findings.md"
    with findings.open("a") as f:
        f.write(f"\n## {agent_id}\n- mode/family: {sol.get('mode')}\n- score: {sol.get('score')}\n- idea: {sol.get('idea', 'oracle')}\n")
    commit_all(wt, f"{sol.get('idea', 'oracle')} | score = {sol.get('score')}")
    return swarmctl_json(run_dir, "collect", "--agent-id", agent_id, "--family", sol.get("mode") or "unknown")


def spawn_oracle_agent(run_dir: Path, counter: int, agent_type: str, branch: str, parents: list[str], parent_agent: str | None, depth: int, wave: int, sol: dict[str, Any], landscape: Landscape) -> dict[str, Any]:
    agent_id = f"researcher-{counter}"
    swarmctl_json(
        run_dir,
        "spawn",
        "--agent-id", agent_id,
        "--type", agent_type,
        "--branch", branch,
        "--parents", *parents,
        "--parent-agent", parent_agent or "",
        "--family", sol.get("mode") or "",
        "--depth", str(depth),
        "--wave", str(wave),
        "--runtime", "sim",
    )
    sol = dict(sol)
    sol["score"] = landscape.score_solution(sol)
    return finish_sim_agent(run_dir, agent_id, branch, sol, landscape)


def run_oracle(run_dir: Path, task: dict[str, Any], seed: int, budget: int, landscape: Landscape) -> None:
    # Upper-bound sanity check: cover all modes, then optimize the best mode.
    rng = random.Random(seed + 3000)
    counter = 1
    wave = 1
    dim = landscape.dim
    for mode in MODES:
        if counter > budget:
            break
        branch = f"researcher-{counter}"
        create_branch(run_dir, branch, ["main"])
        p = landscape.mode_params[mode]
        x = [min(1.0, max(0.0, opt + rng.gauss(0, 0.03))) for opt in p["opt"]]
        sol = {"mode": mode, "x": x, "parent_x": None, "idea": f"oracle seed {mode}"}
        spawn_oracle_agent(run_dir, counter, "explorer", branch, ["main"], None, 1, wave, sol, landscape)
        counter += 1
    agents = latest_agents(run_dir)
    best = top_agents(agents, 1)
    depth = 2
    while counter <= budget and best:
        parent = best[0]
        branch = f"researcher-{counter}"
        create_branch(run_dir, branch, [parent["tip_commit"]])
        parent_sol = load_json(Path(run_dir) / ".worktrees" / parent["branch"] / "solution.json", initial_solution(dim))
        mode = parent_sol.get("mode", "baseline")
        opt_params = landscape.mode_params.get(mode, landscape.mode_params["baseline"])["opt"]
        sigma = max(0.005, 0.04 - depth * 0.004)
        x = [min(1.0, max(0.0, opt + rng.gauss(0, sigma))) for opt in opt_params]
        sol = {"mode": mode, "x": x, "parent_x": parent_sol.get("x"), "idea": f"oracle refine {mode}"}
        spawn_oracle_agent(run_dir, counter, "optimizer", branch, [parent["tip_commit"]], parent["agent_id"], depth, wave, sol, landscape)
        counter += 1
        depth += 1
        agents = latest_agents(run_dir)
        best = top_agents(agents, 1)


def finalize(run_dir: Path, task: dict[str, Any], policy: str, seed: int) -> dict[str, Any]:
    metrics = swarmctl_json(run_dir, "metrics", "--json")
    return {
        "task": task["name"],
        "policy": policy,
        "seed": seed,
        "run_dir": str(run_dir),
        "metrics": metrics,
    }


def run_one(task: dict[str, Any], policy: str, seed: int, out_root: Path) -> dict[str, Any]:
    budget = int(task.get("budget", 30))
    run_dir = out_root / f"{task['name']}-{policy}-s{seed}"
    landscape = Landscape(task, seed)
    init_run_dir(run_dir, task, policy, seed, budget)
    if policy == "fixed" or policy.startswith("fixedw"):
        if policy == "fixed":
            width = int(task.get("fixed_width", 5))
            depth_count = int(task.get("fixed_depth", budget // width))
        else:
            width = int(policy[len("fixedw"):])
            depth_count = max(1, budget // width)
        run_fixed(run_dir, task, seed, budget, width, depth_count, landscape)
    elif policy == "adaptive":
        run_adaptive(run_dir, task, seed, budget, landscape)
    elif policy == "oracle":
        run_oracle(run_dir, task, seed, budget, landscape)
    else:
        raise SystemExit(f"unknown policy {policy}")
    return finalize(run_dir, task, policy, seed)


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


def stdev(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def sign_test_p(wins: int, losses: int) -> float | None:
    n = wins + losses
    if n == 0:
        return None
    k = min(wins, losses)
    # Two-sided exact binomial sign test under p=0.5.
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return round(min(1.0, 2 * tail), 4)


def aggregate(results: list[dict[str, Any]]) -> dict[str, Any]:
    by_policy: dict[str, list[dict[str, Any]]] = {}
    for r in results:
        by_policy.setdefault(r["policy"], []).append(r)
    out = {}
    for policy, rs in sorted(by_policy.items()):
        best = [r["metrics"].get("best_score") for r in rs if r["metrics"].get("best_score") is not None]
        out[policy] = {
            "n": len(rs),
            "best_score_mean": round(mean([float(x) for x in best]), 4),
            "best_score_std": round(stdev([float(x) for x in best]), 4),
            "family_count_mean": round(mean([float(r["metrics"].get("family_count") or 0) for r in rs]), 3),
            "dominant_family_share_mean": round(mean([float(r["metrics"].get("dominant_family_share") or 0) for r in rs]), 3),
            "loc_changed_mean": round(mean([float(r["metrics"].get("loc_changed_mean") or 0) for r in rs]), 2),
            "improvements_mean": round(mean([float(r["metrics"].get("best_score_improvements") or 0) for r in rs]), 3),
        }
    # Pairwise adaptive-vs-fixed win rate on best score.
    if "adaptive" in by_policy and "fixed" in by_policy:
        fixed = {(r["task"], r["seed"]): r["metrics"].get("best_score") for r in by_policy["fixed"]}
        wins = ties = losses = 0
        for r in by_policy["adaptive"]:
            f = fixed.get((r["task"], r["seed"]))
            a = r["metrics"].get("best_score")
            if f is None or a is None:
                continue
            if a > f:
                wins += 1
            elif a == f:
                ties += 1
            else:
                losses += 1
        margins = []
        for r in by_policy["adaptive"]:
            f = fixed.get((r["task"], r["seed"]))
            a = r["metrics"].get("best_score")
            if f is None or a is None:
                continue
            margins.append(float(a) - float(f))
        out["adaptive_vs_fixed"] = {
            "wins": wins,
            "ties": ties,
            "losses": losses,
            "mean_margin": round(mean(margins), 4) if margins else None,
            "sign_test_p": sign_test_p(wins, losses),
        }
    # Adaptive vs the best fixed (n,k) scaling per task/seed, matching the paper's claim.
    fixed_policies = [p for p in by_policy if p == "fixed" or p.startswith("fixedw")]
    if "adaptive" in by_policy and fixed_policies:
        best_fixed: dict[tuple[str, int], tuple[float, str]] = {}
        for p in fixed_policies:
            for r in by_policy[p]:
                score = r["metrics"].get("best_score")
                if score is None:
                    continue
                key = (r["task"], r["seed"])
                score = float(score)
                if key not in best_fixed or score > best_fixed[key][0]:
                    best_fixed[key] = (score, p)
        wins = ties = losses = 0
        margins = []
        for r in by_policy["adaptive"]:
            key = (r["task"], r["seed"])
            a = r["metrics"].get("best_score")
            if key not in best_fixed or a is None:
                continue
            f, fp = best_fixed[key]
            a = float(a)
            margins.append(round(a - f, 4))
            if a > f:
                wins += 1
            elif a == f:
                ties += 1
            else:
                losses += 1
        out["adaptive_vs_best_fixed"] = {
            "wins": wins,
            "ties": ties,
            "losses": losses,
            "mean_margin": round(mean(margins), 4) if margins else None,
            "sign_test_p": sign_test_p(wins, losses),
        }
    return out


def default_tasks() -> list[dict[str, Any]]:
    return [
        {"name": "modes-easy", "dim": 5, "budget": 30, "fixed_width": 5, "fixed_depth": 6, "noise": 0.005, "plateau_patience": 4, "initial_width": 4, "adaptive_max_width": 6, "min_families": 3},
        {"name": "modes-hard", "dim": 8, "budget": 40, "fixed_width": 8, "fixed_depth": 5, "noise": 0.01, "plateau_patience": 5, "initial_width": 5, "adaptive_max_width": 8, "min_families": 4, "explore_prob": 0.85},
        {"name": "modes-wide", "dim": 6, "budget": 36, "fixed_width": 6, "fixed_depth": 6, "noise": 0.008, "plateau_patience": 4, "initial_width": 6, "adaptive_max_width": 9, "min_families": 4},
        {"name": "modes-deceptive", "dim": 3, "budget": 30, "fixed_width": 5, "fixed_depth": 6, "noise": 0.01, "plateau_patience": 4, "initial_width": 5, "adaptive_max_width": 8, "min_families": 4, "explore_prob": 0.9, "optimizer_explore_prob": 0.03, "mode_overrides": {"surrogate": {"scale": 0.35, "base": 0.80, "opt": [0.5, 0.5, 0.5]}, "ensemble": {"scale": 0.12, "base": 0.90}, "baseline": {"scale": 0.2, "base": 0.45}}},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", default=str(HERE / "tasks.json"))
    parser.add_argument("--policies", default="fixed,adaptive,oracle")
    parser.add_argument("--seeds", default="1,2,3")
    parser.add_argument("--out", default=str(RUNS))
    parser.add_argument("--limit", type=int, default=None, help="limit number of run_one calls (smoke test)")
    args = parser.parse_args()

    tasks_path = Path(args.tasks)
    tasks = json.loads(tasks_path.read_text()) if tasks_path.exists() else default_tasks()
    policies = [p.strip() for p in args.policies.split(",") if p.strip()]
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    out_root = Path(args.out)
    out_root.mkdir(parents=True, exist_ok=True)

    results = []
    count = 0
    for task in tasks:
        for policy in policies:
            for seed in seeds:
                if args.limit is not None and count >= args.limit:
                    break
                print(f"[sim] {task['name']} {policy} seed={seed}", flush=True)
                results.append(run_one(task, policy, seed, out_root))
                count += 1
            if args.limit is not None and count >= args.limit:
                break
        if args.limit is not None and count >= args.limit:
            break

    agg = aggregate(results)
    summary_path = out_root / "summary.json"
    dump_json(summary_path, {"results": results, "aggregate": agg})
    print(json.dumps(agg, indent=2, sort_keys=True))
    print(f"wrote {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
