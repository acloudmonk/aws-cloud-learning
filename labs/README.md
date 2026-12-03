# AWS labs

Follow the [beginner](../docs/roadmap.md), [advanced](../docs/advanced-roadmap.md), and [expert](../docs/expert-roadmap.md) roadmaps. Add each lab on its own feature branch as you reach it.

- [Lab 01 · AWS account, billing, and CLI setup](01-account-and-cli/README.md)
- [Lab 02 · Store a file in a private S3 bucket](02-private-s3-bucket/README.md)
- [Lab 03 · Build an isolated VPC and explore EC2](03-ec2-and-vpc/README.md)
- [Lab 04 · Run a Lambda function and read its logs](04-lambda-and-cloudwatch/README.md)
- [Lab 05 · Read DynamoDB items with GetItem, Query, and Scan](05-dynamodb-access-patterns/README.md)
- [Lab 06 · Deliver SNS notifications to an SQS queue](06-sns-and-sqs/README.md)
- [Lab 07 · Define a Lambda stack with AWS SAM](07-sam-and-cloudformation/README.md)
- [Lab 08 · Build a serverless inventory API](08-serverless-inventory-api/README.md)
- [Lab 09 · Run capstone quality checks in GitHub Actions](09-capstone-quality-checks/README.md)
- [Lab 10 · Deploy to a sandbox with GitHub OIDC](10-sandbox-oidc-deployment/README.md)
- [Lab 11 · Process inventory events with SQS and Lambda](11-async-inventory-events/README.md)
- [Lab 12 · Monitor inventory events and respond to an incident](12-observability-and-incident-response/README.md)
- [Lab 13 · Review security, performance, and cost](13-security-performance-and-cost/README.md)
- [Lab 14 · Run a containerized inventory service with PostgreSQL](14-container-database-architecture/README.md)
- [Lab 15 · Design multi-account AWS governance](15-multi-account-governance/README.md)
- [Lab 16 · Trace cross-account access and audit activity](16-cross-account-access-and-audit/README.md)
- [Lab 17 · Restore inventory data and measure recovery](17-backup-restore-and-disaster-recovery/README.md)
- [Lab 18 · Review the inventory API against the AWS Well-Architected Framework](18-well-architected-review/README.md)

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
