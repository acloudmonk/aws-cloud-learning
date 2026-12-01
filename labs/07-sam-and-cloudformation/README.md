# Lab 07 · Define a Lambda stack with AWS SAM

## Goal

Describe a Lambda function as infrastructure as code, validate and build it locally, and test the handler with a sample event. An optional sandbox exercise shows how CloudFormation creates and deletes the resources as a stack.

## Prerequisites

- Windows PowerShell, AWS SAM CLI, and Python 3.12 available on your PATH. The local exercise needs no AWS sign-in or Docker. [Install the AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- For optional deployment, use the learning account, Region, and AWS CLI v2 profile from [Lab 01](../01-account-and-cli/README.md). Use an approved role that can deploy and delete a CloudFormation stack, manage its Lambda, IAM, and log resources, invoke the function, and manage the deployment artifacts.
- Before deploying, create a dedicated private, unversioned artifact bucket in the same Region using the bucket setup in [Lab 02](../02-private-s3-bucket/README.md). Keep Block Public Access on. The optional exercise can incur Lambda, CloudWatch Logs, and S3 charges. Review prices for your Region and clean up during the same session. [Lambda pricing](https://aws.amazon.com/lambda/pricing/) · [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/) · [S3 pricing](https://aws.amazon.com/s3/pricing/)

## Steps

### 1. Read the template and code

The [SAM template](template.yaml) defines a Lambda function and its CloudWatch log group. `CodeUri` points to [the Python source](src/app.py), and `Handler` names the module and function to run. The SAM transform expands `AWS::Serverless::Function` into CloudFormation resources, including a Lambda function and its generated IAM execution role with basic logging permissions. CloudFormation also manages the log group so it is removed when you delete the stack. The `FunctionName` output gives you the generated name to invoke. [AWS SAM function reference](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-resource-function.html)

Compare the template to the console-created function in [Lab 04](../04-lambda-and-cloudwatch/README.md). Find where the runtime, handler, and log retention now live in source control.

### 2. Validate and build locally

From the repository root, run the following commands in PowerShell.

```powershell
Set-Location labs/07-sam-and-cloudformation
python --version
sam --version
sam validate --lint --template-file template.yaml --region us-east-1
sam build --template-file template.yaml
```

Expect Python 3.12, a successful lint check, and **Build Succeeded**. The Region passed to `sam validate` selects the regional validation rules. `sam build` writes the built template and packaged source under the ignored `.aws-sam/` directory. If SAM cannot find Python 3.12, install it or update your PATH, then reopen PowerShell. [SAM validate](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-validate.html) · [SAM build](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-build.html)

### 3. Test the handler locally

From the lab directory, run the handler directly with the [sample event](events/receipt.json).

```powershell
@'
import json
from pathlib import Path
from src.app import lambda_handler

event = json.loads(Path("events/receipt.json").read_text(encoding="utf-8"))
result = lambda_handler(event, None)
assert result == {"item": "notebook", "received": True}
print(json.dumps(result))
'@ | python -B -
```

Expect the log line `Lab 07 receipt processed` followed by a JSON response with `item` set to `notebook` and `received` set to `true`. This directly tests the Python handler. The optional deployment tests invocation and logging in AWS.

### 4. Optionally deploy and invoke in a sandbox

Use the same PowerShell session in the lab directory. Enter your lab Region, a stack name that is unused in that Region, and the name of your dedicated artifact bucket. Change `aws-learning` if you chose a different profile.

```powershell
$profileName = 'aws-learning'
$regionCode = Read-Host 'Lab Region code'
$stackName = Read-Host 'Unused stack name, for example aws-learning-lab-07'
$artifactBucket = Read-Host 'Dedicated private artifact bucket name'
aws sso login --profile $profileName
aws sts get-caller-identity --profile $profileName --output json --no-cli-pager
```

Privately confirm the account and role before continuing. SAM uploads the built code to the artifact bucket and asks CloudFormation to create a change set. `CAPABILITY_IAM` acknowledges that CloudFormation will create an execution role. Review the change set and approve it only if it matches the expected function, role, and log group. [SAM deploy](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-deploy.html)

```powershell
sam deploy --template-file .aws-sam/build/template.yaml --stack-name $stackName --region $regionCode --profile $profileName --s3-bucket $artifactBucket --s3-prefix $stackName --capabilities CAPABILITY_IAM --confirm-changeset
```

Wait for the stack to reach **CREATE_COMPLETE**. In **CloudFormation → Stacks → Outputs**, copy the `FunctionName` value into this prompt, then invoke the function once.

```powershell
$functionName = Read-Host 'FunctionName from the stack Outputs tab'
$responsePath = '.aws-sam/response.json'
aws lambda invoke --function-name $functionName --payload fileb://events/receipt.json --region $regionCode --profile $profileName --no-cli-pager $responsePath
if ($LASTEXITCODE -ne 0) { throw 'The Lambda invoke request failed.' }
Get-Content -LiteralPath $responsePath
```

Check that the invocation metadata shows status 200 with no `FunctionError`, and that the response matches the local test. In CloudWatch Logs, open `/aws/lambda/<function-name>` in the same Region and look for the lab log line. [Lambda invoke command reference](https://docs.aws.amazon.com/cli/latest/reference/lambda/invoke.html)

## Validation

- [ ] The SAM template passed linting and built successfully.
- [ ] The local handler returned the expected JSON and printed the lab log line.
- [ ] If I deployed the stack, the live invocation and CloudWatch log matched the local results.
- [ ] If I prepared for or attempted deployment, I verified cleanup of the resources I created.

Record pass, skipped, or pending for each check. Keep real account details, bucket names, and resource identifiers in private notes.

## Cleanup

1. If you attempted deployment, open **CloudFormation → Stacks** in the lab Region. If a lab stack exists, note its resource names from the **Resources** tab, then delete it and check the deleted stacks view for **DELETE_COMPLETE**. Verify that any function, log group, and generated execution role are gone in the Lambda, CloudWatch, and IAM consoles. If deletion fails, inspect the stack events before retrying. [Delete a CloudFormation stack](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cfn-console-delete-stack.html)
2. If you created a dedicated S3 artifact bucket, check it even if you skipped or cancelled deployment. Delete any lab artifacts under the stack-name prefix, then delete the empty bucket and verify removal. [S3 bucket cleanup from Lab 02](../02-private-s3-bucket/README.md#cleanup)
3. Local build output and the optional invocation response are under `.aws-sam/`. You can remove that generated directory when finished.

## References

- [Getting started with AWS SAM](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-getting-started.html)
- [AWS CloudFormation overview](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)
- [Getting Started with AWS SAM · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=1dzihtC5LJ0)
