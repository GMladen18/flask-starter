---
name: review
description: Help a student review a teammate's pull request on GitHub, explain the changes in plain words, check the tests, then approve and merge it into main or ask for changes. Use when the student says "review", "check the pull requests", "approve", "merge" or "what did my teammates send?".
---

# Review a teammate's work

`main` is protected: a pull request reaches it only when the GitHub tests pass and a teammate (not the author) approves it. This skill helps any teammate (usually the product owner) do that. Use plain words, in the language noted in `PROJECT.md`. The student decides; you explain and carry out their decision.

## Steps

1. Find the team repo from `git remote get-url origin` (`<owner>/<repo>`). Always pass `--repo <owner>/<repo>` to `gh`, never the template it was forked from.
2. Check `gh auth status`. Without `gh`, explain how to do it on the website instead: the repo's **Pull requests** tab -> open one -> **Files changed** -> **Review changes** -> *Approve* -> **Merge pull request**. You can still explain a pull request if they paste its link. Stop.
3. List open pull requests: `gh pr list --repo <owner>/<repo> --state open --json number,title,author,headRefName,reviewDecision`. None: say so and stop. Several: show them as a short list (title, who, tests status) and ask which one.
   If the student is the author, say they cannot approve their own work; a teammate must.
4. Explain the pull request, in plain words: `gh pr view <n> --repo <owner>/<repo>`, `gh pr diff <n> --repo <owner>/<repo>`.
   - What it adds or changes, as the user of the app would see it.
   - Which areas it touches (pages and design, data and logic, tests, plan), and whether it touches another role's files.
   - Anything to worry about, briefly: missing tests, secrets or local files (`.env`, `*.sqlite`, `settings.local.json`), rules in `.claude/rules/` broken, the look not following `DESIGN.md`, the build plan in `PROJECT.md` changed unexpectedly.
5. Ask for the decision:
   - **Approve and merge:** `gh pr review <n> --repo <owner>/<repo> --approve --body "<short thanks / note>"`, then (tests green) `gh pr merge <n> --repo <owner>/<repo> --merge`. Use `--merge` only: no squash or rebase (students keep reusing their branches), no `--admin`, no `--delete-branch`.
   - **Ask for changes:** write kind, concrete feedback with them, then `gh pr review <n> --repo <owner>/<repo> --request-changes --body "<feedback>"`.
   - **Just comment:** `gh pr review <n> --repo <owner>/<repo> --comment --body "<comment>"`.
6. After a merge, tell them: the work is now in `main`; everyone (including the author) should run `/sync`.

## Rules

- Never approve or merge without the student's explicit decision, and never approve a pull request the student wrote themselves.
- Never bypass the protection (`--admin`), force-push, or delete branches.
- If merging fails because the branch is out of date or has conflicts, ask the author to run `/sync` and `/save`; do not fix it on their branch.
