# Lesson 9 — Configure VPC and Networking for ECS with CloudFormation

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 8: EC2 Container Hosts](08-ec2-container-hosts.md) | [Course index](../README.md) | [Extra: How traffic moves in a VPC →](09a-vpc-traffic-flows.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The network an EC2 cluster needs](#1-the-network-an-ec2-cluster-needs) | The VPC, the four subnets, and what lives in each |
| [2. Why the container instances need a way out](#2-why-the-container-instances-need-a-way-out) | What the hosts must reach, and the three ways to reach it |
| [3. The route tables and ACLs in ECSDemo](#3-the-route-tables-and-acls-in-ecsdemo) | Which table each subnet uses, and the two allow-all ACLs |
| [4. Building the network with CloudFormation](#4-building-the-network-with-cloudformation) | The template, creating the stack, and checking the result |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, resilience, and security |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |

---

### Revision summary

**Why it matters:** EC2 container instances should not be reachable from the internet, but they must still reach Amazon ECS and Amazon ECR. The network gives them outbound access only.

The ideas behind this network, such as route tables and gateways, are explained step by step in [How traffic moves in a VPC](09a-vpc-traffic-flows.md).

#### The ECSDemo network

One VPC, `10.0.0.0/16`, in Oregon (`us-west-2`), across two Availability Zones (AZs, separate data centre groups).

| Subnet | Address range | What runs there |
|:---|:---|:---|
| PublicSubnet1 (AZ 1) | `10.0.0.0/24` | The load balancer and the only NAT gateway |
| PublicSubnet2 (AZ 2) | `10.0.1.0/24` | The load balancer |
| PrivateSubnet1 (AZ 1) | `10.0.2.0/24` | EC2 container instances |
| PrivateSubnet2 (AZ 2) | `10.0.3.0/24` | EC2 container instances |

#### The two route tables

| Route table | Used by | `0.0.0.0/0` (anywhere outside the VPC) goes to |
|:---|:---|:---|
| `pubdemo` | Both public subnets | The internet gateway `ECSDemoIGW` |
| `pridemo` | Both private subnets | The NAT gateway |

Both tables also have the automatic `local` route, so all four subnets can talk to each other.

#### Why the hosts need a way out

The ECS agent on each host must reach the ECS service, and Docker must pull images from ECR. Both live on public AWS addresses. A private host with no NAT gateway and no VPC endpoints never joins the cluster.

#### When to use each way out

| Choice | Use it when | Example |
|:---|:---|:---|
| Host in a public subnet with a public IP | A quick test where security does not matter | A one-hour lab |
| Host in a private subnet with a NAT gateway | The normal setup: hosts hidden, simple to run | A company web API |
| Host in a private subnet with VPC endpoints | Traffic must never touch the internet, or NAT data costs are high | A bank's internal system |

#### Building it with CloudFormation

AWS CloudFormation reads a template file (`ECSVPC.yaml`) and creates every resource as one *stack*. Create the stack named `ECSDemo` in `us-west-2`, keep the default VPC range, and wait about five minutes for `CREATE_COMPLETE`. Deleting the stack removes everything it built.

**Warning:** The NAT gateway costs about $0.045 per hour, plus about $0.045 per GB of data, and its public IP address costs $0.005 per hour. Delete the stack when you stop practising.

#### Key takeaways

- **A new EC2 host in a private subnet never joins the cluster:** Check that `pridemo` sends `0.0.0.0/0` to a NAT gateway. Without one, the ECS VPC endpoints must exist.
- **A manager asks why the hosts have no public IP addresses:** Nobody on the internet can connect to them directly. Users reach the app only through the load balancer.
- **The team wants production resilience:** Put one NAT gateway in each Availability Zone. Then losing one zone does not cut off the hosts in the other.

---

### Words to know

The networking terms (VPC, subnet, route table, internet gateway, NAT gateway, Elastic IP, security group, network ACL) are in [How traffic moves in a VPC](09a-vpc-traffic-flows.md#words-to-know).

| Term | Plain meaning |
|:---|:---|
| Region | A geographic area where AWS runs data centres, such as Oregon (`us-west-2`). |
| Availability Zone (AZ) | One or more separate data centres inside a region. If one AZ fails, the others keep running. |
| Application Load Balancer | An Elastic Load Balancing (ELB) service that receives web requests from users and spreads them across many containers. Users talk to it, never to the hosts. |
| Auto Scaling group | An EC2 feature that keeps between a minimum and a maximum number of instances running. If an instance fails, it starts a replacement. |
| VPC endpoint | A private connection from your VPC to one AWS service, such as ECR. Traffic never touches the internet, so no NAT gateway is needed for that service. |
| AWS CloudFormation | An AWS service that builds resources from a text file you write. |
| Template | The CloudFormation file (YAML or JSON) that lists the resources to create. |
| Stack | The group of resources CloudFormation created from one template. You create, update, and delete them together. |
| Rollback | CloudFormation deleting what it made because one resource failed. |

---

### 1. The network an EC2 cluster needs

An ECS cluster on EC2 needs a network before anything else. That network is a VPC with public subnets facing the internet and private subnets hiding the container instances.

If route tables and gateways are new to you, read [How traffic moves in a VPC](09a-vpc-traffic-flows.md) first.

Imagine you want to run a web app as containers on EC2 hosts in Oregon. Users must reach the app. Nobody must reach the hosts directly. The hosts themselves must reach ECS and ECR. This lesson builds that network, named `ECSDemo`, for the cluster in the next lessons.

| Part | Value | What it is |
|:---|:---|:---|
| Stack name | `ECSDemo` | The name CloudFormation gives this group of resources |
| VPC | `ECSDemo`, `10.0.0.0/16` | The virtual network, with 65,536 addresses |
| Template file | `02-ecs/templates/ECSVPC.yaml` in this repo | The file you upload to CloudFormation |

A VPC is like an office building. Public subnets are the reception area, open to visitors. Private subnets are the locked back offices, where the staff (the container instances) work.

#### What lives where

![A VPC across two Availability Zones: public subnets with NAT gateways and a load balancer, private subnets with servers in an Auto Scaling group](../images/09-vpc-private-subnets-nat.png)

*Source: [Amazon VPC User Guide: Example VPC with servers in private subnets and NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html). The `ECSDemo` VPC has the same layout, with two differences. It has only one NAT gateway, in PublicSubnet1, which both private subnets use. It also has no S3 gateway endpoint. The icons along the top are other AWS services and are not part of this VPC.*

| Subnet | Address range | Availability Zone | What runs there |
|:---|:---|:---|:---|
| PublicSubnet1 | `10.0.0.0/24` | AZ 1 | Load balancer and the NAT gateway |
| PublicSubnet2 | `10.0.1.0/24` | AZ 2 | Load balancer |
| PrivateSubnet1 | `10.0.2.0/24` | AZ 1 | EC2 container instances |
| PrivateSubnet2 | `10.0.3.0/24` | AZ 2 | EC2 container instances |

#### Why each piece goes there

| What goes there | Why there |
|:---|:---|
| Application Load Balancer (ELB), in both public subnets | Users on the internet must reach it. An Application Load Balancer needs subnets in at least two AZs. |
| NAT gateway, in `PublicSubnet1` | It needs the internet gateway to send traffic out. |
| EC2 container instances, in an Auto Scaling group, in both private subnets | Nobody on the internet can connect to them. Two AZs keep the app running if one AZ fails. |
| Containers (ECS tasks), on the hosts | They run on the hosts, so they sit in the private subnets too. |

Users never talk to a host directly. They send requests to the load balancer, which forwards each one to a container on a host. A later lesson builds the load balancer, the Auto Scaling group, and the tasks.

---

### 2. Why the container instances need a way out

A container instance is hidden in a private subnet, but it still has to call two AWS services that live outside the VPC.

| Who on the host | Must reach | Why |
|:---|:---|:---|
| The ECS agent | The Amazon ECS service | To register the host in the cluster and receive tasks ([Lesson 8](08-ec2-container-hosts.md#4-the-ecs-agent)) |
| Docker | Amazon ECR | To pull container images |

**Important:** ECS and ECR are AWS services, but they live on public AWS addresses, not inside your VPC. A host with only a private address needs a way out to reach them.

#### Let's follow a host joining the cluster

1. **The ECS agent** on a host in PrivateSubnet1 (`10.0.2.15`) sends "register me" to the ECS service.
2. **The `pridemo` route table** sends `0.0.0.0/0` to the NAT gateway in PublicSubnet1.
3. **The NAT gateway** swaps `10.0.2.15` for its Elastic IP address. The `pubdemo` route table then sends the request to the internet gateway.
4. **The ECS service** replies to the Elastic IP address, and the NAT gateway passes the reply back to `10.0.2.15`.
5. **The host** now appears in the cluster.

Without the route in step 2, the host starts but never appears in the cluster. The same path, with every hop explained, is in [How traffic moves in a VPC](09a-vpc-traffic-flows.md#6-outbound-from-a-private-subnet-the-nat-gateway).

#### Three ways to give hosts outbound access

| Way out | How it works | Use it when |
|:---|:---|:---|
| Public subnet with a public IP | Each host talks to the internet directly | A short test, and you accept that hosts are exposed |
| Private subnet with a NAT gateway | Hosts call out through the NAT gateway | Most real projects: hosts stay hidden and setup is simple |
| Private subnet with VPC endpoints | Private links to each AWS service, with no internet at all | Rules forbid internet access, or NAT data charges are large |

VPC endpoints need one per service. For ECS on EC2, that means `ecs`, `ecs-agent`, and `ecs-telemetry`. Pulling from ECR adds `ecr.api`, `ecr.dkr`, and an Amazon S3 gateway endpoint, because ECR stores image layers in S3.

#### EC2 hosts versus Fargate

| Launch type | What needs outbound access | In a public subnet | Use it when |
|:---|:---|:---|:---|
| ECS on EC2 | Each EC2 host (for the agent and image pulls) | The host needs a public IP | You manage hosts and want them hidden behind a NAT gateway |
| ECS on Fargate | Each task (for image pulls and logs) | The task needs **Auto-assign public IP** turned on | You want no hosts; tasks still need the same way out |

In a private subnet, both launch types need a NAT gateway or VPC endpoints.

---

### 3. The route tables and ACLs in ECSDemo

The `ECSDemo` stack creates two route tables and two network ACLs. How each kind works is explained in [How traffic moves in a VPC](09a-vpc-traffic-flows.md#2-route-tables-the-gps-for-leaving-traffic).

#### The route tables

| Route table (Name tag) | Used by | Rule for `10.0.0.0/16` | Rule for `0.0.0.0/0` |
|:---|:---|:---|:---|
| `pubdemo` | `PublicSubnet1`, `PublicSubnet2` | Stay inside the VPC (`local`) | Send to the internet gateway |
| `pridemo` | `PrivateSubnet1`, `PrivateSubnet2` | Stay inside the VPC (`local`) | Send to the NAT gateway |

**Important:** The route table, not the name, makes a subnet public. `PublicSubnet1` is public only because `pubdemo` sends `0.0.0.0/0` to the internet gateway.

#### The network ACLs

| Network ACL | Protects | Rules |
|:---|:---|:---|
| `PublicNetworkAcl` | Both public subnets | Rule 100 allows all traffic in and out |
| `PrivateNetworkAcl` | Both private subnets | Rule 100 allows all traffic in and out |

The security groups for the hosts and the load balancer come in a later lesson.

**Warning:** Allow-all network ACLs are fine for practice, but they add no protection. In a real project, keep them simple and do the detailed control with security groups. A tightened ACL that forgets replies breaks connections, because ACLs are stateless.

---

### 4. Building the network with CloudFormation

AWS CloudFormation builds AWS resources from a text file called a template. You describe what you want, and CloudFormation creates it in the right order and tracks it as one stack.

Building this network by hand takes about 20 console steps. You would create the VPC, the internet gateway, four subnets, two route tables, and their routes. Then you would link the subnets, add two ACLs, and create the Elastic IP and the NAT gateway. A template does all of it in one step, the same way every time. It is like a recipe card: the cook (CloudFormation) follows it exactly, and you can bin the whole dish by deleting the stack.

#### The template file

The template is in this repo, with a comment on every resource:

```text
ECSAndFargate/
└── 02-ecs/
    ├── 09-configure-vpc-and-networking.md
    └── templates/
        └── ECSVPC.yaml      <- you upload this to CloudFormation; CloudFormation reads it
```

A short part of it, to show the shape:

```yaml
Parameters:
  VpcCIDR:                          # A value you may change when you create the stack
    Type: String
    Default: '10.0.0.0/16'          # Keep the default

Resources:
  PrivateRouteViaNat:               # The logical name CloudFormation uses for this resource
    Type: 'AWS::EC2::Route'         # A route in a VPC route table
    Properties:
      RouteTableId: !Ref ECSDemoPrivateRouteTable   # !Ref points to another resource in the same file
      DestinationCidrBlock: '0.0.0.0/0'             # Every address outside the VPC
      NatGatewayId: !Ref NatGateway                 # goes to the NAT gateway
```

The `Outputs` section at the end lists the VPC ID and the four subnet IDs. You will need them when you create the cluster.

#### Creating the stack in the console

1. You sign in to the AWS Management Console and choose **US West (Oregon) us-west-2** at the top right. The template works in any region with at least two AZs, but later lessons use Oregon.
2. You open **CloudFormation** and choose **Create stack**, then **With new resources (standard)**.
3. Under **Specify template**, you choose **Upload a template file**, choose `ECSVPC.yaml`, and choose **Next**.
4. You enter the stack name `ECSDemo`, keep the `VpcCIDR` default, and choose **Next**.
5. You skip tags and options, choose **Next**, then **Submit**. No IAM acknowledgement box appears, because this template creates no IAM resources.
6. CloudFormation shows `CREATE_IN_PROGRESS` and builds the resources. After about five minutes (the NAT gateway is the slow part), the stack shows `CREATE_COMPLETE`.

If a resource fails, the **Events** tab shows it in red and CloudFormation deletes what it made (a *rollback*).

#### The same with the AWS CLI

Run these in PowerShell from the repo folder:

```powershell
# create-stack: ask CloudFormation to build the stack
# --stack-name ECSDemo: the stack's name
# --template-body file://...: read the template from this local file
# --region us-west-2: build it in Oregon
aws cloudformation create-stack --stack-name ECSDemo --template-body file://02-ecs/templates/ECSVPC.yaml --region us-west-2

# wait stack-create-complete: pause until the stack finishes (or fails)
aws cloudformation wait stack-create-complete --stack-name ECSDemo --region us-west-2

# describe-stacks with --query: print only the Outputs (the VPC ID and subnet IDs)
aws cloudformation describe-stacks --stack-name ECSDemo --region us-west-2 --query "Stacks[0].Outputs"
```

Example output (IDs shortened):

```text
[
  { "OutputKey": "VpcId",            "OutputValue": "vpc-0a1b2c3d4e5f60789" },
  { "OutputKey": "PrivateSubnet1Id", "OutputValue": "subnet-0aaa1111bbbb2222c" },
  ...
]
```

#### Checking what was built

In the **VPC** console, check these four things:

| Where | What you should see |
|:---|:---|
| **Your VPCs** | `ECSDemo` with `10.0.0.0/16`, next to the default VPC every account has |
| **Subnets**, filtered by the `ECSDemo` VPC | Four subnets, two in each AZ |
| **Route tables** | `pubdemo` with `0.0.0.0/0` to an `igw-...` ID, and `pridemo` with `0.0.0.0/0` to a `nat-...` ID |
| **Network ACLs** | `PublicNetworkAcl` and `PrivateNetworkAcl`, each allowing all traffic in and out |

The same check for the route tables with the CLI:

```powershell
# describe-route-tables: list route tables
# --filters Name=vpc-id,Values=...: only those in the ECSDemo VPC (use the VpcId from Outputs)
# --query: show each table's Name tag and where 0.0.0.0/0 goes
aws ec2 describe-route-tables --region us-west-2 --filters Name=vpc-id,Values=vpc-0a1b2c3d4e5f60789 --query "RouteTables[].{Name:Tags[?Key=='Name']|[0].Value,Routes:Routes[?DestinationCidrBlock=='0.0.0.0/0']}"
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Private hosts do not need internet access, because ECS is an AWS service." | ECS and ECR use public AWS addresses. Hosts need a NAT gateway or VPC endpoints to reach them. |
| "The NAT gateway goes in the private subnet." | It goes in a public subnet, because it needs the internet gateway to send traffic out. |
| "One NAT gateway covers both Availability Zones safely." | A standard NAT gateway lives in one AZ. If that AZ fails, hosts in the other AZ lose outbound access too. |
| "Fargate tasks in a private subnet need no way out." | Fargate tasks pull images and send logs too, so they need a NAT gateway or VPC endpoints like EC2 hosts. |
| "Deleting the VPC by hand is the clean-up." | Delete the CloudFormation stack. It removes every resource it made, including the billable NAT gateway and Elastic IP. |

---

### Test yourself

<details>
<summary>1. An EC2 host starts in PrivateSubnet2 but never joins the cluster. Which network setting do you check first?</summary>

Check the `pridemo` route table. It must send `0.0.0.0/0` to the NAT gateway, so the ECS agent can reach the ECS service.
</details>

<details>
<summary>2. Why does the load balancer go in the public subnets but the hosts go in the private subnets?</summary>

Users on the internet must reach the load balancer, so it needs the internet gateway. The hosts only need to call out, so they stay hidden in private subnets and receive traffic only from the load balancer.
</details>

<details>
<summary>3. A rule forbids any traffic to the internet. How do private hosts still reach ECS and ECR?</summary>

Through VPC endpoints: `ecs`, `ecs-agent`, `ecs-telemetry`, `ecr.api`, `ecr.dkr`, and an S3 gateway endpoint.
</details>

<details>
<summary>4. What is the fastest safe way to remove everything this lesson created?</summary>

Delete the `ECSDemo` CloudFormation stack. CloudFormation deletes the NAT gateway, the Elastic IP, the subnets, and the VPC for you.
</details>

You should be able to explain these without looking:

1. Why the hosts sit in private subnets.
2. How a private host reaches the ECS service.
3. What deleting the stack removes.

---

### Practical notes

#### Cost

- The NAT gateway bills about $0.045 per hour while it exists, even with no traffic. A partial hour counts as a full hour.
- It also bills about $0.045 per GB it processes, so large image pulls through it add up. VPC endpoints for ECR and S3 avoid that charge.
- The Elastic IP address bills $0.005 per hour, like every public IPv4 address.
- The VPC, subnets, route tables, internet gateway, and network ACLs are free.

#### Resilience

- This network has one NAT gateway, in Availability Zone 1. AWS advises one NAT gateway in each AZ, with each private subnet routing to the one in its own AZ.
- AWS also offers *regional* NAT gateways, which spread across AZs automatically and bill per AZ.

#### Security

- Keep hosts in private subnets. Only the load balancer should face the internet.
- The default VPC in every region has only public subnets. Do not put container instances there.

---

## My notes / practice

These tasks need the AWS CLI on your laptop, signed in to your own AWS account.

- [ ] **Create the network.** Create the `ECSDemo` stack from `02-ecs/templates/ECSVPC.yaml` in `us-west-2`, with the console steps or the CLI commands in [section 4](#4-building-the-network-with-cloudformation).

  **Warning:** The NAT gateway and its Elastic IP start billing as soon as the stack is created, about $1.20 per day together. Keep the stack only while you need it for the next lessons.
- [ ] **Write down the Outputs.** Note the VPC ID and the four subnet IDs. The cluster lessons need them.
- [ ] **Check the routes.** In the VPC console, open `pridemo` and confirm `0.0.0.0/0` goes to a `nat-...` ID. Open `pubdemo` and confirm it goes to an `igw-...` ID.
- [ ] **Find the NAT gateway's AZ.** In the VPC console, choose **NAT gateways** and note its subnet. It is in `PublicSubnet1`, in Availability Zone 1 only.
- [ ] **Clean up when you finish the EC2 cluster lessons** (or today, if you stop here). Delete anything you built inside the VPC first, such as instances or a load balancer, then delete the stack:

  ```powershell
  # delete-stack: delete every resource the ECSDemo stack created
  aws cloudformation delete-stack --stack-name ECSDemo --region us-west-2
  # wait stack-delete-complete: pause until the delete finishes
  aws cloudformation wait stack-delete-complete --stack-name ECSDemo --region us-west-2
  ```

  Then open **NAT gateways** and **Elastic IPs** in the VPC console, in `us-west-2`, and confirm none from `ECSDemo` remain.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 8: EC2 Container Hosts](08-ec2-container-hosts.md) | [Course index](../README.md) | [Extra: How traffic moves in a VPC →](09a-vpc-traffic-flows.md) |
