# Expert AWS roadmap

Start after the [advanced roadmap](advanced-roadmap.md). Use the inventory API as the reference workload. Practice setting measurable requirements and defending the design with test results and operational evidence. Labs marked planned describe the intended exercises.

| Lab | Topic | Evidence of completion |
| --- | --- | --- |
| 15 | [Multi-account governance](../labs/15-multi-account-governance/README.md) | Design a landing zone and use tabletop requests to explain how service control policies restrict sandbox activity. |
| 16 | [Cross-account access and audit](../labs/16-cross-account-access-and-audit/README.md) | Map deployment, operator, and audit roles. Review a two-sided IAM trust relationship and use synthetic CloudTrail events to trace one allowed and two denied requests. |
| 17 | [Backup, restore, and disaster recovery](../labs/17-backup-restore-and-disaster-recovery/README.md) | Restore synthetic inventory data locally, measure recovery time and the recovery-point gap, and explain how to validate an Amazon RDS recovery. |
| 18 · Planned | Well-Architected review | Defend the proposed design against workload requirements. Record trade-offs, runbooks, cost assumptions, unresolved risks, and prioritized improvements in a reviewed PR. |

Start governance and cross-account work with diagrams and policy review. Use an approved sandbox with a cost and cleanup plan for any live drills. Label simulated evidence so reviewers can tell which measurements came from an actual recovery.

## References

- [AWS multi-account strategy for Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/aws-multi-account-landing-zone.html)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/framework.html)
- [Reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/framework/reliability.html)
