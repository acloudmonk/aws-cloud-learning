# Sample review · Inventory API

## Scope and decision

The workload is the [Lab 08 stack](../08-serverless-inventory-api/template.yaml) in one Region. Authenticated clients use the HTTP API to write and read inventory items. Lambda handles the requests and DynamoDB stores the items. The CI deployment path and operating procedures are in scope. The [queue and consumer](../11-async-inventory-events/README.md) are a separate lab stack and would need a separate review before integration.

Keep API Gateway, Lambda, and DynamoDB for this small, bursty workload with simple keyed reads and writes. Revisit the [ECS and RDS option](../14-container-database-architecture/aws-design.md) if relational constraints or multi-table queries become core requirements. That option adds a continuously running database and an application deployment path that the team would have to own.

## Example requirements

All targets are proposed for this exercise. Cloud performance, reliability, and spend are unverified.

| Requirement | Target and verification |
| --- | --- |
| Availability | At least 99.9% successful eligible requests over a rolling 30 days. Divide successful authorized, well-formed requests by all eligible attempts, including timeouts and other failures. Define how expected application responses such as item-not-found count before measurement. |
| Read latency | p95 under 250 ms for successful signed reads during a 15-minute test at 20 reads and 5 writes per second. Record client timings, successful sample size, and failures. |
| Logical data recovery | Restore service within 60 minutes of interruption and recover to a point within 15 minutes before it. Verify a signed read and write against the recovered API and reconcile missing writes. |
| Recurring cost | Gross monthly estimate at or below an illustrative USD 25 cap for the stated scenario, using dated ap-south-1 prices. |

## Pillar findings

| Pillar | Evidence | Finding |
| --- | --- | --- |
| Operational excellence | Repository inspection of the [Lab 12 incident runbook](../12-observability-and-incident-response/incident-runbook.md) and the [API template](../08-serverless-inventory-api/template.yaml). | The queue runbook provides a triage pattern. The standalone API still needs an owner, user-facing alarm, and verified escalation path. |
| Security | Repository inspection of the API template and the [OIDC role design](../10-sandbox-oidc-deployment/README.md). [Synthetic audit evidence](../16-cross-account-access-and-audit/evidence/cloudtrail-management-events.json) illustrates how an assumed role can be traced. | API routes require IAM authorization and the runtime role scopes data access to one table. Verify caller permissions separately from deployer permissions, and verify organization audit delivery before relying on it. |
| Reliability | Repository inspection of the API template and the [local restore drill](../17-backup-restore-and-disaster-recovery/README.md). | The DynamoDB table has no PITR configuration in the lab template. Lab 17 exercises SQLite recovery and leaves the DynamoDB restore and application cutover times unverified. |
| Performance efficiency | The [Lab 13 worksheet](../13-security-performance-and-cost/review-worksheet.md) supplies a small tabletop latency sample. | The sample cannot establish latency under load. Retain strongly consistent reads while immediate post-write visibility is required and verify latency at the proposed read and write rates. |
| Cost optimization | Repository inspection of on-demand DynamoDB billing and the modeled inputs below. | On-demand billing suits the proposed low, uneven traffic. Logging and backup retention need explicit cost inputs before making a budget claim. |
| Sustainability | Repository inspection of the request-driven components and [AWS sustainability guidance](https://docs.aws.amazon.com/wellarchitected/latest/framework/sustainability.html). | Track Lambda GiB-seconds and log volume per successful request as usage proxies. Tune memory and retention against performance and audit needs. These usage measures do not estimate carbon emissions. |

## Cost assumptions

Assume 100,000 monthly API requests with one Lambda invocation each, split into 90,000 strongly consistent reads on items up to 4 KiB and 10,000 standard writes on items up to 1 KiB. Assuming 128 MiB and 50 billed milliseconds per invocation gives 625 GiB-seconds of compute. The request model gives 90,000 read request units and 10,000 write request units before retries.

For ap-south-1, price API calls, Lambda requests and compute, DynamoDB request units, and expected table storage, PITR, log ingestion and retention, and outbound transfer. Record usage assumptions, rate lookup date, and gross charges before credits. The sample excludes a second Region, one-time recovery drills, and other lab stacks. A priced estimate is still due. [Lab 13 rate worksheet](../13-security-performance-and-cost/review-worksheet.md#cost)

## API incident and recovery outline

1. **Triage.** The on-call operator checks the user-facing error signal, the time of the last deploy, and whether reads, writes, or both are failing. Inspect API Gateway and Lambda metrics alongside DynamoDB errors and throttles. For suspected bad writes, involve the data owner and restrict further writes if authorized.
2. **Choose a recovery path.** If the evidence points to a recent code rollout and the data remains valid, use the approved previous release. If data was corrupted and PITR is configured, identify a known-good time within the restore window and restore to a new table. Verify its settings, the application's table reference, and IAM access before changing traffic. [DynamoDB point-in-time restores](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/pointintimerecovery_restores.html)
3. **Verify and reopen.** Run a signed read and an approved synthetic write followed by a read. Check errors, critical item counts, and the gap in acknowledged writes. Keep writes restricted if verification fails. If cutover accepted writes, reconcile them and obtain the data owner's approval before switching back.

## Prioritized improvements

| Order | Owner | Change | Acceptance evidence |
| --- | --- | --- | --- |
| 1 | Data owner | Enable PITR in the proposed production design and rehearse a restore and cutover in an approved sandbox. | A signed read and write work after cutover, the recovery targets are met, and missing writes are accounted for. Block production approval until verified. |
| 2 | Operations owner | Add an API availability alert and exercise escalation. | An approved error simulation triggers a notification and a responder follows the runbook to a verified recovery. |
| 3 | Workload owner | Run the representative load check and price the monthly scenario. | The report shows p95, failures, usage assumptions, and a dated gross estimate compared with the targets. |

Record unresolved findings and the reviewer who will accept or defer them. Revisit the decision after a material traffic change, a data model change, or a failed recovery exercise.
