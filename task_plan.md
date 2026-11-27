# SwarmResearch implementation plan

Goal: implement the adaptive fan-out idea from arXiv:2607.02807 in this ecosystem, with enough instrumentation to verify the paper's claims and test robustness.

## Claims to verify

1. Orchestrator-guided adaptive scaling beats optimal fixed width×depth scaling.
2. Branch-per-agent + local context increases high-level exploration and reduces premature convergence.
3. Explorer/optimizer separation works: explorers find new families, optimizers refine promising parents.
4. Shepherd steering via parent selection, agent type, and minimal non-prescriptive context improves outcomes without prescribing ideas.
5. Results are robust across seeds/tasks, or variance is measured honestly.

## Design

- `swarmctl.py`: file-based harness for swarm workspaces. Manages git branches/worktrees, append-only agent/event ledgers, score/LOC/family metrics, fixed vs adaptive schedulers for simulated runs, and live-run helpers for Devin/agy/aider runtimes.
- `skills/`: adapted SwarmResearch skills for this environment. Devin `run_subagent` is primary; `agy` is the headless CLI path when session resume/conversation IDs are available.
- `eval/`: deterministic synthetic landscape + simulated agent policies to validate the harness and scheduler before spending live-agent budget; toy live tasks with locked evaluators for pilot runs.

## Phases

- **Status:** in_progress — scaffold project and plan files.
- Extract paper claims and official skills. **Status:** complete.
- Implement `swarmctl.py` core: init/branch/spawn/collect/status/metrics/sim.
- Implement adapted skills and install into `~/.agents/skills/` + Devin symlink.
- Build synthetic eval and run smoke tests.
- Define live pilot protocol and run if budget allows.
- Write RESULTS.md with verified/refuted/untested claims.
