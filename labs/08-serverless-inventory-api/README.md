# Lab 08 · Build a serverless inventory API

## Goal

Combine the previous labs into a small inventory API. Create an item, read it back by its DynamoDB partition key, and verify that a repeat create cannot overwrite it.

```text
Signed client → API Gateway HTTP API → Python Lambda → DynamoDB table
                                              └────→ CloudWatch Logs
```

| Request | Result |
| --- | --- |
| `POST /items` with the [sample JSON](examples/notebook.json) | `201` with the created item |
| `GET /items/notebook` | `200` with the item |
| Repeat the create | `409` because the ID exists |
| Read a missing item | `404` |
| Create with invalid input | `400` |

## Prerequisites

- For local work, use Windows PowerShell, Python 3.12, AWS SAM CLI, and Boto3. See [Lab 07](../07-sam-and-cloudformation/README.md) for SAM setup. Install Boto3 with `python -m pip install boto3` in an active local virtual environment if needed. The Lambda Python runtime supplies Boto3 in AWS.
- For optional deployment, use the approved learning account, Region, SSO profile, and dedicated private S3 artifact bucket setup from [Lab 07](../07-sam-and-cloudformation/README.md). Use an approved deployment role that can manage the stack and its resources. The caller also needs `execute-api:Invoke` on the two lab routes.
- Before deploying, check the regional rates for API Gateway requests, Lambda invocations and duration, DynamoDB on-demand reads and writes, CloudWatch Logs, and S3 artifacts. [API Gateway](https://aws.amazon.com/api-gateway/pricing/) · [Lambda](https://aws.amazon.com/lambda/pricing/) · [DynamoDB](https://aws.amazon.com/dynamodb/pricing/) · [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) · [S3](https://aws.amazon.com/s3/pricing/)

## Steps

### 1. Trace an item through the stack

In [the template](template.yaml), find the two HTTP routes, DynamoDB table, IAM execution role, and log group. In [the handler](src/app.py), trace the `POST` path from the JSON body to the conditional write. Then trace the `GET` path from `itemId` in the URL to the strongly consistent DynamoDB read.

The HTTP API authorizes calls with IAM. It accepts only appropriately signed requests from an identity with route access. Lambda uses a separate role with `GetItem` and `PutItem` access to the lab table and permission to write to the lab log group. [IAM authorization for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html) · [DynamoDB conditional writes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html)

### 2. Validate locally

From the repository root, use PowerShell.

```powershell
Set-Location labs/08-serverless-inventory-api
python -B -m unittest discover -s tests -v
sam validate --lint --template-file template.yaml --region us-east-1
sam build --template-file template.yaml
```

The tests replace the DynamoDB table with a mock and exercise the handler directly. Check the create, read, duplicate, missing-item, and invalid-input cases. SAM writes the build to the ignored `.aws-sam/` directory. API Gateway authorization is configured in the template and can be exercised in an optional live deployment.

### 3. Optionally deploy and try signed requests

Follow the identity check and change-set review in [Lab 07](../07-sam-and-cloudformation/README.md#4-optionally-deploy-and-invoke-in-a-sandbox). Use a new stack name, such as `aws-learning-lab-08`, and a dedicated artifact bucket. Stay in the **Lab 08** directory. Verify the selected account and role privately before deployment.

```powershell
sam deploy --template-file .aws-sam/build/template.yaml --stack-name $stackName --region $regionCode --profile $profileName --s3-bucket $artifactBucket --s3-prefix $stackName --capabilities CAPABILITY_IAM --confirm-changeset
```

Once the stack reaches **CREATE_COMPLETE**, copy `ApiUrl` from **CloudFormation → Stacks → Outputs**. Verify that both routes show **AWS_IAM** under API Gateway authorization. Use the included client to sign and send the sample requests with the named profile. The client keeps credentials in memory and prints the HTTP status and response.

```powershell
$apiUrl = Read-Host 'ApiUrl from the stack Outputs tab'
python -B invoke_api.py create --url $apiUrl --region $regionCode --profile $profileName
python -B invoke_api.py read --url $apiUrl --region $regionCode --profile $profileName
```

Expect `201` then `200`, with the notebook item in both responses. Run the create command again and expect `409`. Check that an unsigned request to the same read route returns `403`.

```powershell
curl.exe --silent --show-error --output NUL --write-out '%{http_code}\n' "$apiUrl/items/notebook"
```

In CloudWatch, find the log group listed under **Resources** in the stack. Verify the route and status in the log without publishing the endpoint, account identifiers, or log screenshots.

### 4. Review the design

Use the AWS Well-Architected Serverless Applications Lens to discuss the following decisions in your PR review. [Serverless Applications Lens](https://docs.aws.amazon.com/wellarchitected/latest/serverless-applications-lens/welcome.html)

| Area | Question |
| --- | --- |
| Security | Which permissions belong to the caller, and which belong to the Lambda execution role? |
| Reliability | How does the DynamoDB write condition protect an item when two requests try to create the same ID? |
| Performance and cost | What does a primary-key lookup avoid, and when is the cost of a strongly consistent read worth it? |
| Operations | How do route and status logs help diagnose a failure without recording request bodies, and how will you verify cleanup? |

## Validation

- [ ] Local unit tests, template linting, and SAM build passed.
- [ ] I can explain the caller permissions, execution role permissions, and conditional write.
- [ ] If deployed, signed create and read worked, the duplicate returned `409`, and unsigned access returned `403`.
- [ ] If I created cloud resources, I verified their removal.

## Cleanup

If you created a stack, delete that specific Lab 08 stack in CloudFormation. Wait for **DELETE_COMPLETE** and verify that its HTTP API, Lambda function, DynamoDB table, IAM role, and log group are gone. Deleting the table removes the lab's sample data. If you prepared a dedicated private S3 artifact bucket, follow [Lab 07 cleanup](../07-sam-and-cloudformation/README.md#cleanup) to remove the lab artifacts and bucket. Generated local output is under the ignored `.aws-sam/` directory. [Delete a CloudFormation stack](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cfn-console-delete-stack.html)

## References

- [API Gateway HTTP APIs with Lambda](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html)
- [SAM HTTP API authorization](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-property-httpapi-httpapiauth.html)
- [Getting Started with AWS SAM · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=1dzihtC5LJ0)
