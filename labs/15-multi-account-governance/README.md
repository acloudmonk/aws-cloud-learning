# Lab 15 · Design multi-account AWS governance

## Goal

Design a multi-account landing zone for the inventory workload. Explain which account owns each responsibility, how service control policies (SCPs) constrain member accounts, and how to stage and roll back a policy change.

## Prerequisites

- Review the [inventory API](../08-serverless-inventory-api/README.md) and the [sandbox deployment model](../10-sandbox-oidc-deployment/README.md).
- Complete this lab as a tabletop exercise. It uses no AWS account and incurs no AWS charges. For a future deployment, estimate the underlying costs of logging, configuration recording, storage, and each workload. [AWS Control Tower pricing](https://aws.amazon.com/controltower/pricing/)

## Steps

### 1. Assign account responsibilities

```mermaid
flowchart TD
    Root["AWS Organizations root"]
    Root --> Management["Management account"]
    Root --> Security["Security OU"]
    Root --> Workloads["Workloads OU"]
    Root --> Sandbox["Sandbox OU"]
    Security --> Audit["Audit account"]
    Security --> Archive["Log archive account"]
    Workloads --> Test["Inventory nonproduction account"]
    Workloads --> Prod["Inventory production account"]
    Sandbox --> Training["Training account"]
    Sandbox --> Canary["Policy test account"]
```

An organizational unit (OU) groups member accounts that need common controls. The organization root is a hierarchy container. The management account is a distinct AWS account with organization administration and consolidated billing responsibilities. The root user is an identity within an account.

| Account | Responsibility |
| --- | --- |
| Management | Organization administration and consolidated billing. Keep workloads in member accounts. |
| Audit | Security review and approved cross-account audit access. |
| Log archive | Central storage and retention for organization logs. Limit writers and readers separately. |
| Inventory nonproduction and production | Separate workloads and deployment boundaries. Split the environments into separate OUs if they later need different inherited controls. |
| Training and policy test | Disposable exercises and a dedicated member account for rehearsing policy changes. |

AWS Organizations provides the account hierarchy and policy attachments. AWS Control Tower helps set up and govern a landing zone using AWS Organizations and other AWS services. Sketch where the roles and audit logs would live. Lab 16 will work through the cross-account access and logging paths. [Control Tower multi-account strategy](https://docs.aws.amazon.com/controltower/latest/userguide/aws-multi-account-landing-zone.html)

### 2. Predict the effect of two SCPs

Review the [sandbox Region guardrail](policies/sandbox-region-guardrail.json). It blocks four specific create actions when a covered principal requests an endpoint outside `ap-south-1` or `us-east-1`. It does not cover every provisioning action or guarantee where a cross-Region operation has effects. Review the [prevent member leave policy](policies/prevent-member-leave.json), which blocks a covered member-account principal from calling `organizations:LeaveOrganization`.

For this exercise, assume both example policies are attached to **Sandbox OU**, and `FullAWSAccess` is retained along the path. An SCP establishes a permissions ceiling. An applicable explicit deny wins even if an IAM policy allows the request. Requests that pass these examples still need an applicable permission grant and can be restricted by other policies. SCPs apply to covered member-account principals, including the member account root user. The management account and service-linked roles are outside SCP enforcement. [SCP effects and exceptions](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [SCP evaluation](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html)

Predict whether either example denies or does not cover each request before reading the result.

| Request | Expected result from these SCPs |
| --- | --- |
| Training role calls `ec2:RunInstances` in `eu-west-1` | Denied by the Region guardrail. |
| Training role calls `ec2:RunInstances` in `ap-south-1` | The Region guardrail does not deny it. The role still needs permission. |
| Training role calls `ec2:DescribeInstances` in `eu-west-1` | Neither example denies this read action. |
| Training account root user calls `organizations:LeaveOrganization` | Denied by the member leave policy. |
| Nonproduction role calls `lambda:CreateFunction` in `eu-west-1` | The account is outside Sandbox OU. Check its own policies separately. |
| A management account role calls a covered create action | SCPs do not restrict the management account. Inspect the role's permissions separately. |

### 3. Plan a rollout and rollback

Write a short change proposal. Start with a direct attachment to the dedicated **policy test account**. Record the current attachments and policy versions, identify the change owner and rollback operator, and define the permissions and requests used to check the expected denials and legitimate access. Keep the test cases synthetic. Use a dry-run or harmless read where supported and authorized. Simulate leaving the organization as a tabletop case.

Use these acceptance checks before proposing a wider attachment.

- At least one intended restriction has evidence, and expected deployment and cleanup paths still work in the test account.
- Existing permissions and dependencies were reviewed before changing the scope.
- An operator authorized to manage Organizations policies can detach the new policy or restore the previous document. The rollout record identifies the exact target and prior policy version.

The rollback plan should name what would trigger it, who would make the change, and how to verify restored access. Review results before considering wider rollout. [AWS guidance on testing SCP effects](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

## Validation

- [ ] I can distinguish the organization root, management account, OUs, and account root users.
- [ ] I explained all six request outcomes and one limitation of the Region guardrail.
- [ ] I documented a staged rollout, a rollback owner, and a check that verifies recovery.

## Troubleshooting

- If a request is denied in an approved Region, trace the complete root-to-account SCP path and the caller's IAM policy before adjusting the Region list.
- If a request unexpectedly passes, check the caller's account, its OU, the policy attachments, and whether the action and Region match the condition. Use the called endpoint Region when evaluating `aws:RequestedRegion`.

## Cleanup

This tabletop exercise creates no resources or policy attachments. Use account aliases and example Regions in your review notes. Keep actual account IDs, policies containing private identifiers, and console exports in approved private storage.

## References

- [AWS Organizations SCP syntax](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_syntax.html)
- [AWS global condition keys, including RequestedRegion](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html#condition-keys-requestedregion)
- [What is AWS Control Tower? · AWS on YouTube](https://www.youtube.com/watch?v=daLvEb44d5Q)
