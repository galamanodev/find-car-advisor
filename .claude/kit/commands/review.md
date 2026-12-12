---
description: Five-axis review of the branch in a fresh context; findings go to sdlc/<branch>/review.md
---

Invoke `sdlc:code-review-and-quality`. Paths come from `sdlc:sdlc-artifacts`.

1. **Scope.** The branch diff against its base (`git diff $(git merge-base HEAD <default>)`),
   plus `spec.md` and `plan.md`.
2. **Fresh eyes.** Run the review in the `code-reviewer` agent, so the reviewer doesn't
   inherit the author's reasoning. Give it the diff, the spec and the plan. Ask for five
   axes: correctness (including alignment with the spec), readability, architecture,
   security and performance. Each finding needs a severity (Critical, Required,
   Optional or Nit, as the `code-reviewer` agent defines them), a `file:line` and a concrete fix.
3. **Record.** Write the findings to `$DIR/review.md` as a table with a Status column, all
   starting as `open`.
4. **Confirm.** Check each finding against the code before presenting it. Set the ones the
   code disproves to `rejected: <reason>`.
5. **Decide together.** Present the confirmed findings and ask which to fix. Fix each chosen
   one in its own commit, re-run the tests, and set its status to `fixed` or
   `won't fix: <reason>`.
6. **Lessons.** Don't propose rule changes here. `/sdlc:pr` runs `sdlc:self-improve` on the
   fixed findings and the simplify commits.
7. Tick `/sdlc:review` in the coverage checklist, for example
   `5 findings: 3 fixed, 1 won't fix, 1 rejected`, and commit `review.md` and `plan.md` as
   `docs(sdlc): review for <feature>`.
