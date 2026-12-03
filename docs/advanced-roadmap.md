# Advanced AWS roadmap

Start after the [beginner roadmap](roadmap.md). Use the inventory API from [Lab 08](../labs/08-serverless-inventory-api/README.md) to practice releasing, operating, and troubleshooting a workload. Labs marked planned describe the intended exercises.

| Lab | Topic | Evidence of completion |
| --- | --- | --- |
| 09 | [Capstone quality checks](../labs/09-capstone-quality-checks/README.md) | Read the PR check results, run them locally, and explain what a green check covers. |
| 10 | [Sandbox deployments with GitHub OIDC](../labs/10-sandbox-oidc-deployment/README.md) | Use temporary credentials from a scoped AWS role to deploy from an explicitly triggered workflow. Review the change and demonstrate redeployment of a known-good revision. |
| 11 | [Asynchronous inventory events](../labs/11-async-inventory-events/README.md) | Process inventory events idempotently, identify partial batch failures, and redrive a simulated failure from the dead-letter queue. |
| 12 | [Observability and incident response](../labs/12-observability-and-incident-response/README.md) | Use a CloudWatch dashboard, DLQ alarm, and runbook to diagnose the Lab 11 failure and verify recovery. |
| 13 | [Security, performance, and cost](../labs/13-security-performance-and-cost/README.md) | Review IAM and deployment audit evidence, sample read latency and failures, and estimate cost from measured usage. |
| 14 | [Container and database architecture](../labs/14-container-database-architecture/README.md) | Run a containerized service with PostgreSQL, observe a dependency failure, and design its AWS equivalent with ECS, an ALB, and private RDS. |

Keep each lab on a feature branch and open a PR for manual review. Run local checks first. Before any cloud exercise, confirm sandbox access, estimate costs, and document how to verify cleanup.

## References

- [GitHub Actions OIDC for AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- [AWS Well-Architected Serverless Applications Lens](https://docs.aws.amazon.com/wellarchitected/latest/serverless-applications-lens/welcome.html)

Continue with the [expert roadmap](expert-roadmap.md) after completing the advanced exercises.
