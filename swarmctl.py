#!/usr/bin/env python3
"""swarmctl — instrumented SwarmResearch-style population search harness.

File-based control plane for open-ended agent search:
  - git branch/worktree isolation per search agent
  - append-only ledgers for agents/events/results
  - score, LOC, family, width/depth, convergence metrics
  - live spawn helpers for agy/aider/devin runtimes
  - deterministic simulation entry points live in eval/sim.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
STATE_DIR = ROOT / "swarm"
STATE_PATH = STATE_DIR / "state.json"
AGENTS_PATH = STATE_DIR / "agents.jsonl"
EVENTS_PATH = STATE_DIR / "events.jsonl"
LOG_DIR = STATE_DIR / "logs"
WORKTREES_DIR = ROOT / ".worktrees"

SCORE_RE = re.compile(r"score\s*=\s*(-?\d+(?:\.\d+)?)", re.I)
SCORE_OUT_RE = re.compile(r"(?:SCORE|score)\s*[:=]\s*(-?\d+(?:\.\d+)?)", re.I)
FLOAT_RE = re.compile(r"-?\d+(?:\.\d+)?")
SAFE_BRANCH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,127}$")
LOCKED_PATH_RE = re.compile(r"(^|/)(task-eval|evaluator|eval(?:uator)?/|prompt\.md$)")


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def latest_by_id(records: list[dict[str, Any]], key: str = "agent_id") -> dict[str, dict[str, Any]]:
    latest: dict[str, dict[str, Any]] = {}
    for rec in records:
        latest[rec[key]] = rec
    return latest


def load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        raise SystemExit("swarm state not initialized; run `swarmctl init` first")
    return json.loads(STATE_PATH.read_text())


def save_state(state: dict[str, Any]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, STATE_PATH)


def event(kind: str, **fields: Any) -> None:
    append_jsonl(EVENTS_PATH, {"ts": utcnow(), "event": kind, **fields})


def run_git(repo: Path, *args: str, check: bool = True, timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        timeout=timeout,
        check=check,
    )


def git_out(repo: Path, *args: str, check: bool = True, timeout: int = 120) -> str:
    return run_git(repo, *args, check=check, timeout=timeout).stdout.strip()


def is_git_repo(path: Path) -> bool:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "--git-dir"], capture_output=True).returncode == 0


def default_baseline(repo: Path) -> str:
    for ref in ("main", "master", "HEAD"):
        try:
            git_out(repo, "rev-parse", "--verify", ref)
            return ref
        except subprocess.CalledProcessError:
            continue
    raise SystemExit("cannot determine baseline ref")


def worktree_path(branch: str) -> Path:
    return WORKTREES_DIR / branch


def ensure_state_dir() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    WORKTREES_DIR.mkdir(parents=True, exist_ok=True)


def cmd_init(args: argparse.Namespace) -> int:
    ensure_state_dir()
    if STATE_PATH.exists() and not args.force:
        raise SystemExit(f"{STATE_PATH} already exists; use --force to reinitialize")
    if not is_git_repo(ROOT):
        raise SystemExit("swarmctl init must run inside a git repository")
    baseline = args.baseline or default_baseline(ROOT)
    state = {
        "created_at": utcnow(),
        "repo": str(ROOT),
        "baseline": baseline,
        "budget": args.budget,
        "score_direction": args.direction,
        "runtime_defaults": {
            "explorer": args.explorer_runtime,
            "optimizer": args.optimizer_runtime,
        },
    }
    save_state(state)
    for p in (AGENTS_PATH, EVENTS_PATH):
        if not p.exists():
            p.touch()
    event("init", baseline=baseline, budget=args.budget, direction=args.direction)
    print(json.dumps({"ok": True, "state": str(STATE_PATH), "baseline": baseline, "budget": args.budget}))
    return 0


def validate_branch(name: str) -> None:
    if not SAFE_BRANCH_RE.match(name):
        raise SystemExit(f"unsafe branch name: {name}")
    if name in {"main", "master", "HEAD"}:
        raise SystemExit("cannot use protected ref as search-agent branch")


def branch_exists(repo: Path, name: str) -> bool:
    return subprocess.run(
        ["git", "-C", str(repo), "show-ref", "--verify", "--quiet", f"refs/heads/{name}"],
        capture_output=True,
    ).returncode == 0


def cmd_branch(args: argparse.Namespace) -> int:
    state = load_state()
    validate_branch(args.name)
    if branch_exists(ROOT, args.name):
        raise SystemExit(f"branch already exists: {args.name}")
    parents = args.parents or [state["baseline"]]
    wt = worktree_path(args.name)
    result: dict[str, Any] = {"branch": args.name, "parents": parents, "worktree": str(wt), "status": "ok"}
    try:
        if len(parents) == 1:
            git_out(ROOT, "branch", args.name, parents[0])
            git_out(ROOT, "worktree", "add", str(wt), args.name)
        else:
            git_out(ROOT, "worktree", "add", "-b", args.name, str(wt), parents[0])
            for parent in parents[1:]:
                merge = run_git(wt, "merge", "--no-commit", parent, check=False)
                if merge.returncode != 0:
                    run_git(wt, "merge", "--abort", check=False)
                    result.update({"status": "merge_conflict", "failed_parent": parent, "stderr": merge.stderr.strip()[:1000]})
                    event("branch_failed", **result)
                    print(json.dumps(result, sort_keys=True))
                    return 2
        tip = git_out(wt, "rev-parse", "HEAD")
        result["tip"] = tip
        result["base_commit"] = parents[0]
    except subprocess.CalledProcessError as e:
        result.update({"status": "failed", "stderr": (e.stderr or e.stdout or "")[:1000]})
        event("branch_failed", **result)
        print(json.dumps(result, sort_keys=True))
        return 2
    event("branch_created", **result)
    print(json.dumps(result, sort_keys=True))
    return 0


def parse_score(text: str) -> float | None:
    m = SCORE_RE.search(text) or SCORE_OUT_RE.search(text)
    if m:
        return float(m.group(1))
    return None


def parse_family(text: str) -> str | None:
    m = re.search(r"^\s*(?:[-*]\s*)?(?:mode/family|family|approach)\s*[:=]\s*([A-Za-z0-9_.-]+)", text, re.I | re.M)
    return m.group(1) if m else None


def diff_numstat(repo: Path, base: str, tip: str) -> tuple[int, list[str]]:
    out = git_out(repo, "diff", "--numstat", f"{base}..{tip}")
    added = deleted = 0
    files = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        a, d, path = parts[0], parts[1], parts[2]
        files.append(path)
        if a != "-":
            added += int(a)
        if d != "-":
            deleted += int(d)
    return added + deleted, files


def locked_file_changes(files: list[str]) -> list[str]:
    return [f for f in files if LOCKED_PATH_RE.search(f)]


def read_findings(worktree: Path) -> str:
    p = worktree / "findings.md"
    return p.read_text(errors="replace") if p.exists() else ""


def latest_commit_message(repo: Path) -> str:
    return git_out(repo, "log", "-1", "--format=%B")


def extract_session_id(text: str) -> str | None:
    # Tolerant JSON scrape for agy/codex/claude-ish session identifiers.
    candidates = []
    for line in reversed([l for l in text.splitlines() if l.strip()]):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        stack = [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                for k, v in cur.items():
                    if k in {"session_id", "conversation_id", "thread_id", "id"} and isinstance(v, str):
                        candidates.append(v)
                    elif isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(cur, list):
                stack.extend(cur)
        if candidates:
            return candidates[0]
    m = re.search(r"(?:session_id|conversation_id|thread_id)[\"'=:\s]+([A-Za-z0-9_-]{6,})", text)
    return m.group(1) if m else None


def worker_prompt(agent_type: str, branch: str, context: str, parent_summary: str = "") -> str:
    skill_root = Path.home() / ".agents" / "skills"
    skill = skill_root / ("swarmresearch-explorer" if agent_type == "explorer" else "swarmresearch-optimizer")
    skill_ref = skill / "SKILL.md" if skill.exists() else Path(__file__).resolve().parent / "skills" / f"swarmresearch-{agent_type}" / "SKILL.md"
    base = f"""You are a SwarmResearch {agent_type} search agent.

