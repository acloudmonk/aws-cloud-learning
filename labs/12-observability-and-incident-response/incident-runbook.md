# Inventory consumer incident runbook

## Trigger

The CloudWatch dead-letter queue alarm is in `ALARM` after at least one message became visible in the Lab 11 DLQ. Treat this as evidence of a delivery problem and check the corresponding receipt before declaring impact.

## Diagnose

1. Record the alarm time and Region. Verify that the dashboard and alarm refer to the Lab 11 queues and function.
2. Inspect DLQ depth, source queue depth and age, and Lambda invocations, errors, and throttles in the same time window. The consumer returns partial batch failures as a normal Lambda response, so the invocation error count can stay at zero while individual messages fail.
3. Open **CloudWatch → Logs Insights**, select only the Lab 11 consumer log group, and restrict the time range to the exercise. Run this query.

   ```text
   fields @timestamp, @message
   | filter @message like /Inventory event failed|Inventory event receipt recorded|Duplicate inventory event acknowledged/
   | sort @timestamp desc
   | limit 50
   ```

4. Check the deployed `SimulateRetryFailure` parameter, the matching failure warnings, and the missing DynamoDB receipt for `inventory-retry-1`. Together these identify the controlled fault. If the parameter is already disabled, investigate the actual failure before replaying any messages. [Logs Insights query syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)

## Recover and verify

1. Clear the simulated fault and wait for the consumer stack update. Then redrive the failed event to its original source queue. [Lab 11 redrive procedure](../11-async-inventory-events/README.md#4-fix-the-failure-and-redrive-the-event)
2. Confirm the redrive task completed, the receipt for `inventory-retry-1` exists with quantity 12, and the original notebook receipt still has quantity 8 if you sent that sample.
3. Confirm the DLQ is empty and watch the alarm return to `OK`. Metrics and alarm state can lag. Use the receipt and queue state as recovery evidence even if the dashboard shows a gap.
4. If the message returns to the DLQ, pause replay and investigate the function logs and stack configuration.

## Record the incident

| Evidence | What to record |
| --- | --- |
| Detection | Alarm time, time zone, and observed DLQ depth |
| Diagnosis | The log evidence and why the receipt was missing |
| Mitigation | Time the fault was cleared and redrive started |
| Recovery | Time the receipt was verified and time the alarm cleared, if observed |
| Follow-up | One improvement to detection, prevention, or recovery |

Use relative or sanitized timestamps in GitHub. Keep actual account information, resource identifiers, screenshots, and message bodies in private notes. Label a walk-through without a deployment as a tabletop exercise.
