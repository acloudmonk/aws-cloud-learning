# Lab 14 · Run a containerized inventory service with PostgreSQL

## Goal

Run a containerized inventory read against PostgreSQL, see how the application behaves when the database stops, and design the equivalent request path using ECS on Fargate, an Application Load Balancer (ALB), and private RDS.

## Prerequisites

- For the local exercise, use Docker with Linux containers, Docker Compose, Python 3.12, and PowerShell. The workstation needs access to public image and package registries for the first build. No AWS sign-in is needed.
- For an optional AWS sandbox walkthrough, use an approved VPC, test client, and deployment role. Complete the architecture and cost review first. [AWS design and sandbox walkthrough](aws-design.md)

## Steps

### 1. Read the local configuration

The [Compose configuration](compose.yaml) starts a Python web container and a PostgreSQL container. The API listens on port 8080 and Compose publishes it only on your machine's loopback address. PostgreSQL listens on the Compose network and has no host port mapping. The [seed SQL](db/seed.sql) creates a synthetic inventory row on first initialization.

The [handler](app.py) has a process check at `GET /health`, a database reachability check at `GET /ready`, and a database-backed route at `GET /items/notebook`. Predict which responses will change when PostgreSQL stops. [Compose startup and health checks](https://docs.docker.com/compose/how-tos/startup-order/)

### 2. Start the services and read an item

From the repository root, run these commands in PowerShell. Keep the same terminal open until cleanup. The password is generated for this disposable local database and held in the current shell.

```powershell
Set-Location labs/14-container-database-architecture
$env:LAB_DB_PASSWORD = python -c 'import secrets; print(secrets.token_urlsafe(24))'
docker compose up --build --detach --wait --wait-timeout 120
if ($LASTEXITCODE -ne 0) { throw 'The lab services did not become healthy.' }
Invoke-RestMethod http://127.0.0.1:8080/ready
Invoke-RestMethod http://127.0.0.1:8080/items/notebook
```

Expect `ready` and an item with ID `notebook`, name `Notebook`, and quantity `8`.

### 3. Stop the dependency and observe recovery

```powershell
docker compose stop db
curl.exe -i http://127.0.0.1:8080/health
curl.exe -i http://127.0.0.1:8080/ready
curl.exe -i http://127.0.0.1:8080/items/notebook
```

Expect `200` from `/health` and `503` from both database-dependent routes. The API process is still running. Check `docker compose logs api` for the sanitized database failure message.

```powershell
docker compose up --detach --wait --wait-timeout 120
if ($LASTEXITCODE -ne 0) { throw 'The lab services did not recover.' }
Invoke-RestMethod http://127.0.0.1:8080/items/notebook
```

The original item should still be available because the database volume persisted across the stop and restart.

### 4. Design the AWS version

Work through the [AWS design](aws-design.md). For each hop, note the source, destination, port, and access controls. Choose a health-check policy and estimate the cost of leaving the service running for one hour and for a month. Explain which local observations you can use to diagnose a similar failure on AWS. Complete the design exercise offline if you have no approved sandbox.

## Validation

- [ ] I observed a successful database read, a database outage, and recovery, or labeled my predicted results as tabletop.
- [ ] I can explain which security group allows each connection and why RDS needs private subnets across two Availability Zones.
- [ ] I documented how a task pulls its image and obtains database access and how I would diagnose unhealthy targets.
- [ ] I estimated operating costs and verified cleanup for any resources I created.

## Troubleshooting

- If Docker cannot connect to its engine, start Docker Desktop with Linux containers and run `docker info` before trying again. Use the AWS design exercise if you cannot run containers.
- If port 8080 is taken, change only the published host port in `compose.yaml` and use that port in your local requests. Leave the application and its health check on container port 8080.
- If you generated a different password while keeping an earlier lab volume, PostgreSQL still uses the password associated with that volume. Use the original value or remove the disposable lab volume with the cleanup command below and start over.

## Cleanup

From the **Lab 14** directory, remove the disposable Compose services and database volume, then clear the generated value from your shell.

```powershell
docker compose down --volumes
if ($LASTEXITCODE -ne 0) { throw 'Lab 14 Compose cleanup did not finish.' }
Remove-Item Env:LAB_DB_PASSWORD
```

See the [AWS design cleanup plan](aws-design.md#cleanup-plan) if you created sandbox resources.

## References

- [Application Load Balancers for Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html)
- [Working with an RDS DB instance in a VPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html)
- [Amazon ECS and AWS Fargate overview · AWS on YouTube](https://www.youtube.com/watch?v=yi22xrvPnPk)
