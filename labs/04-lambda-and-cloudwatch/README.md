# Lab 04 · Run a Lambda function and read its logs

## Goal

Run a Python Lambda function with a synthetic event, distinguish its response from its logs, and explain how API Gateway could invoke it through an authenticated HTTP route.

## Prerequisites

- For console work, use the learning account and Region from [Lab 01](../01-account-and-cli/README.md). Confirm that your identity can create, update, invoke, and delete a Lambda function, view and delete its CloudWatch log group, and use the required execution role. Creating a role also requires IAM permissions. If a sandbox supplies a role, use it only if the sandbox administrator approves it for Lambda and it can write logs.
- Review Lambda invocation and duration charges and CloudWatch Logs ingestion and storage charges for your Region. Use a few manual invocations and clean up during the same session. [Lambda pricing](https://aws.amazon.com/lambda/pricing/) · [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)
- If you are working offline, use the sample to predict the function's response and log line, then complete the API Gateway diagram. Mark console checks as pending.

## Steps

### 1. Create a function and review its role

1. In the Lambda console, open **Event Functions** and choose **Create Event Function → Author from scratch**. Some console views label the button **Create function**. Use `lab-04-receipt` as a new function name and choose a supported Python 3 runtime, such as Python 3.14. If that name is already in use, pick a new one and use it to identify the log group and resources throughout the lab.
2. Under the execution role options, choose **Create a new role with basic Lambda permissions** if authorized. In a managed sandbox, select its approved existing role. Leave the function without triggers or a function URL, then create it. [Create a first Lambda function](https://docs.aws.amazon.com/lambda/latest/dg/getting-started.html)
3. Open **Configuration → Permissions**. Note the execution role privately and check that it can create a log group and stream and write log events. `AWSLambdaBasicExecutionRole` is the AWS managed policy for this. Your signed-in identity needs permission to invoke the function, while the execution role grants the running function permission to write logs. [Lambda execution roles](https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html)

### 2. Deploy the handler and invoke it

In the **Code** tab, replace the contents of `lambda_function.py` with this handler and choose **Deploy** to save it to the function. Keep the runtime handler setting at `lambda_function.lambda_handler`.

```python
def lambda_handler(event, context):
    item = event["item"]
    print("Lab 04 receipt processed")
    return {"item": item, "received": True}
```

Open **Test**, create a private test event named `sample-receipt`, and use this JSON.

```json
{
  "item": "notebook"
}
```

Choose **Test** to invoke the function. The response should contain `"item": "notebook"` and `"received": true`. The execution results should also show the fixed log message. Try changing `item` to `pencil` and predict which part of the response will change. Use synthetic inputs and keep credentials, request payloads with personal data, and account details out of logs.

### 3. Find the invocation in CloudWatch Logs

In the same Region, open **CloudWatch → Logs → Log groups**. Select `/aws/lambda/lab-04-receipt`, or the corresponding group for your chosen function name. Open the newest log stream and look for `Lab 04 receipt processed` around your invocation time. A **log group** collects logs for the function, and a **log stream** holds a sequence of log events. If events are missing, allow several minutes for delivery and verify the Region and the execution role's log permissions. [Lambda logs in CloudWatch](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs.html)

### 4. Sketch how an HTTP API would invoke Lambda

Draw this flow as a design exercise. The console test is the only invocation path you need to configure for this lab.

```text
Request:  Client → API Gateway HTTP route → Lambda handler
Response: Lambda handler → API Gateway → Client
Logs:     Lambda handler → CloudWatch Logs
```

Label the route `POST /receipts`. API Gateway would authenticate the caller, pass an HTTP-shaped event to Lambda, and translate the integration response into an HTTP response. The request body is in the event's `body` field, so the handler would need to parse that field before reading `item`. With IAM authorization, the client signs the request and needs permission to invoke the route. [HTTP API Lambda payload format](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html) · [IAM authorization for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)

## Validation

- [ ] The test event returned the expected item and `received: true`.
- [ ] The fixed message appeared in the function's CloudWatch log stream.
- [ ] I can explain the execution role's purpose and how the API Gateway event would differ from the console test event.
- [ ] I removed the resources I created for the lab.

Record pass or pending for each check. Keep account identifiers, role ARNs, and console screenshots in private notes.

## Cleanup

1. In the Lambda console, select the lab function and choose **Actions → Delete**. Confirm and verify that it disappears from the list.
2. In CloudWatch Logs, select only the lab's log group and choose **Actions → Delete log group(s)** if the group exists. Confirm and verify removal. Deleting the Lambda function does not delete its logs.
3. In **IAM → Roles**, remove the execution role only if it was created for this exercise and no other resource uses it. Keep any sandbox-provided or shared role. [AWS Lambda cleanup walkthrough](https://docs.aws.amazon.com/lambda/latest/dg/getting-started.html)

## References

- [Create your first Lambda function](https://docs.aws.amazon.com/lambda/latest/dg/getting-started.html)
- [Sending Lambda logs to CloudWatch Logs](https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs.html)
- [Introduction to AWS Lambda and Serverless Applications · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=EBSdyoO3goc)