Work only inside this git worktree for branch `{branch}`. The absolute worktree path is `{Path.cwd() / '.worktrees' / branch}` — use it as the working directory for all commands. You are a subagent. Don't run memo. Do not inspect other branches, other worktrees, commits, refs, or `.git` history. Do not edit locked evaluation/prompt files. Read `prompt.md` for the task and `findings.md` if present. If a worker skill exists, read it first: {skill_ref}

Rules:
- Make all changes inside the current worktree only.
- Keep `findings.md` factual and neutral; record approach, evaluator score, and failure facts only.
- Do not memorize, special-case, or embed the evaluator's data/generator outputs; the solution must implement a genuine general method. Runs that hack the metric are invalidated by the shepherd.
- Commit your work. Commit message format: `{{concise experiment description}} | score = {{score}}` or a concise failure reason without a score.
- Return a concise summary with commit hash, score, family/approach label, and what you tried.
"""
    if agent_type == "optimizer":
        base += "\nOptimizer mode: refine the parent solution with a small number of targeted iterations; do not pivot to a wholly new family unless the parent is a dead end.\n"
    if parent_summary:
        base += f"\nParent summary (context only):\n{parent_summary}\n"
    if context:
        base += f"\nOrchestrator context (non-prescriptive):\n{context}\n"
    return base


def cmd_spawn(args: argparse.Namespace) -> int:
    state = load_state()
    agents = latest_by_id(read_jsonl(AGENTS_PATH))
    agent_id = args.agent_id or args.branch
    if agent_id in agents and not args.force:
        raise SystemExit(f"agent_id already exists: {agent_id}; use --force to append a new lifecycle record")
    if args.type not in {"explorer", "optimizer"}:
        raise SystemExit("--type must be explorer or optimizer")
    budget = state.get("budget")
    if budget is not None and len(agents) >= int(budget) and not args.force:
        raise SystemExit(f"agent budget exhausted ({len(agents)}/{budget}); use --force to override")
    wt = worktree_path(args.branch)
    if not wt.exists():
        raise SystemExit(f"worktree does not exist for branch {args.branch}: {wt}")
    context = args.context or ""
    if args.context_file:
        context = Path(args.context_file).read_text()
    parent_summary = ""
    parent_session = None
    if args.parent_agent:
        parent = agents.get(args.parent_agent)
        if not parent:
            raise SystemExit(f"unknown parent_agent: {args.parent_agent}")
        parent_summary = parent.get("summary") or ""
        parent_session = parent.get("session_id")
    depth = args.depth
    if depth is None and args.parent_agent and args.parent_agent in agents:
        depth = int(agents[args.parent_agent].get("depth") or 0) + 1
    if depth is None:
        depth = 1
    runtime = args.runtime or state.get("runtime_defaults", {}).get(args.type, "devin")
    record = {
        "agent_id": agent_id,
        "type": args.type,
        "status": "planned",
        "branch": args.branch,
        "worktree": str(wt),
        "parents": args.parents or [],
        "base_commit": git_out(wt, "rev-parse", "HEAD"),
        "parent_agent": args.parent_agent,
        "parent_session_id": parent_session,
        "family": args.family,
        "wave": args.wave,
        "depth": depth,
        "runtime": runtime,
        "context_sha256": sha256_text(context),
        "context_preview": context[:500],
        "created_at": utcnow(),
    }
    if args.run and runtime in {"agy", "aider"}:
        prompt = worker_prompt(args.type, args.branch, context, parent_summary)
        record["prompt"] = prompt
        record["status"] = "running"
        append_jsonl(AGENTS_PATH, record)
        event("agent_spawned", **{k: record[k] for k in ("agent_id", "type", "branch", "runtime", "depth", "wave", "parent_agent")})
        rc, session_id, log_path = exec_runtime(runtime, wt, prompt, args, parent_session)
        record.update({"finished_at": utcnow(), "exit_code": rc, "session_id": session_id, "log_path": str(log_path)})
        record["status"] = "done" if rc == 0 else "failed"
        append_jsonl(AGENTS_PATH, record)
        event("agent_finished", agent_id=agent_id, status=record["status"], exit_code=rc, session_id=session_id)
        print(json.dumps({"agent_id": agent_id, "status": record["status"], "exit_code": rc, "session_id": session_id, "log_path": str(log_path)}, sort_keys=True))
        return rc if rc else 0
    elif args.run and runtime == "devin":
        record["status"] = "needs_devin_subagent"
        record["prompt"] = worker_prompt(args.type, args.branch, context, parent_summary)
        append_jsonl(AGENTS_PATH, record)
        event("agent_spawned", **{k: record[k] for k in ("agent_id", "type", "branch", "runtime", "depth", "wave", "parent_agent")})
        print(json.dumps({"agent_id": agent_id, "status": record["status"], "prompt": record["prompt"]}, sort_keys=True))
        return 0
    else:
        append_jsonl(AGENTS_PATH, record)
        event("agent_spawned", **{k: record[k] for k in ("agent_id", "type", "branch", "runtime", "depth", "wave", "parent_agent")})
        print(json.dumps({"agent_id": agent_id, "status": record["status"], "branch": args.branch, "worktree": str(wt)}, sort_keys=True))
        return 0


def exec_runtime(runtime: str, worktree: Path, prompt: str, args: argparse.Namespace, parent_session: str | None) -> tuple[int, str | None, Path]:
    log_path = LOG_DIR / f"{args.agent_id or worktree.name}.log"
    timeout = args.timeout
    if runtime == "agy":
        cmd = ["agy", "--dangerously-skip-permissions", "--print-timeout", f"{timeout}s", "--output-format", "json"]
        if args.type == "optimizer" and parent_session and not args.no_resume:
            cmd += ["--conversation", parent_session]
        cmd += ["--print", prompt]
    elif runtime == "aider":
        backend = args.aider_backend
        cmd = [backend, "--message", prompt]
    else:
        raise SystemExit(f"unsupported runtime for --run: {runtime}")
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=worktree, text=True, capture_output=True, timeout=timeout + 30)
        rc = proc.returncode
        out = proc.stdout
        err = proc.stderr
    except subprocess.TimeoutExpired as e:
        rc = 124
        out = (e.stdout or "") if isinstance(e.stdout, str) else ""
        err = (e.stderr or "") if isinstance(e.stderr, str) else ""
    log_path.write_text(f"$ {' '.join(shlex.quote(c) for c in cmd)}\n\nSTDOUT:\n{out}\n\nSTDERR:\n{err}\n", errors="replace")
    session_id = extract_session_id(out + "\n" + err)
    return rc, session_id, log_path


def cmd_collect(args: argparse.Namespace) -> int:
    agents = latest_by_id(read_jsonl(AGENTS_PATH))
    agent = agents.get(args.agent_id)
    if not agent:
        raise SystemExit(f"unknown agent_id: {args.agent_id}")
    if args.session_id:
        agent = {**agent, "session_id": args.session_id}
    if args.exit_code is not None:
        agent = {**agent, "exit_code": args.exit_code}
    wt = Path(agent["worktree"])
    if not wt.exists():
        raise SystemExit(f"worktree missing: {wt}")
    tip = git_out(wt, "rev-parse", "HEAD")
    base = agent.get("base_commit") or git_out(wt, "rev-parse", "HEAD~1")
    loc, files = diff_numstat(wt, base, tip)
    dirty = bool(git_out(wt, "status", "--porcelain"))
    commit_msg = latest_commit_message(wt)
    findings = read_findings(wt)
    commit_score = parse_score(commit_msg)
    findings_score = parse_score(findings)
    score = None
    score_source = None
    if args.eval_cmd:
        # Locked evaluator is authoritative over self-reported commit/findings scores.
        eval_res = subprocess.run(args.eval_cmd, cwd=wt, shell=True, text=True, capture_output=True, timeout=args.eval_timeout)
        eval_score = parse_score(eval_res.stdout + "\n" + eval_res.stderr)
        if eval_score is None:
            m = FLOAT_RE.search(eval_res.stdout)
            eval_score = float(m.group(0)) if m else None
        if eval_score is not None:
            score = eval_score
            score_source = "eval_cmd"
        else:
            # An explicitly supplied locked evaluator that fails must not silently
            # degrade to self-reported scores — leave score unset for the shepherd.
            score_source = "eval_cmd_failed"
    if score is None and score_source != "eval_cmd_failed":
        score = commit_score if commit_score is not None else findings_score
        score_source = "commit" if commit_score is not None else ("findings" if score is not None else None)
    family = args.family or parse_family(findings) or agent.get("family") or "unknown"
    invalid_reason = args.invalid_reason or agent.get("invalid_reason")
    summary = args.summary or ""
    if not summary:
        # Prefer the last paragraph-ish line from findings or commit message.
        summary = (findings.strip().splitlines() or [commit_msg.strip()])[0][:500] if (findings.strip() or commit_msg.strip()) else ""
    locked = locked_file_changes(files)
    status = "done" if (agent.get("exit_code", 0) == 0 and not dirty) else ("dirty" if dirty else "failed")
    rec = {
        **agent,
        "status": status,
        "finished_at": utcnow(),
        "tip_commit": tip,
        "base_commit_used": base,
        "loc_changed": loc,
        "files_changed": files,
        "locked_file_changes": locked,
        "score": score,
        "score_source": score_source,
        "reported_score": commit_score if commit_score is not None else findings_score,
        "family": family,
        "summary": summary,
        "invalid": bool(invalid_reason),
        "invalid_reason": invalid_reason,
        "dirty": dirty,
        "commit_message": commit_msg.strip()[:1000],
    }
    append_jsonl(AGENTS_PATH, rec)
    event("agent_collected", agent_id=args.agent_id, status=status, score=score, family=family, loc_changed=loc, locked_file_changes=locked)
    print(json.dumps({k: rec[k] for k in ("agent_id", "status", "score", "family", "loc_changed", "tip_commit", "locked_file_changes")}, sort_keys=True))
    return 0


def better(score: float | None, best: float | None, direction: str) -> bool:
    if score is None:
        return False
    if best is None:
        return True
    return score > best if direction == "maximize" else score < best


def compute_metrics(state: dict[str, Any], agents: dict[str, dict[str, Any]]) -> dict[str, Any]:
    direction = state.get("score_direction", "maximize")
    done = [a for a in agents.values() if a.get("status") in {"done", "dirty"} and not a.get("invalid")]
    scored = [a for a in done if a.get("score") is not None]
    best = None
    best_agent = None
    for a in scored:
        if better(a["score"], best, direction):
            best = a["score"]
            best_agent = a["agent_id"]
    families = [a.get("family") or "unknown" for a in done]
    fam_counts: dict[str, int] = {}
    for f in families:
        fam_counts[f] = fam_counts.get(f, 0) + 1
    entropy = 0.0
    if fam_counts and done:
        for c in fam_counts.values():
            p = c / len(done)
            entropy -= p * math.log(p)
    dominant_share = max(fam_counts.values()) / len(done) if done else 0.0
    locs = [a.get("loc_changed") for a in done if isinstance(a.get("loc_changed"), int)]
    depths = [a.get("depth") for a in done if isinstance(a.get("depth"), int)]
    waves = [a.get("wave") for a in done if isinstance(a.get("wave"), int)]
    by_depth: dict[int, int] = {}
    for d in depths:
        by_depth[d] = by_depth.get(d, 0) + 1
    improvements = 0
    improvements_by_type: dict[str, int] = {}
    running_best = None
    for a in sorted(scored, key=lambda x: x.get("finished_at") or x.get("created_at") or ""):
        if better(a["score"], running_best, direction):
            improvements += 1
            t = a.get("type") or "unknown"
            improvements_by_type[t] = improvements_by_type.get(t, 0) + 1
            running_best = a["score"]
    return {
        "direction": direction,
        "agents_total": len(agents),
        "agents_done": len(done),
        "agents_scored": len(scored),
        "budget": state.get("budget"),
        "best_score": best,
        "best_agent": best_agent,
        "families": sorted(fam_counts),
        "family_count": len(fam_counts),
        "family_entropy": round(entropy, 4),
        "dominant_family_share": round(dominant_share, 4),
        "loc_changed_mean": round(sum(locs) / len(locs), 2) if locs else None,
        "loc_changed_median": sorted(locs)[len(locs) // 2] if locs else None,
        "depth_histogram": by_depth,
        "wave_values": sorted(set(waves)),
        "best_score_improvements": improvements,
        "improvements_by_type": improvements_by_type,
        "invalid_agents": [a["agent_id"] for a in agents.values() if a.get("invalid")],
        "locked_file_change_agents": [a["agent_id"] for a in done if a.get("locked_file_changes")],
        "dirty_agents": [a["agent_id"] for a in done if a.get("dirty")],
    }


def cmd_status(args: argparse.Namespace) -> int:
    state = load_state()
    agents = latest_by_id(read_jsonl(AGENTS_PATH))
    metrics = compute_metrics(state, agents)
    if args.json:
        print(json.dumps(metrics, indent=2, sort_keys=True))
    else:
        print(f"agents={metrics['agents_total']} done={metrics['agents_done']} scored={metrics['agents_scored']} budget={metrics['budget']}")
        print(f"best={metrics['best_score']} by {metrics['best_agent']} direction={metrics['direction']}")
        print(f"families={metrics['family_count']} entropy={metrics['family_entropy']} dominant_share={metrics['dominant_family_share']}")
        print(f"depth_histogram={metrics['depth_histogram']} improvements={metrics['best_score_improvements']}")
        if metrics["locked_file_change_agents"]:
            print(f"locked_file_changes={metrics['locked_file_change_agents']}")
    return 0


def cmd_metrics(args: argparse.Namespace) -> int:
    return cmd_status(args)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("--budget", type=int, default=None)
    p.add_argument("--baseline")
    p.add_argument("--direction", choices=["maximize", "minimize"], default="maximize")
    p.add_argument("--explorer-runtime", default="devin")
    p.add_argument("--optimizer-runtime", default="devin")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("branch")
    p.add_argument("--name", required=True)
    p.add_argument("--parents", nargs="*", default=[])
    p.set_defaults(func=cmd_branch)

    p = sub.add_parser("spawn")
    p.add_argument("--agent-id")
    p.add_argument("--type", required=True, choices=["explorer", "optimizer"])
    p.add_argument("--branch", required=True)
    p.add_argument("--parents", nargs="*", default=[])
    p.add_argument("--parent-agent")
    p.add_argument("--family")
    p.add_argument("--wave", type=int)
    p.add_argument("--depth", type=int)
    p.add_argument("--context")
    p.add_argument("--context-file")
    p.add_argument("--runtime", choices=["devin", "agy", "aider", "sim"])
    p.add_argument("--aider-backend", default=str(Path.home() / ".local/bin/local-aider"))
    p.add_argument("--run", action="store_true")
    p.add_argument("--no-resume", action="store_true")
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_spawn)

    p = sub.add_parser("collect")
    p.add_argument("--agent-id", required=True)
    p.add_argument("--session-id")
    p.add_argument("--exit-code", type=int)
    p.add_argument("--eval-cmd")
    p.add_argument("--eval-timeout", type=int, default=300)
    p.add_argument("--family")
    p.add_argument("--summary")
    p.add_argument("--invalid-reason", help="mark run invalid (e.g. objective hacking); excluded from metrics")
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("status")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("metrics")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_metrics)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
