# Lab 10 · Deploy to a sandbox with GitHub OIDC

## Goal

Use a manually triggered GitHub Actions workflow to deploy the [inventory API](../08-serverless-inventory-api/README.md) with short-lived AWS credentials. Then select a reviewed earlier commit and verify that the same workflow can redeploy it.

## Prerequisites

- Complete [Lab 09](../09-capstone-quality-checks/README.md). You can review the workflow and trust policy offline and mark the deployment and rollback checks as pending.
- For the live exercise, use an approved sandbox in a standard AWS commercial Region. You'll need a GitHub repository administrator to set up the environment and an AWS administrator to provision the provider, roles, and artifact bucket. Work through the [Lab 08 cost references](../08-serverless-inventory-api/README.md#prerequisites) before deploying. CloudFormation creates the application and its supporting resources when the run is approved.

## Steps

### 1. Set the GitHub deployment boundary

In the repository's **Settings → Environments**, create `aws-sandbox`. Under deployment branches and tags, select **Selected branches and tags** and add a branch rule for exactly `main`. Add a separate deployment reviewer if one is available. Confirm the branch restriction before enabling the AWS trust policy. The workflow requests an environment-scoped OIDC token, so the branch rule is what limits which Git refs may use that environment. [GitHub deployment environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)

### 2. Prepare the AWS roles and private artifact bucket

In sandbox IAM, create or reuse the OIDC provider at `https://token.actions.githubusercontent.com` with audience `sts.amazonaws.com`. Create the GitHub deployment role with **Web identity** trust. In this example, replace `111122223333` with the sandbox account ID. Use the exact subject for your repository and environment. This repository was renamed after GitHub's immutable-subject rollout, so the example includes its public GitHub owner and repository IDs. [GitHub OIDC subject formats](https://docs.github.com/en/actions/reference/security/oidc#immutable-subject-claims)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:acloudmonk@49566909/aws-cloud-learning@1185960236:environment:aws-sandbox"
        }
      }
    }
  ]
}
```

If you use your own copy of the repository, replace the subject with its exact owner, repository, IDs where applicable, and environment name. Keep the subject comparison exact. [Configure GitHub OIDC for AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

Create a dedicated private, unversioned S3 artifact bucket in the stack's Region using [Lab 02](../02-private-s3-bucket/README.md#1-create-the-bucket-in-the-aws-console). Keep Block Public Access on. Review the [capstone template](../08-serverless-inventory-api/template.yaml) with the sandbox administrator and have them scope the two roles to these operations.

| Role | Permissions to review |
| --- | --- |
| GitHub deployment role | Check the artifact bucket and read or upload objects under `aws-learning-lab-10/`. Create, inspect, execute, and delete CloudFormation change sets for the `aws-learning-lab-10` stack, and read its stack status and events. Allow `iam:PassRole` only for the CloudFormation service role with `iam:PassedToService` set to `cloudformation.amazonaws.com`. |
| CloudFormation service role | Trust `cloudformation.amazonaws.com`. Read the lab artifacts and manage the stack's API Gateway API, Lambda function, DynamoDB table, log group, and Lambda execution role. Scope IAM management and `iam:PassRole` to the lab's Lambda role. Retain access for stack cleanup. |

Review dependent actions and resource scopes in the sandbox's IAM policy before using the workflow. Limit who can update the lab stack because CloudFormation continues to use its attached service role on later operations. [CloudFormation service roles](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-iam-servicerole.html) · [CloudFormation permissions reference](https://docs.aws.amazon.com/service-authorization/latest/reference/list_awscloudformation.html)

### 3. Add environment configuration

In GitHub's `aws-sandbox` environment, add the following entries. Account and resource identifiers stay in environment secrets for this public repository. AWS access keys, session tokens, and OIDC tokens are never entered here.

| Name | Type | Value |
| --- | --- | --- |
| `AWS_REGION` | Variable | The Region shared by the stack and the bucket |
| `AWS_SANDBOX_ACCOUNT_ID` | Secret | The 12-digit sandbox account ID |
| `AWS_DEPLOY_ROLE_ARN` | Secret | The GitHub OIDC deployment role ARN |
| `AWS_CFN_EXECUTION_ROLE_ARN` | Secret | The CloudFormation service role ARN |
| `AWS_SAM_ARTIFACT_BUCKET` | Secret | The dedicated private bucket name |

### 4. Deploy a reviewed commit

1. After the [workflow](../../.github/workflows/sandbox-deploy.yml) is merged into `main` and the sandbox is ready, open **Actions → Deploy capstone to AWS sandbox → Run workflow**. Select `main`. Leave `revision` blank to use the `main` commit shown for the run. Complete the environment approval if configured.
2. The job tests, lints, and builds the selected code, then requests temporary credentials. It applies the CloudFormation change set to `aws-learning-lab-10` in the configured sandbox. The summary records the source commit SHA. SAM's deployment output stays on the temporary runner so the public job log does not expose the API URL or CloudFormation resource details. [SAM deploy command](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-deploy.html)
3. In the sandbox's CloudFormation console, confirm the stack reached `CREATE_COMPLETE` or `UPDATE_COMPLETE`. Use its output and the [Lab 08 signed request steps](../08-serverless-inventory-api/README.md#3-optionally-deploy-and-try-signed-requests) to verify the create and read routes.

### 5. Practise redeployment

After reviewing and deploying a second compatible revision, rerun the workflow from `main` with the previous successful run's full commit SHA in `revision`. The workflow accepts only commits in the `main` history at dispatch that contain the capstone. Check the run summary and repeat the signed read to verify the redeployment. A run against an identical stack can succeed with no changes. For real rollbacks, review the data and resource changes first. Redeploying earlier code does not restore deleted data.

## Validation

- [ ] I can explain how the OIDC trust, environment branch restriction, and two AWS roles work together.
- [ ] I reviewed the automated checks and the selected commit before any deployment.
- [ ] If deployed, I verified the API and redeployment of a compatible earlier revision.
- [ ] If I created cloud resources, I verified cleanup.

## Troubleshooting

- If the job skips, check that you dispatched the workflow from `main`. If it waits, check the environment's deployment rules and approval status.
- An OIDC assume-role error can indicate a mismatch in the sandbox account, exact subject, audience, or identity provider. Review IAM and GitHub configuration without printing or sharing any token.
- For a SAM or CloudFormation failure, check the first failed step and the stack events privately. Verify the deployment role's artifact and change-set access, its ability to pass the designated role, and the CloudFormation role's access to the affected resource.

## Cleanup

Delete only the `aws-learning-lab-10` stack from CloudFormation and wait for `DELETE_COMPLETE`. Verify removal of the resources listed in [Lab 08 cleanup](../08-serverless-inventory-api/README.md#cleanup). Then delete the dedicated artifact bucket and remove the GitHub environment secrets and any roles created solely for this lab. Keep a shared OIDC provider and shared roles in place. Remove a lab-only provider only after confirming no other role uses it.

## References

- [AWS Security Blog · Use IAM roles to connect GitHub Actions to AWS](https://aws.amazon.com/blogs/security/use-iam-roles-to-connect-github-actions-to-actions-in-aws/)
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [Securely deploy to AWS with GitHub Actions and OIDC · YouTube](https://www.youtube.com/watch?v=Io5UFJlEJKc)
