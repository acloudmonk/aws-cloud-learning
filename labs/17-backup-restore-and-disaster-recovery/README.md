# Lab 17 · Restore inventory data and measure recovery

## Goal

Restore synthetic inventory data to a fresh database. Measure how long it takes to recover and how much recent data the restore loses. Apply those findings to a recovery plan for the PostgreSQL workload from [Lab 14](../14-container-database-architecture/README.md).

## Prerequisites

- Use Python 3.12 with its standard library. The drill uses SQLite as a local stand-in for the inventory database.
- The AWS recovery plan is a tabletop exercise. It requires no AWS credentials and incurs no AWS charges.

## Steps

### 1. Set recovery objectives

| Objective | Meaning | Local drill target |
| --- | --- | --- |
| Recovery time objective (RTO) | Maximum acceptable time to restore the agreed level of service after an interruption. | Within 30 seconds from the simulated outage to a verified query of the restored database. |
| Recovery point objective (RPO) | Maximum acceptable data loss expressed as time before the incident. | Restore a point within 60 seconds before the simulated outage. |

Record these targets before running the drill. A workload owner should set AWS targets using the business impact of downtime and lost writes. [AWS guidance on defining recovery objectives](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp01.html)

### 2. Back up and restore inventory data

Run from the repository root.

```powershell
python labs/17-backup-restore-and-disaster-recovery/restore_drill.py
```

The [drill](restore_drill.py) creates a disposable primary database with eight notebooks and takes a backup. It then updates the notebook quantity to twelve and inserts a row for five pens. After marking the primary unavailable, it restores the backup into a fresh database and verifies the restored contents. [Python SQLite backup API](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup)

- Record the measured database recovery time. The timer ends after the restored inventory query returns the expected baseline.
- Record the measured recovery-point gap from the selected backup point to the simulated outage. Then list the data differences. The notebook quantity reverted to eight and the pen row is missing.
- Compare both measurements to the objectives. A recovery-point gap within 60 seconds can still contain committed inventory changes. If the selected backup were five minutes old at the outage, the 60-second RPO would be missed regardless of how fast the restore ran.

These are measured SQLite timings for a simulated interruption. The drill excludes incident detection, cloud provisioning, application cutover, and reconciliation.

### 3. Plan the AWS recovery

Draft a tabletop runbook for the inventory API with Amazon RDS for PostgreSQL. Assign a decision owner, restore operator, and application verifier. Pick one incident, such as accidental inventory changes or a Region outage, and name the recovery method that covers it.

| Stage | Decisions and evidence |
| --- | --- |
| Prepare | Configure and verify automated backup retention against the workload's needs. Define how the team will detect suspect writes, identify the last known good time, and monitor backup freshness. If the design must cover a Region outage, verify that copies or replication and their keys are already available in the recovery Region. |
| Restore | For a logical incident, choose a point before the bad writes and confirm it is within the available RDS restore window. Point-in-time recovery creates a new DB instance. For a snapshot-based recovery, record the selected snapshot's timestamp. Check networking, database parameters, encryption, credential access, and capacity before directing clients to the restored instance. |
| Verify | Run a representative database query and an application smoke test against the recovered endpoint. Inspect critical rows and count missing or reverted writes. Decide who can reconcile the lost writes and approve reopening traffic. |
| Cut over | Record the service recovery time when the agreed user path works through the application. Update the database endpoint or secret configuration and record a backout plan that accounts for writes accepted after cutover. |
| Review | Compare the service recovery time and the gap between the selected recovery point and the interruption with the original goals. Record assumptions and choose a change, such as more frequent copies or a faster cutover process, if either target is missed. |

Estimate the cost of retained backups, cross-Region copies if needed, and the temporary restore instance before planning any live drill. [Amazon RDS point-in-time restore](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) · [Copying RDS snapshots](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CopySnapshot.html)

## Validation

- [ ] I verified the restored inventory and identified both kinds of data loss.
- [ ] I recorded elapsed recovery time, the recovery-point gap, and whether each met its objective.
- [ ] I labeled the local results and explained which steps would add time to an AWS recovery.
- [ ] My tabletop runbook identifies the recovery method, an application smoke test, a cutover owner, and how to handle writes after cutover.

## Troubleshooting

- If Python cannot be found, check `python --version` and use `py -3.12` on Windows if the Python launcher is installed.
- If SQLite reports that it cannot open a database, confirm the system temporary directory is writable and has free space.
- If restored data includes the pen row or the later notebook quantity, verify that the backup was captured before both writes and that the read used the restored database.

## Cleanup

The script removes its temporary databases when it exits normally or raises an exception. The AWS tabletop creates no resources. Keep real backup files, restore logs, and credential material outside the repository.

## References

- [AWS Well-Architected · Test disaster recovery implementation](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp03.html)
- [AWS re:Invent · Backup and disaster recovery strategies for increased resilience](https://www.youtube.com/watch?v=Gd7U-zGeZEo)
