# Advanced AWS roadmap

Start after the [beginner roadmap](roadmap.md). Use the inventory API from [Lab 08](../labs/08-serverless-inventory-api/README.md) to practice releasing, operating, and troubleshooting a workload. See the [lab sequence](../labs/README.md#lab-sequence) for practice modes.

| Lab | Topic | Evidence of completion |
| --- | --- | --- |
| 09 | [Capstone quality checks](../labs/09-capstone-quality-checks/README.md) | Read the PR check results, run them locally, and explain what a green check covers. |
| 10 | [Sandbox deployments with GitHub OIDC](../labs/10-sandbox-oidc-deployment/README.md) | Explain the workflow and role trust. If deploying live, verify deployment and redeployment of a known-good revision. |
| 11 | [Asynchronous inventory events](../labs/11-async-inventory-events/README.md) | Test idempotency and partial batch failures locally. If deploying live, observe the failure and verify redrive from the dead-letter queue. |
| 12 | [Observability and incident response](../labs/12-observability-and-incident-response/README.md) | Use the runbook and tabletop evidence or live CloudWatch signals to diagnose the Lab 11 failure and explain how recovery is verified. |
| 13 | [Security, performance, and cost](../labs/13-security-performance-and-cost/README.md) | Review IAM boundaries, audit evidence, latency, failures, and cost using the tabletop worksheet or approved live measurements. |
| 14 | [Container and database architecture](../labs/14-container-database-architecture/README.md) | Demonstrate local PostgreSQL failure and recovery or predict the outcomes in a tabletop review. Explain the AWS design using ECS, an ALB, and private RDS. |

Keep each lab on a feature branch and open a PR for manual review. Run local checks first. Before any cloud exercise, confirm sandbox access, estimate costs, and document how to verify cleanup.

## Plan the live lab handoffs

- For live Lab 12, follow its instructions to deploy a fresh Lab 11 stack in the monitoring stack's Region. Wait until monitoring is ready before sending the events. Clean up both stacks after the drill. [Lab 12 deployment steps](../labs/12-observability-and-incident-response/README.md#2-optionally-deploy-the-monitoring-stack)
- For live Lab 13, use an approved Lab 08 API with the synthetic notebook item. If you cleaned up Lab 08, redeploy and seed it for this session, then follow its cleanup steps. [Lab 08 deployment and sample requests](../labs/08-serverless-inventory-api/README.md#3-optionally-deploy-and-try-signed-requests)

## References

- [GitHub Actions OIDC for AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
- [AWS Well-Architected Serverless Applications Lens](https://docs.aws.amazon.com/wellarchitected/latest/serverless-applications-lens/welcome.html)

## Advanced completion checklist

- [ ] I worked through Labs 09–13 and recorded evidence for local checks, delivery and access review, incident response, and the cost worksheet.
- [ ] I completed the Lab 14 local drill or its tabletop design review and explained the failure, recovery, and AWS architecture.
- [ ] I labeled any hosted or live checks that remain pending and verified cleanup for resources I created.

Continue with the [expert roadmap](expert-roadmap.md) after completing the advanced exercises.
