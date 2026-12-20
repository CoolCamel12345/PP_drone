# Agent Scratchpads

One file per launched subagent: `agents/<role-name>.md` (kebab-case, e.g. `agents/controls-engineer.md`). These are working notes, not controlled documents. Only record agents that were actually launched. Summaries of active work go in [[PROJECT_STATUS]]; approvals stay with the project lead.

Link generously so Obsidian's Graph View connects each scratchpad to the documents it touches: use `[[REQUIREMENTS]]`, `[[ARCHITECTURE]]`, `[[DESIGN_DECISIONS]]`, `[[TEST_PLAN]]`, and requirement IDs such as `PERF-003`.

## Template

```markdown
# <Role name>

**Role:** one sentence on the assignment and scope.
**Linked requirement IDs:** [[REQUIREMENTS]] — e.g. SW-001, PERF-003
**Status:** not started | in progress | blocked | complete — updated YYYY-MM-DD
**Launched by / session:** who started it, and when

## Findings / Drafts
- Verified facts, estimates, and assumptions kept separate; cite sources.
- Draft text is labelled "proposed" until approved by the project lead.
- Links to produced files, e.g. [[Simulation/MATLAB/README]].

## Blockers
- Specific blocker, what depends on it, who can resolve it. "None" if clear.
```

## Rules
- Update the scratchpad when status changes; set Status to complete when done.
- Do not claim approvals, passed tests, or flight results without retained evidence.
- Remove or archive the file's entry from `PROJECT_STATUS.md` when the agent finishes.
