# Lesson 11 — Demo: Launch a Web Server as a Task in ECS and Test It

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 10: Create an ECS Cluster](10-create-an-ecs-cluster.md) | [Course index](../README.md) | [Lesson 12: Modify an ECS Cluster →](12-modify-an-ecs-cluster.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. Look at the container instances first](#1-look-at-the-container-instances-first) | The Auto Scaling group, the hosts, and their IAM role |
| [2. Write a task definition](#2-write-a-task-definition) | Family, network mode, size, container, port mapping, memory limits |
| [3. Run the task on the cluster](#3-run-the-task-on-the-cluster) | Run new task, placement, desired versus actual state |
| [4. Test the web server from inside the VPC](#4-test-the-web-server-from-inside-the-vpc) | A test instance in a public subnet, and `curl` |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Cost, scaling limits, and security |
| [My notes / practice](#my-notes--practice) | Hands-on tasks and cleanup |

---

### Revision summary

#### What you do

1. In Amazon Elastic Compute Cloud (EC2), you look at the Auto Scaling group and the two container instances that the `ECSDemo` cluster created. Each host has the `ecsInstanceRole` Identity and Access Management (IAM) role.
2. In Amazon Elastic Container Service (ECS), you create a **task definition** named `WebServers`. It is a saved recipe for one `nginx` web server container.
3. You **run two tasks** from that task definition on the `ECSDemo` cluster. ECS puts one task on each host.
4. You start a small test EC2 instance in a public subnet of the same Virtual Private Cloud (VPC). From it, you run `curl` against each host's private IP address and see the "Welcome to nginx!" page.

#### The task definition settings

| Setting | Value | What it means |
|:---|:---|:---|
| Family | `WebServers` | The task definition's name. Each save adds a revision: `WebServers:1`, `WebServers:2`. |
| Launch type | EC2 | The task runs on your EC2 hosts, not on AWS Fargate. |
| Network mode | `bridge` | Containers sit on Docker's bridge network inside the host and are reached through a host port. |
| Task size | 0.25 vCPU (256 CPU units), 0.25 GB (256 MiB) | ECS reserves this much of a host for the task. |
| Task role | None | The container calls no other AWS service. |
| Container | `WebServerContainer`, image `nginx:latest` from Docker Hub, essential | If an essential container stops, ECS stops the whole task. |
| Port mapping | Host port 80 to container port 80 | A static port mapping: one copy of the task per host. |

#### Memory limits for a container

| | Hard limit (`memory`) | Soft limit (`memoryReservation`) |
|:---|:---|:---|
| What ECS does with it | Never lets the container go above it | Reserves this much on the host when placing the task |
| If the container uses more | The container is killed (out of memory) | Nothing happens, while the host has free memory |
| Use it when | You must stop a leaking app from starving others | You want a guaranteed share but allow short bursts |

#### Standalone task or service

| | Standalone task (Run new task) | Service |
|:---|:---|:---|
| What it does | Starts tasks once | Keeps a chosen number of tasks running |
| If a task stops | Nothing replaces it | ECS starts a replacement |
| Use it when | A one-off job, a test, a batch run | A website or API that must always be up |

#### Desired state

ECS is declarative: you say what you want, and ECS works to make it true. Each task has a **desired status** (what you asked for, such as `RUNNING`) and a **last status** (what is true now, such as `PENDING`). A task moves through `PROVISIONING`, `PENDING`, `ACTIVATING`, and then `RUNNING`.

#### Why the test works

The hosts are in private subnets with no public IP, so the internet cannot reach them. The test instance is in the same VPC, so it can reach the hosts' private IP addresses. The hosts' security group `ECSDemoSG` allows HTTP on port 80, and bridge mode passes port 80 on the host to port 80 in the container.

#### When to use each choice

| Choice | Use it when | Example |
|:---|:---|:---|
| `bridge` network mode | Tasks run on EC2 hosts and many tasks can share the host's IP address | Several small web apps on one large host |
| `awsvpc` network mode | Each task needs its own VPC IP address and security group, or it runs on Fargate | A payments API with strict security group rules |
| Static port mapping | One copy per host is enough, or for a quick test | This lesson's nginx test |
| Dynamic port mapping | You need many copies of the task on one host, behind a load balancer | A busy web service |

**Warning:** The test instance, its public IPv4 address, and the two hosts all cost money while running. Stop the tasks and terminate the test instance when you finish.

#### Key takeaways

- **A teammate runs two tasks with host port 80 on one host and the second stays PENDING:** Only one container can use port 80 on a host. Use dynamic port mapping, `awsvpc` mode, or more hosts.
- **A developer stops a standalone task and asks why ECS did not restart it:** Standalone tasks are never replaced. Use a service to keep tasks running.
- **A manager asks why `curl` to the host works from the test instance but not from a laptop:** The hosts are in private subnets with no public IP. Only instances inside the VPC can reach them until a load balancer is added.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| Task definition | A saved recipe, in JSON, that says which containers to run and with what settings. It runs nothing by itself. |
| Family and revision | The family is the task definition's name, such as `WebServers`. Each saved change gets a new number, called a revision: `WebServers:6` is the sixth version. |
| Task | One running copy of a task definition. It holds one or more containers that start and stop together. |
| Standalone task | A task you start once with **Run new task**. Nothing restarts it if it stops. |
| Service | An ECS setting that keeps a chosen number of tasks running and replaces any that stop. A later lesson covers services. |
| Launch type | Where a task runs: `EC2` (your own hosts) or `FARGATE` (servers AWS runs for you). |
| Network mode | How a task's containers connect to the network. On Linux EC2 hosts the choices are `bridge`, `awsvpc`, `host`, and `none`. |
| `bridge` mode | Docker gives each container an address on Docker's bridge network inside the host. Traffic reaches the container through a port on the host. Works only on EC2 hosts. |
| `awsvpc` mode | Each task gets its own elastic network interface (ENI), with its own private IP address in the VPC. Required on Fargate. |
| Port mapping | A rule that sends traffic arriving at a host port to a container port. Same idea as `docker run -p`. |
| Static port mapping | You choose the host port yourself, such as 80. Only one container per host can use it. |
| Dynamic port mapping | You leave the host port empty, and Docker picks a free high port for each container. A later lesson covers it. |
| vCPU and CPU units | A virtual CPU (vCPU) is one processor thread. ECS counts 1 vCPU as 1,024 CPU units, so 0.25 vCPU is 256 units. |
| MiB | Mebibyte: 1,048,576 bytes. 1 GB in the ECS console means 1,024 MiB. |
| Essential container | A container the task cannot live without. If it stops, ECS stops every other container in the task. |
| Task role | An IAM role the containers use to call other AWS services, such as Amazon S3 or Amazon DynamoDB. |
| Task execution role | An IAM role the ECS agent uses for the task, for example to pull a private image from Amazon Elastic Container Registry (ECR) or send logs to Amazon CloudWatch. |
| Docker Hub | A public website that stores container images. `nginx:latest` comes from there. |
| Desired status and last status | Desired status is what you asked ECS for. Last status is what the ECS agent last saw on the host. |
| Task placement | How ECS chooses which host a task goes on. |
| EC2 Instance Connect | A button in the EC2 console that opens a Secure Shell (SSH) terminal to an instance in your browser, with no key file on your laptop. |
| `curl` | A command-line program that sends a web request and prints the reply. |

---

### 1. Look at the container instances first

The container instances are the EC2 instances that run your containers. Before you run a task, you check that they exist and that ECS controls them.

| What you open | What you see | Why it matters |
|:---|:---|:---|
| EC2, **Auto Scaling groups** | The group made by the `ECSDemo` cluster: desired 2, minimum 2, maximum 5 | ECS changes the desired number itself, through a scaling policy it owns (*managed scaling*). Do not edit that policy by hand. |
| EC2, **Instances** | Two running hosts, one in `PrivateSubnet1` and one in `PrivateSubnet2`, in different Availability Zones (AZs) | One AZ can fail and the other host keeps working. |
| Each instance, **Security** tab | IAM role `ecsInstanceRole` | The ECS agent on the host uses this role to register with ECS and report on its containers. |
| ECS, `ECSDemo`, **Infrastructure** tab | One capacity provider (the Auto Scaling group) and two container instances | ECS knows about both hosts and can place tasks on them. |

**Warning:** If you build your own Auto Scaling group instead of letting ECS create it, attach `ecsInstanceRole` to its launch template. Without the role, the hosts run but never join the cluster. [Lesson 10](10-create-an-ecs-cluster.md#the-ec2-instance-role) explains the role.

---

### 2. Write a task definition

A task definition is a recipe for a task. It says which container image to run, how much CPU and memory to reserve, and which ports to open. It is like a recipe card. Writing the card cooks nothing; running a task cooks one meal from it.

**Important:** A task definition and a task are easy to mix up. The task definition (`WebServers:1`) is the saved recipe, and it runs nothing. A task is one running copy started from it, with real containers on a host. One task definition can start many tasks.

#### Steps in the console

1. In the ECS console, you choose **Task definitions**, then **Create new task definition**.
2. You fill in the settings below, then choose **Create**.

| Console field | You enter | Plain meaning |
|:---|:---|:---|
| Task definition family | `WebServers` | The name. Later saves become `WebServers:2`, `WebServers:3`, and so on. |
| Launch type | **Amazon EC2 instances** | Run on your hosts, not on Fargate. |
| Network mode | `bridge` | See the next sub-section. |
| CPU | `.25 vCPU` | Choose the unit **vCPU**; a bare number is rejected. |
| Memory | `.25 GB` | Choose the unit **GB**; a bare number is rejected. |
| Task role | None | Only needed if the container calls AWS services, such as reading files from an Amazon S3 bucket. |
| Container name | `WebServerContainer` | A label for the container inside the task. |
| Image URI | `nginx:latest` | The official nginx web server image on Docker Hub. `latest` is the image's tag. See [image tags in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/01_Tag.md). |
| Essential container | Yes | If nginx stops, ECS stops the whole task. |
| Container port | `80` | nginx listens on port 80 inside the container. |
| Host port | `80` | Traffic to port 80 on the host goes to this container. |
| Memory hard and soft limit | Empty | No per-container limit; the task's 256 MiB applies. |

Each host pulls `nginx:latest` from Docker Hub through the Network Address Translation (NAT) gateway from [Lesson 9](09-configure-vpc-and-networking.md). If log collection is turned on, the console also sets a **task execution role**. The agent uses that role to send the container's output to Amazon CloudWatch Logs.

#### One task, several containers

A task can hold several containers that belong together. For example, nginx plus a small container that ships its log files. Put containers in the same task only if they start, stop, and scale together. Size the task for all of its containers added up.

#### Bridge network mode and static port mapping

In `bridge` mode, Docker gives each container an address on Docker's bridge network inside the host, such as `172.17.0.2`. Nothing outside the host can use that address. Traffic reaches the container through a port on the host instead. A port mapping of host port 80 to container port 80 does exactly what `docker run -p 80:80 nginx` does; see [port mapping in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md).

![Bridge mode with static port mapping: in a private subnet, two EC2 instances each receive traffic on port 80 at their own IP address, and a network bridge passes it to port 3000 in the container](../images/11-bridge-static-port-mapping.png)

*Source: AWS, Amazon ECS best practices guide. The picture maps host port 80 to container port 3000. This lesson maps 80 to 80, but the path is the same.*

Static means you fix the host port. A host has only one port 80, so only one copy of this task fits on each host.

| | `bridge` mode | `awsvpc` mode |
|:---|:---|:---|
| Where it works | EC2 hosts only | EC2 hosts and Fargate |
| Address you connect to | The host's IP address and host port | The task's own VPC IP address |
| Security group | The host's security group, shared by all its tasks | A security group for each task |
| Use it when | Many small tasks share a host, and you want to save IP addresses | Each task needs its own address and security group, or it runs on Fargate |

#### Memory hard limit and soft limit

You can set two memory numbers on each container, in MiB. The hard limit is like a credit card limit: the payment is refused at the limit. The soft limit is like a budget: you plan around it, but can spend more if money is there.

| | Hard limit (`memory`) | Soft limit (`memoryReservation`) |
|:---|:---|:---|
| What it is | The most the container may ever use | The amount ECS reserves for the container on the host |
| If the container goes above it | The host's Linux kernel kills the container (an *out-of-memory kill*) | Nothing, while the host has free memory. When memory runs short, Docker tries to push the container back to this amount. |
| Use it when | A memory leak must never starve other tasks | The app usually needs little, but sometimes bursts |

If the killed container is essential, the whole task stops. A standalone task stays stopped; a service would start a new one.

#### EC2 versus Fargate for these settings

| | EC2 launch type | Fargate launch type |
|:---|:---|:---|
| Network mode | `bridge`, `awsvpc`, `host`, or `none` | `awsvpc` only |
| Task size | Any amount that fits on a host | Fixed pairs: 0.25 vCPU needs 0.5 GB to 2 GB of memory |
| Use it when | You run your own hosts, as in this lesson | You want AWS to run the servers ([Lesson 7](07-intro-to-fargate.md)) |

So `.25 vCPU` with `.25 GB` works on EC2 but would be rejected on Fargate.

#### The same with the AWS CLI

You write `webservers-taskdef.json` in the folder you run the command from. The AWS CLI reads it and sends it to ECS. Each field matches a console field in the table above.

```text
C:\ecs-practice\
└── webservers-taskdef.json   <- you write it; the AWS CLI reads it
```

```json
{
  "family": "WebServers",
  "requiresCompatibilities": ["EC2"],
  "networkMode": "bridge",
  "cpu": "256",
  "memory": "256",
  "containerDefinitions": [
    {
      "name": "WebServerContainer",
      "image": "nginx:latest",
      "essential": true,
      "portMappings": [ { "containerPort": 80, "hostPort": 80, "protocol": "tcp" } ]
    }
  ]
}
```

```powershell
# Save the recipe in ECS in Oregon (us-west-2); ECS replies with the new revision, such as WebServers:1
aws ecs register-task-definition --region us-west-2 `
  --cli-input-json file://webservers-taskdef.json     # read every setting from the JSON file
```

---

### 3. Run the task on the cluster

Running a task tells ECS to start real containers from the recipe. You choose how many copies, and ECS chooses which hosts they go on.

#### Steps in the console

1. In ECS, you choose **Clusters**, then `ECSDemo`, then the **Tasks** tab, then **Run new task**.
2. Under **Compute options**, you choose **Launch type**, then **EC2**.
3. Under **Deployment configuration**, you keep **Task** as the application type. You pick family `WebServers` and its latest revision.
4. You set **Desired tasks** to `2` and leave **Task group** and **Task placement** at their defaults.
5. You choose **Create**.

The default placement template, **AZ balanced spread**, spreads tasks across Availability Zones first and then across hosts. Here each host can hold only one task anyway, because each host has one port 80. So one task lands on each host.

#### Desired state versus actual state

The **Tasks** tab shows two columns for each task. **Desired status** is `RUNNING`, because you asked for running tasks. **Last status** starts as `PENDING`, because the containers do not exist yet. ECS and the agent on each host keep working until the two match. This is what *declarative* means: you state the goal, not the steps.

**Important:** **Desired tasks** in **Run new task** is only how many tasks to start now. ECS does not keep that number afterwards. Keeping a count is the job of a service, and it works differently:

| | Standalone tasks (this lesson) | Service with a desired count |
|:---|:---|:---|
| A task's container crashes | The task stops, and nothing replaces it | ECS starts a new task to get back to the count |
| A host disappears | Its tasks are gone for good | ECS starts the lost tasks on other registered hosts with room |
| No host has room | The task fails to place, or waits in `PROVISIONING` with a capacity provider | The new tasks wait until a host has room, then ECS places them |

A service checks the real number of tasks against its desired count again and again, and fixes any gap. This is called *reconciling*. A later lesson covers services.

![Task lifecycle: Provisioning, Pending, Activating, Running, then Deactivating, Stopping, Deprovisioning, Stopped](../images/11-task-lifecycle.png)

*Source: AWS, Amazon ECS Developer Guide.*

| Status | What is happening |
|:---|:---|
| `PROVISIONING` | ECS does setup before launch, such as creating and attaching the task's ENI in `awsvpc` mode. Quick in `bridge` mode. |
| `PENDING` | ECS waits for the agent on the host to act. |
| `ACTIVATING` | The agent pulls the image, creates the container, and sets up networking. |
| `RUNNING` | The container is up. |
| `DEACTIVATING` to `STOPPED` | When asked to stop, the agent sends the container a stop signal, waits, then forces it to stop and cleans up. |

#### The same with the AWS CLI

```powershell
# Start two copies of WebServers on the ECSDemo cluster.
#   --task-definition WebServers : the family name alone means the latest revision
#   --count 2                    : number of copies; at most 10 per call
#   --launch-type EC2            : run on the cluster's EC2 hosts
aws ecs run-task --region us-west-2 --cluster ECSDemo `
  --task-definition WebServers --count 2 --launch-type EC2

# List the task IDs in the cluster
aws ecs list-tasks --region us-west-2 --cluster ECSDemo

# Show one task's desired and last status (use a task ID from list-tasks)
aws ecs describe-tasks --region us-west-2 --cluster ECSDemo `
  --tasks 0a1b2c3d4e5f60789abcdef012345678 --query "tasks[].[desiredStatus,lastStatus]"
```

---

### 4. Test the web server from inside the VPC

The hosts have only private IP addresses, so you cannot open them from your laptop. You start a small test instance in a public subnet of the same VPC and send web requests from there.

```mermaid
flowchart LR
    subgraph VPC["ECSDemo VPC (Virtual Private Cloud), us-west-2"]
        subgraph PUB["Public subnet"]
            T["TestEC2<br/>t2.micro, public IP<br/>you run curl here"]
        end
        subgraph PRIV1["PrivateSubnet1"]
            H1["Container instance 1<br/>private IP 10.0.2.25, port 80"] --> C1["nginx container<br/>port 80"]
        end
        subgraph PRIV2["PrivateSubnet2"]
            H2["Container instance 2<br/>private IP 10.0.3.71, port 80"] --> C2["nginx container<br/>port 80"]
        end
    end
    YOU["You, in the browser<br/>EC2 Instance Connect"] -->|SSH port 22| T
    T -->|"curl http://10.0.2.25<br/>allowed by ECSDemoSG"| H1
    T -->|"curl http://10.0.3.71"| H2
    classDef box fill:#1f2937,stroke:#93c5fd,color:#f9fafb
    class T,H1,H2,C1,C2,YOU box
```

The IP addresses are examples. Yours will differ.

#### Steps

1. **You launch the test instance.** In EC2, choose **Launch instances** and set:

   | Setting | Value | Why |
   |:---|:---|:---|
   | Name | `TestEC2` | Easy to find and delete later. |
   | Amazon Machine Image (AMI) | Amazon Linux 2023 | `curl` is already installed. |
   | Instance type | `t2.micro` | The smallest size is enough. |
   | Key pair | An existing key | Needed only for SSH from your own laptop. |
   | VPC and subnet | `ECSDemo`, any **public** subnet | A public subnet lets you connect from the browser. |
   | Auto-assign public IP | Enable | EC2 Instance Connect needs a public IP address. |
   | Security group | New group `TestServerSG`, SSH (port 22) from anywhere | Lets EC2 Instance Connect reach the instance. |

2. **You copy each host's private IP.** In EC2, **Instances**, choose a container instance and copy **Private IPv4 address**.
3. **You connect.** Select `TestEC2`, choose **Connect**, then **EC2 Instance Connect**, then **Connect**. A terminal opens in your browser.
4. **You send the request.** You type the command below. The test instance sends the request to port 80 on the host. Bridge mode passes it to port 80 in the nginx container, and nginx replies.

```bash
curl http://10.0.2.25    # send an HTTP GET request to host 1 on port 80 and print the reply
```

```text
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
...
```

5. **You repeat** with the second host's IP and get the same page. Each host runs its own copy of the task.

#### Let's follow the test request

1. **`curl` on `TestEC2`** (public subnet) sends `GET /` to `10.0.2.25` on port 80.
2. **The public subnet's route table** matches `10.0.0.0/16` to `local`, so the request stays inside the VPC.
3. **The private subnet's network ACL** allows it (allow-all), then **the host's security group `ECSDemoSG`** allows HTTP on port 80.
4. **The host** receives the request on its port 80. **Docker's bridge network** passes it to port 80 inside the nginx container, at an address such as `172.17.0.2`.
5. **nginx** answers with its welcome page, and the reply goes back the same way. The security group lets the reply out automatically, because it is stateful.

The request never touches the internet gateway or the NAT gateway, because both instances are inside the VPC ([How traffic moves in a VPC](09a-vpc-traffic-flows.md#2-route-tables-the-gps-for-leaving-traffic)).

The request is allowed because the hosts' security group `ECSDemoSG` allows HTTP on port 80 from anywhere ([Lesson 10](10-create-an-ecs-cluster.md#3-place-the-hosts-in-the-network)). Inside the VPC, every subnet can reach every other subnet by default.

#### The same with the AWS CLI

```powershell
# Create the test security group in the ECSDemo VPC, and allow SSH from anywhere
aws ec2 create-security-group --region us-west-2 --group-name TestServerSG `
  --description "SSH for the test instance" --vpc-id vpc-0a1b2c3d4e5f60789    # prints the new sg- ID
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id sg-0fedcba9876543210 `
  --protocol tcp --port 22 --cidr 0.0.0.0/0

# Launch the test instance in a public subnet, with a public IP
#   resolve:ssm:... looks up the latest Amazon Linux 2023 AMI ID for you
aws ec2 run-instances --region us-west-2 `
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 `
  --instance-type t2.micro --key-name my-ecs-key `
  --subnet-id subnet-0eee5555ffff6666a --security-group-ids sg-0fedcba9876543210 `
  --associate-public-ip-address `
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=TestEC2}]"

# Find the container instances' private IPs: running instances that use the ecsInstanceRole profile
aws ec2 describe-instances --region us-west-2 `
  --filters "Name=instance-state-name,Values=running" "Name=iam-instance-profile.arn,Values=*ecsInstanceRole" `
  --query "Reservations[].Instances[].[InstanceId,PrivateIpAddress,Placement.AvailabilityZone]" --output table
```

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A task definition runs containers." | A task definition is only a recipe. **Run new task** or a service starts containers from it. |
| "For always-on containers, I skip the task definition and use a service." | A service also needs a task definition. The service decides how many tasks run and replaces failed ones. |
| "In bridge mode each container gets its own VPC IP address." | The container's address is on Docker's bridge network inside the host. Other instances reach it through the host's IP and host port. Only `awsvpc` gives a task its own VPC address. |
| "Going over the soft limit sends the container a warning." | Nothing is sent. The soft limit only reserves memory for placement. Only the hard limit stops a container. |
| "Desired tasks 2 in Run new task means ECS keeps 2 tasks running." | It only starts 2 tasks once. Only a service keeps a desired count and replaces lost tasks. |
| "ECS restarts a container that hits its hard limit." | The container is killed, and if it is essential the task stops. A standalone task is not replaced; a service would start a new task. |

---

### Test yourself

<details>
<summary>1. You run three tasks of <code>WebServers</code> (host port 80) on a cluster with two hosts. What happens to the third task?</summary>

It cannot be placed, because both hosts already use port 80. With an Auto Scaling group capacity provider and `run-task --capacity-provider-strategy`, ECS can add a host; with `--launch-type EC2`, the task fails to place. Dynamic port mapping avoids the problem.
</details>

<details>
<summary>2. Why can the test instance reach a container instance, but your laptop cannot?</summary>

The hosts are in private subnets and have no public IP address. The test instance is inside the same VPC, and `ECSDemoSG` allows port 80, so it can use the hosts' private IP addresses.
</details>

<details>
<summary>3. A task shows desired status <code>RUNNING</code> and last status <code>PENDING</code>. What does that mean?</summary>

You asked for the task to run, but its containers have not started yet. ECS and the agent on the host are still working, for example pulling the image.
</details>

<details>
<summary>4. Would 0.25 vCPU with 0.25 GB of memory work on Fargate?</summary>

No. On Fargate, 0.25 vCPU needs at least 0.5 GB of memory, and the network mode must be `awsvpc`.
</details>

You should be able to explain these without looking:

1. The difference between a task definition and a task.
2. What `PENDING` and `RUNNING` mean, and who moves a task between them.
3. Every hop of the test request, from `curl` to the nginx container.

---

### Practical notes

#### Cost

- Tasks on EC2 cost nothing extra. You pay for the hosts from Lesson 10, whether tasks run or not.
- The `t2.micro` test instance costs about $0.0116 per hour in `us-west-2`, plus about $0.005 per hour for its public IPv4 address.
- Each host pulls the image from Docker Hub through the NAT gateway, which charges per GB of data it handles.

#### Scaling limits of this setup

- Static host port 80 allows one copy of the task per host. Dynamic port mapping, covered in a later lesson, removes that limit.
- Standalone tasks are not replaced when they stop. Production web servers belong in a service.
- `nginx:latest` changes whenever nginx releases a new version. Pin a version tag, such as `nginx:1.27`, so every host runs the same code.
- Docker Hub limits how many images can be pulled anonymously from one IP address. All hosts share the NAT gateway's IP address, so busy clusters can hit the limit. Copy the image into Amazon ECR to avoid it.

#### Security

- SSH from anywhere on `TestServerSG` is for this test only. Terminate the instance afterwards.
- In `bridge` mode, every task on a host shares that host's security group. Use `awsvpc` mode when tasks need different security group rules.

---

## My notes / practice

These tasks need the `ECSDemo` cluster from [Lesson 10](10-create-an-ecs-cluster.md) in `us-west-2`.

- [ ] **Create the task definition** `WebServers` in the console, then register revision 2 with the CLI command in section 2. Compare the two revisions in **Task definitions**.
- [ ] **Run two tasks** and refresh the **Tasks** tab until last status changes from `PENDING` to `RUNNING`. Open one task and note which host and AZ it is on.
- [ ] **Test with curl** from `TestEC2`, as in section 4.

  **Warning:** `TestEC2` starts billing as soon as it launches, and its public IPv4 address is billed too.
- [ ] **See the port limit.** Run a third task. Read the message on the **Tasks** tab that says why it cannot be placed.
- [ ] **See a standalone task stay stopped.** Stop one task with **Stop**. Confirm that ECS does not start a new one.
- [ ] **Clean up:**
  1. In ECS, `ECSDemo`, **Tasks** tab, select all tasks and choose **Stop**, then **Stop all**.
  2. In EC2, **Instances**, select `TestEC2`, choose **Instance state**, then **Terminate instance**.
  3. After it has terminated, in EC2, **Security Groups**, delete `TestServerSG`.
  4. Optional, and free either way: in ECS, **Task definitions**, `WebServers`, deregister each revision.
  5. If you are not continuing today, delete the cluster and the network stack as in [Lesson 10](10-create-an-ecs-cluster.md#my-notes--practice).

  ```powershell
  # The same cleanup with the CLI
  aws ecs stop-task --region us-west-2 --cluster ECSDemo --task 0a1b2c3d4e5f60789abcdef012345678  # repeat for each task ID
  aws ec2 terminate-instances --region us-west-2 --instance-ids i-0123456789abcdef0                 # the TestEC2 instance ID
  aws ec2 wait instance-terminated --region us-west-2 --instance-ids i-0123456789abcdef0            # wait until it is gone
  aws ec2 delete-security-group --region us-west-2 --group-id sg-0fedcba9876543210                  # TestServerSG
  aws ecs deregister-task-definition --region us-west-2 --task-definition WebServers:1              # repeat for each revision
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 10: Create an ECS Cluster](10-create-an-ecs-cluster.md) | [Course index](../README.md) | [Lesson 12: Modify an ECS Cluster →](12-modify-an-ecs-cluster.md) |
