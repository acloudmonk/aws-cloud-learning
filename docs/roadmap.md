# Beginner AWS roadmap

Plan for eight weeks at roughly three to five hours per week. For each week, read the official guide, try the exercise, then write down what you could reproduce and where you got stuck. Use [the resource list](resources.md) for each topic.

| Week | Learn | Practice and completion check |
| --- | --- | --- |
| 1 | Cloud basics, shared responsibility, Regions and Availability Zones, IAM, billing, AWS CLI v2 | Follow [Lab 01](../labs/01-account-and-cli/README.md) to secure account access, set a budget alert, and verify your named CLI profile without publishing the output. |
| 2 | S3 buckets, objects, and public access controls | Follow [Lab 02](../labs/02-private-s3-bucket/README.md) to upload, download, and compare a synthetic file in a private S3 bucket. Verify Block Public Access and clean up the lab resources. |
| 3 | EC2, VPCs, subnets, routing and security groups | Follow [Lab 03](../labs/03-ec2-and-vpc/README.md) to inspect an isolated subnet and its routes. Optionally launch a private EC2 instance, verify its status, and clean up the instance, storage, and VPC. |
| 4 | Lambda, execution roles, API Gateway, and CloudWatch Logs | Follow [Lab 04](../labs/04-lambda-and-cloudwatch/README.md) to invoke a Python Lambda, find its CloudWatch log, and sketch how an authenticated HTTP API could invoke it. Clean up the function, log group, and lab-owned role. |
| 5 | DynamoDB tables, partition keys, sort keys, and access patterns | Follow [Lab 05](../labs/05-dynamodb-access-patterns/README.md) to retrieve one item by its full key, query a category, compare a filtered scan, and remove the table. |
| 6 | SQS queues, SNS topics, event-driven design | Follow [Lab 06](../labs/06-sns-and-sqs/README.md) to subscribe a standard queue to a standard topic, verify delivery of a synthetic event, and remove the subscription, topic, and queue. |
| 7 | Infrastructure as code with AWS SAM and CloudFormation | Follow [Lab 07](../labs/07-sam-and-cloudformation/README.md) to lint and build a Lambda stack locally. Optionally deploy it, invoke the function, and verify stack and artifact cleanup. |
| 8 | Capstone and AWS Well-Architected review | Follow [Lab 08](../labs/08-serverless-inventory-api/README.md) to build and test a serverless inventory API. Review its IAM boundaries, optional signed requests, costs, and cleanup. |

## Before a live lab

Use AWS Educate or another provisioned sandbox when possible. In your own AWS account, check the Free Tier offer for your account, estimate costs, set a budget alert, and use a single region where practical. Budget notifications can arrive after costs accrue. Avoid leaving chargeable resources running between sessions. [AWS cost controls tutorial](https://docs.aws.amazon.com/hands-on/latest/control-your-costs-free-tier-budgets/control-your-costs-free-tier-budgets.html)

For temporary CLI access, follow the AWS IAM Identity Center guide and choose a named profile such as `aws-learning`. Use a lab-specific role with the permissions required by the exercise. [AWS CLI SSO guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)

## Beginner completion checklist

- [ ] I worked through Labs 01–06 in order and recorded the results or pending checks for my available practice modes.
- [ ] I built and tested the Lab 07 SAM example and the Lab 08 inventory API locally. I can explain how a request reaches the database and how IAM controls access.
- [ ] I marked any live checks I did not run and verified cleanup for the resources I created.

Continue with the [advanced roadmap](advanced-roadmap.md).
