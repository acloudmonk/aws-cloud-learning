# Lab 11 · Process inventory events with SQS and Lambda

## Goal

Handle an inventory event asynchronously, record its processing receipt once, and recover a failed event from a dead-letter queue (DLQ). The lab uses the inventory domain from [Lab 08](../08-serverless-inventory-api/README.md) and the queue concepts from [Lab 06](../06-sns-and-sqs/README.md). This stack receives its own synthetic events and stores receipts in a separate DynamoDB table.

```text
Sample publisher → SQS source queue → Lambda consumer → DynamoDB receipts
                           │                    └────→ CloudWatch Logs
                           └── receive limit reached → SQS dead-letter queue
                               ↑                              │
                               └────── redrive after fix ─────┘
```

## Prerequisites

- For local work, use PowerShell, Python 3.12, Boto3, and AWS SAM CLI as in [Lab 09](../09-capstone-quality-checks/README.md).
- For the optional live exercise, use the approved sandbox, named CLI profile, and dedicated private artifact bucket setup in [Lab 07](../07-sam-and-cloudformation/README.md). Use a role approved to deploy and delete this stack, send sample messages, start a DLQ redrive task, and read the test receipts and logs.
- Review your Region's charges for SQS requests, Lambda invocations, DynamoDB writes and storage, CloudWatch logs, and S3 artifacts. Use the sample messages only and clean up the stack in the same session. [SQS pricing](https://aws.amazon.com/sqs/pricing/) · [Lambda pricing](https://aws.amazon.com/lambda/pricing/) · [DynamoDB pricing](https://aws.amazon.com/dynamodb/pricing/) · [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/) · [S3 pricing](https://aws.amazon.com/s3/pricing/)

## Steps

### 1. Trace the two identifiers

In [the handler](src/consumer.py), the SQS `messageId` identifies an individual delivery for the partial batch response. The event's `eventId` identifies the application event. A second send or a DLQ redrive can assign a new SQS message ID while preserving the application event ID.

The consumer saves a receipt with a conditional `PutItem` on `eventId`. Concurrent attempts with the same ID can record only one receipt. A conditional-write rejection acknowledges the duplicate and preserves the first receipt. Use a stable, unique event ID for each new event. This lab has one side effect, the receipt write. [DynamoDB conditional writes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html)

In [the template](template.yaml), find the standard source queue, the DLQ, and the Lambda event source mapping. The 30-second visibility timeout is six times the function timeout. The redrive policy allows five receives before forwarding a repeatedly failed message. With `ReportBatchItemFailures`, Lambda can retry the failed records from a mixed batch while acknowledging the successful ones. [Configuring SQS with Lambda](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html) · [Lambda partial batch responses](https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html)

### 2. Run the checks locally

From the repository root, run these commands in PowerShell.

```powershell
Set-Location labs/11-async-inventory-events
python -B -m unittest discover -s tests -v
sam validate --lint --template-file template.yaml --region us-east-1
sam build --template-file template.yaml
```

The tests simulate DynamoDB and use the [normal event](examples/inventory-added.json) and [retry event](examples/retry-demo.json). Check how a mixed batch identifies only the failed SQS record, and how the retry test uses a new SQS message ID with the same event ID.

### 3. Optionally deploy and send the events

In the **Lab 11** directory, follow the identity check and artifact-bucket setup in [Lab 07](../07-sam-and-cloudformation/README.md#4-optionally-deploy-and-invoke-in-a-sandbox). Use an unused stack name such as `aws-learning-lab-11`. Use the `$profileName`, `$regionCode`, `$stackName`, and `$artifactBucket` values for this lab. Review the change set before accepting it.

```powershell
$samOptions = @(
    '--template-file', '.aws-sam/build/template.yaml',
    '--stack-name', $stackName, '--region', $regionCode, '--profile', $profileName,
    '--s3-bucket', $artifactBucket, '--s3-prefix', $stackName,
    '--capabilities', 'CAPABILITY_IAM', '--confirm-changeset'
)
sam deploy @samOptions --parameter-overrides SimulateRetryFailure=true
```

Once the stack is `CREATE_COMPLETE`, copy `SourceQueueUrl` from its outputs. Send the normal event twice and the retry event once. [AWS CLI send-message](https://docs.aws.amazon.com/cli/latest/reference/sqs/send-message.html)

```powershell
$sourceQueueUrl = Read-Host 'SourceQueueUrl from the Lab 11 stack outputs'
$queueOptions = @('--queue-url', $sourceQueueUrl, '--profile', $profileName, '--region', $regionCode, '--no-cli-pager')
aws sqs send-message @queueOptions --message-body file://examples/inventory-added.json
aws sqs send-message @queueOptions --message-body file://examples/inventory-added.json
aws sqs send-message @queueOptions --message-body file://examples/retry-demo.json
```

In DynamoDB, use `ReceiptTableName` from the stack outputs. Verify that `inventory-added-1` has a single receipt with quantity 8. In CloudWatch Logs, look for the acknowledgement of the duplicate. Allow several minutes for the simulated retry event to exhaust its receives. In SQS, locate the queue from `DeadLetterQueueUrl` and confirm it has a visible message before continuing. The receipt table should still have no row for `inventory-retry-1`.

### 4. Fix the failure and redrive the event

Run the deployment again with failure simulation disabled. Review the change set and wait for `UPDATE_COMPLETE`.

```powershell
sam deploy @samOptions --parameter-overrides SimulateRetryFailure=false
```

In **SQS → Queues**, open the lab DLQ and choose **Start DLQ redrive**. Select the original source queue option and start the task. Confirm the task completed, the DLQ drained, and DynamoDB contains one receipt for `inventory-retry-1` with quantity 12. The original notebook receipt should still have quantity 8. [SQS redrive from a dead-letter queue](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.html)

## Validation

- [ ] The local tests, SAM lint, and build passed.
- [ ] I can explain why deduplication uses `eventId` and partial batch retry uses `messageId`.
- [ ] If deployed, I observed the retry event reach the DLQ and confirmed it was processed after redrive.
- [ ] If I created cloud resources, I verified cleanup.

## Troubleshooting

- If receipts are missing, check the source queue URL, Region, Lambda event source mapping status, and function logs.
- If the DLQ stays empty during the exercise, confirm that `SimulateRetryFailure` is `true` and the sample event uses `inventory-retry-1`. SQS counts are approximate, so allow time for the repeated receives.
- If the redriven event returns to the DLQ, confirm that the updated function has failure simulation disabled and review the log for the actual error before redriving again.

## Cleanup

Wait for any active redrive task to finish, then delete the Lab 11 CloudFormation stack. Verify that both queues, the receipt table, the Lambda function and event source mapping, the execution role, and the log group were removed. Remove the lab artifacts and its dedicated bucket using [Lab 07 cleanup](../07-sam-and-cloudformation/README.md#cleanup). Local build output is in the ignored `.aws-sam/` directory.

## References

- [Using Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
- [SAM SQS event source](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-property-function-sqs.html)
- [Why did my Amazon SQS messages get sent to a dead-letter queue? · AWS on YouTube](https://www.youtube.com/watch?v=ilqSaeQ_Ebc)
