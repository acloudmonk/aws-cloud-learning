# Lab 09 · Run capstone quality checks in GitHub Actions

## Goal

Use continuous integration (CI) to run the [inventory API](../08-serverless-inventory-api/README.md) tests and verify that its SAM template builds before a pull request is merged.

## Prerequisites

- Complete Lab 08's local checks and have Python 3.12 and the AWS SAM CLI available.
- Use a GitHub repository with Actions enabled and permission to open a pull request. The hosted job uses GitHub Actions runner time. It needs no AWS account and creates no cloud resources.

## Steps

1. Read the [workflow](../../.github/workflows/capstone-checks.yml). It runs on pull requests targeting `main`. Identify the checkout, Python setup, unit test, template lint, and build steps.
2. Identify the workflow's trust boundary. It uses a read-only repository token with checkout credential persistence disabled. The actions are pinned to commit SHAs. The job has no deployment step or AWS credentials. The lint command uses `us-east-1` for regional template rules.
3. To reproduce the checks locally from the repository root, run the commands below. Install the pinned test dependency in your active virtual environment if it is missing.

   ```powershell
   Set-Location labs/08-serverless-inventory-api
   python -m pip install boto3==1.42.59
   python -B -m unittest discover -s tests -v
   sam validate --lint --template-file template.yaml --region us-east-1
   sam build --template-file template.yaml
   ```

4. Add a sanitized note about your local results on a feature branch. Open a PR against `main` in your practice repository and select **Checks → Capstone checks**. Open the job for `labs/08-serverless-inventory-api` and find the unit test results, the valid SAM template message, and **Build Succeeded**. Review any additional lab jobs before merging. If you cannot run Actions, record your local results and mark hosted verification pending. [Practice PR setup](../../docs/start-here.md#open-a-practice-pull-request)

## Validation

- [ ] I can explain why the PR workflow performs no AWS deployment.
- [ ] I verified that the unit tests, lint, and build passed in the PR's check run, or recorded my local results and marked hosted verification pending.
- [ ] I reviewed the diff and understand what still requires live verification, including API authorization and deployment behavior.

## Troubleshooting

- A test failure names the failing case. Reproduce it with the local unit test command and compare the actual result with the expected response.
- A lint failure usually identifies a template line or resource. Fix that issue and rerun lint before rebuilding.
- If the check is missing, confirm the PR targets `main` and that GitHub Actions is enabled for the repository.

## Cleanup

The hosted runner is discarded after the job. Local SAM artifacts are in the ignored `.aws-sam/` folder. Remove those generated artifacts when you no longer need them.

## References

- [Build and test Python with GitHub Actions](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [Validate a SAM template](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-validate.html)
- [How to use GitHub Actions · GitHub for Beginners on YouTube](https://www.youtube.com/watch?v=BQrohJ3PT7I)
