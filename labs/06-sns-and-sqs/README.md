# Lab 06 · Deliver SNS notifications to an SQS queue

## Goal

Publish one synthetic inventory event to Amazon SNS, receive it from an Amazon SQS queue, and explain how the subscription lets a producer and consumer work independently.

## Prerequisites

- For console work, use an approved sandbox or the learning account and Region from [Lab 01](../01-account-and-cli/README.md). Create the topic and queue in the same account and Region.
- Use an authorized identity that can create and delete the topic, subscription, and queue. It also needs permission to publish, receive and delete the sample message, and update and inspect the queue policy when subscribing.
- Check regional request and delivery pricing before starting. You will publish one small message and poll a few times. Clean up during the same session. [SNS pricing](https://aws.amazon.com/sns/pricing/) · [SQS pricing](https://aws.amazon.com/sqs/pricing/)
- For an offline exercise, trace the sample event through the diagram and identify where it waits for a consumer. Mark the live checks as pending.

## Steps

### 1. Trace the message path

```text
Publisher → SNS standard topic → SNS subscription → SQS standard queue
                                                          ↑
                                                  Consumer polls
```

An **SNS topic** pushes each published event to its subscribers. An **SQS queue** stores delivered messages until a consumer receives and deletes them or they expire. In this lab the console acts as the publisher and consumer. For a fan-out example, sketch a second queue subscribed to the same topic and explain why each queue would get its own copy. [SNS fan-out to SQS](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html)

### 2. Create a topic and queue

Check the topic and queue lists first. If either name below is already in use, add a unique suffix and use the new name throughout.

1. In the SNS console, open **Topics → Create topic**. Choose **Standard** and use the name `lab-06-inventory-events`. Keep the default access policy. [Create an SNS topic](https://docs.aws.amazon.com/sns/latest/dg/sns-create-topic.html)
2. In the SQS console, open **Queues → Create queue**. Choose **Standard** and use the name `lab-06-inventory-queue`. Keep server-side encryption enabled with the **Amazon SQS key (SSE-SQS)** and leave the default access policy in place. [Create a standard SQS queue](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/creating-sqs-standard-queues.html) · [SQS-managed encryption](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-sqs-sse-queue.html)

### 3. Subscribe the queue to the topic

1. In **SQS → Queues**, select the lab queue and choose **Actions → Subscribe to Amazon SNS topic**. Select the lab topic and choose **Save**. [Subscribe an SQS queue to an SNS topic](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-subscribe-queue-sns-topic.html)
2. In the queue's **Access policy**, verify that the new statement allows `sqs:SendMessage` on the lab queue and restricts the source to the lab topic's exact ARN with an `aws:SourceArn` condition. In SNS, confirm that the topic has a **Confirmed** SQS subscription for this queue. Keep raw message delivery disabled to inspect the SNS envelope.
3. If the subscription or policy is missing, verify the account, Region, and your role's permissions. An approved sandbox administrator can help resolve denied actions.

### 4. Publish and inspect one event

In **SNS → Topics**, open the lab topic and choose **Publish message**. In **Message body**, choose **Identical payload for all delivery protocols** and enter the following text. Leave the subject and message attributes blank, then publish. [Publish an SNS message](https://docs.aws.amazon.com/sns/latest/dg/sns-publishing.html)

```json
{
  "eventType": "InventoryAdded",
  "itemId": "pencil",
  "quantity": 12
}
```

Return to the lab queue in SQS, choose **Send and receive messages → Poll for messages**, and open the received message. The SQS body contains an SNS notification envelope. Check that `Type` is `Notification` and that the `Message` field contains the JSON text you published. It may show escaped quotes because the JSON payload is stored as a string inside the envelope. Compare the decoded values with the sample event. [SNS message envelope and raw delivery](https://docs.aws.amazon.com/sns/latest/dg/sns-large-payload-raw-message-delivery.html) · [Receive and delete SQS messages](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/step-receive-delete-message.html)

If a poll returns nothing, wait and poll again. If delivery still fails, confirm the topic and queue are the ones you subscribed, check the queue policy, and ensure the subscription has no filter. Once you've verified the message, select it in the SQS console and choose **Delete**. A receive leaves the message in the queue until an explicit delete or expiry. A standard queue can deliver a message more than once, so a real consumer should be able to handle duplicates. [SQS standard queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html)

## Validation

- [ ] I confirmed that only the lab topic was allowed to deliver messages by the new SNS policy statement.
- [ ] I found the sample event in the received notification's `Message` field.
- [ ] I can explain why a consumer deletes a message after processing and how a second queue could receive its own copy.
- [ ] I verified that the subscription, queue, and topic were removed if I created them.

Record pass or pending. Keep actual account details, ARNs, queue URLs, and console screenshots in private notes.

## Cleanup

1. In **SNS → Subscriptions**, select only the subscription for the lab topic and queue, choose **Delete**, and verify that the subscription is gone. [Delete an SNS subscription](https://docs.aws.amazon.com/sns/latest/dg/sns-delete-subscription-topic.html)
2. In **SQS → Queues**, select the lab queue, choose **Delete**, and complete the confirmation. Check that the queue disappears from the list. [Delete an SQS queue](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/step-delete-queue.html)
3. In **SNS → Topics**, select the lab topic, choose **Delete**, and complete the confirmation. Refresh the list to verify removal.

## References

- [SNS fan-out to SQS](https://docs.aws.amazon.com/sns/latest/dg/sns-sqs-as-subscriber.html)
- [Subscribing to SNS from the SQS console](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-subscribe-queue-sns-topic.html)
- [Building fan-out architectures with SNS and SQS · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=CEj0yyubNgQ)
