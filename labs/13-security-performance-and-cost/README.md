# Lab 13 · Review security, performance, and cost

## Goal

Review who can deploy and call the [inventory API](../08-serverless-inventory-api/README.md), examine deployment audit evidence, and measure a small batch of signed reads. Turn the observations into an estimate with explicit assumptions.

## Prerequisites

- Review the Lab 08 [template](../08-serverless-inventory-api/template.yaml) and [Lab 10's deployment roles](../10-sandbox-oidc-deployment/README.md#2-prepare-the-aws-roles-and-private-artifact-bucket). Use Python 3.12 and Boto3 as in Lab 08.
- For a live exercise, use only your approved sandbox and your own Lab 08 API. Use a caller with `execute-api:Invoke` for the intended route, plus approved read access to CloudWatch and CloudTrail if you plan to inspect their evidence. Set up the synthetic notebook item first.
- If you cleaned up Lab 08, redeploy it and create the notebook item using its [deployment and signed request steps](../08-serverless-inventory-api/README.md#3-optionally-deploy-and-try-signed-requests). Use the cleanup links below after this session.
- Review API Gateway, Lambda, DynamoDB, CloudWatch, and data transfer rates before deploying. Use the [review worksheet](review-worksheet.md) to estimate costs before and after a run. You can complete the same review offline using its tabletop example.

## Steps

### 1. Review the permission boundaries

| Identity | Intended access | What to verify |
| --- | --- | --- |
| API caller | Invoke the HTTP method and route it needs | Both routes use IAM authorization. For the measurement, use a caller authorized for `GET /items/notebook`. |
| Lambda execution role | Read and write the one inventory table and write to the lab log group | Inspect the template's resource ARNs and the two DynamoDB actions. Verify that the role has no permission to scan or delete items. |
| Deployment role | Operate the approved lab stack and pass only its designated CloudFormation role | If you used Lab 10, check the sandbox trust, stack scope, and `iam:PassRole` restriction. |

For a live check, use the [Lab 08 signed and unsigned requests](../08-serverless-inventory-api/README.md#3-optionally-deploy-and-try-signed-requests). Confirm an authorized signed read works and the unsigned read is rejected. Record outcomes without including the endpoint, credentials, or account identifiers. [IAM authorization for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)

### 2. Inspect deployment audit evidence

In the sandbox's CloudTrail console, choose the stack's Region and open **Event history**. Search for `CreateChangeSet` or `ExecuteChangeSet` during the deployment window. Check the event time, action, and the role that performed it. Record a sanitized summary. CloudTrail Event history shows recent management events, so use it to answer who changed the stack. Use CloudWatch for request and performance observations. [CloudTrail event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)

If the stack was never deployed, write down which event and role you expect to see and label it as a tabletop result.

### 3. Measure signed reads

For a live sample, sign in with your approved profile and run one signed read using the Lab 08 instructions. After it returns `200`, run the measurement from the **Lab 08** directory using your existing `$apiUrl`, `$regionCode`, and `$profileName` values.

```powershell
python -B invoke_api.py measure --url $apiUrl --region $regionCode --profile $profileName --samples 10
```

The client sends only the sample `GET` route. It allows 1–20 attempts, waits one second between requests, and stops early for an authentication failure or throttling. It prints only a summary, including status counts, the failure rate over attempted requests, and the median, p95, and maximum time for successful responses. Client latency includes request signing, a new HTTPS connection, and reading the response. With 20 or fewer successes, treat p95 as a summary of this small sample.

Record the start and end time. Compare the client observations with API Gateway `Count`, `4xx`, `5xx`, `Latency`, and `IntegrationLatency` in CloudWatch in the same window. Use the API-level dimensions for this exercise. Check Lambda's report lines for billed duration if you have access. [HTTP API CloudWatch metrics](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html)

### 4. Estimate cost and explain a trade-off

Fill out the [review worksheet](review-worksheet.md) using observed service usage or clearly labeled assumptions. Estimate the cost of both the sample and a stated monthly scenario. Identify what your estimate excludes and name one design trade-off you would investigate next. For example, an eventually consistent read uses fewer DynamoDB read units for the sample item, while the current strongly consistent read lets the learner confirm a write immediately. [DynamoDB read consumption](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html)

## Validation

- [ ] I recorded the caller, execution role, and deployment boundaries.
- [ ] I described the deployment audit evidence or labeled the expected evidence as tabletop.
- [ ] I reported the sample size, failure rate, and latency with their limits.
- [ ] I recorded the cost estimate assumptions and a trade-off.

## Troubleshooting and cleanup

- If an initial signed read fails, verify the item exists and check the profile, Region, and caller permissions before measuring.
- If the measurement stops early or reports a transport failure, record how many requests actually ran. Diagnose the failure before starting another sample.
- If CloudWatch numbers differ from client attempts, align the time window and account for other requests, metric delivery delay, or a client failure before a request reached AWS.
- The measurement creates no resources. If you deployed a stack or created an artifact bucket for this lab, follow [Lab 08 cleanup](../08-serverless-inventory-api/README.md#cleanup) or [Lab 10 cleanup](../10-sandbox-oidc-deployment/README.md#cleanup) for that deployment.

## References

- [AWS Well-Architected guidance on load testing](https://docs.aws.amazon.com/wellarchitected/latest/framework/perf_process_culture_load_test.html)
- [AWS Pricing Calculator](https://calculator.aws/)
- [Making Sense of AWS Pricing · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=Txny5HLCImY)
