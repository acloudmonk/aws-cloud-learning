# AWS labs

Start with the [getting started guide](../docs/start-here.md). Use the [beginner](../docs/roadmap.md), [advanced](../docs/advanced-roadmap.md), and [expert](../docs/expert-roadmap.md) roadmaps for stage checklists.

## Lab sequence

**Local** means you run tools on your machine. **Tabletop** means you use diagrams, sample data, or a written scenario to predict behavior. **Live AWS** means you use an authorized learning account or sandbox. Mark any unrun checks using the [course guidance](../docs/start-here.md#work-through-the-course).

| Lab | Practice mode |
| --- | --- |
| [Lab 01 · AWS account, billing, and CLI setup](01-account-and-cli/README.md) | Live AWS for account and CLI verification. Without access, read the concepts and mark the verification pending. |
| [Lab 02 · Store a file in a private S3 bucket](02-private-s3-bucket/README.md) | Live AWS and a verified CLI profile from Lab 01. Without access, read the workflow and mark bucket and file checks pending. |
| [Lab 03 · Build an isolated VPC and explore EC2](03-ec2-and-vpc/README.md) | Tabletop network design or live AWS. The EC2 launch is optional. |
| [Lab 04 · Run a Lambda function and read its logs](04-lambda-and-cloudwatch/README.md) | Tabletop predictions and diagram or live AWS invocation and logging. |
| [Lab 05 · Read DynamoDB items with GetItem, Query, and Scan](05-dynamodb-access-patterns/README.md) | Tabletop predictions or live AWS queries. |
| [Lab 06 · Deliver SNS notifications to an SQS queue](06-sns-and-sqs/README.md) | Tabletop event trace or live AWS delivery. |
| [Lab 07 · Define a Lambda stack with AWS SAM](07-sam-and-cloudformation/README.md) | Local build and handler check. Live AWS deployment is optional. |
| [Lab 08 · Build a serverless inventory API](08-serverless-inventory-api/README.md) | Local tests and build. Live AWS deployment and signed requests are optional. |
| [Lab 09 · Run capstone quality checks in GitHub Actions](09-capstone-quality-checks/README.md) | Local checks and a hosted GitHub Actions run. Mark hosted checks pending if Actions is unavailable. |
| [Lab 10 · Deploy to a sandbox with GitHub OIDC](10-sandbox-oidc-deployment/README.md) | Tabletop workflow and trust review. Live AWS deployment and redeployment require GitHub and AWS setup. |
| [Lab 11 · Process inventory events with SQS and Lambda](11-async-inventory-events/README.md) | Local tests and build. Live AWS queue failure and redrive are optional. |
| [Lab 12 · Monitor inventory events and respond to an incident](12-observability-and-incident-response/README.md) | Local template check plus a tabletop drill or live AWS with a fresh Lab 11 stack. |
| [Lab 13 · Review security, performance, and cost](13-security-performance-and-cost/README.md) | Tabletop worksheet or live AWS measurements with a deployed Lab 08 API. |
| [Lab 14 · Run a containerized inventory service with PostgreSQL](14-container-database-architecture/README.md) | Local Docker drill or tabletop design. The AWS sandbox walkthrough is optional. |
| [Lab 15 · Design multi-account AWS governance](15-multi-account-governance/README.md) | Tabletop account and policy design. |
| [Lab 16 · Trace cross-account access and audit activity](16-cross-account-access-and-audit/README.md) | Tabletop policy and synthetic CloudTrail review. |
| [Lab 17 · Restore inventory data and measure recovery](17-backup-restore-and-disaster-recovery/README.md) | Local SQLite drill and tabletop RDS recovery plan. |
| [Lab 18 · Review the inventory API against the AWS Well-Architected Framework](18-well-architected-review/README.md) | Offline architecture review with a GitHub pull request. |

## Adding a lab

```text
labs/01-account-and-cli/
└── README.md
```

Add code or infrastructure templates beside the lab README once the exercise needs them. Include these sections in each lab README.

1. **Goal** — What you will build or observe.
2. **Prerequisites** — Tools, profile, region, permissions, and expected cost.
3. **Steps** — Console steps or reproducible commands with placeholders.
4. **Validation** — Expected behavior or sanitized output.
5. **Troubleshooting** — Common failures and how to reproduce or diagnose them.
6. **Rollback or cleanup** — How to undo the change or remove lab-owned resources and verify removal.
7. **References** — Relevant official AWS resources and any videos used.
