---
name: self-improve
description: After review findings and simplify fixes land, asks what was missing that let each mistake happen, and proposes a lesson where it reaches everyone it applies to (this kit, the product repo, or the engineer's own setup), preferring a deterministic check over text. Use inside /sdlc:pr once the PR is open or pr.md is written, or on its own after any review or cleanup pass, such as a review agent's findings or a human's PR comments.
---

# Self-improve after review

A review that only fixes the code leaves the next agent free to make the same mistake. This
step asks what was missing when the code was written, and proposes the fix to that, in the
place where it reaches everyone it is true for. Paths come from `sdlc:sdlc-artifacts`.

## Input

- The findings in `$DIR/review.md` with status `fixed`.
- The changes in this branch's `refactor:` commits from `/sdlc:code-simplify`. Each
  simplification counts as a finding: code that needed simplifying was written that way for
  a reason.

Run on its own, the input is the review or cleanup pass the engineer points to, limited to
the findings that were confirmed against the code and fixed.

## 1. Keep the findings worth a lesson

A finding is worth a lesson only when all three hold:

- It would have shipped a bug, caused rework, or left the code harder to read or change.
- The cause was missing context: a rule that doesn't exist, is unclear, or sits where the
  agent didn't look. A one-off slip is not a lesson.
- It would plausibly happen again on another diff.

Nits, typos and matters of taste never qualify. "No lessons" is a valid result, and most
runs end there.

## 2. Ask what was missing

For each finding you keep, write one sentence naming what was missing when the code was
written, for example "nothing told the agent that types also need a reuse search" or "the
rule is in the testing skill, but its description doesn't mention hooks, so it never
loaded". The lesson fixes that gap, not the symptom.

## 3. Pick the target

Use the widest scope the lesson is true for:

1. **This kit:** true for every repo that uses it. The target is in
   `haco29/agentic-sdlc`: its CI (`.github/workflows/validate.yml`), or a command or skill
   named by its repo path, such as `commands/review.md`. Read it from the kit's default
   branch (`gh api -H "Accept: application/vnd.github.raw" repos/haco29/agentic-sdlc/contents/<path>`),
   or the working tree when you are in that repo: the installed copy can be older. When
   neither works, read the installed copy and say it may be stale. Include a version bump in
   `.claude-plugin/plugin.json` and `marketplace.json`.
2. **The repo:** true for everyone working in this repo. The target is a check the repo
   runs (CI, a lint rule, a hook, a test), or a skill under `.claude/skills/`, a new one
   when no existing skill fits.
3. **The engineer:** true for one person's way of working. The target is their own setup:
   a check it runs, or their user-level `CLAUDE.md` (`~/.claude/CLAUDE.md`, or the one
   under `CLAUDE_CONFIG_DIR` when that is set).

Always prefer a deterministic check over text, at any of the three targets: if the rule
can be enforced by something that runs on its own and fails when the rule is broken,
propose that, using a mechanism the target already has. The next agent can't skip it. Add
text only for what no check can catch. Never propose a per-skill line in `AGENTS.md`.

## 4. Read the target first

Group the lessons by target and merge those that would land in the same place. Then read
each target, and the siblings that could already hold the rule, once:

- **Not there:** propose the addition.
- **Already there:** don't repeat it. It was missed because it wasn't findable or wasn't
  enforced, so propose fixing that, such as a check or a sharper skill description. If
  neither would help, drop the lesson.

## 5. Report

For each lesson:

```text
LESSON <n> (<kit | repo | personal>)
Where: <file path> · <section or anchor>
Add:   <the exact text, rule or config to add>
Why:   <the finding, in one line, and what was missing>
```

Write the Add text in the target's own style. Keep tickets, PR numbers and people's names
out of it; those belong in the Why line. With no lessons, report `Lessons: none`.

## Rules

- **Session only.** Print lessons in the session. Never put them in a PR body, `pr.md` or
  any other artifact: personal lessons don't belong where reviewers read, and kit or repo
  lessons are follow-ups, not part of this PR's change.
- **Propose, don't apply.** Apply a lesson only when the engineer says yes to it in this
  session. In the current repo, cut its own branch from the default branch in a separate
  worktree: `git fetch origin "$DEFAULT"`, then
  `git worktree add --no-track -b <type>/<slug> <path> origin/$DEFAULT` (with no remote,
  skip the fetch and use `$DEFAULT`). Make one commit there, and give the engineer the
  branch. Never commit a lesson on the PR's branch, and
  don't push it. Anywhere else, apply it only where the engineer says.
- **Unattended runs report only.** When no one is there to say yes, print the lessons and
  apply none.
