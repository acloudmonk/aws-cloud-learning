# Start the AWS learning course

## Set up your practice repository

Install Git and use PowerShell for the commands in this course. You need a GitHub account to practice pull requests. On GitHub, fork the course repository into your own account and keep the name `aws-cloud-learning`. Replace `YOUR-GITHUB-USERNAME` with your GitHub username before running these commands. [GitHub guide to forking a repository](https://docs.github.com/en/pull-requests/how-tos/work-with-forks/fork-a-repo)

```powershell
git clone https://github.com/YOUR-GITHUB-USERNAME/aws-cloud-learning.git
Set-Location aws-cloud-learning
git remote -v
```

You are now at the repository root, the directory containing `README.md` and `labs`. Verify that `origin` points to your fork for fetch and push.

If Git has no commit identity, set it for this checkout with `git config user.name "Your Name"` and `git config user.email "YOUR-COMMIT-EMAIL"`. Use the commit email you chose in GitHub settings, such as its provided `noreply` address.

## Open a practice pull request

1. Run `git switch -c lab/practice-notes` from your local `main`. Create `learning-notes.md` at the repository root and add a short note about what you want to learn. Use synthetic examples in anything you publish.
2. Run `git status --short`, then `git add -- learning-notes.md`. Review `git diff --cached`, run `git diff --cached --check`, and commit with `git commit -m "Add practice learning notes"`.
3. Run `git push -u origin HEAD`. In GitHub, enable the existing workflow from your fork's **Actions** tab if GitHub prompts you to. Open a pull request with **your fork** as the base repository, `main` as the base branch, and `lab/practice-notes` as the compare branch. Check the repository shown on both sides before submitting.
4. Review **Files changed** and the available **Checks** before merging into your fork. If Actions is unavailable, mark hosted checks pending and revisit them in Lab 09. For later branches, return to `main` and run `git pull --ff-only origin main` after each merge. [Contribution guide](../CONTRIBUTING.md) · [GitHub guide to choosing PR branches](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request-from-a-fork)

Keep AWS keys, credentials, raw CLI output, and account screenshots outside the repository. Review the staged diff before each commit and use the repo's existing [ignore rules](../.gitignore) for local configuration.

## Install tools as you reach them

| When | What to prepare |
| --- | --- |
| Start | Git, PowerShell, a text editor, and GitHub for PR practice. |
| Lab 01 live work | AWS CLI v2 and an authorized learning account or sandbox identity. Check access, billing permissions, and budget guidance in [Lab 01](../labs/01-account-and-cli/README.md). |
| Before Lab 07 | Python 3.12 and the AWS SAM CLI for local tests and builds. Check `python --version` and `sam --version`. Install any dependencies when the lab asks for them. [Lab 07 setup](../labs/07-sam-and-cloudformation/README.md#prerequisites) |
| Lab 09 hosted checks | GitHub Actions enabled on the practice repository. The checks run without AWS credentials. [Lab 09](../labs/09-capstone-quality-checks/README.md) |
| Lab 14 local containers | Docker running Linux containers and Docker Compose. Use the tabletop design option if Docker is unavailable. [Lab 14 setup](../labs/14-container-database-architecture/README.md#prerequisites) |
| Lab 17 local restore | Python 3.12 for the standard-library SQLite drill. [Lab 17](../labs/17-backup-restore-and-disaster-recovery/README.md) |

## Work through the course

1. Follow [Beginner · Labs 01–08](roadmap.md), [Advanced · Labs 09–14](advanced-roadmap.md), and [Expert · Labs 15–18](expert-roadmap.md). Each roadmap ends with a stage checklist. The advanced and expert stages are self-paced.
2. Before each lab, check its prerequisites and [practice mode](../labs/README.md#lab-sequence). Read the linked guides, then run the steps your access and tools allow. For live exercises, check the expected cost and cleanup instructions before creating anything.
3. Record what you observed and where you verified it. Label local results, live results, and tabletop predictions. Mark a check **pending** if you still need access or tools, or **skipped** if you chose to omit an optional exercise. If you created resources, verify their cleanup.
4. Submit your own [Lab 18 Well-Architected review](../labs/18-well-architected-review/README.md) on a feature branch for manual review. Link your evidence, keep open checks visible, and record review feedback. Use the [sample review](../labs/18-well-architected-review/sample-review.md) to see what the finished deliverable looks like.
