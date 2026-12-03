# Lab 16 · Trace cross-account access and audit activity

## Goal

Design how an inventory operator gains temporary read access in a workload account. Use synthetic CloudTrail events to explain who called AWS, which role they used, and where an auditor would find the evidence.

## Prerequisites

- Review the [GitHub OIDC deployment model](../10-sandbox-oidc-deployment/README.md) and the [multi-account design](../15-multi-account-governance/README.md).
- Use a text editor and the files in this lab. The account IDs, role names, and events are examples. This exercise runs offline and incurs no AWS charges.

## Steps

### 1. Assign roles and trust

| Role | Account | Intended scope |
| --- | --- | --- |
| InventoryDeployment | Inventory nonproduction | Deploy the inventory stack through a separately scoped CI role. Reuse the OIDC design from Lab 10 for this environment. |
| InventoryOperator | Inventory nonproduction | Read the resource policy of the inventory API function during an investigation. |
| CloudTrailAuditRead | Log archive | Read the approved organization log prefix and decrypt those objects if the archive uses a customer managed KMS key. An authorized auditor starts from the Audit account. |

In this exercise, a human has already signed in through the organization's identity provider and is using the `PlatformOperator` source role in a separate operations account. Review the policies for the next hop.

1. The [source role permission](policies/source-assume-inventory-operator.json) authorizes `sts:AssumeRole` on the single destination role.
2. The [destination role trust policy](policies/inventory-operator-trust.json) names the exact source role ARN.
3. The [destination role permissions](policies/inventory-operator-permissions.json) allow `lambda:GetPolicy` on the unqualified `inventory-api` function ARN in `ap-south-1`.

Cross-account role assumption requires both sides to allow the request. After it succeeds, subsequent requests use the role session's permissions, subject to applicable SCPs, permissions boundaries, session policies, and other policy evaluation rules. For this exercise, assume the function has a resource policy to read, and the three sample documents provide the only relevant allows. [IAM cross-account access](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies-cross-account-resource-access.html) · [Lambda IAM action and resource types](https://docs.aws.amazon.com/service-authorization/latest/reference/list_lambda.html)

### 2. Route and protect audit evidence

1. Have the organization management account or an authorized CloudTrail delegated administrator manage a multi-Region organization trail. Include both read and write management events for the API calls in this lab.
2. Deliver logs to a private S3 bucket in Log archive. Scope CloudTrail delivery through the bucket policy to the organization trail ARN using `aws:SourceArn` and permit the required organization delivery prefix. Member-account logs are grouped under `AWSLogs/<organization-id>/<account-id>/CloudTrail/<region>/` after any configured S3 prefix.
3. Keep log policy administration and retention separate from audit read access. Enable log file integrity validation and schedule a verification step. Enable encryption and confirm that both CloudTrail delivery and approved audit reads work with the chosen key policy when using SSE-KMS.
4. Look for evidence in the organization trail's archive. The CloudTrail console's Event history is specific to the current account and Region.

[Organization trails](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) · [CloudTrail bucket policy](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html) · [Log integrity validation](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html)

### 3. Trace the operator session

Open [the synthetic CloudTrail records](evidence/cloudtrail-management-events.json). The fixture combines selected fields from records that would be delivered to separate account prefixes. Use `eventSource`, `eventName`, `recipientAccountId`, `userIdentity`, and `errorCode` to complete the exercise.

| Request | Expected evidence |
| --- | --- |
| `PlatformOperator` assumes `InventoryOperator` | A successful STS event. Find the requested role ARN and resulting assumed-role ARN, then match that session ARN to the Lambda events. |
| The session calls `lambda:GetPolicy` for `inventory-api` | A read management event in the workload account. Match the caller session and its issuer to the destination role and confirm the function ARN. |
| The same session calls `lambda:UpdateFunctionConfiguration` | A workload-account event with `AccessDeniedException`. The destination permissions omit the write action. |
| `InventoryViewer` tries to assume `InventoryOperator` | A denied STS call in the source account. Assume the viewer has a source-side allow for the exercise. The destination trust still excludes that role. |

Use the session ARN for this synthetic trace. Session names can be reused. For live investigations, narrow by time, recipient account, and event identifiers, and use verified source identity when your identity setup provides it. If two accounts received copies of the same AWS action, use `sharedEventID` when present to pair those copies. A denied cross-account STS request has no target-account record in CloudTrail. Lambda event names can include an API date or version suffix. [CloudTrail record fields](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [IAM and STS events in CloudTrail](https://docs.aws.amazon.com/IAM/latest/UserGuide/cloudtrail-integration.html) · [Lambda events in CloudTrail](https://docs.aws.amazon.com/lambda/latest/dg/logging-using-cloudtrail.html)

## Validation

- [ ] I can distinguish the source permission, the destination trust policy, and the destination session permissions.
- [ ] I matched the successful role assumption to the subsequent read and denied write using the session ARN.
- [ ] I identified the source-account record for the denied role assumption and the archive prefix for each recipient account.

## Troubleshooting

- If role assumption fails, verify the current source role, the role ARN named in the source permission, the destination trust, and any applicable SCP or permissions boundary. Start with the source account's evidence for a denied STS request.
- If the role assumption succeeds and a resource request fails, check the destination role's action and resource scope, then review applicable policy limits. For a successful `GetPolicy`, the function must also have a resource policy.
- If records are missing from the archive, check the trail's management event selectors, logging status, Region, S3 prefix and bucket policy, and KMS permissions when applicable.

## Cleanup

This exercise creates no resources or credentials. Use the checked-in synthetic data for review notes. Keep real CloudTrail exports and session details in approved private storage outside the repository.

## References

- [IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)
- [CloudTrail management events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-management-events-with-cloudtrail.html)
- [AWS re:Invent · A security operator’s guide to practical AWS CloudTrail analysis](https://www.youtube.com/watch?v=Tr78kq-Oa70)
