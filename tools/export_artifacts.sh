#!/usr/bin/env bash
# Export public artifacts for github.com/tommyalba/swarm-research.
# The live pilot-* repos and eval/runs*/*/ dirs are themselves git repos
# (worktree isolation is the experiment); git cannot track files inside
# nested repos, so we export their evidence files here instead.
# Bundles preserve full agent-commit history for the five pilot repos.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD

PILOTS="pilot-repo pilot2-repo pilot2-fixed pilot3-repo pilot3-fixed pilot4-serial pilot5-steered pilot6-steered pilot7-reactive"
for p in $PILOTS; do
  dest="artifacts/$p"
  rm -rf "$dest"; mkdir -p "$dest"
  for f in prompt.md solution.py findings.md shepherd-log.md; do
    [ -f "$p/$f" ] && cp "$p/$f" "$dest/"
    [ -f "$p/swarm/$f" ] && cp "$p/swarm/$f" "$dest/"
  done
  [ -d "$p/swarm" ] && cp -r "$p/swarm" "$dest/swarm-tmp" && mv "$dest/swarm-tmp" "$dest/swarm" 2>/dev/null || true
  rm -rf "$dest/swarm/logs/__pycache__" 2>/dev/null || true
  [ -d "$p/task-eval" ] && cp -r "$p/task-eval" "$dest/task-eval"
  git -C "$p" bundle create "$ROOT/artifacts/bundles/$p.bundle" --all >/dev/null 2>&1 \
    && echo "bundle: $p" || echo "WARN: bundle failed for $p"
done

# Sim runs: export per-run ledgers + results (skip .git/.worktrees)
for runs in eval/runs*/; do
  rname=$(basename "$runs")
  for run in "$runs"*/; do
    [ -d "$run" ] || continue
    name=$(basename "$run")
    dest="artifacts/sim-runs/$rname/$name"
    mkdir -p "$dest"
    for f in findings.md prompt.md solution.json; do
      [ -f "$run/$f" ] && cp "$run/$f" "$dest/"
    done
    [ -d "$run/swarm" ] && cp -r "$run/swarm" "$dest/swarm"
  done
done
echo "export complete: $(find artifacts -type f | wc -l) files, $(du -sh artifacts | cut -f1)"
