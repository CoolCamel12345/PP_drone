# Claude Code Instructions — PP Drone

@AGENTS.md

The imported `AGENTS.md` is authoritative: its authority gates, engineering rules, and approval workflow apply to Claude Code and every subagent without exception.

## Session Start / End

- **Start:** read `SESSION_HANDOFF.md` first (project scope, rules, current state, next steps), then `PROJECT_STATUS.md`. Do not ask the project lead to re-explain the simulation.
- **End:** when the project lead says they are quitting, or after a milestone, update the "Current state" and "Next steps" sections of `SESSION_HANDOFF.md` and the snapshot in `PROJECT_STATUS.md`, then commit.

## Multi-Agent & Obsidian Coordination

- **Check before editing.** Read `PROJECT_STATUS.md` before modifying any file, to avoid conflicting with Codex or another active agent. If a file or task is claimed by another agent, work elsewhere or record the blocker.
- **Log subagent work.** Each subagent that is actually launched keeps a scratchpad at `agents/<role-name>.md` (structure in `agents/README.md`). Update it as status changes; mark it complete when the agent finishes.
- **Keep `PROJECT_STATUS.md` a concise snapshot.** It is not an activity log. List only agents that were actually launched and whose status is known; never list proposed or unlaunched agents as active, and record "no active agents" when none are running. Detailed notes belong in `agents/`.
- **Obsidian.** The repository doubles as an Obsidian vault. Use relative Markdown links or `[[wikilinks]]` between documents and requirement IDs so they appear in Graph View. `.obsidian/` and `CLAUDE.local.md` are local-only and not committed.
- Do not modify `MISSION.md`, `REQUIREMENTS.md`, or `TEST_PLAN.md` without an explicit request from the project lead; draft proposals instead.
