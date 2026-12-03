# Lab 18 · Review the inventory API against the AWS Well-Architected Framework

## Goal

Complete the course by reviewing the inventory API across all six pillars. Use evidence from earlier labs to defend an architecture decision, explain uncertainty, and prioritize changes before a production rollout.

## Prerequisites

- Review the [inventory API](../08-serverless-inventory-api/README.md), [security, performance, and cost exercise](../13-security-performance-and-cost/README.md), and [recovery drill](../17-backup-restore-and-disaster-recovery/README.md).
- Use a text editor, Git, and the repository artifacts. This review needs no AWS credentials and creates no AWS resources. The AWS Well-Architected Tool is available for a future account-based review.

## Steps

### 1. Set the workload boundary and requirements

Trace a signed request from the caller through API Gateway and Lambda to DynamoDB. Include delivery, observability, recovery, and the people responsible for them. Review the [sample review](sample-review.md), then set your own availability, latency, recovery, and cost targets. Give each target a unit, measurement window, and measurement method.

Decide whether to keep the serverless design or adopt the [ECS and RDS design](../14-container-database-architecture/aws-design.md). Record one reason for your choice and one condition that would make you revisit it.

### 2. Review all six pillars

Use the sample review's pillar table. For each pillar, record one design observation, one linked piece of evidence, and one finding or open question. Label evidence as repository inspection, local measurement, or tabletop. If an earlier exercise used synthetic records, keep that label in your review.

Compare evidence with each requirement. A unit test can confirm handler behavior. A local restore can confirm the rehearsal procedure. Cloud latency and recovery targets need their own measurements before anyone can mark them as met. [AWS Well-Architected review process](https://docs.aws.amazon.com/wellarchitected/latest/framework/the-review-process.html)

### 3. Prepare an estimate and a runbook

Use the [cost worksheet](../13-security-performance-and-cost/review-worksheet.md) to compute expected monthly usage. Record the Region, rate lookup date, request volume, and assumptions about duration, logs, backups, and data transfer. Keep exclusions with the estimate. Compare gross recurring charges with the proposed budget. A missing price or usage input leaves the budget target unverified. [AWS Pricing Calculator](https://calculator.aws/)

Write a short runbook for an API outage or bad inventory write. Identify the signal, decision owner, immediate action, verification step, and backout condition. Link relevant procedures from [the incident runbook](../12-observability-and-incident-response/incident-runbook.md) or [the recovery lab](../17-backup-restore-and-disaster-recovery/README.md) and adapt them to the service under review.

### 4. Prioritize and submit the review

Order open findings by impact and likelihood. Give the top three a role owner, an action, and an observable acceptance check. Identify issues that should block a production decision and name the evidence needed to resolve them. Recheck the highest-impact finding when the design or workload assumptions change.

Put the sanitized review on a feature branch and open a PR for manual review. Ask the reviewer to challenge one target, one trade-off, and the highest-priority action. Follow the [contribution guide](../../CONTRIBUTING.md) for staging and review.

## Validation

- [ ] I recorded review scope, measurable targets, a design choice, and a condition for revisiting it.
- [ ] I reviewed all six pillars and labeled the source and limits of each piece of evidence.
- [ ] I documented recurring cost assumptions, exclusions, and an incident or recovery runbook.
- [ ] I assigned owners and acceptance checks to three improvements and opened a PR for review.

## Troubleshooting

- If earlier labs have only sample or tabletop evidence, describe what you would collect to resolve each finding and leave affected targets unverified.
- If reviewers disagree on priorities, compare the impact on the agreed requirements and revisit the owners' acceptance checks.

## Cleanup

This offline review creates no AWS resources. Use synthetic or sanitized notes in GitHub. Keep raw logs, account identifiers, screenshots, endpoints, and credentials in approved private storage.

## References

- [AWS Well-Architected Framework and its six pillars](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [AWS guidance on workload improvement plans](https://docs.aws.amazon.com/wellarchitected/latest/userguide/improving-your-workload.html)
- [AWS re:Invent · Architectural best practices throughout the lifecycle](https://www.youtube.com/watch?v=Ru_FWuZXPJI)
