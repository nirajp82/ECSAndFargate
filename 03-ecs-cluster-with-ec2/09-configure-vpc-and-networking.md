# Lesson 9 — Configure VPC and Networking for ECS with CloudFormation

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 3:** ECS Cluster with EC2 &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 8: EC2 Container Hosts](../02-ecs/08-ec2-container-hosts.md) | [Course index](../README.md) | [Lesson 10: Create an ECS Cluster →](10-create-an-ecs-cluster.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. The network an EC2 cluster needs](#1-the-network-an-ec2-cluster-needs) | The VPC, the four subnets, and what lives in each |
| [2. Why private hosts need a NAT gateway](#2-why-private-hosts-need-a-nat-gateway) | How a host with no public address reaches ECS and ECR |
| [3. Route tables and network ACLs](#3-route-tables-and-network-acls) | The signposts and the subnet firewalls |
| [4. Building the network with CloudFormation](#4-building-the-network-with-cloudformation) | The template, creating the stack, and checking the result |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, resilience, and security |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |

---

### Revision summary

**Why it matters:** EC2 container hosts should not be reachable from the internet, but they must still reach ECS and ECR. The network has to give them outbound access only.

#### The network pieces

All of these live in one VPC (your own private network in AWS), in one region, spread over two Availability Zones (separate data centres).

| Piece | What it is, in plain words | Its job here |
|:---|:---|:---|
| VPC | Your own private network in AWS, here with the addresses `10.0.0.0/16`. Nothing gets in or out until you add a door. | Holds every piece below. |
| Subnet | A smaller block of the VPC's addresses, in one Availability Zone. Every machine sits in exactly one subnet. | Splits the VPC into internet-facing areas and hidden areas. |

The tables below explain the other pieces: the two kinds of subnet, the route tables, the two gateways, and the two firewalls.

#### Public subnet versus private subnet

| | Public subnet | Private subnet |
|:---|:---|:---|
| What makes it so | Its route table sends internet traffic (`0.0.0.0/0`) to the internet gateway. | Its route table has no route to the internet gateway. |
| Can a machine there reach the internet? | Yes, if the machine has a public IP address. | Not by itself. It can call out, but only through a NAT gateway. |
| Can someone on the internet reach a machine there? | Yes, if the machine has a public IP address and its security group allows the traffic. | No. Even a security group open to `0.0.0.0/0` does not help, because no route leads in. |
| What goes there in this network | The load balancer and the NAT gateway | The EC2 container hosts |
| Use it when | The thing must be reached from the internet | The thing must stay hidden: servers, databases, container hosts |

#### Route tables: the signposts

A route table is a list of directions attached to a subnet. Each rule says "traffic for these addresses goes to this next stop". AWS always uses the most specific rule that matches.

| Route table | Used by | Traffic inside the VPC (`10.0.0.0/16`) | Traffic for anywhere else (`0.0.0.0/0`) | Result |
|:---|:---|:---|:---|:---|
| `pubdemo` | Both public subnets | Stays in the VPC (`local`) | Goes to the internet gateway | The subnets are public |
| `pridemo` | Both private subnets | Stays in the VPC (`local`) | Goes to the NAT gateway | The subnets are private, with outbound access only |

A route table only points the way; it never blocks traffic. Security groups and network ACLs do the blocking. A subnet with no `0.0.0.0/0` rule cannot reach the internet at all.

#### Internet gateway versus NAT gateway

| | Internet gateway | NAT gateway |
|:---|:---|:---|
| Where it sits | Attached to the whole VPC | Inside one public subnet |
| Who can start a connection | Both sides. Machines can call out, and the internet can call in to machines with a public IP address. | Only the private machine. The internet can send replies, but never start a connection. |
| Does the machine need a public IP address? | Yes | No. The NAT gateway uses its own public address (an Elastic IP address). |
| Cost | Free | About $0.045 per hour, plus about $0.045 per GB |
| Use it when | Something must be reachable from the internet, such as the load balancer | Hidden machines must download images or updates |

#### Security group versus network ACL

Both are firewalls: they decide which traffic is let through.

| | Security group | Network ACL |
|:---|:---|:---|
| What it protects | One resource, such as an EC2 host or a load balancer | A whole subnet: every machine in it |
| Rules | Allow rules only. Anything not allowed is blocked. | Numbered allow and deny rules, checked from the lowest number until one matches |
| Replies to allowed traffic | Let back in automatically (*stateful*) | Checked like new traffic, so you must allow them too (*stateless*) |
| Before you add any rules | Blocks all incoming traffic and allows all outgoing traffic | The VPC's default ACL allows everything. A new custom ACL blocks everything. |
| Use it when | Almost always: it is the main firewall for each resource | You must block an address range for a whole subnet |

#### Why the hosts need outbound access

The ECS agent on each host must talk to the ECS service, and Docker must pull images from ECR. Both are public AWS addresses. A host with no public IP address and no NAT gateway or VPC endpoints never joins the cluster.

#### When to use each way out

| Choice | Use it when | Example |
|:---|:---|:---|
| Host in a public subnet with a public IP | A quick test where security does not matter | A one-hour lab |
| Host in a private subnet with a NAT gateway | The normal setup: hosts hidden, simple to run | A company web API |
| Host in a private subnet with VPC endpoints | Traffic must never touch the internet, or NAT data costs are high | A bank's internal system |

#### Building it with CloudFormation

AWS CloudFormation reads a template file (`ECSVPC.yaml`) and creates every resource as one *stack*. Create the stack named `ECSDemo` in the Oregon region (`us-west-2`), keep the default VPC range, and wait about five minutes for `CREATE_COMPLETE`. Deleting the stack removes everything it built.

**Warning:** The NAT gateway costs about $0.045 per hour, plus about $0.045 per GB of data, and its public IP address costs $0.005 per hour. Delete the stack when you stop practising.

#### Key takeaways

- **A new EC2 host in a private subnet never joins the cluster:** Check that the private route table sends `0.0.0.0/0` to a NAT gateway. Without one, the ECS VPC endpoints must exist.
- **A manager asks why the hosts have no public IP addresses:** Nobody on the internet can connect to them directly. Users reach the app only through the load balancer.
- **The team wants production resilience:** Put one NAT gateway in each Availability Zone. Then losing one zone does not cut off the hosts in the other.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Region | A geographic area where AWS runs data centres, such as Oregon (`us-west-2`). |
| Availability Zone (AZ) | One or more separate data centres inside a region. If one AZ fails, the others keep running. |
| VPC | Virtual Private Cloud: your own private network inside AWS, in one region. |
| CIDR block | A range of IP addresses written as `10.0.0.0/16`. A smaller number after the slash means more addresses. |
| Subnet | A slice of the VPC's addresses that lives in one Availability Zone. Every machine sits in exactly one subnet. |
| Public subnet | A subnet whose route table sends internet traffic to an internet gateway. A machine there with a public IP address can be reached from the internet. |
| Private subnet | A subnet with no route to an internet gateway. The internet can never reach a machine there; the machine can call out only through a NAT gateway. |
| Internet gateway | The VPC's door to the internet, open both ways. Machines with a public IP address can call out, and the internet can call in to them. It is free. |
| NAT gateway | A one-way door that sits in a public subnet. Private machines can start connections out through it, but nobody on the internet can start one in. NAT stands for *network address translation*. |
| Elastic IP address | A public IP address that stays the same until you release it. The NAT gateway uses one. It bills by the hour while you hold it. |
| Route table | A list of directions attached to a subnet, such as "traffic for anywhere outside the VPC goes to the internet gateway". It decides whether a subnet is public or private. It does not block traffic; firewalls do that. |
| Network ACL | A firewall on the edge of a subnet that checks every machine's traffic going in and out. It has allow and deny rules and does not remember replies. ACL stands for *access control list*. |
| Security group | A firewall attached to one resource, such as an EC2 instance or a load balancer. It has allow rules only: incoming traffic is blocked unless a rule allows it, and replies come back automatically. |
| Stateless / stateful | A stateless firewall checks replies as new traffic. A stateful one lets replies back in automatically. |
| Application Load Balancer | An Elastic Load Balancing (ELB) service that receives web requests from users and spreads them across many containers. Users talk to it, never to the hosts. |
| Auto Scaling group | An EC2 feature that keeps between a minimum and a maximum number of instances running. If an instance fails, it starts a replacement. |
| VPC endpoint | A private connection from your VPC to one AWS service, such as ECR. Traffic never touches the internet, so no NAT gateway is needed for that service. |
| AWS CloudFormation | An AWS service that builds resources from a text file you write. |
| Template | The CloudFormation file (YAML or JSON) that lists the resources to create. |
| Stack | The group of resources CloudFormation created from one template. You create, update, and delete them together. |

---

### 1. The network an EC2 cluster needs

An ECS cluster on EC2 needs a network to live in before anything else. That network is a VPC with public subnets facing the internet and private subnets hiding the container hosts.

This lesson builds that network for the cluster used in the next lessons. Everything lives in your AWS account, in the Oregon region (`us-west-2`):

| Part | Value | What it is |
|:---|:---|:---|
| Stack name | `ECSDemo` | The name CloudFormation gives this group of resources |
| VPC | `ECSDemo`, `10.0.0.0/16` | The private network, with 65,536 addresses |
| Template file | `03-ecs-cluster-with-ec2/templates/ECSVPC.yaml` in this repo | The file you upload to CloudFormation |

A VPC is like an office building. Public subnets are the reception area, open to visitors. Private subnets are the locked back offices, where the staff (the container hosts) work.

#### What lives where

![A VPC across two Availability Zones: public subnets with NAT gateways and a load balancer, private subnets with servers in an Auto Scaling group](../images/09-vpc-private-subnets-nat.png)

*Source: [Amazon VPC User Guide: Example VPC with servers in private subnets and NAT](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-example-private-subnets-nat.html). The `ECSDemo` VPC has the same layout, with two differences. It has only one NAT gateway, in PublicSubnet1, which both private subnets use. It also has no S3 gateway endpoint. The icons along the top are other AWS services and are not part of this VPC.*

| Subnet | Address range | Availability Zone | What runs there |
|:---|:---|:---|:---|
| PublicSubnet1 | `10.0.0.0/24` | AZ 1 | Load balancer and the NAT gateway |
| PublicSubnet2 | `10.0.1.0/24` | AZ 2 | Load balancer |
| PrivateSubnet1 | `10.0.2.0/24` | AZ 1 | EC2 container hosts |
| PrivateSubnet2 | `10.0.3.0/24` | AZ 2 | EC2 container hosts |

Users on the internet reach the load balancer through the internet gateway `ECSDemoIGW`. The container hosts in the private subnets reach Amazon ECS and Amazon ECR only outbound, through the NAT gateway.

| What goes there | Which subnets | Why there |
|:---|:---|:---|
| Application Load Balancer (ELB) | Both public subnets | Users on the internet must reach it. An Application Load Balancer needs subnets in at least two AZs. |
| NAT gateway | `PublicSubnet1` | It needs a route to the internet gateway to send traffic out. |
| EC2 container hosts, in an Auto Scaling group | Both private subnets | Nobody on the internet can connect to them. Two AZs keep the app running if one AZ fails. |
| Containers (ECS tasks) | On the hosts | They run on the hosts, so they sit in the private subnets too. |

Users never talk to a host directly. They send requests to the load balancer, which forwards each one to a container on a host. A later lesson builds the load balancer, the Auto Scaling group, and the tasks.

---

### 2. Why private hosts need a NAT gateway

A NAT gateway lets machines in a private subnet start connections out to the internet, while nothing on the internet can start a connection in. It is like a company mailroom: staff can send letters out, and replies come back, but strangers cannot walk into the back offices.

Each container host must reach two AWS services that live on public AWS addresses, outside your VPC:

- The **ECS agent** on the host must talk to the ECS service to register the host and receive tasks ([Lesson 8](../02-ecs/08-ec2-container-hosts.md#4-the-ecs-agent)).
- **Docker** on the host must pull container images from Amazon ECR.

A host in a private subnet has only a private address such as `10.0.2.15`. The internet cannot send replies to a private address. On the way out, the NAT gateway swaps the host's private address for its own public Elastic IP address. On the reply, it swaps the address back.

```mermaid
sequenceDiagram
    participant Agent as ECS agent on a host<br/>(PrivateSubnet1, 10.0.2.15)
    participant NAT as NAT gateway<br/>(PublicSubnet1, Elastic IP)
    participant IGW as Internet gateway
    participant ECS as Amazon ECS service
    Agent->>NAT: Register me in the cluster<br/>(private route table: 0.0.0.0/0 to NAT)
    NAT->>IGW: Same request, from the NAT's public IP<br/>(public route table: 0.0.0.0/0 to IGW)
    IGW->>ECS: Request arrives
    ECS-->>IGW: Registered
    IGW-->>NAT: Reply to the NAT's public IP
    NAT-->>Agent: Reply passed back to 10.0.2.15
```

Without that route, the host starts but never appears in the cluster, because the agent cannot reach ECS.

#### Three ways to give hosts outbound access

| Way out | How it works | Use it when |
|:---|:---|:---|
| Public subnet with a public IP | Each host talks to the internet directly | A short test, and you accept that hosts are exposed |
| Private subnet with a NAT gateway | Hosts call out through the NAT gateway | Most real projects: hosts stay hidden and setup is simple |
| Private subnet with VPC endpoints | Private links to each AWS service, with no internet at all | Rules forbid internet access, or NAT data charges are large |

VPC endpoints need one per service. For ECS on EC2, that means `ecs`, `ecs-agent`, and `ecs-telemetry`. Pulling from ECR adds `ecr.api`, `ecr.dkr`, and an Amazon S3 gateway endpoint, because ECR stores image layers in S3.

#### EC2 hosts versus Fargate

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| What needs outbound access | Each EC2 host (for the agent and image pulls) | Each task (for image pulls and logs) |
| In a private subnet | Needs a NAT gateway or VPC endpoints | Needs a NAT gateway or VPC endpoints too |
| In a public subnet | The host needs a public IP | The task needs **Auto-assign public IP** turned on |
| Use it when | You manage hosts and want them hidden behind a NAT gateway | You want no hosts; tasks still need the same way out |

---

### 3. Route tables and network ACLs

A route table is a list of signposts for traffic leaving a subnet. A network ACL is a firewall on the subnet's edge that checks traffic going in and out.

#### Route tables: what makes a subnet public or private

A subnet is public or private only because of its route table. The name `PublicSubnet1` alone does nothing.

That one route decides two things:

- **Public subnet:** a machine with a public IP address can reach the internet. The internet can reach it too, if its security group allows the traffic.
- **Private subnet:** nobody on the internet can reach a machine there, even with every firewall rule open. The machine can call out only through a NAT gateway.

| Route table (Name tag) | Used by | Rule for `10.0.0.0/16` | Rule for `0.0.0.0/0` (everything else) |
|:---|:---|:---|:---|
| `pubdemo` | `PublicSubnet1`, `PublicSubnet2` | Stay inside the VPC (`local`) | Send to the internet gateway |
| `pridemo` | `PrivateSubnet1`, `PrivateSubnet2` | Stay inside the VPC (`local`) | Send to the NAT gateway |

AWS adds the `local` rule to every route table automatically. It lets all subnets in the VPC talk to each other. AWS always picks the most specific rule, so traffic to `10.0.2.15` stays local, and traffic to anywhere else uses `0.0.0.0/0`.

#### Network ACLs versus security groups

Both are firewalls, but they sit in different places and behave differently.

| | Network ACL | Security group |
|:---|:---|:---|
| Attached to | A subnet | One resource, such as an EC2 host or a load balancer |
| Replies | Stateless: you must allow replies in the other direction yourself | Stateful: replies are allowed back in automatically |
| Rules | Allow and deny rules, checked from the lowest rule number up | Allow rules only |
| Before you add any rules | The VPC's default ACL allows everything; a new custom ACL blocks everything | Blocks all incoming traffic, allows all outgoing |
| In this network | `PublicNetworkAcl` and `PrivateNetworkAcl`, each with rule 100 allowing all traffic both ways | Created in a later lesson for the hosts and the load balancer |
| Use it when | You need a broad block for a whole subnet, such as one bad IP range | Almost always: the main way to control access to each resource |

**Warning:** Allow-all network ACLs are fine for practice, but they add no protection. In a real project, keep them simple and do the detailed control with security groups. A tightened ACL that forgets replies breaks connections, because ACLs are stateless.

---

### 4. Building the network with CloudFormation

AWS CloudFormation builds AWS resources from a text file called a template. You describe what you want, and CloudFormation creates it in the right order and tracks it as one stack.

Building this network by hand takes about 20 console steps. You would create the VPC, the internet gateway, four subnets, two route tables, and their routes. Then you would link the subnets, add two ACLs, and create the Elastic IP and the NAT gateway. A template does all of it in one step, the same way every time. It is like a recipe card: the cook (CloudFormation) follows it exactly, and you can bin the whole dish by deleting the stack.

#### The template file

The template is in this repo, with a comment on every resource:

```text
ECSAndFargate/
└── 03-ecs-cluster-with-ec2/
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
aws cloudformation create-stack --stack-name ECSDemo --template-body file://03-ecs-cluster-with-ec2/templates/ECSVPC.yaml --region us-west-2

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
| "A subnet named Public is public." | A subnet is public only if its route table sends `0.0.0.0/0` to an internet gateway. |
| "A NAT gateway lets users reach my private hosts." | A NAT gateway only lets private hosts start connections out. Users reach the app through the load balancer. |
| "Private hosts do not need internet access, because ECS is an AWS service." | ECS and ECR use public AWS addresses. Hosts need a NAT gateway or VPC endpoints to reach them. |
| "The NAT gateway goes in the private subnet." | It goes in a public subnet, because it needs the internet gateway to send traffic out. |
| "One NAT gateway covers both Availability Zones safely." | A standard NAT gateway lives in one AZ. If that AZ fails, hosts in the other AZ lose outbound access too. |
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
<summary>3. You tighten a network ACL to allow only inbound port 80. Web requests arrive, but users get no reply. Why?</summary>

Network ACLs are stateless. The replies go out on a high temporary port (1024-65535), so the outbound rules must allow them too.
</details>

<details>
<summary>4. What is the fastest safe way to remove everything this lesson created?</summary>

Delete the `ECSDemo` CloudFormation stack. CloudFormation deletes the NAT gateway, the Elastic IP, the subnets, and the VPC for you.
</details>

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
- The default VPC in every region has only public subnets. Do not put container hosts there.

---

## My notes / practice

These tasks need the AWS CLI on your laptop, signed in to your own AWS account.

- [ ] **Create the network.** Create the `ECSDemo` stack from `03-ecs-cluster-with-ec2/templates/ECSVPC.yaml` in `us-west-2`, with the console steps or the CLI commands in [section 4](#4-building-the-network-with-cloudformation).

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
| [← Lesson 8: EC2 Container Hosts](../02-ecs/08-ec2-container-hosts.md) | [Course index](../README.md) | [Lesson 10: Create an ECS Cluster →](10-create-an-ecs-cluster.md) |
