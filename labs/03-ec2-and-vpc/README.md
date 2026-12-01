# Lab 03 · Build an isolated VPC and explore EC2

## Goal

Build an isolated network in Amazon Virtual Private Cloud (VPC) and explain what its route table and security group each control. You can complete the networking exercise on paper or in the AWS console. Launching an EC2 instance is optional.

## Prerequisites

- For console work, use the approved learning account and Region from [Lab 01](../01-account-and-cli/README.md). Confirm that your role can create, describe, and delete the VPC, subnet, and security group. To launch the optional instance, you also need access to launch, inspect, and terminate it and to inspect and delete lab-owned EBS volumes.
- Check the rates for your Region before creating resources. The optional instance can incur compute and EBS storage charges. This lab uses no NAT gateway, load balancer, VPC endpoint, or public IPv4 address. Use a sandbox if available and skip the instance if you cannot confirm its cost. [VPC pricing](https://aws.amazon.com/vpc/pricing/) · [EC2 On-Demand pricing](https://aws.amazon.com/ec2/pricing/on-demand/) · [EBS pricing](https://aws.amazon.com/ebs/pricing/)

## Steps

### 1. Sketch the network and predict what can connect

```text
Learning Region
└── VPC lab-03-vpc · 10.42.0.0/16
    └── Isolated subnet lab-03-private · 10.42.1.0/24 · one Availability Zone
        ├── Main route table · 10.42.0.0/16 → local
        └── Optional EC2 instance · private IPv4 address
            └── Security group lab-03-isolated-sg · no inbound rules
```

- A **VPC** defines the network's address range. A **subnet** uses part of that range and belongs to one Availability Zone. Here, the subnet's `10.42.1.0/24` fits inside the VPC's `10.42.0.0/16`. [What is Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- A **route table** determines where traffic for a destination goes. The local route allows routing within the VPC. A **security group** determines what traffic an instance permits. With an empty inbound rule list, new inbound connections are blocked. [Subnet route tables](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html) · [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- Draw a request from your laptop to the instance. For this design, there is no internet gateway, default internet route, or public instance IP. The request has no direct internet path. For a hypothetical internet-facing IPv4 instance, label the internet gateway, the subnet's `0.0.0.0/0` route to that gateway, the instance's public IPv4 address, and the security group rule for the intended traffic. Keep this example on paper. [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

If you're doing the paper exercise, record your explanation and mark the console and instance checks as skipped.

### 2. Create and inspect the isolated subnet

1. In the VPC console, open **Your VPCs → Create VPC** and choose **VPC only**. Name it `lab-03-vpc`, enter IPv4 CIDR `10.42.0.0/16` using manual input, and choose no IPv6 CIDR block. Use a different range only if your sandbox requires it, then update the subnet range to fit. [Create a VPC](https://docs.aws.amazon.com/vpc/latest/userguide/create-vpc.html)
2. Open **Subnets → Create subnet**. Select the new VPC, name the subnet `lab-03-private`, choose one available Availability Zone in your lab Region, and enter `10.42.1.0/24` as its IPv4 CIDR. Check that **Auto-assign public IPv4 address** is off. [Create a subnet](https://docs.aws.amazon.com/vpc/latest/userguide/create-subnets.html)
3. Open the subnet's **Route table** tab and confirm that it uses the VPC's main route table. Expect a route for `10.42.0.0/16` with target `local` and no route for `0.0.0.0/0`. Leave the route table as created.
4. Under **Security groups**, create `lab-03-isolated-sg` in `lab-03-vpc` and describe it as an isolated lab instance group. Leave inbound rules empty. Confirm that the group belongs to the lab VPC.

### 3. Optionally launch one private EC2 instance

Use the EC2 console to launch a single instance. Review the following settings before choosing **Launch instance**. Skip the launch if the sandbox requires a public address or inbound access for this exercise. [Launch an EC2 instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html)

| Setting | Lab choice |
| --- | --- |
| Name | `lab-03-instance` |
| AMI and instance type | Amazon Linux 2023 from AWS Quick Start, with a small On-Demand instance type that matches the AMI architecture and fits your budget |
| Key pair | Choose the option to proceed without a key pair if your sandbox allows it. This exercise verifies the instance from the console. |
| Network | Edit network settings and choose `lab-03-vpc` and `lab-03-private`. Disable auto-assigned public IP and select only `lab-03-isolated-sg` as the existing security group. |
| Storage | Keep one root EBS volume with **Delete on termination** enabled. Add no extra volumes. |

In **EC2 → Instances**, select the new instance. Wait for it to show **Running** and for its status checks to pass. In **Networking**, confirm the correct VPC and subnet, a private IPv4 address in the subnet range, and an empty public IPv4 field. In **Security**, confirm that the intended group is attached with no inbound rules. Before terminating the instance, note the root EBS volume ID from **Storage** so you can verify cleanup. [EC2 status checks](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html)

## Validation

- [ ] I can explain how the route table and the security group affect connectivity.
- [ ] If I used the console, the subnet's route table had the local VPC route and no default internet route.
- [ ] If I launched an instance, its status checks passed and it had a private IPv4 address, no public IPv4 address, and no inbound security group rules.
- [ ] If I created resources, I confirmed their cleanup in the lab Region.

Record which checks passed or were skipped. Keep actual resource IDs, IP addresses, and account screenshots in your private notes.

## Cleanup

1. If you launched the instance, select only `lab-03-instance` in **EC2 → Instances**. Choose **Instance state → Terminate (delete) instance**, confirm, and wait for **Terminated**. A stopped instance can still have billable storage. [Terminate an EC2 instance](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-terminate-methods.html)
2. In **EC2 → Volumes**, look up the root volume ID noted earlier. If the lab-owned volume remains after termination and is **Available**, delete it and verify it is gone. [Delete an EBS volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-deleting-volume.html)
3. In **VPC → Your VPCs**, select only `lab-03-vpc`, choose **Actions → Delete VPC**, and review the resources listed for deletion. The console deletes the subnet and other listed VPC components with it. Confirm and refresh the VPC list. If a dependency blocks deletion, identify its owner before changing it. [Delete a VPC](https://docs.aws.amazon.com/vpc/latest/userguide/delete-vpc.html)

## References

- [What is Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Getting started with Amazon EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html)
- [What is Amazon EC2? · Amazon Web Services on YouTube](https://www.youtube.com/watch?v=t48aVpw6kkI)
