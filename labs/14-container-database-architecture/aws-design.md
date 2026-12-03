# AWS design for the container inventory service

```mermaid
flowchart LR
    Client["Approved client with VPC access"]
    subgraph VPC["VPC across two Availability Zones"]
        ALB["Internal ALB in two subnets"]
        ECS["ECS Fargate service in private app subnets"]
        RDS["Private RDS PostgreSQL in a DB subnet group"]
        ALB -->|"HTTP 8080 to IP targets"| ECS
        ECS -->|"PostgreSQL over TLS 5432"| RDS
    end
    Client -->|"HTTPS 443"| ALB
```

## Network and identity review

| Connection | Required boundary |
| --- | --- |
| Client → ALB | The internal listener uses HTTPS and a certificate matching the client hostname. Its security group accepts 443 only from the approved test network. The client needs a route into the VPC and security group access. |
| ALB → ECS | The task security group accepts TCP 8080 from the ALB security group. The ALB can send to that group and port. Fargate uses `awsvpc` networking, so the target type is `ip`. Disable public addresses for tasks. |
| ECS → RDS | The instance uses a DB subnet group spanning two Availability Zones, with **Public access** off. The database security group accepts TCP 5432 from the task security group. If an approved migration client needs access, limit it separately and remove its access afterward. A two-AZ subnet group supports placement in either AZ. RDS Multi-AZ is a separate availability setting. |
| ECS → dependencies | Private tasks need a route to ECR, S3 image layers, CloudWatch Logs, and Secrets Manager. Review the required VPC endpoints and their policies or use the sandbox's approved egress path. |

The ECS **task execution role** pulls the private ECR image, publishes container logs, and accesses the specific secret if ECS injects it. The container connects to PostgreSQL as a read-only database user. Give a **task role** only the AWS API permissions the application itself needs. [ECR VPC endpoints](https://docs.aws.amazon.com/AmazonECR/latest/userguide/vpc-endpoints.html) · [ECS secret injection](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html)

Use `/health` for the ALB target check in this design. A shared database outage can affect every replica at once, so use `/ready` and application error responses to detect the database failure separately. Monitor the healthy target count and 5xx responses. Review ALB behavior when all targets are unhealthy before using a dependency-sensitive target check. [ALB target group health checks](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)

## Optional sandbox walkthrough

Use this as a deployment review with your sandbox administrator. The repository includes the local container and schema. The network, certificate, database credentials, and image registry are sandbox-specific.

1. Confirm the VPC subnets, routes, security groups, and private client path above. Plan how the tasks will reach their startup dependencies without public IPs.
2. Create a private PostgreSQL instance in the approved DB subnet group. From an approved migration client, initialize the lab database with the [seed SQL](db/seed.sql). Create a separate application user with access to connect to that database, use the schema, and select from `items`.
3. Store the application password in Secrets Manager. Publish the container image to the sandbox's private ECR repository. Include the official AWS RDS CA bundle in the sandbox image at a readable path. In the task definition, set `PGHOST` to the RDS DNS endpoint and set `PGPORT`, `PGDATABASE`, and `PGUSER` for the lab. Inject `PGPASSWORD` from Secrets Manager. Set `PGSSLMODE=verify-full` and point `PGSSLROOTCERT` to the bundle. Replace running tasks after rotating a secret injected as an environment variable. [TLS for PostgreSQL on RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html)
4. Set up the internal ALB with its approved HTTPS certificate, and connect it to an IP target group on port 8080 with the `/health` check. Create the ECS service in the private app subnets using that target group. Confirm the image matches the runtime architecture and that targets register as healthy. [Use an ALB with ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html)
5. From the approved client, request `/health`, `/ready`, and `/items/notebook` through the ALB. Verify the expected item and confirm that tasks and the database have no public address. Use the local fault exercise for the database outage scenario.

Record diagram changes, intended access, and test outcomes. Keep live endpoints, IP ranges, resource identifiers, and credentials in private notes.

## Cost worksheet

Estimate both one hour and one month in your Region. Use the task count and sizes you plan to run, and state your traffic and availability assumptions.

| Charge | Quantity to estimate |
| --- | --- |
| Fargate | Task runtime, allocated vCPU, memory, and any additional ephemeral storage. [Fargate pricing](https://aws.amazon.com/fargate/pricing/) |
| ALB | Load balancer hours and capacity units based on the test traffic. [Load balancing pricing](https://aws.amazon.com/elasticloadbalancing/pricing/) |
| RDS PostgreSQL | Instance hours, deployment mode, storage, backups, and any applicable I/O. [RDS PostgreSQL pricing](https://aws.amazon.com/rds/postgresql/pricing/) |
| Network and support services | Endpoints or NAT, applicable data transfer, ECR images, Secrets Manager, and CloudWatch Logs. [VPC pricing](https://aws.amazon.com/vpc/pricing/) · [AWS Pricing Calculator](https://calculator.aws/) |

For example, two tasks with 0.25 vCPU and 0.5 GiB each consume 0.5 vCPU-hours and 1 GiB-hour over one hour. Applying a 730-hour assumption gives 365 vCPU-hours and 730 GiB-hours in a month. Calculate ALB and RDS hours separately. Compare this running baseline with the request-based serverless example in [Lab 13](../13-security-performance-and-cost/review-worksheet.md).

## Cleanup plan

Track which resources were created for this lab so you can identify remaining charges. Remove the lab ECS service and tasks first, then remove the lab ALB and target group. Delete the disposable RDS instance and review retained snapshots and backups. Remove lab-only ECR images, secrets, log groups, endpoints or NAT, and networking resources after their dependencies are gone. Verify each removal in the sandbox and keep shared resources in place.
