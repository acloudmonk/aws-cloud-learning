# Expert AWS roadmap

Start after the [advanced roadmap](advanced-roadmap.md). Use the inventory API as the reference workload. Practice setting measurable requirements and defending the design with test results and operational evidence. The labs below are planned.

| Lab | Topic | Evidence of completion |
| --- | --- | --- |
| 15 | Multi-account governance | Diagram workload, sandbox, audit, and log archive accounts. Explain the AWS Organizations structure and what selected service control policies would restrict. |
| 16 | Cross-account access and audit | Map deployment, operator, and audit roles. Trace how an account's activity reaches centralized CloudTrail logs. Show how you would verify an intended action succeeds and an out-of-scope action is denied. |
| 17 | Backup, restore, and disaster recovery | Define a recovery time objective and a recovery point objective. Restore or simulate recovery of the inventory data and report actual elapsed time and the amount of data lost or recovered. |
| 18 | Well-Architected review | Defend the proposed design against workload requirements. Record trade-offs, runbooks, cost assumptions, unresolved risks, and prioritized improvements in a reviewed PR. |

Start governance and cross-account work with diagrams and policy review. Use an approved sandbox with a cost and cleanup plan for any live drills. Label simulated evidence so reviewers can tell which measurements came from an actual recovery.

## References

- [AWS multi-account strategy for Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/aws-multi-account-landing-zone.html)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
- [Reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html)
