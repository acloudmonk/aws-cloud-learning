# Lab 12 · Monitor inventory events and respond to an incident

## Goal

Use CloudWatch metrics, an alarm, and a log query to diagnose and recover from the [Lab 11 retry scenario](../11-async-inventory-events/README.md). Build a dashboard that shows what each signal can tell you.

## Prerequisites

- For local work, use PowerShell and the AWS SAM CLI from [Lab 07](../07-sam-and-cloudformation/README.md). The [template](template.yaml) uses CloudFormation resources for the dashboard and alarm.
- For the optional live exercise, use an approved sandbox with the Lab 11 stack in the same Region. Use an identity authorized to create and delete the CloudFormation monitoring stack, view CloudWatch metrics and run log queries, and perform the Lab 11 drill.
- Review dashboard, alarm, and Logs Insights pricing, plus the Lab 11 workload costs. The alarm has no notification actions. Run the query on one log group and a short time window. [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)

## Steps

### 1. Review the signals and lint the template

The alarm watches the DLQ's one-minute maximum of `ApproximateNumberOfMessagesVisible`. One visible message is enough to trigger it. Idle queues may stop publishing data, so the alarm treats missing data as non-breaching. Check queue state and receipts during recovery. SQS metrics are approximate. [SQS CloudWatch metrics](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-available-cloudwatch-metrics.html)

The dashboard also shows source queue backlog and age, plus Lambda invocation errors and throttles. Use these to distinguish a stuck backlog from a repeatedly failing record. A standard queue can move repeatedly failing messages to the back, so oldest-message age alone can miss these failures.

From the repository root, run this local check. The Region selects the lint rules.

```powershell
Set-Location labs/12-observability-and-incident-response
sam validate --lint --template-file template.yaml --region us-east-1
```

### 2. Optionally deploy the monitoring stack

If you are working offline, skip to the [tabletop exercise](#4-run-the-tabletop-exercise). For a live drill, deploy a fresh Lab 11 stack with `SimulateRetryFailure=true` using [Lab 11's deploy steps](../11-async-inventory-events/README.md#3-optionally-deploy-and-send-the-events). Wait to send the events until the monitoring stack is ready.

In CloudFormation, find the physical names of the Lab 11 consumer and both queues. For queue URLs, use the last path segment as the queue name. In the **Lab 12** directory, enter your Lab 11 Region and named AWS CLI profile. Check the resulting account and role privately.

```powershell
$profileName = 'aws-learning'
$regionCode = Read-Host 'Lab 11 Region code'
aws sso login --profile $profileName
aws sts get-caller-identity --profile $profileName --output json --no-cli-pager
```

Prepare a change set for a new monitoring stack name and review it in CloudFormation. Execute it only if it creates the dashboard and alarm you expect. [CloudFormation deploy](https://docs.aws.amazon.com/cli/latest/reference/cloudformation/deploy.html)

```powershell
$monitoringStack = Read-Host 'Unused monitoring stack name, for example aws-learning-lab-12'
$sourceQueueName = Read-Host 'Lab 11 source queue name'
$deadLetterQueueName = Read-Host 'Lab 11 dead-letter queue name'
$consumerFunctionName = Read-Host 'Lab 11 consumer function name'
$parameters = @(
    "SourceQueueName=$sourceQueueName",
    "DeadLetterQueueName=$deadLetterQueueName",
    "ConsumerFunctionName=$consumerFunctionName"
)
aws cloudformation deploy --template-file template.yaml --stack-name $monitoringStack --profile $profileName --region $regionCode --parameter-overrides @parameters --no-execute-changeset --no-cli-pager
```

In **CloudFormation → Stacks → Change sets**, open the new change set and select **Execute change set** after reviewing it. Wait for `CREATE_COMPLETE`, then open the dashboard and alarm using their names in the stack outputs. The dashboard is global within the account and its widgets use the stack's Region. [CloudWatch dashboard resource](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-dashboard.html)

### 3. Induce the failure and follow the runbook

Use the send commands in [Lab 11](../11-async-inventory-events/README.md#3-optionally-deploy-and-send-the-events) from the **Lab 11** directory. Send the normal event and the retry event from that lab. Compare the successful receipt with the missing retry receipt. Allow time for repeated receives and CloudWatch metric delivery before looking for the alarm transition.

Once the alarm goes to `ALARM`, use the [incident runbook](incident-runbook.md) to record evidence, clear the simulated failure, redrive the event, and verify recovery.

### 4. Run the tabletop exercise

Use this scenario if you did not deploy, or as a comparison after a live run. These are example observations.

| Observation | Question to answer |
| --- | --- |
| A notebook receipt exists, but the pencil receipt is missing. | Which event appears affected? |
| The DLQ alarm is in `ALARM` while Lambda invocation errors still show zero. | Why can those signals occur together? |
| Logs contain `Inventory event failed (RuntimeError)` during the drill. | Which parameter and event ID should you check before redriving? |
| The DLQ drains, and the pencil receipt appears after redrive. | Which evidence shows that the event was processed? |

Write a short incident timeline using the runbook's evidence table. Label each result as tabletop or live.

## Validation

- [ ] The monitoring template passed linting.
- [ ] I explained why the DLQ can contain a message even with zero Lambda invocation errors.
- [ ] I documented the suspected cause, mitigation, and evidence of recovery.
- [ ] If deployed, I observed the alarm and verified the receipt after replay.

## Troubleshooting

- A blank dashboard can mean the queues are idle, metric delivery is delayed, or a name or Region is wrong. Check the dimensions against the Lab 11 resources before changing the alarm threshold.
- If the DLQ has a message and the alarm has yet to change state, refresh after CloudWatch has evaluated another period. Compare the current SQS queue state with the CloudWatch metric and timestamp.
- If the alarm is `OK` after replay but the receipt is missing, keep investigating using the runbook. A missing datapoint also counts as non-breaching for this alarm.

## Cleanup

Delete only the Lab 12 monitoring stack in CloudFormation and verify `DELETE_COMPLETE`. Confirm that its dashboard and alarm are gone. If you left a change set unexecuted, remove it and delete any review-only stack for this exercise. Then follow [Lab 11 cleanup](../11-async-inventory-events/README.md#cleanup) if you created that stack for the drill. [Delete a CloudFormation stack](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cfn-console-delete-stack.html)

## References

- [CloudWatch dashboard structure](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Dashboard-Body-Structure.html)
- [Lambda invocation metrics](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-metrics-types.html)
- [How to set up best practice alarms using CloudWatch · AWS on YouTube](https://www.youtube.com/watch?v=E2gAm12Ldq0)
