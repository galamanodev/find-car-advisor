---
name: open-pull-request
description: Checks the SDLC gates for the current branch, closes the feature (ROADMAP, BACKLOG, docs) once they pass, and updates the branch's draft pull request with the evidence, or writes the PR description to sdlc/<branch>/pr.md when no PR can be opened. Use when the user runs /sdlc:pr or asks to open, raise or prepare a pull request.
---

# Open a pull request

A PR is the end of the loop, so it should prove the loop ran. Paths, gates and the coverage
checklist are defined in `sdlc:sdlc-artifacts`.

## Steps

1. **Resolve the folder.** On the default branch or a detached HEAD, stop and ask for a
   feature branch.
2. **Check the working tree.** Run `git status --porcelain`. Uncommitted changes inside
   `$DIR/` are artifacts: commit them as `docs(sdlc): artifacts for <feature>`. Any other
   uncommitted change: show it and ask the user to commit or stash it. Don't commit code on
   their behalf here.
3. **Update from the base.** `git fetch origin`, then merge the base branch (see step 8)
   into this branch. On a conflict, stop and show it to the user. If a decision file this
   branch added has a number that is now taken on the base, renumber it as the project's
   `docs/decisions/README.md` says, fix the links to it (in `spec.md` and elsewhere), and
   commit as `docs(sdlc): renumber decisions for <feature>`.
4. **Run the gates.** Find the project's test and lint commands (its `CLAUDE.md`, `README`,
   or CI config) and run them yourself for G4. Append the run to Test evidence and commit
   `plan.md` as `docs(sdlc): gate run for <feature>`. Show the gate table.
5. **Decide readiness.**
   - Before the PR becomes ready, when the feature changed something a person can see or
     use: give the user the command that runs the app and a short checklist from the spec's
     success criteria and edge cases, and wait for their answer. Fix a bug they find
     test-first, then run the gates again. Log their answer in Test evidence.
   - All gates pass, and the user's own check is done where one is needed: the PR becomes
     ready.
   - Any gate fails: name the failing gates and ask: fix first (recommended), or keep it a
     **draft** that lists the failures. Never mark a PR ready with a failing gate.
6. **Close the feature.** Only when every gate passed. On a re-run, skip what is already
   done.
   - Tick this feature in `ROADMAP.md` (the line named like the heading of `spec.md`),
     and delete this feature's tasks from its section "משימות שמחכות לפיצ'ר".
   - Sort `BACKLOG.md` as its section "מתי ממיינים" says, using the questions at its top.
     Propose a decision for each item, and wait for the person working on the feature to
     decide.
   - When this is the last feature of the version, remind the user to check the section
     "מתי ה-MVP גמור" in `docs/product.md`.
   - If this feature added or changed anything written in `docs/product.md`, in
     `docs/architecture.md`, or in the project-structure table in `README.md`, update it.
   - Show the changes, then commit them as `docs: close <feature>`.
7. **Write the title and body.**
   - Title: keep the draft PR's title, the feature's name from `ROADMAP.md`. Never rename it.
   - Body, in this order:
     - **Why**: the spec's objective, linking `spec.md`.
     - **What changed**: one line per task from `plan.md`.
     - **How it was tested**: the latest Test evidence lines, verbatim.
     - **Gates**: the gate table.
     - **Review**: from `review.md`, what was fixed, deferred and rejected, with reasons.
     - **Closing**: what step 6 changed: the `ROADMAP.md` tick, the `BACKLOG.md` decisions
       with their reasons, new decision files, and doc updates.
     - **Out of scope**: the spec's non-goals and any follow-ups.
8. **Choose the repo and base.** The PR goes to the repository `origin` points at:
   `gh repo view --json nameWithOwner,isFork,defaultBranchRef,viewerPermission`. On a fork,
   `gh` would otherwise target the parent, so always pass `--repo <nameWithOwner>` unless the
   user asks for the parent. The base is the branch the user named, else that repo's default
   branch.
9. **Update it.**
   - When `gh auth status` succeeds, `origin` is on GitHub, and `viewerPermission` is
     `WRITE`, `MAINTAIN` or `ADMIN`: the branch already has a draft PR, opened after the
     spec was approved (see the project's `CLAUDE.md`). First find it with
     `gh pr view "$BRANCH" --repo <nameWithOwner> --json number,url,isDraft,baseRefName`.
     If there is none, stop and tell the user to open it as the project's `CLAUDE.md` says,
     in its section "התחלת פיצ'ר". Never create one here. Then `git push -u origin HEAD`,
     write the body to a temporary file, and run
     `gh pr edit <number> --repo <nameWithOwner> --body-file <file>`.
     When every gate passed, `gh pr ready <number> --repo <nameWithOwner>`; when a gate
     failed, leave it a draft. Print the PR URL.
   - Otherwise (no GitHub, no `gh`, no network, or no write access to `origin`, as in a
     plain clone of someone else's repo): write `$DIR/pr.md` with the title, base and body,
     and tell the user to paste it into their review tool. Without write access, also say
     why, and that a fork or a copy of their own would let them open a real PR. Never
     create a fork or a repo for them.
10. **Lessons.** Run `sdlc:self-improve` on this branch's fixed review findings and
    simplify commits. Print its lessons in the session right under the PR URL (or the
    `pr.md` note), or `Lessons: none`.
11. **Tick nothing new.** `/sdlc:pr` is not in the coverage list; the PR itself is the evidence.

## Never

- Push to the base branch, force-push, or merge the PR.
- Mark a failing gate as passing, or tick coverage lines for commands that didn't run.
- Pad the body with claims that aren't in the artifacts.
