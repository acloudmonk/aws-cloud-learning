# Lab 01 · AWS account, billing, and CLI setup

## Goal

Understand who is responsible for what in AWS, secure access to a learning account, set a spending alert, and verify which identity your AWS CLI commands use.

## Prerequisites

- Windows PowerShell, a web browser, and AWS CLI v2. If the CLI needs installing, use the Windows instructions. [AWS CLI v2 installation](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- A personal learning account you administer, or an approved sandbox with an assigned AWS identity. With a managed sandbox, leave root MFA and billing to the account owner. If you only have console access, complete the console steps you are authorized to run and mark CLI verification as pending.
- For the CLI exercises, an IAM Identity Center access portal URL, its SSO Region, and a role assigned to you for the learning account. For AWS Budgets, use an identity with billing and budget permissions.
- The lab deploys no workloads. Review your account plan and the pricing for the budget options you choose before setting them up. [AWS Free Tier](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier.html) · [AWS Budgets pricing](https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/)

## Steps

### 1. Learn the three concepts you’ll use

- **Shared responsibility** means AWS secures the infrastructure that runs AWS services, while you manage responsibilities such as identity permissions and access to your data. The split depends on the service. [AWS shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/)
- An AWS **Region** is a separate geographic area, and each Region contains multiple **Availability Zones**. Choose one lab Region so you know where to look for resources later. [AWS Global Infrastructure](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)
- **IAM** controls who can sign in and what they can do. Use a role with the permissions required for learning exercises and obtain temporary credentials through IAM Identity Center. [IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)

### 2. Secure access to your personal learning account

1. Sign in as the root user to handle root security only. Open **Security credentials** and find **Multi-factor authentication (MFA)**.
2. If you need to enroll an authenticator app, choose **Assign MFA device** and complete the enrollment on your device. Keep the setup QR code and one-time codes private. [AWS root MFA instructions](https://docs.aws.amazon.com/IAM/latest/UserGuide/enable-virt-mfa-for-root.html)
3. Sign out of root. Use your assigned IAM Identity Center identity for daily access. If you administer the account and need to set up IAM Identity Center, follow the AWS setup guide. [Get started with IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/getting-started.html)

### 3. Create a monthly budget alert

1. Open **Billing and Cost Management → Budgets** with an authorized identity. Check whether an existing budget already covers your lab spending.
2. If you need one, choose **Create budget → Use a template (simplified) → Monthly cost budget**. Give it a recognizable name, enter a monthly amount you are comfortable spending, and add an email address you monitor.
3. Review the alert thresholds and recipient, create the budget, then verify it appears in the list. Budget alerts can be delayed and spending can continue after an alert. [Creating a budget](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)

### 4. Configure a named CLI profile

Open PowerShell and check that the output starts with `aws-cli/2`.

```powershell
aws --version
```

If you already have an authorized `aws-learning` SSO profile for the intended account, reuse it. Otherwise, run the configuration wizard.

```powershell
aws configure sso --profile aws-learning
```

Enter the portal's SSO start URL and SSO Region, complete the browser authorization, and select the intended account and role. If the wizard asks for a default client Region, enter the Region chosen for your labs. The SSO Region is where IAM Identity Center is configured and may differ from your lab Region. Keep the profile in the AWS CLI's default home-directory location. [AWS CLI SSO guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)

### 5. Verify your identity

```powershell
aws sso login --profile aws-learning
aws sts get-caller-identity --profile aws-learning --output json --no-cli-pager
```

Complete browser sign-in when prompted. Privately compare the returned `Account` and `Arn` with the account and role you expected. If they differ, stop and check the profile selection before using it for later labs. If the session expires, rerun the sign-in command. [AWS CLI command reference for GetCallerIdentity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

## Validation

- [ ] I can explain the difference between a Region and an Availability Zone and give one example of my security responsibilities.
- [ ] Root MFA is enabled on my personal learning account or handled by the sandbox owner.
- [ ] A budget alert covers my learning account or the sandbox owner handles billing.
- [ ] The CLI identity check returned the expected account and role, or I recorded that CLI access is pending.

Record only the outcome and any sanitized notes. Keep account IDs, role ARNs, access portal URLs, credentials, MFA information, alert recipients, and console screenshots out of GitHub.

## Cleanup

This lab creates no workload resources. Keep the budget alert, MFA, and CLI profile for later labs. On a shared machine, sign out of the console when finished. If you need to clear CLI SSO sessions, `aws sso logout` clears cached SSO credentials across all CLI SSO profiles on the machine. [AWS CLI SSO sign-out](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html#cli-configure-sso-logout)

## References

- [Lab 01 resources from the AWS roadmap](../../docs/resources.md#official-aws-references)
- [What is AWS? · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=a9__D53WsUs)
