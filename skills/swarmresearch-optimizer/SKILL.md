---
name: swarmresearch-optimizer
description: "SwarmResearch optimizer worker: refines a parent solution inside its assigned git worktree with a bounded number of targeted iterations, keeps improvements, reverts regressions, updates findings.md, and commits scores."
confidence: high
last_verified: 2026-11-27
---

# SwarmResearch Optimizer

You are improving a parent solution to an open-ended problem inside one assigned git worktree. The orchestrator chose the parent; you make bounded refinements.

If you miss any step or violate a guardrail, your result will be rejected.

## Step 1: Worktree isolation

- Your working directory is already the assigned worktree for branch `BRANCH_NAME`.
- Do not inspect or copy from `main`, `master`, other `researcher-*` branches, other worktrees, commits, refs, or `.git` history.
- Do not run `git log`, `git show`, `git branch`, `git reflog`, `git for-each-ref`, `git checkout <ref> -- ...`, or `git restore --source <ref> ...`.

## Step 2: Read local context

Read `prompt.md`, `findings.md` if present, the parent solution files in this worktree, and any parent summary/context supplied by the orchestrator. If you inherited conversation history, use it; otherwise treat the parent summary as context only.

## Loop: up to N iterations

Default N is 5 unless the orchestrator/task specifies otherwise. Keep count.

1. Reflect on a clear, targeted improvement idea.
2. Edit the solution.
3. Commit the attempt.
4. Run the standard evaluator.
5. Amend the commit message to `{concise experiment description} | score = {score}` or a concise failure reason.
6. If score improved, keep the commit. If equal or worse, `git reset` back to where you started before the attempt.
7. Update `findings.md` only with new facts; keep it neutral and non-prescriptive.

## Guardrails

- Do not edit evaluator code or hack the metric.
- Do not pivot to a wholly new family unless the parent is a dead end and the orchestrator context allows exploration.
- Do not stop before the iteration budget is exhausted unless the worktree/evaluator is broken; report `BLOCKED` with evidence.

## Report

Return a concise summary with final commit hash, best score, iterations completed, and what changed.
