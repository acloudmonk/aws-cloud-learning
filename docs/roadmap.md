# Beginner AWS roadmap

Plan for eight weeks at roughly three to five hours per week. For each week, read the official guide, try the exercise, then write down what you could reproduce and where you got stuck. Use [the resource list](resources.md) for each topic.

| Week | Learn | Practice and completion check |
| --- | --- | --- |
| 1 | Cloud basics, shared responsibility, Regions and Availability Zones, IAM, billing, AWS CLI v2 | Secure the root user with MFA, configure daily access with temporary credentials, and set a budget alert. Run `aws sts get-caller-identity --profile aws-learning` locally using your configured profile. Confirm the intended identity without publishing the output. |
| 2 | S3 buckets, objects, and public access controls | Upload, download, and compare a synthetic file in a private S3 bucket with Block Public Access enabled. Delete the objects and bucket. |
| 3 | EC2, VPCs, subnets, routing and security groups | Sketch how a request reaches a test instance. Use a sandbox for EC2 practice, or launch an eligible instance only after checking costs. Verify termination and check for leftover volumes and public IP allocations. |
| 4 | Lambda, execution roles, API Gateway, and CloudWatch Logs | Run a small Python Lambda with a synthetic test event and locate its log entry. Use the AWS docs to understand how API Gateway exposes it. Remove the function, lab-owned log group, and any lab-created role or API. |
| 5 | DynamoDB tables, partition keys, and access patterns | Create a table with synthetic items and retrieve one by partition key. Explain when to query versus scan, then remove the table. |
| 6 | SQS queues, SNS topics, event-driven design | Wire an SNS standard topic to an SQS standard queue in a sandbox. Publish a sample message, verify receipt, and remove the subscription, topic, and queue. |
| 7 | Infrastructure as code with AWS SAM and CloudFormation | Define a minimal Lambda stack, validate the template, then deploy it only in a sandbox or after a cost check. If deployed, delete the stack and verify deletion. |
| 8 | Capstone and AWS Well-Architected review | Build a small lab inventory API with API Gateway, Lambda, and DynamoDB. Document a create and read request, the Lambda IAM role, costs, and cleanup. Keep any deployed endpoint authenticated and open the capstone PR for manual review. |

## Before a live lab

Use AWS Educate or another provisioned sandbox when possible. In your own AWS account, check the Free Tier offer for your account, estimate costs, set a budget alert, and use a single region where practical. Budget notifications can arrive after costs accrue. Avoid leaving chargeable resources running between sessions. [AWS cost controls tutorial](https://docs.aws.amazon.com/hands-on/latest/control-your-costs-free-tier-budgets/control-your-costs-free-tier-budgets.html)

For temporary CLI access, follow the AWS IAM Identity Center guide and choose a named profile such as `aws-learning`. Use a lab-specific role with the permissions required by the exercise. [AWS CLI SSO guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)
