# Contributing

## Work on a branch

Start each lab, documentation update, or fix from the latest `main` and give it a descriptive branch name.

```powershell
git switch main
git pull --ff-only origin main
git switch -c lab/01-account-and-cli
```

Before committing, check `git status --short`, stage specific files, then read `git diff --cached` and run `git diff --cached --check`. Use a clear commit message, push the feature branch with `git push -u origin HEAD`, and open a pull request targeting `main`.

Review the PR's **Files changed** and validation notes manually before merging. Request an independent reviewer when one is available. Keep each PR focused on one lab or related change.

Open the **Checks** tab and review the **Capstone checks** results as part of that manual review. The workflow lints the selected lab templates, tests and builds the Lambda applications, and runs the Lab 14 container exercise. [Lab 09](labs/09-capstone-quality-checks/README.md) shows how to read the results and reproduce failures.

## Remove the GitHub source branch after merging

After a PR is manually merged into `main`, the source branch should be removed. GitHub's repository setting **Automatically delete head branches** handles eligible branches after merge. The setting applies repository-wide. For a PR from a fork, the fork's setting and the merger's write access to the fork determine whether GitHub can delete the branch. If an eligible branch remains, verify that it contains no later commits and use **Delete branch** on the merged PR if you have permission. [GitHub automatic branch deletion](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches)

## Required local cleanup after merging

On GitHub, confirm that the PR for your feature branch is marked **Merged** and that its base branch was `main` in the repository configured as `origin`. If you worked in a fork, check the PR in that fork. Find the full SHA of the merge result in the PR. Run these commands from the repository root.

```powershell
$featureBranch = Read-Host 'Local feature branch from the merged PR'
$prMergeCommit = Read-Host 'Full merge result SHA shown on GitHub'
if ($prMergeCommit -notmatch '^[0-9a-f]{40}$') { throw 'Enter the full GitHub commit SHA.' }

$pendingChanges = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $pendingChanges) {
    throw 'Preserve your staged, unstaged, or untracked work before continuing.'
}

git fetch origin main
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch origin/main.' }

git merge-base --is-ancestor $prMergeCommit refs/remotes/origin/main
if ($LASTEXITCODE -ne 0) { throw 'The PR merge result is not confirmed on origin/main.' }

git merge-base --is-ancestor "refs/heads/$featureBranch" refs/remotes/origin/main
if ($LASTEXITCODE -ne 0) { throw 'The local branch has commits not confirmed on origin/main. Keep it for review.' }

git switch main
if ($LASTEXITCODE -ne 0) { throw 'Could not switch to main.' }
git merge --ff-only origin/main
if ($LASTEXITCODE -ne 0) { throw 'Could not fast-forward local main.' }
git branch -d -- $featureBranch
if ($LASTEXITCODE -ne 0) { throw 'Git refused deletion. Keep the branch for review.' }
```

The branch-tip check protects commits made locally after you pushed the PR. Squash or rebase merges can change commit IDs, so this check may stop even when GitHub shows the PR as merged. If a check fails, keep the local branch and inspect its commits before proceeding. [Git ancestry checks](https://git-scm.com/docs/git-merge-base) · [Git branch deletion](https://git-scm.com/docs/git-branch)

## Keep credentials out of GitHub

- Use temporary credentials through an [IAM Identity Center CLI profile](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html) when available, and use IAM roles for AWS workloads. Keep AWS profiles and credential files in your home directory.
- Use synthetic data and placeholders in tracked examples. Exclude real keys, tokens, passwords, private keys, session output, and sensitive screenshots from commits, PRs, issues and logs.
- Keep local configuration and generated infrastructure state covered by [`.gitignore`](.gitignore). Ignore rules apply to untracked files, so check the staged diff every time. GitHub push protection checks supported patterns and complements manual review. [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
- If a secret is exposed, revoke or rotate it immediately and review activity using the affected credentials. Then remove the secret from the relevant files and history. [GitHub guidance on removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
