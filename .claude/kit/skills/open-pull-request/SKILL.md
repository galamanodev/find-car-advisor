---
name: open-pull-request
description: Closes the feature (ROADMAP, BACKLOG, docs), checks the SDLC gates for the current branch and updates the branch's draft pull request with the evidence, or writes the PR description to sdlc/<branch>/pr.md when no PR can be opened. Use when the user runs /sdlc:pr or asks to open, raise or prepare a pull request.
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
3. **Close the feature.** Before the gates:
   - Tick this feature in `ROADMAP.md`.
   - Sort the new items in `BACKLOG.md` by the rules at its top. When this is the last
     feature of its milestone, sort the waiting items too.
   - When this is the last feature of the version, remind the user to check the section
     "מתי ה-MVP גמור" in `docs/product.md`.
   - If this feature changed anything written in `docs/product.md`, in
     `docs/architecture.md`, or in the project-structure table in `README.md`, update it.
   - Show the changes and the sorting decisions, then commit them as
     `docs: close <feature>`.
4. **Run the gates.** Find the project's test and lint commands (its `CLAUDE.md`, `README`,
   or CI config) and run them yourself for G4. Append the run to Test evidence. Show the
   gate table.
5. **Decide readiness.**
   - All gates pass: the PR becomes ready.
   - Any gate fails: name the failing gates and ask: fix first (recommended), or keep it a
     **draft** that lists the failures. Never mark a PR ready with a failing gate.
6. **Write the title and body.**
   - Title: conventional-commit style, from the spec's objective, at most 72 characters.
   - Body, in this order:
     - **Why**: the spec's objective, linking `spec.md`.
     - **What changed**: one line per task from `plan.md`.
     - **How it was tested**: the latest Test evidence lines, verbatim.
     - **Gates**: the gate table.
     - **Review**: from `review.md`, what was fixed, deferred and rejected, with reasons.
     - **Out of scope**: the spec's non-goals and any follow-ups.
7. **Choose the repo and base.** The PR goes to the repository `origin` points at:
   `gh repo view --json nameWithOwner,isFork,defaultBranchRef,viewerPermission`. On a fork,
   `gh` would otherwise target the parent, so always pass `--repo <nameWithOwner>` unless the
   user asks for the parent. The base is the branch the user named, else that repo's default
   branch.
8. **Update it.**
   - When `gh auth status` succeeds, `origin` is on GitHub, and `viewerPermission` is
     `WRITE`, `MAINTAIN` or `ADMIN`: the branch already has a draft PR, opened after the
     spec was approved (see the project's `CLAUDE.md`). `git push -u origin HEAD`, find it
     with `gh pr view --repo <nameWithOwner> --json number,url`, write the body to a
     temporary file, then
     `gh pr edit <number> --repo <nameWithOwner> --title "<title>" --body-file <file>`.
     When every gate passed, `gh pr ready <number> --repo <nameWithOwner>`; when a gate
     failed, leave it a draft. Print the PR URL.
   - Otherwise (no GitHub, no `gh`, no network, or no write access to `origin`, as in a
     plain clone of someone else's repo): write `$DIR/pr.md` with the title, base and body,
     and tell the user to paste it into their review tool. Without write access, also say
     why, and that a fork or a copy of their own would let them open a real PR. Never
     create a fork or a repo for them.
9. **Lessons.** Run `sdlc:self-improve` on this branch's fixed review findings and
   simplify commits. Print its lessons in the session right under the PR URL (or the
   `pr.md` note), or `Lessons: none`.
10. **Tick nothing new.** `/sdlc:pr` is not in the coverage list; the PR itself is the evidence.

## Never

- Push to the base branch, force-push, or merge.
- Mark a failing gate as passing, or tick coverage lines for commands that didn't run.
- Pad the body with claims that aren't in the artifacts.
