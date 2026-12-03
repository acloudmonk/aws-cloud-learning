# Contributing

## Work on a branch

Start each lab, documentation update, or fix from the latest `main` and give it a descriptive branch name.

```powershell
git switch main
git pull --ff-only origin main
git switch -c lab/01-account-and-cli
```

Before committing, check `git status --short`, stage specific files, then read `git diff --cached` and run `git diff --cached --check`. Use a clear commit message, push the feature branch with `git push -u origin HEAD`, and open a pull request targeting `main`.

Review the PR's **Files changed** and validation notes manually before merging. Request an independent reviewer when one is available. Keep each PR focused on one lab or related change and delete its feature branch after merging.

Open the **Checks** tab and review the **Capstone checks** results as part of that manual review. The workflow lints the selected lab templates, tests and builds the Lambda applications, and runs the Lab 14 container exercise. [Lab 09](labs/09-capstone-quality-checks/README.md) shows how to read the results and reproduce failures.

## Keep credentials out of GitHub

- Use temporary credentials through an [IAM Identity Center CLI profile](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html) when available, and use IAM roles for AWS workloads. Keep AWS profiles and credential files in your home directory.
- Use synthetic data and placeholders in tracked examples. Exclude real keys, tokens, passwords, private keys, session output, and sensitive screenshots from commits, PRs, issues and logs.
- Keep local configuration and generated infrastructure state covered by [`.gitignore`](.gitignore). Ignore rules apply to untracked files, so check the staged diff every time. GitHub push protection checks supported patterns and complements manual review. [GitHub push protection](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
- If a secret is exposed, revoke or rotate it immediately and review activity using the affected credentials. Then remove the secret from the relevant files and history. [GitHub guidance on removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
