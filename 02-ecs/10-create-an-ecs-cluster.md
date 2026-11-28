# Lesson 10 — Demo: Create an ECS Cluster

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Extra: How traffic moves in a VPC](09a-vpc-traffic-flows.md) | [Course index](../README.md) | [Lesson 11: Launch a Web Server as a Task →](11-launch-web-server-as-a-task.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Name the cluster and choose its compute](#1-name-the-cluster-and-choose-its-compute) | Cluster name, and EC2 versus Fargate capacity |
| [2. Set up the container instances](#2-set-up-the-container-instances) | Auto Scaling group, On-Demand or Spot, AMI, size, role, capacity |
| [3. Place the hosts in the network](#3-place-the-hosts-in-the-network) | VPC, private subnets, security group, public IP |
| [4. Create, and check the result](#4-create-and-check-the-result) | What AWS builds, how to check it, and the CLI version |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost and security |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### What you create

An ECS cluster named `ECSDemo` in Oregon (`us-west-2`), with two EC2 container instances in the private subnets of the `ECSDemo` VPC from [Lesson 9](09-configure-vpc-and-networking.md). You choose **Create cluster** in the ECS console, fill in three groups of settings, and choose **Create**.

#### The settings

| Setting | Value | Why |
|:---|:---|:---|
| Infrastructure | **Fargate and Self-managed instances** | Adds EC2 hosts. Fargate stays available too. |
| Auto Scaling group | Create new group | ECS builds hosts that already run Docker and the ECS agent. |
| Provisioning model | On-demand | AWS never takes these hosts back. |
| AMI | Amazon Linux 2023, ECS-optimized | Docker and the ECS agent come pre-installed. |
| Instance type | `t3.large` (2 vCPU, 8 GiB) | Room for many containers. `t3.micro` or `t3.medium` is enough for practice. |
| EC2 instance role | `ecsInstanceRole` | Lets the agent call ECS and pull images from ECR. |
| Minimum / maximum | 2 / 5 | One host per Availability Zone, always on. |
| SSH key pair, root volume | Your key, 30 GiB | SSH access if needed; the default disk size. |
| VPC and subnets | `ECSDemo`, both private subnets | Hosts are hidden from the internet. |
| Security group | New `ECSDemoSG`, SSH 22 and HTTP 80 from anywhere | For testing only; tighten later. |
| Auto-assign public IP | Use subnet setting (none) | Hosts reach ECS and ECR through the NAT gateway. |

#### What Create builds

AWS runs a CloudFormation stack that creates an EC2 launch template and an Auto Scaling group. The group starts two hosts, and each host's ECS agent registers it with the cluster. After a few minutes the cluster shows **2** registered container instances.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| Fargate only | You do not want to manage any servers | A small API team with no ops staff |
| Fargate and Self-managed instances | You need host control, GPUs, or cheaper steady capacity | A busy service running all day |
| On-demand hosts | The work must not be interrupted | A web shop's checkout API |
| Spot hosts | The work can restart, and the discount matters | Nightly image-resizing jobs |
| Minimum 0 hosts | Cost matters more than start-up speed | A test cluster used once a week |
| Minimum 2 or more hosts | Tasks must start at once, in two AZs | A production web app |

**Warning:** Two `t3.large` hosts cost about $4 per day in `us-west-2`, plus their disks. Delete the cluster when you finish practising.

#### Key takeaways

- **A teammate asks if one service can run half on Fargate and half on EC2:** No. A cluster can hold both kinds of capacity, but each service uses one kind only.
- **Hosts start but the cluster shows 0 container instances:** Check the NAT gateway route and the `ecsInstanceRole` role. The agent needs both to register.
- **A manager asks why HTTP is open to anywhere:** It is for testing only. A later lesson allows HTTP only from the load balancer's security group.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| ECS cluster | A named group in Amazon ECS that your containers run in. It is a logical group, not a server. |
| Container instance | An EC2 instance that runs Docker and the ECS agent and is registered with a cluster. |
| Capacity provider | The source of compute a cluster uses: an Auto Scaling group, Fargate, or Fargate Spot. ECS places tasks on it; it does not run anything itself. |
| Auto Scaling group (ASG) | An Amazon EC2 Auto Scaling feature that keeps between a minimum and a maximum number of instances running. If an instance fails, it starts a replacement. |
| Launch template | A saved EC2 recipe: which disk image, instance size, role, key, disk, and security group to use. |
| On-Demand instance | An EC2 instance at the normal price, which AWS never takes back. |
| Spot instance | A spare EC2 instance at a large discount, which AWS can take back with two minutes' warning. |
| AMI | Amazon Machine Image: the disk image a new instance starts from. |
| ECS-optimized AMI | An AMI from AWS with Docker and the ECS agent already installed. |
| Instance type | The size of an EC2 instance, such as `t3.large` (2 vCPU, 8 GiB memory). |
| IAM role | A set of AWS permissions that an AWS service or EC2 instance, not a person, uses. Without the right role, the host is running but ECS refuses its calls. |
| Key pair | A pair of keys for SSH: AWS keeps the public key, you keep the private key file. |
| Root EBS volume | The main disk of an EC2 instance, stored in Amazon EBS (Elastic Block Store). |
| Security group | A set of rules attached to a resource's ENI, such as an EC2 instance's. It acts as a virtual firewall. It has allow rules only: incoming traffic is blocked unless a rule allows it, and replies come back automatically. It cannot make a private host reachable from the internet. |
| Task | One running copy of your containers in ECS. A later lesson starts tasks. |
| Service | An ECS setting that keeps a chosen number of tasks running. A later lesson covers services. |

---

### 1. Name the cluster and choose its compute

An ECS cluster is a named group that holds your container instances and tasks. You choose a name and say where the compute comes from.

Imagine you have just built the `ECSDemo` network in [Lesson 9](09-configure-vpc-and-networking.md). Now you want two EC2 hosts in its private subnets, ready to run containers. The console's **Create cluster** page does this in three groups of settings. They are the cluster name and compute (this section), the hosts (section 2), and the network (section 3).

1. You sign in to the AWS console and choose **US West (Oregon) us-west-2** at the top right.
2. You search for **ECS** and open **Elastic Container Service**.
3. You choose **Clusters**, then **Create cluster**.

![Create cluster: the cluster name and the Infrastructure choice](../images/10-create-cluster-basics.svg)

#### Fargate, EC2, or both

A cluster can hold EC2 capacity and Fargate capacity at the same time. Each service or task still picks one. A capacity provider strategy cannot mix an Auto Scaling group with Fargate, so one service never spans both.

| | EC2 capacity (this lesson) | Fargate capacity |
|:---|:---|:---|
| Who runs the servers | You, in an Auto Scaling group | AWS |
| What you pay for | Every running host, busy or idle | Each task's CPU and memory, while it runs |
| Use it when | You need host control or cheap steady capacity | You want no servers to look after |

Lesson [7](07-intro-to-fargate.md) compares the two in depth.

---

### 2. Set up the container instances

The Auto Scaling group settings describe the hosts: how many, how big, which disk image, and which permissions. ECS writes them into a launch template, and the group starts hosts from it. It is like a staffing agency: you give a job description and a headcount, and it keeps that many workers on site.

![Auto Scaling group settings: provisioning model, AMI, instance type, role, capacity, key pair, disk](../images/10-auto-scaling-group-settings.svg)

#### Your own Auto Scaling group or a new one

| | Create new group | Use an existing group |
|:---|:---|:---|
| Who sets up the hosts | ECS, with the ECS-optimized AMI and cluster settings | You |
| What can go wrong | Little | Hosts without the ECS agent, or with the wrong cluster name, never join |
| Use it when | Almost always, and for practice | You already need a custom AMI or launch template |

#### The EC2 instance role

Each host needs an IAM role so the ECS agent can register the host and pull images. The standard role is `ecsInstanceRole`, with the AWS managed policy `AmazonEC2ContainerServiceforEC2Role`. If the role does not exist, choose **Create new role** in this field.

#### Minimum and maximum

The Auto Scaling group never runs fewer hosts than the minimum or more than the maximum. ECS adds hosts when tasks need room, up to the maximum.

**Warning:** With a minimum of 0, no host may be running when you start a task. The task waits several minutes while a new host boots and joins.

---

### 3. Place the hosts in the network

The network settings decide where the hosts live and who may connect to them. You use the `ECSDemo` VPC and its private subnets from [Lesson 9](09-configure-vpc-and-networking.md).

![Network settings: VPC, private subnets, new security group with SSH and HTTP rules, public IP setting](../images/10-network-settings.svg)

| Setting | What you choose | What it means |
|:---|:---|:---|
| VPC | `ECSDemo` | The console picks the default VPC first. Change it. |
| Subnets | `PrivateSubnet1` and `PrivateSubnet2` only | Remove the public subnets with **X**. One host lands in each AZ. |
| Security group | **Create a new security group**, `ECSDemoSG` | **Anywhere** adds both `0.0.0.0/0` (IPv4) and `::/0` (IPv6). |
| Auto-assign public IP | **Use subnet setting** | The private subnets give no public IP. **Turn on** would give one. |

**Important:** A security group rule open to **Anywhere** does not make the hosts reachable from the internet. They sit in private subnets with no route in, so only instances inside the VPC can use those rules ([How traffic moves in a VPC](09a-vpc-traffic-flows.md#4-inbound-a-customer-opens-the-shop)).

The HTTP rule is wide open for now, so you can test containers. A later lesson puts an Application Load Balancer in front and allows HTTP only from it. The SSH rule should allow only your own IP address in a real project.

---

### 4. Create, and check the result

You choose **Create**. AWS takes a few minutes to build everything as a CloudFormation stack.

#### Let's follow what happens after you choose Create

1. **The ECS console** sends your settings to AWS CloudFormation as a new stack, named `Infra-ECS-Cluster-ECSDemo-...`.
2. **CloudFormation** creates the empty cluster `ECSDemo` in Amazon ECS.
3. **CloudFormation** creates the security group `ECSDemoSG` in the `ECSDemo` VPC.
4. **CloudFormation** creates a launch template. It names the ECS-optimized AMI, `t3.large`, `ecsInstanceRole`, and a user data script with the cluster name.
5. **CloudFormation** creates the Auto Scaling group from that template, with minimum 2 and maximum 5, in the two private subnets.
6. **CloudFormation** creates a capacity provider for the group and attaches it to the cluster.
7. **The Auto Scaling group** starts two hosts, one per private subnet, and each one joins the cluster (next sub-section).

![What Create builds: the ECS cluster, launch template, Auto Scaling group, and one host in each private subnet](../images/10-what-create-builds.svg)

#### How a host joins the cluster

```mermaid
sequenceDiagram
    participant ASG as EC2 Auto Scaling group
    participant Host as New EC2 host<br/>(private subnet)
    participant Agent as ECS agent on the host
    participant ECS as Amazon ECS service
    ASG->>Host: Start from the launch template
    Host->>Host: User data writes<br/>ECS_CLUSTER=ECSDemo to /etc/ecs/ecs.config
    Host->>Agent: The ecs service starts the agent
    Agent->>Agent: Read /etc/ecs/ecs.config
    Agent->>ECS: Register me in ECSDemo<br/>(through the NAT gateway, using ecsInstanceRole)
    ECS-->>Agent: Registered as a container instance
```

1. **The Auto Scaling group** starts a host from the launch template, in a private subnet.
2. **The host** runs the user data at first boot, writing `ECS_CLUSTER=ECSDemo` to `/etc/ecs/ecs.config`.
3. **The `ecs` service** on the host starts the ECS agent.
4. **The agent** calls the ECS service through the NAT gateway, signed with `ecsInstanceRole`: "register me in `ECSDemo`".
5. **ECS** registers the host as a container instance. It now shows on the **Infrastructure** tab.

If step 4 cannot reach ECS, because of a missing NAT route or a missing role, the host runs but never appears in the cluster. [Lesson 8](08-ec2-container-hosts.md#4-the-ecs-agent) explains the agent in more detail.

#### Checking it worked

Open **Clusters**, choose `ECSDemo`, then the **Infrastructure** tab.

![The finished cluster: Active, two container instances, agent connected](../images/10-cluster-created.svg)

| Where | What you should see |
|:---|:---|
| ECS, cluster `ECSDemo`, **Infrastructure** | 2 container instances, **Agent connected** `True` |
| EC2, **Auto Scaling groups** | A group whose name starts with `ECSDemo`, desired 2, min 2, max 5 |
| EC2, **Instances** | Two running `t3.large` instances, one per AZ, with no public IP |
| CloudFormation, **Stacks** | A stack whose name starts with `Infra-ECS-Cluster-ECSDemo` |

#### The same with the AWS CLI

The console does five jobs in one click. The CLI needs each job as its own command.

<details>
<summary>Show the CLI commands</summary>

Replace the `sg-`, `subnet-`, and ARN placeholders with your own values. Run in PowerShell.

```powershell
# 1. Find the latest ECS-optimized Amazon Linux 2023 AMI ID (AWS publishes it in SSM Parameter Store)
aws ssm get-parameters --region us-west-2 `
  --names /aws/service/ecs/optimized-ami/amazon-linux-2023/recommended/image_id `
  --query "Parameters[0].Value" --output text          # prints only the ID, such as ami-0abc...

# 2. Create the empty cluster
aws ecs create-cluster --region us-west-2 --cluster-name ECSDemo

# 3. Create the security group in the ECSDemo VPC, then open ports 22 and 80
aws ec2 create-security-group --region us-west-2 --group-name ECSDemoSG `
  --description ECSDemoSG --vpc-id vpc-0a1b2c3d4e5f60789             # prints the new sg- ID
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id sg-0123456789abcdef0 `
  --protocol tcp --port 22 --cidr 0.0.0.0/0                          # SSH from anywhere (testing only)
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id sg-0123456789abcdef0 `
  --protocol tcp --port 80 --cidr 0.0.0.0/0                          # HTTP from anywhere (testing only)

# 4. Create the launch template from a JSON file (content below)
aws ec2 create-launch-template --region us-west-2 --launch-template-name ECSDemo-hosts `
  --launch-template-data file://lt.json

# 5. Create the Auto Scaling group in both private subnets
#    Version=`$Latest: always use the newest template version (the backtick stops PowerShell reading $Latest as a variable)
aws autoscaling create-auto-scaling-group --region us-west-2 --auto-scaling-group-name ECSDemo-asg `
  --launch-template "LaunchTemplateName=ECSDemo-hosts,Version=`$Latest" `
  --min-size 2 --max-size 5 --desired-capacity 2 `
  --vpc-zone-identifier "subnet-0aaa1111bbbb2222c,subnet-0ccc3333dddd4444e"  # the two private subnets

# 6. Turn the group into a capacity provider, with ECS managing its size
aws ecs create-capacity-provider --region us-west-2 --name ECSDemo-cp `
  --auto-scaling-group-provider "autoScalingGroupArn=arn:aws:autoscaling:us-west-2:123456789012:autoScalingGroup:example:autoScalingGroupName/ECSDemo-asg,managedScaling={status=ENABLED,targetCapacity=100},managedTerminationProtection=DISABLED"

# 7. Attach the EC2 and Fargate capacity providers to the cluster; EC2 is the default
aws ecs put-cluster-capacity-providers --region us-west-2 --cluster ECSDemo `
  --capacity-providers ECSDemo-cp FARGATE FARGATE_SPOT `
  --default-capacity-provider-strategy capacityProvider=ECSDemo-cp,weight=1
```

`lt.json`, a file you write in the folder you run the commands from:

```json
{
  "ImageId": "ami-0abc1234def567890",
  "InstanceType": "t3.large",
  "IamInstanceProfile": { "Name": "ecsInstanceRole" },
  "KeyName": "my-ecs-key",
  "SecurityGroupIds": ["sg-0123456789abcdef0"],
  "BlockDeviceMappings": [
    { "DeviceName": "/dev/xvda", "Ebs": { "VolumeSize": 30, "VolumeType": "gp3" } }
  ],
  "UserData": "IyEvYmluL2Jhc2gKZWNobyBFQ1NfQ0xVU1RFUj1FQ1NEZW1vID4+IC9ldGMvZWNzL2Vjcy5jb25maWcK"
}
```

`UserData` is the script below, Base64-encoded. It tells the agent which cluster to join:

```bash
#!/bin/bash
echo ECS_CLUSTER=ECSDemo >> /etc/ecs/ecs.config
```

</details>

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "The cluster is a server." | The cluster is only a named group. The EC2 hosts in the Auto Scaling group do the work. |
| "Choosing EC2 removes Fargate from the cluster." | Fargate stays available. Each service picks one capacity type. |
| "HTTP from anywhere means anyone on the internet can reach my hosts." | The hosts have no public IP and sit in private subnets, so the internet cannot reach them. The rule matters inside the VPC. |
| "Any EC2 instance in my own Auto Scaling group joins the cluster." | It joins only if it runs the ECS agent, has the instance role, and has `ECS_CLUSTER` set to the cluster name. |
| "A minimum of 0 hosts costs nothing and works the same." | It saves money, but the first task waits minutes for a host to boot. |

---

### Test yourself

<details>
<summary>1. You want one service on Fargate and another on EC2 hosts. Do you need two clusters?</summary>

No. One cluster can have both an Auto Scaling group capacity provider and the Fargate capacity providers. Each service picks one of them.
</details>

<details>
<summary>2. Why pick On-demand rather than Spot for a web shop's checkout API?</summary>

AWS can take Spot instances back with only two minutes' warning. A checkout API must not stop, so On-demand is safer.
</details>

<details>
<summary>3. The two hosts are running in EC2, but the cluster shows 0 container instances. Name two likely causes.</summary>

The private subnets have no working route to the NAT gateway, or the hosts lack the `ecsInstanceRole` role. Either one stops the ECS agent from registering.
</details>

<details>
<summary>4. Why set the minimum to 2 rather than 1?</summary>

Two hosts put one in each Availability Zone. If one AZ fails, the host in the other AZ keeps running.
</details>

You should be able to explain these without looking:

1. What the three groups of **Create cluster** settings decide.
2. What CloudFormation builds when you choose **Create**.
3. How each new host joins the cluster, and what stops it joining.

---

### Practical notes

#### Cost

- A `t3.large` in `us-west-2` costs about $0.083 per hour On-Demand. Two hosts cost about $4 per day.
- Each 30 GiB gp3 disk costs about $2.40 per month while it exists.
- The cluster itself is free. You pay for the hosts, their disks, and the NAT gateway from Lesson 9.
- Spot instances can cost up to about 90% less, for work that can restart.

#### Security

- SSH open to `0.0.0.0/0` is for practice only. Allow only your own IP address, or use AWS Systems Manager Session Manager instead of SSH.
- Keep the hosts in private subnets with no public IP. Only the load balancer should face the internet.

---

## My notes / practice

These tasks need the `ECSDemo` VPC stack from [Lesson 9](09-configure-vpc-and-networking.md) in `us-west-2`.

- [ ] **Create the cluster.** Follow sections 1 to 3 with `t3.micro` hosts to save money.

  **Warning:** The two hosts start billing as soon as they launch. Two `t3.micro` hosts cost about $0.50 per day, plus their disks.
- [ ] **Watch the hosts join.** Open the **Infrastructure** tab every minute until 2 container instances show **Agent connected** `True`.
- [ ] **Find the hidden pieces.** In EC2, find the launch template and the Auto Scaling group. In CloudFormation, find the `Infra-ECS-Cluster-ECSDemo` stack and open its **Resources** tab.
- [ ] **Test self-healing.** In EC2, terminate one host. Watch the Auto Scaling group start a replacement and the cluster show 2 hosts again.
- [ ] **Clean up when you finish the EC2 cluster lessons** (or today, if you stop here):
  1. In ECS, choose **Clusters**, `ECSDemo`, then **Delete cluster**, and type the name to confirm. This also deletes the CloudFormation stack, the Auto Scaling group, and the hosts.
  2. In CloudFormation, confirm no stack named `Infra-ECS-Cluster-ECSDemo...` remains. Delete it if one does.
  3. In EC2, confirm no `ECSDemo` instances are running and the `ECSDemoSG` security group is gone. Delete the group if it remains.
  4. Delete the Lesson 9 network stack too, if you are not continuing.

  ```powershell
  # The same cleanup with the CLI (if you built it with the CLI commands in section 4)
  # Delete the Auto Scaling group and terminate its hosts (--force-delete skips waiting for scale-in)
  aws autoscaling delete-auto-scaling-group --region us-west-2 --auto-scaling-group-name ECSDemo-asg --force-delete
  # Detach the capacity providers, then delete the EC2 one and the cluster
  aws ecs put-cluster-capacity-providers --region us-west-2 --cluster ECSDemo --capacity-providers "[]" --default-capacity-provider-strategy "[]"
  aws ecs delete-capacity-provider --region us-west-2 --capacity-provider ECSDemo-cp
  aws ecs delete-cluster --region us-west-2 --cluster ECSDemo
  # Delete the launch template and, once the hosts are gone, the security group
  aws ec2 delete-launch-template --region us-west-2 --launch-template-name ECSDemo-hosts
  aws ec2 delete-security-group --region us-west-2 --group-id sg-0123456789abcdef0
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Extra: How traffic moves in a VPC](09a-vpc-traffic-flows.md) | [Course index](../README.md) | [Lesson 11: Launch a Web Server as a Task →](11-launch-web-server-as-a-task.md) |
