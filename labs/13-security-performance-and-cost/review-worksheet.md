# Inventory API review worksheet

Use private notes for actual account identifiers, endpoints, ARNs, and screenshots. Label all sample data as tabletop.

## Security and audit

| Evidence | Result |
| --- | --- |
| Signed read and unsigned read | Record the two status codes or expected outcomes. |
| Caller and Lambda permissions | Record one action allowed by each identity and one action outside its scope. |
| Deployment audit | Record the event name, approximate time, and a generic role label. |

## Performance

Record the Region, time window, whether requests were sequential, and the requested and attempted counts. Record successful reads, each HTTP failure or transport error, and successful-read median, p95, and maximum latency. Note whether CloudWatch observations included requests outside the sample.

**Tabletop example.** You requested 10 reads. Nine returned `200` and one returned `500`. The successful client times were 71, 73, 74, 75, 79, 80, 81, 89, and 160 ms. The failure rate is 10%, the median is 79 ms, and the nearest-rank p95 is 160 ms. A sample of nine successes does not establish a production latency target. Use service-side metrics and logs to investigate a slow response or a server error.

## Cost

Use measured service counts when available. Apply the regional rate and its billing unit from the service pricing page. If a rate is quoted per million requests, divide the count by one million before multiplying. Estimate gross usage charges separately from credits or free allowances.

| Component | Quantity to estimate | Pricing |
| --- | --- | --- |
| API Gateway HTTP API | Requests that reached API Gateway and applicable data transfer | [API Gateway pricing](https://aws.amazon.com/api-gateway/pricing/) |
| Lambda | Invocations and total billed seconds × configured memory in GiB | [Lambda pricing](https://aws.amazon.com/lambda/pricing/) |
| DynamoDB on demand | Read request units, separately from item writes and table storage | [DynamoDB pricing](https://aws.amazon.com/dynamodb/pricing/) |
| CloudWatch and S3 | Log ingestion and retention, plus any artifact storage and requests | [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/) · [S3 pricing](https://aws.amazon.com/s3/pricing/) |

**Tabletop cost example.** For a separate all-success scenario, assume 10 reads reached the API, each invoked Lambda once at 128 MiB for 40 billed milliseconds, and each read one item up to 4 KiB with strong consistency. The sample represents 10 API requests, 10 Lambda requests, 0.05 GiB-seconds of Lambda compute, and 10 DynamoDB read request units. Repeating that pattern 1,000 times in a month gives 10,000 API requests, 10,000 Lambda requests, 50 GiB-seconds, and 10,000 read request units. Add logs, storage, and data transfer separately. [DynamoDB read units](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html)

Record the rate lookup date, Region, input assumptions, total estimate, and exclusions. Separate any one-time deployment and cleanup cost from recurring usage. Treat the monthly scenario as an estimate that you can revise when you have new measurements.
