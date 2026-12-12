---
description: Check the SDLC gates, close the feature once they pass, and update the branch's draft pull request with the evidence, or write sdlc/<branch>/pr.md when no PR can be opened
argument-hint: "[base branch]"
---

Invoke `sdlc:open-pull-request`. The base branch is `$ARGUMENTS` when given,
otherwise the repository's default branch.
