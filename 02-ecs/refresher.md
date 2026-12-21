# Section 2 — ECS: full refresher

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Covers:** Lessons 6 to 16

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |

This page is the full, detailed refresher for Section 2. For a short, plain-English version organised by goal, read the [Section 2 summary](README.md) first. Read this refresher top to bottom in about 15 minutes to remember how Amazon ECS, tasks, and containers fit together. Each topic links to its full lesson.

---

**On this page**

| Topic |
|:---|
| [1. The whole picture in two diagrams](#1-the-whole-picture-in-two-diagrams) |
| [2. Words to know](#2-words-to-know) |
| [3. The building blocks, one at a time](#3-the-building-blocks-one-at-a-time) |
| [4. Task definitions](#4-task-definitions) |
| [5. Tasks and services](#5-tasks-and-services) |
| [6. Where tasks run: EC2 or Fargate](#6-where-tasks-run-ec2-or-fargate) |
| [7. Running your own EC2 capacity](#7-running-your-own-ec2-capacity) |
| [8. The VPC around the cluster](#8-the-vpc-around-the-cluster) |
| [9. Network modes: bridge and awsvpc](#9-network-modes-bridge-and-awsvpc) |
| [10. Follow one request from a user to a container](#10-follow-one-request-from-a-user-to-a-container) |
| [11. Docker ideas and their ECS equivalents](#11-docker-ideas-and-their-ecs-equivalents) |
| [12. Common mix-ups](#12-common-mix-ups) |
| [13. When something goes wrong](#13-when-something-goes-wrong) |
| [14. Cost and cleanup](#14-cost-and-cleanup) |
| [15. Lessons in this section](#15-lessons-in-this-section) |

---

### 1. The whole picture in two diagrams

Imagine you built a web API in a Docker image. You want it to run on AWS, stay up all day, and restart by itself if it crashes. Amazon Elastic Container Service (ECS) does that job. ECS is a *container orchestrator*: software that decides where each container runs, keeps the right number running, and replaces any that fail.

#### Where everything lives

![Amazon ECS architecture: a container image is pushed to a container registry. Inside a Region and a VPC, an Amazon ECS cluster spans two Availability Zones. Each zone has container instances that run the ECS agent and tasks. A task definition, and a service made of a task definition plus a service description, are sent to the container instances. The ECS agent pulls images from the registry.](../images/section2-ecs-architecture.png)

*Source: AWS, Amazon ECS Developer Guide.*

Read the diagram from the outside in:

1. **Region.** Everything sits in one AWS Region, such as Oregon (`us-west-2`).
2. **Container registry.** Your container image is stored in a registry, usually Amazon Elastic Container Registry (ECR).
3. **VPC.** A Virtual Private Cloud (VPC) is your own isolated virtual network in AWS. It is split across two Availability Zones (AZ 1 and AZ 2), which are separate groups of data centres.
4. **Amazon ECS cluster.** The orange dotted box is the cluster: a named group of capacity where tasks run.
5. **Container instances.** These are EC2 instances that joined the cluster. Each one runs the **ECS agent** and some **tasks**.
6. **Task definition and service.** On the left, you give ECS a task definition (the recipe). A **service** is a task definition plus a service description, such as "always run 4 copies".
7. **The arrow up to the registry.** The ECS agent on each container instance pulls the image from the registry before it starts a container.

With Fargate, the container instances disappear from your view. AWS supplies the compute, and everything else stays the same.

#### The order you do things in

![Amazon ECS application lifecycle: an Amazon ECR image feeds a task definition. The application is deployed as an Amazon ECS task or service onto capacity (Fargate, on-premises servers, or EC2 instances), and then you monitor the application.](../images/section2-ecs-lifecycle.png)

*Source: AWS, Amazon ECS Developer Guide.*

1. **Build and push the image** to Amazon ECR.
2. **Define the application** in a task definition: which image, how much CPU and memory, which ports.
3. **Deploy it** as a standalone task or as a service, onto capacity: Fargate, EC2 instances, or your own on-premises servers.
4. **Monitor it**, for example with Amazon CloudWatch Logs.

---

### 2. Words to know

The terms are grouped by topic. Each one is used somewhere on this page.

#### The core pieces

| Term | Plain meaning |
|:---|:---|
| Container image | A packaged app with its code, runtime, libraries, and settings. See [images in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_01_Introduction.md). |
| Amazon ECR (Elastic Container Registry) | AWS's private store for container images, organised into one *repository* per app. |
| Image tag | A label for one version of an image, such as `1.0`. |
| Orchestrator | Software that decides where containers run, keeps the right number running, and replaces any that fail. |
| Amazon ECS (Elastic Container Service) | AWS's own orchestrator. It has no extra charge; you pay for the compute. |
| Amazon EKS (Elastic Kubernetes Service) | AWS's other orchestrator, which runs Kubernetes. It charges a fee per cluster per hour. |
| Cluster | A named, logical grouping of tasks and services, plus the capacity they run on, in one Region. It is a label, not hardware (section 3). |
| Task definition | A saved recipe for a task: containers, images, CPU, memory, ports, network mode, roles. |
| Revision | A numbered version of a task definition, such as `MyWebApi:2`. Each save makes a new one. |
| Task | One running copy of a task definition. It holds one container or a few that run together. |
| Container | One running process from one image, inside a task. |
| Essential container | A container whose stop makes ECS stop the whole task. |
| Sidecar | A small helper container that runs beside the main container in the same task, such as a log shipper. |
| `dependsOn` | A container setting that makes one container wait for another, for example until it has started or is healthy. |
| Reservation and limit | A reservation sets CPU or memory aside on a host for a task, used or not. A limit is the most a task or container may use. |
| ECS service | A supervisor inside a cluster that keeps a chosen number of tasks running and replaces any that stop. It is not your app. |
| Desired count | The number of tasks an ECS service keeps running. |
| Standalone task | A task started with **Run task**, or on a timetable as a scheduled task. No ECS service watches it, so nothing replaces it when it stops. |
| Tag propagation | An ECS service setting (`propagateTags`) that copies the service's or task definition's tags onto every task it starts. |
| Desired status / last status | What you asked ECS for (such as `RUNNING`) versus what is true right now (such as `PENDING`). |

#### Where tasks run

| Term | Plain meaning |
|:---|:---|
| Launch type | A setting on a task or service that names where it runs: `EC2`, `FARGATE`, or `EXTERNAL`. When you set it, ECS ignores capacity providers for that task or service. |
| Capacity provider | The setting that tells ECS where compute comes from: an Auto Scaling group, ECS Managed Instances, `FARGATE`, or `FARGATE_SPOT`. |
| Capacity provider strategy | A rule that splits tasks between capacity providers. `base` is how many tasks go to one provider first. `weight` splits the remaining tasks in proportion. |
| AWS Fargate | A way to run tasks where AWS manages the compute, so you never patch or scale EC2 instances. |
| Fargate Spot | Spare Fargate capacity at up to 70% off. AWS can take it back after a two-minute warning. |
| ECS Managed Instances | EC2 instances that AWS provisions, patches, and scales for you, while you still choose instance types such as GPUs. |
| vCPU / CPU units | A virtual CPU, one share of a processor. ECS counts 1 vCPU as 1024 CPU units. |
| Savings Plan | A promise to spend a fixed amount per hour for 1 or 3 years, in return for lower prices. |

#### Running your own EC2 instances

| Term | Plain meaning |
|:---|:---|
| EC2 instance | A virtual server that you rent in Amazon EC2. |
| Container instance | An EC2 instance that runs the ECS agent and is registered to a cluster. |
| ECS container agent | A small program on each container instance that connects it to ECS and starts or stops containers. |
| AMI (Amazon Machine Image) | The disk image an EC2 instance starts from, including its operating system. |
| ECS-optimized AMI | An AMI from AWS with Docker and the ECS agent already installed. |
| Auto Scaling group | An EC2 feature that keeps between a minimum and a maximum number of instances running, and replaces failed ones. |
| Launch template | The recipe an Auto Scaling group uses to start instances: AMI, instance type, role, and disk. |
| Instance refresh | An Auto Scaling feature that replaces running instances, a few at a time, so they pick up a new launch template version. |
| Managed scaling | An ECS feature where ECS changes the Auto Scaling group's desired number of instances for you. |
| Target capacity | How full, from 1 to 100 percent, managed scaling keeps the instances. 100 means no spare room. |
| Managed termination protection | An ECS feature that stops scale-in from removing an instance that still runs tasks. |

#### Permissions

| Term | Plain meaning |
|:---|:---|
| IAM (Identity and Access Management) | The AWS service that decides who and what may do which actions in an account. |
| IAM role | A set of permissions that an AWS resource can use, with no password. |
| Instance role (`ecsInstanceRole`) | The role on a container instance. It lets the ECS agent call ECS and pull images from ECR. |
| Task execution role | The role ECS uses to start a task: pull a private ECR image and send logs to CloudWatch. |
| Task role | The role your app's code uses inside the task, for example to read from Amazon S3. |

#### Networking

| Term | Plain meaning | Lives in or attached to |
|:---|:---|:---|
| Region / Availability Zone (AZ) | A Region is an AWS area such as Oregon (`us-west-2`). An AZ is a separate group of data centres inside it. | One Region has several AZs. One AZ belongs to exactly one Region. |
| VPC (Virtual Private Cloud) | Your own isolated virtual network in AWS, in one Region. | One VPC is in exactly one Region. It spans every AZ in that Region. |
| Subnet | A smaller block of a VPC's addresses, in one AZ. *Public* subnets route to an internet gateway; *private* ones do not. | One subnet is in exactly one AZ. One AZ can hold many subnets. |
| Route table | Rules for *outbound* traffic: traffic leaving a subnet, to another subnet, the internet, or an AWS service. Each rule says where that traffic goes next. *Inbound* traffic arriving at a subnet is not routed by that subnet's route table. It is delivered straight to the destination's private IP address. | One subnet uses exactly one route table. One route table can serve many subnets. |
| Internet gateway | Connects a VPC to the internet, in both directions. *Outbound*: resources in a public subnet reach the internet. *Inbound*: the internet reaches resources that have a public IP address. It is free. | One VPC can have only one internet gateway. One internet gateway attaches to only one VPC. |
| NAT gateway | *Outbound only*: lets resources in a private subnet call out to the internet, and the replies come back. *Inbound*: nobody on the internet can start a connection to them. | One NAT gateway is in exactly one subnet, so one AZ. |
| VPC endpoint | A private link for *outbound* calls from a VPC to one AWS service, such as ECR, with no internet path. The replies come back the same way. | One VPC endpoint belongs to one VPC and reaches one AWS service. |
| Security group | A set of rules that acts as a virtual firewall for one resource, such as an EC2 instance or a task's ENI. It has *inbound rules* (traffic coming in to the resource) and *outbound rules* (traffic the resource sends out). Replies to allowed traffic are allowed automatically, in either direction. | One security group belongs to one VPC. It attaches to ENIs, and one ENI can have several. |
| Network ACL | A set of rules for a whole subnet, with *inbound rules* (traffic entering the subnet) and *outbound rules* (traffic leaving it). Unlike a security group, it checks replies too, so each reply must be allowed by a rule in the other direction. | One subnet has exactly one network ACL. One network ACL can serve many subnets. |
| Elastic network interface (ENI) | A virtual network interface in a VPC. It holds a private IP address and security groups. | One ENI is in exactly one subnet. It attaches to one resource at a time. |
| Network mode | The task definition setting that decides how containers get network access: `bridge`, `awsvpc`, `host`, or `none`. | One task definition has exactly one network mode. |
| `bridge` mode | All containers on an EC2 instance share the instance's IP address. Docker's bridge network links host ports to container ports. | All tasks on one EC2 instance share that instance's ENI. |
| `awsvpc` mode | Each task gets its own ENI, private IP address, and security groups. Required on Fargate. | One task gets exactly one ENI of its own. |
| Host port / container port | The port on the EC2 instance, and the port the app listens on inside the container. A *port mapping* links them. | A host port is on one EC2 instance. A container port is inside one container. |
| Static / dynamic port mapping | Static fixes the host port, such as 80. Dynamic (host port 0) lets Docker pick a free one, so many copies fit on one instance. | One port mapping belongs to one container definition. |
| Ephemeral port range | The range Docker picks dynamic host ports from, usually 32768 to 60999 on Linux. | One range for each EC2 instance. |
| ENI trunking (`awsvpcTrunking`) | A way to fit more `awsvpc` tasks on one EC2 instance than its ENI limit allows. ECS attaches one *trunk* ENI to the instance, and each task gets a lighter *branch* ENI on it. You turn it on with the account setting `awsvpcTrunking`. It works only on supported instance types, such as `m5.large` (not `t3`), and only on instances started after you turn it on. | One setting for each account in each Region. One trunk ENI for each EC2 instance. |
| Application Load Balancer (ALB) | An Elastic Load Balancing (ELB) service that receives users' web requests and spreads them across healthy tasks. | One ALB is in one VPC. It needs subnets in at least two AZs. |
| Target group | The list of places the ALB sends requests to. Its *target type* is `instance` (for `bridge` mode) or `ip` (for `awsvpc` mode). | One target group is in one VPC and is used by one load balancer. |
| Health check | A regular test request the ALB sends to each target. Only healthy targets get traffic. | One target group has exactly one health check setting. |
| Deregistration delay | How long the ALB keeps finishing requests to a stopping target before removing it. The default is 300 seconds. | One target group has exactly one deregistration delay. |

#### Stopping tasks

| Term | Plain meaning |
|:---|:---|
| `SIGTERM` | The signal that asks a program to shut down cleanly. `docker stop` sends it too. |
| `SIGKILL` | The signal that stops a program at once, with no chance to clean up. |
| `stopTimeout` | How many seconds ECS waits after `SIGTERM` before it sends `SIGKILL`. The default is 30. |

---

### 3. The building blocks, one at a time

#### How the pieces fit together: one example

Imagine you want three copies of your .NET web API, `MyWebApi`, always running on AWS. Here is every piece, using one example. Each piece is compared to hosting the same API on an IIS web farm: two Windows servers behind a load balancer.

| Piece | In the `MyWebApi` example | IIS equivalent |
|:---|:---|:---|
| **Image** | `my-web-api:1.0` in Amazon ECR: the output of `dotnet publish`, packaged. Nothing runs. | The published folder from `dotnet publish` |
| **Task definition** | `MyWebApi:1`: "run image `my-web-api:1.0` with 0.25 vCPU, 512 MiB, port 8080". Nothing runs. | The site and application pool settings |
| **Cluster** | `ECSDemo`: the named place where the tasks run | The web farm, "Production farm" |
| **Container instance** (EC2 only) | One of the two EC2 instances in `ECSDemo` | One IIS server in the farm |
| **ECS agent** | The program on each container instance that starts and stops containers when ECS says so | The IIS service on each server (WAS) that starts and stops `w3wp.exe` |
| **ECS service** | "Always keep 3 tasks of `MyWebApi:1` running in `ECSDemo`" | The app pool's auto-restart, plus the load balancer's list of healthy servers |
| **Task** | One running copy, with its own IP address. There are 3. | One running `w3wp.exe` worker process |
| **Container** | The process `dotnet MyWebApi.dll` inside each task | The app running inside that worker process |

The task definition's settings map almost one to one onto IIS settings:

| Task definition setting | IIS setting |
|:---|:---|
| Port mapping, such as host port 80 to container port 8080 | Site binding, such as `http` on port 80 |
| Memory hard limit | App pool **Private Memory Limit** |
| Task role | App pool **identity**, the account your code runs as |
| Desired count of 3 (on the ECS service) | A web garden of 3 worker processes, spread across the farm |

The comparison breaks in three places:

- **IIS has no central brain across servers.** You deploy to each server yourself. ECS is one scheduler for the whole cluster, and it picks the instance for each task.
- **Tasks are more isolated than worker processes.** In `awsvpc` mode, each task has its own IP address. Worker processes on one IIS server share the server's address, which is like `bridge` mode.
- **IIS cannot tie processes together.** A task with two containers is like `w3wp.exe` plus a log agent that always start and stop together.

#### Task definition versus task

**Important:** The task definition and the task are easy to mix up. In .NET terms, the task definition is a class, and a task is an object made from it.

| .NET | ECS |
|:---|:---|
| `class MyWebApi { ... }`: a description that runs nothing | Task definition `MyWebApi:1` |
| `new MyWebApi()`, called three times: three separate objects | Three tasks, each with its own IP address and memory |
| Editing the class does not change objects that already exist | Editing makes revision `MyWebApi:2`. Running tasks stay on revision 1 until they are replaced. |

A task usually has one container, which is why "task" and "container" feel the same. A task can hold more than one container, such as your API plus a log shipper that must run beside it (section 5).

#### An ECS service is a supervisor

The word "service" means three things on AWS. An *AWS service* is a product, such as Amazon S3. *Your service* is your app. An **ECS service** is a supervisor inside a cluster.

**Important:** An ECS service is not your app. It is the supervisor that keeps your app's tasks running.

You give the ECS service a task definition and a desired count once. Then the ECS service keeps making that true:

1. **A task crashes.** The ECS service sees 2 running instead of 3, and it starts a new one.
2. **An EC2 instance dies.** The ECS service starts the lost tasks on other instances with room. The Auto Scaling group replaces the instance, and its ECS agent joins the cluster.
3. **Fargate's compute fails.** The task stops, and the ECS service starts a new one. You never see or replace a host.
4. **You point the ECS service at `MyWebApi:2`.** The ECS service replaces the old tasks a few at a time, so the app stays up.
5. **A new task starts.** The ECS service registers its IP address and port in the load balancer's target group. It removes stopped tasks from the target group.

A task started with **Run task** has no supervisor. When it stops, nothing brings it back.

#### What sits inside the cluster, and what does not

```text
AWS account, Region us-west-2
├── ECR repository: my-web-api (image 1.0)    <- outside the cluster
├── Task definition: MyWebApi:1               <- outside the cluster; any cluster can use it
└── Cluster: ECSDemo
    ├── Capacity: 2 EC2 container instances, or Fargate
    └── ECS service: keeps 3 tasks of MyWebApi:1 running
        ├── Task 1 -> container: dotnet MyWebApi.dll
        ├── Task 2 -> container: dotnet MyWebApi.dll
        └── Task 3 -> container: dotnet MyWebApi.dll
```

The same task definition can run in several clusters, such as `shop-test` and `shop-prod`.

**With Fargate, the cluster still exists.** You still create `ECSDemo` and run tasks in it. It just has no instances you manage. This is like Azure App Service: the farm still has a name, but you never see or patch its servers.

#### Container image and Amazon ECR

ECR's job is to store your images privately, so every host can pull them.

- One **repository** per app, such as `my-web-api`, in one account and Region.
- **Tags** label versions, such as `1.0`. *Tag immutability* stops anyone from pushing a new image under an existing tag.
- Images are always encrypted at rest. **IAM policies** decide who may push and pull.
- **Lifecycle policies** delete old images automatically, such as "keep the last 10".
- To push: log Docker in with `aws ecr get-login-password`, tag the image with the repository address, and run `docker push`.

More in [Lesson 8](08-ec2-container-hosts.md).

#### Cluster

A cluster's job is to group your tasks and services, and the capacity they run on, under one name. AWS defines it as "a logical grouping of tasks or services that provides the infrastructure capacity for your containerized applications".

Like the name of an IIS web farm, the cluster itself costs nothing. You pay for the EC2 instances or Fargate tasks in it.

**Important:** A cluster is not hardware and not a network. Creating the `ECSDemo` cluster starts no EC2 instances by itself. Instances appear only when an Auto Scaling group or a task asks for them.

The Create cluster form in the ECS console shows these parts:

![The ECS console's Create cluster form: Cluster name, an optional default namespace, then Infrastructure with two checkboxes, AWS Fargate (serverless) and Amazon EC2 instances. Under EC2 instances: Auto Scaling group set to Create new ASG, the operating system and AMI, the EC2 instance type, desired capacity minimum 0 and maximum 5, SSH key pair, and root EBS volume size.](https://files.readme.io/111a64e-lumeo-ecs-cluster-1.png)

*Source: [Lumeo docs, AWS ECS guide](https://docs.lumeo.com/docs/aws-elastic-container-service). The screenshot shows Lumeo's own GPU app, so its values differ from the `MyWebApi` example. The ECS console layout may have changed since it was taken.*

What to look at:

- **Cluster name** is the only required field. The cluster is just this name.
- **Infrastructure** has a checkbox for Fargate and one for EC2 instances. You can tick both, so one cluster holds both kinds of capacity.
- **Everything under Amazon EC2 instances** configures the Auto Scaling group, not the cluster. That includes the instance type, the AMI, and the minimum and maximum.
- **Default namespace** is the optional Service Connect namespace from the table below.

##### What a cluster holds

| Part | What it is | Example |
|:---|:---|:---|
| Capacity | Where tasks run: container instances (EC2), ECS Managed Instances, Fargate, or external instances (your own on-premises servers, using ECS Anywhere) | Two `t3.large` container instances |
| Capacity providers | The settings that tell ECS how to get that capacity: an Auto Scaling group, Managed Instances, or the built-in `FARGATE` and `FARGATE_SPOT` | `FARGATE` and an Auto Scaling group provider |
| Default capacity provider strategy | The cluster's fallback rule for where tasks run. ECS uses it when you start a task or service without saying where it should run. | Put the first 2 tasks on `FARGATE`, then split the rest evenly between `FARGATE` and `FARGATE_SPOT` |
| Services and tasks | The work running in the cluster | The `WebServers` tasks |
| Network | The VPC and subnets where tasks and services run. You choose them per service or task, or through the container instances' subnets. | The `ECSDemo` VPC's private subnets |
| Monitoring (optional) | CloudWatch Container Insights, which collects cluster metrics and logs, at extra cost | CPU and memory per service |
| Namespace (optional) | A Service Connect namespace, so services can call each other by short names | `shop.local` |

##### Rules to remember

- **One Region only.** A cluster in `us-west-2` cannot use instances or run tasks in `us-east-1`. It can span every Availability Zone in its Region.
- **One cluster per instance.** An EC2 instance can be registered to only one cluster at a time. The ECS agent reads which one from `ECS_CLUSTER` in `/etc/ecs/ecs.config`. If that line is missing, the agent joins a cluster named `default`.
- **A cluster can use Fargate and EC2 instances at the same time.** For example, in `ECSDemo` one service can run on Fargate while another runs on the cluster's own EC2 instances.
- **One service cannot split its tasks between Fargate and EC2 instances.** A service's capacity provider strategy can split tasks between `FARGATE` and `FARGATE_SPOT`, because both are Fargate. It cannot split them between `FARGATE` and an Auto Scaling group. To use both, create two services.
- **Launch type EC2 never adds instances.** Managed scaling ignores tasks started with launch type EC2, so ECS starts no new instances for them. Use a capacity provider strategy when ECS should add instances.
- **Access by cluster.** IAM policies can limit who may run or stop tasks in a given cluster.

##### Cluster states

| State | Meaning |
|:---|:---|
| `ACTIVE` | Ready to run tasks and accept container instances. |
| `PROVISIONING` | Resources for its capacity providers are being created. |
| `DEPROVISIONING` | Resources for its capacity providers are being deleted. |
| `FAILED` | Resources for its capacity providers could not be created. |
| `INACTIVE` | The cluster was deleted. It may stay visible for a while, but do not rely on it. |

##### One cluster or several

| Choice | Use it when | Example |
|:---|:---|:---|
| One cluster | A small team runs a few related services | `ECSDemo` for practice |
| One cluster per environment | Test work must never touch production | `shop-dev`, `shop-test`, `shop-prod` |
| One cluster per team | Teams need separate access rules and costs | `payments-prod`, `search-prod` |

##### The same with the AWS CLI

```powershell
# Create an empty cluster named ECSDemo in Oregon. No EC2 instances start.
aws ecs create-cluster --region us-west-2 --cluster-name ECSDemo

# List every cluster in the Region (shows their ARNs, the full AWS names)
aws ecs list-clusters --region us-west-2

# Show the cluster's state and counts of running tasks and container instances
aws ecs describe-clusters --region us-west-2 --clusters ECSDemo

# Delete the cluster. First stop its tasks, delete its services,
# and deregister or terminate its container instances.
aws ecs delete-cluster --region us-west-2 --cluster ECSDemo
```

---

### 4. Task definitions

A task definition's job is to describe your app once, so ECS can start identical copies of it.

#### The important settings

| Setting | What it means | Example |
|:---|:---|:---|
| Family | The task definition's name. | `WebServers` |
| Revision | Each save makes a new numbered version. You never edit an old revision. | `WebServers:1`, `WebServers:2` |
| Launch type compatibility | Where it may run: EC2, Fargate, or both. | `EC2` |
| Network mode | How containers get network access (section 9). | `bridge` or `awsvpc` |
| Task size | CPU and memory reserved for the whole task. 1 vCPU equals 1024 CPU units. | 256 CPU units, 256 MiB |
| Task role | An IAM role that lets your app's code call AWS services, such as Amazon S3. | None, if the app calls no AWS service |
| Task execution role | An IAM role that lets ECS pull a private ECR image and send logs to CloudWatch on the task's behalf. | `ecsTaskExecutionRole` |
| Container definitions | One entry per container: name, image, ports, memory limits, and whether it is essential. | `WebServerContainer`, `nginx:latest` |


#### The task definition form in the console

![The ECS console's Create task definition form. Task definition family and revision at the top. Under Infrastructure requirements: Launch type with checkboxes for AWS Fargate and Amazon EC2 instances (EC2 ticked), operating system and architecture Linux/X86_64, network mode bridge, task size CPU 1 vCPU and memory 3 GB, then Task role set to None and Task execution role set to ecsTaskExecutionRole. Below starts Container - 1, marked Essential container.](https://files.readme.io/b8361f6-lumeo-ecs-task-1.png)

*Source: [Lumeo docs, AWS ECS guide](https://docs.lumeo.com/docs/aws-elastic-container-service). The screenshot shows Lumeo's own GPU app, so its values differ from the `MyWebApi` example. The ECS console layout may have changed since it was taken.*

What to look at, from top to bottom:

1. **Task definition family** is the name. **Revision** is the version number that ECS adds each time you save.
2. **Launch type** has two checkboxes. They say where tasks from this task definition may run. You can tick both.
3. **Network mode** is chosen here, in the task definition, not on the cluster.
4. **Task size** is the CPU and memory for the whole task, shared by all its containers.
5. **Task role** and **Task execution role** are two separate roles. The task role is for your code. The task execution role is for ECS, to pull the image and send logs.
6. **Container - 1** starts the list of containers. Each one has its own section.

#### The same form when you tick Fargate

![The ECS console's Create task definition form with only AWS Fargate ticked under Launch type. Network mode is greyed out and fixed to awsvpc. Task size CPU and Memory are drop-down lists, set to 1 vCPU and 3 GB.](../images/section2-fargate-task-definition.png)

Tick **AWS Fargate** instead of EC2, and two fields change:

| Field | With EC2 ticked | With Fargate ticked |
|:---|:---|:---|
| Network mode | You choose: `bridge`, `awsvpc`, `host`, or `none` | Greyed out and fixed to `awsvpc` |
| Task size | Free text boxes. Optional on EC2. | Drop-down lists of allowed values. Required. |
| What the task size does | Reserves room on a container instance you already pay for | Sizes the compute that AWS gives this task alone, and sets its price |

The Fargate drop-downs offer only these CPU and memory pairs:

| CPU | Memory you can choose |
|:---|:---|
| 0.25 vCPU | 512 MiB, 1 GB, or 2 GB |
| 0.5 vCPU | 1 GB to 4 GB |
| 1 vCPU | 2 GB to 8 GB |
| 2 vCPU | 4 GB to 16 GB |
| 4 vCPU | 8 GB to 30 GB |

So 1 vCPU with 3 GB, as in the screenshot, is allowed. 2 vCPU with 512 MiB is not.

**Important:** If you tick both EC2 and Fargate, ECS checks the task definition against both. Fargate's stricter rules then apply even when a task runs on EC2: `awsvpc` mode and an allowed pair.

**Important:** On EC2, the task size is only a reservation. ECS places the task on a container instance with enough unreserved CPU and memory. If no instance has room, the task waits in `PROVISIONING` for a new instance, or it fails to place.

![The Container - 1 section of the form: name, Image URI, and Essential container set to Yes. Port mappings with host port 554 to container port 554 for TCP and UDP. A blue note says bridge network mode is selected and dynamic host port mappings are used by default, unless you specify a host port. Then Resource allocation limits: CPU, GPU, Memory hard limit, and Memory soft limit.](https://files.readme.io/6b208aa-lumeo-ecs-task-2.png)

*Source: [Lumeo docs, AWS ECS guide](https://docs.lumeo.com/docs/aws-elastic-container-service). The screenshot shows Lumeo's own GPU app, so its values differ from the `MyWebApi` example. The ECS console layout may have changed since it was taken.*

What to look at:

- **Image URI** is the image that this container runs. For `MyWebApi`, it would be the ECR address of `my-web-api:1.0`.
- **Essential container** set to Yes means the whole task stops if this container stops.
- **Port mappings** has a host port and a container port. The blue note confirms that, in `bridge` mode, leaving the host port empty gives a dynamic port.
- **Resource allocation limits** are per container. The memory hard limit and soft limit here are the two limits explained below.

#### Container settings that matter

- **Essential.** If an essential container stops, ECS stops the whole task. Mark helper containers as not essential if the task can live without them.
- **Port mappings.** Which container port to open, and in `bridge` mode, which host port to link it to.
- **`stopTimeout`.** How long ECS lets the container shut down cleanly before it forces it to stop (see Words to know).

#### Memory: hard limit and soft limit

| | Hard limit (`memory`) | Soft limit (`memoryReservation`) |
|:---|:---|:---|
| What it is | The most the container may ever use | The amount ECS reserves on the host when placing the task |
| If the container uses more | The Linux kernel kills it (an out-of-memory kill) | Nothing, while the host has free memory |
| Use it when | A memory leak must never starve other tasks | The app usually needs little but sometimes bursts |

#### CPU: reservation and limit

| Setting | Kind | What happens at the edge |
|:---|:---|:---|
| Container `cpu` | Reservation | On Linux, the container may use spare CPU above it. When CPU is busy, it still gets at least its share. |
| Task-level `cpu` | Limit | The task can never use more, even if the host is idle. |

**Important:** ECS counts a task's reservations as taken on the host, even while the containers sit idle. On Fargate, you pay for the task size you choose, not for what the containers use. So right-size: load test the app, watch its real use in Amazon CloudWatch, then set the size a little above the busiest point.

#### An example task definition

You write this JSON file and the AWS CLI sends it to ECS.

```jsonc
{
  "family": "WebServers",                     // the name; ECS adds the revision number
  "requiresCompatibilities": ["EC2"],         // may run only on EC2 container instances
  "networkMode": "bridge",                    // containers share the host's IP address
  "cpu": "256",                               // 0.25 vCPU for the whole task
  "memory": "256",                            // 256 MiB for the whole task
  "containerDefinitions": [
    {
      "name": "WebServerContainer",
      "image": "nginx:latest",                // pulled from Docker Hub when the task starts
      "essential": true,                      // if this container stops, the task stops
      "portMappings": [
        { "containerPort": 80, "hostPort": 80, "protocol": "tcp" }   // static mapping, like docker run -p 80:80
      ]
    }
  ]
}
```

The comments are for reading only. Real JSON does not allow comments, so remove them before you save `webservers-taskdef.json`.

```powershell
# Save the recipe in ECS in Oregon; ECS replies with the new revision, such as WebServers:1
aws ecs register-task-definition --region us-west-2 `
  --cli-input-json file://webservers-taskdef.json   # read every setting from the JSON file
```

**Important:** The 256 MiB task size above works on EC2, but Fargate rejects it. Fargate's smallest allowed pair is 0.25 vCPU with 512 MiB.

More in [Lesson 11](11-launch-web-server-as-a-task.md) and [Lesson 15](15-ecs-tasks-and-services.md#1-how-big-should-a-task-be).

---

### 5. Tasks and services

#### Several containers in one task

A task can hold several containers that belong together, such as `nginx` plus a small container that ships its logs (a *sidecar*).

- **Give each part of the app its own task definition.** Every new task starts every container in its task definition. If nginx and an API share one, adding nginx copies also adds API copies you do not need.
- Put containers in one task only when they pass all four tests:
  1. They start and stop together (they share a lifecycle).
  2. They must run on the same host, for example because they talk over `localhost`.
  3. They share resources.
  4. They share data volumes.
- `dependsOn` sets the start order inside one task. Its conditions are `START`, `HEALTHY`, `COMPLETE`, and `SUCCESS`.
- All containers in a task share one task role. Separate task definitions let each part have its own role, with only the permissions it needs (*least privilege*).
- **The task size is one shared budget for all its containers.** ECS does not give each container its own share. Every container draws from the same pool. So add up what each container needs, and set the task size to at least that total.

  For example, a `WebShop` task runs two containers:

  | Container | Needs |
  |:---|:---|
  | `nginx` | 0.125 vCPU (128 CPU units) and 128 MiB |
  | Log shipper (sidecar) | 0.125 vCPU (128 CPU units) and 64 MiB |
  | **Task size you set** | **At least 0.25 vCPU (256 CPU units) and 192 MiB** |

  On EC2, you could set 256 CPU units and 256 MiB. On Fargate, you must pick the next allowed pair, 0.25 vCPU with 512 MiB.

  **Important:** If you size the task for `nginx` alone, the log shipper has no room left. The two containers then fight over the same memory, and one of them can be killed.
- Containers in the same task reach each other on `localhost`, and each must listen on a different port.

#### Standalone task or service

| | Standalone task (**Run new task**) | Service |
|:---|:---|:---|
| What it does | Starts tasks once | Keeps a chosen number of tasks (the *desired count*) running |
| If a task stops | Nothing replaces it | ECS starts a replacement |
| Registers with a load balancer | Never | Yes, when you name a target group |
| Scaling | You start more by hand | Service Auto Scaling changes the desired count |
| Tags | You tag each task yourself | `propagateTags` copies tags onto every task |
| Use it when | A one-off job, a test, or a batch run | A website or API that must always be up |

The console asks this question directly when you deploy:

![The ECS console's Deployment configuration form. Application type offers Service (a group of long-running tasks, such as a web application) or Task (a standalone task that runs and terminates, such as a batch job). Below: task definition Family and Revision 15 (LATEST), Service name, Service type Replica or Daemon, and Desired tasks set to 1.](https://files.readme.io/1d61ad3-lumeo-ecs-service-2.png)

*Source: [Lumeo docs, AWS ECS guide](https://docs.lumeo.com/docs/aws-elastic-container-service). The screenshot shows Lumeo's own GPU app, so its values differ from the `MyWebApi` example. The ECS console layout may have changed since it was taken.*

What to look at:

- **Application type** is the choice in the table above: an ECS service or a standalone task.
- **Family** and **Revision** pick the task definition. This is how the ECS service knows what to run.
- **Service type: Replica** keeps the desired number of tasks anywhere in the cluster. **Daemon** runs exactly one task on every container instance, for example a log agent.
- **Desired tasks** is the desired count.

#### Tags for cost reports

1. Tag the service, such as `team=checkout`, and set `propagateTags` to `SERVICE` so every task gets the tag. `enableECSManagedTags` also adds `aws:ecs:clusterName` and `aws:ecs:serviceName`.
2. In the AWS Billing and Cost Management console, activate `team` as a cost allocation tag. Reports include it only from that day on.
3. In AWS Cost Explorer, group costs by `team`. On EC2, also turn on split cost allocation data, because AWS bills the instances, not the tasks.

More in [Lesson 15](15-ecs-tasks-and-services.md).

#### Desired state

ECS is *declarative*: you say what you want, and ECS keeps working to make it true. Each task shows a **desired status** (what you asked for) and a **last status** (what is true now).

A task moves through these states:

```mermaid
flowchart LR
    A[PROVISIONING] --> B[PENDING] --> C[ACTIVATING] --> D[RUNNING]
    D --> E[DEACTIVATING] --> F[STOPPING] --> G[DEPROVISIONING] --> H[STOPPED]
```

- `PROVISIONING`: ECS is getting capacity ready, such as an ENI or a new EC2 instance.
- `PENDING`: the agent is pulling the image and creating the containers.
- `RUNNING`: the containers are up.

---

### 6. Where tasks run: EC2 or Fargate

There are two separate choices. The **orchestrator** decides what runs: Amazon ECS or Amazon Elastic Kubernetes Service (EKS). The **compute** is where it runs: EC2 instances or Fargate. Either orchestrator can use either kind of compute.

#### Who looks after what

| Job | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Place tasks, keep the count, replace failed tasks | ECS | ECS |
| Choose instance types and the number of instances | You (or managed scaling) | AWS |
| Replace a failed EC2 instance | The Auto Scaling group | AWS |
| Patch the OS, update Docker and the ECS agent | You, by moving to a newer ECS-optimized AMI | AWS |

*ECS Managed Instances* sits in between: you get EC2 instance types, such as GPU instances, but AWS provisions, patches, and scales them.

#### EC2 versus Fargate

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| What you size | The instance type and the number of instances | CPU and memory per task, from a fixed menu |
| Network mode | `bridge`, `awsvpc`, `host`, or `none` | `awsvpc` only |
| You pay for | Each instance per second, busy or idle | Each task's CPU and memory per second, from the start of the image download. Minimum 1 minute. |
| GPUs, SSH to the host, custom AMIs | Yes | No |
| Use it when | Load is steady and fills the instances, or you need GPUs or host access | You want no server work, or load goes up and down |

Each Fargate task gets 20 GiB of temporary disk (up to 200 GiB for a fee) and never shares a kernel with another task.

#### Paying less

| Option | Saving | The catch | Use it when |
|:---|:---|:---|:---|
| Fargate Spot | Up to 70% | AWS can stop the task after a two-minute warning. Linux only. | The task can stop and restart safely |
| Compute Savings Plan | Up to 50% on Fargate, up to 66% on EC2 | You promise an hourly spend for 1 or 3 years | The app will run for years |

When AWS takes Fargate Spot capacity back, ECS first sends the container `SIGTERM`. It waits up to `stopTimeout` seconds, then sends `SIGKILL`. Set `stopTimeout` to 120 to use the full two minutes. Build Spot tasks to save progress as they go and to be safe to repeat.

#### Splitting a service between FARGATE and FARGATE_SPOT

A capacity provider strategy (see Words to know) can split one service's tasks between `FARGATE` and `FARGATE_SPOT`. Here is how ECS splits 10 tasks with `base` 2 on `FARGATE` and weight 1 on each provider:

1. The `base` comes first. ECS puts 2 tasks on `FARGATE`.
2. ECS splits the other 8 tasks by weight. The weights are equal (1 and 1), so each provider gets 4.
3. The result is 6 tasks on `FARGATE` and 4 on `FARGATE_SPOT`.

**Warning:** `aws ecs put-cluster-capacity-providers` replaces the cluster's whole list of providers. Any provider you leave out is removed.

More in [Lesson 7](07-intro-to-fargate.md).

---

### 7. Running your own EC2 capacity

#### What a container instance needs

1. **An AMI with Docker and the ECS agent.** Use the Amazon Linux 2023 ECS-optimized AMI.
2. **The cluster name.** The agent reads `ECS_CLUSTER` from `/etc/ecs/ecs.config` to know which cluster to join.
3. **An instance role.** The `ecsInstanceRole` role, with the `AmazonEC2ContainerServiceforEC2Role` policy, lets the agent call ECS and pull from ECR.
4. **A way out to AWS.** The agent must reach the ECS endpoint, and Docker must reach ECR (section 8).

If any one is missing, the instance starts but never appears in the cluster.

#### The Auto Scaling group's three numbers

| Number | Meaning |
|:---|:---|
| Minimum | The group never runs fewer instances than this. |
| Desired | How many instances the group runs right now. It must sit between minimum and maximum. |
| Maximum | The group never runs more instances than this. |

#### Managed scaling

- With *managed scaling* on, ECS changes the group's **desired** number. It never changes the minimum or maximum.
- *Target capacity* (1 to 100 percent, default 100) is how full ECS keeps the instances. 80 keeps 20 percent spare room.
- ECS publishes the CloudWatch metric `CapacityProviderReservation` to drive the scaling.
- *Managed termination protection* stops scale-in from removing an instance that still runs tasks.

#### Scaling to zero

Set the group's minimum to 0 so idle hosts can be removed. When tasks arrive later:

- Tasks started with a **capacity provider strategy** wait in `PROVISIONING` while ECS starts hosts. From zero, ECS starts two hosts first.
- Tasks started with **launch type EC2** cannot be placed, because nothing starts hosts for them.

#### Launch template versions

The launch template is the recipe the Auto Scaling group uses to start instances: AMI, instance type, role, and disk. Each save adds a numbered version. The group reads the template only when it launches an instance. Running instances keep their old settings until they are replaced, for example by an *instance refresh*.

More in [Lesson 6](06-intro-to-ecs.md), [Lesson 8](08-ec2-container-hosts.md), [Lesson 10](10-create-an-ecs-cluster.md), and [Lesson 12](12-modify-an-ecs-cluster.md).

---

### 8. The VPC around the cluster

The goal is simple. Users reach the app only through a load balancer. The container instances stay hidden, but can still call out to AWS.

#### The layout used in this section

| Subnet | Range | Route for `0.0.0.0/0` | What runs there |
|:---|:---|:---|:---|
| PublicSubnet1 (AZ 1) | `10.0.0.0/24` | Internet gateway | Load balancer, NAT gateway |
| PublicSubnet2 (AZ 2) | `10.0.1.0/24` | Internet gateway | Load balancer |
| PrivateSubnet1 (AZ 1) | `10.0.2.0/24` | NAT gateway | Container instances or tasks |
| PrivateSubnet2 (AZ 2) | `10.0.3.0/24` | NAT gateway | Container instances or tasks |

The VPC is `10.0.0.0/16`. Every route table also has the automatic `local` route, so all subnets can reach each other. AWS CloudFormation builds the whole network from one template file as one *stack*, and deleting the stack removes it all.

#### What makes something reachable from the internet

All four must be true:

1. The VPC has an internet gateway attached.
2. The subnet's route table sends `0.0.0.0/0` to that internet gateway.
3. The resource has a public IPv4 address or an Elastic IP address.
4. Its security group and network ACL allow the traffic.

#### Why the container instances need a way out

| Who | Must reach | Why |
|:---|:---|:---|
| The ECS agent | Amazon ECS | Register the host, report tasks, receive start and stop orders |
| The agent and Docker | Amazon ECR | Pull images |
| Your app | Services such as Amazon S3 or DynamoDB | Read and write data |

#### When to use each way out

| Choice | Use it when |
|:---|:---|
| Public subnet with a public IP | A quick test where security does not matter |
| Private subnet with a NAT gateway | The normal setup: hosts hidden, simple to run |
| Private subnet with VPC endpoints | Traffic must never touch the internet, or NAT data costs are high |

More in [Lesson 9](09-configure-vpc-and-networking.md) and [Lesson 9a](09a-vpc-traffic-flows.md).

---

### 9. Network modes: bridge and awsvpc

**Important:** The network mode is set in the task definition, not on the cluster. Fargate supports only `awsvpc`.

#### bridge mode

In `bridge` mode, every container on a host shares the host's one IP address and its security group. Docker's bridge network inside the host passes traffic from a **host port** to a **container port**.

| | Static port mapping | Dynamic port mapping |
|:---|:---|:---|
| Host port in the task definition | A fixed number, such as `80` | `0`, or left out |
| Copies of the task per host | One | Many, each on a different host port |
| How clients find a copy | The host's IP address and the fixed port | A load balancer that the ECS service keeps up to date |
| Use it when | One copy per host is enough, or for a quick test | Many copies share a host behind a load balancer |

Facts to remember about dynamic ports:

- Docker picks a free port from the host's *ephemeral port range*, usually 32768 to 60999 on Linux.
- Ports 22, 2375, 2376, and 51678 to 51680 are reserved on every host.
- The target group uses target type `instance` (instance ID plus host port).
- The hosts' security group must allow the ephemeral range from the load balancer's security group.
- When a task stops, the load balancer drains it for the deregistration delay (300 seconds by default).

#### awsvpc mode

In `awsvpc` mode, ECS gives each task its own ENI. The ENI holds a private IP address from the subnet and up to 5 security groups.

- Every task can listen on the same port, such as 80, because each has its own address. No port mapping is needed.
- All containers in one task share that ENI. Each container needs its own port.
- The target group must use target type `ip`.
- ECS creates and deletes the task ENI. You cannot detach or change it.

#### bridge versus awsvpc

| | `bridge` mode | `awsvpc` mode |
|:---|:---|:---|
| IP address | The host's, shared | One per task |
| Security groups | The host's, shared | Per task |
| Port mapping | Needed | Not needed |
| Load balancer target type | `instance` | `ip` |
| Launch types | EC2 only | EC2 and Fargate |
| Use it when | Many small tasks per host can share security group rules | Tasks need their own security groups, or run on Fargate |

#### The two limits of awsvpc on EC2

| Limit | What it means | Fix |
|:---|:---|:---|
| ENIs per instance | Each instance type allows a fixed number of ENIs, and the host uses one. A `t3.medium` allows 3, so it runs only 2 `awsvpc` tasks. | A larger instance type, or ENI trunking (see Words to know), which raises an `m5.large` from 2 to 10 tasks. The `t3` family does not support trunking. |
| IP addresses per subnet | Each task uses one address. AWS reserves 5 per subnet, so a `/24` has 251 usable. | Size subnets for the most tasks you expect |

#### How awsvpc tasks reach the internet

| Launch type | How | Who pulls the image |
|:---|:---|:---|
| EC2 | Private subnet with a NAT gateway. Task ENIs never get public IPs. | The host, through its own ENI |
| Fargate | A public IP in a public subnet, or a private subnet with a NAT gateway | The task, through its own ENI |

More in [Lesson 11](11-launch-web-server-as-a-task.md), [Lesson 13](13-ecs-bridge-networks.md), and [Lesson 14](14-ecs-awsvpc-networks.md).

---

### 10. Follow one request from a user to a container

This trace shows a service in `bridge` mode with dynamic port mapping, behind an Application Load Balancer (ALB).

#### Let's follow what happens when the task starts

1. **The ECS service** asks for a task. ECS chooses a container instance with enough free CPU and memory.
2. **The ECS agent** on that instance pulls the image from ECR, through the NAT gateway.
3. **Docker** starts the container and picks a free host port, such as 32770.
4. **The agent** reports that network binding to ECS.
5. **The ECS service** registers the instance ID and port 32770 in the ALB's target group.
6. **The ALB** health-checks port 32770. Once the target is healthy, it starts sending requests.

#### Let's follow a user's request

```mermaid
sequenceDiagram
    participant U as User's browser
    participant IGW as Internet gateway
    participant ALB as Application Load Balancer<br/>(public subnets)
    participant H as Container instance<br/>(private subnet, port 32770)
    participant C as Container<br/>(port 80)
    U->>IGW: GET http://shop.example.com
    IGW->>ALB: Delivers to the ALB's private address
    ALB->>H: Forwards to a healthy target, host port 32770
    H->>C: Docker bridge passes port 32770 to port 80
    C-->>U: The reply returns the same way
```

In `awsvpc` mode, there is no host port and no Docker bridge step. The ALB sends the request straight to the task's own IP address and port 80.

#### The same app on Fargate

This is the setup for one nginx web service on Fargate behind an ALB:

1. **Create the ALB** in the two public subnets. Its security group allows HTTP on port 80 from the internet.
2. **Create the cluster** with **AWS Fargate (serverless)** ticked. ECS creates no Auto Scaling group and no EC2 instances.
3. **Register a Fargate task definition** with 0.5 vCPU, 1 GB, and one essential nginx container on port 80. nginx calls no AWS service, so it needs no task role.
4. **Create the ECS service** with four tasks in the two private subnets. Turn the public IP setting off, because users come in through the ALB. Point the service at a target group of type `ip`.
5. **Set a health check grace period** on the ECS service, such as 30 seconds for nginx. It is a wait after a task starts before failed health checks count against it.
6. **Open the ALB's DNS name** in a browser. The nginx welcome page appears. By default, the ALB sends requests to the healthy tasks in turn (*round robin*), across both Availability Zones.
7. **Find the task ENIs** in the EC2 console, under **Network interfaces**. Each task's ENI has a description that starts with `arn:aws:ecs`.

To clean up, delete the ECS service first, so ECS stops the four tasks and removes their ENIs. Then delete the listener, the target group, the ALB, and the cluster.

More in [Lesson 16](16-fargate-demo.md).

---

### 11. Docker ideas and their ECS equivalents

| Docker | ECS | Use the ECS version when |
|:---|:---|:---|
| `docker run nginx` | Run a standalone task | A one-off job or a test |
| `docker run --restart always` | A service with a desired count | The app must always be up, on many hosts |
| `docker run -p 80:80` ([port mapping](https://github.com/nirajp82/DockerAndKubernetes/blob/main/03_DockerRun/02_PortMapping.md)) | `portMappings` in the task definition | Always, because the task definition replaces the command line |
| `docker run --memory` | The container's hard limit, `memory` | A container must never use more than a set amount |
| A Docker Compose file with several services | One task definition with several containers | The containers start, stop, and scale together |
| Docker Hub | Amazon ECR | You want private images with IAM access control |
| `docker stop` (sends `SIGTERM`) | Stopping a task, or a Fargate Spot interruption | The app must shut down cleanly |

---

### 12. Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "A task definition is a running app." | It is only a recipe. A task is a running copy of it. |
| "ECS restarts my task if it stops." | Only a service does. A standalone task stays stopped. |
| "Putting the whole app in one task definition makes scaling easier." | Every new task starts every container, so one part cannot scale alone. Use one task definition per part, plus sidecars. |
| "An idle task does not use any host capacity." | ECS counts its reservation as taken on the host, whether the containers use it or not. |
| "With ECS, we no longer look after servers." | Only with Fargate or ECS Managed Instances. On EC2, you still patch and size instances. |
| "Fargate is always cheaper." | No. EC2 is often cheaper for steady load that keeps instances busy. |
| "`0.0.0.0/0` to the internet gateway lets the internet in." | A route only sends traffic out. Inbound also needs a public IP and allowing rules. |
| "Changing the launch template changes my running hosts." | Only new instances use it. Replace running hosts with an instance refresh. |
| "Two tasks on one host can both use host port 80." | Only one can. Use dynamic ports or `awsvpc` mode. |
| "Lowering ECS desired count to 0 stops paying for hosts." | Hosts are counted by the Auto Scaling group, not by ECS. Set the group's minimum to 0 too. |

---

### 13. When something goes wrong

| Symptom | Likely cause | Fix |
|:---|:---|:---|
| A new EC2 instance never appears in the cluster | The agent cannot register | Check `ECS_CLUSTER` in `/etc/ecs/ecs.config`, the `ecsInstanceRole` role, and the private subnet's route to the NAT gateway |
| A second copy of a task stays `PENDING` | A static host port is already taken on every host | Set the host port to 0, use `awsvpc`, or add hosts |
| A third `awsvpc` task stays `PENDING` with free CPU and memory | The host ran out of ENIs | Use a larger instance type, turn on ENI trunking, or add hosts |
| A task waits in `PROVISIONING` on an empty cluster | ECS is starting hosts through managed scaling | Wait a few minutes; this is normal |
| The task cannot be placed on an empty cluster | It was started with launch type EC2, so ECS started no hosts for it | Start it with a capacity provider strategy instead |
| The ALB shows every target unhealthy | The tasks' security group does not allow the port from the ALB's security group | Allow TCP 80 from the ALB's security group, and check that the target group type is `ip` |
| A target group for `awsvpc` tasks stays empty | It was created with target type `instance` | Recreate it with target type `ip` |
| A task stopped and nobody restarted it | It was a standalone task | Run it as a service |
| A container keeps getting killed | It used more than its hard memory limit | Raise the limit, or fix the memory leak |

---

### 14. Cost and cleanup

| Resource | Rough cost in `us-west-2` | How to stop paying |
|:---|:---|:---|
| NAT gateway | About $0.045 per hour, plus $0.045 per GB, plus $0.005 per hour for its public IP | Delete the `ECSDemo` CloudFormation stack |
| Two `t3.large` container instances | About $4 per day, plus disks | Set the Auto Scaling group's desired and minimum to 0, or delete the cluster |
| Two `t3.medium` container instances | About $2 per day | Same as above |
| A test EC2 instance with a public IPv4 address | Charged per hour while running | Terminate it |
| Application Load Balancer | About $0.0225 per hour, plus a charge for the traffic it handles | Delete the ALB |
| Fargate tasks | Per second for the task size you chose, while running, with a one-minute minimum | Stop the tasks, or set the service's desired count to 0 |
| Amazon ECS itself, internet gateway | Free | Nothing to do |

**Warning:** The NAT gateway and the ALB bill every hour even when nothing uses them. After practice, stop all tasks, scale the Auto Scaling group to 0, delete the ALB, and delete the `ECSDemo` stack.

---

### 15. Lessons in this section

| # | Lesson | One-line reminder |
|:---:|:---|:---|
| 6 | [Intro to ECS](06-intro-to-ecs.md) | ECS is AWS's orchestrator; the pieces of ECS on EC2 and who does what |
| 7 | [Intro to Fargate](07-intro-to-fargate.md) | ECS versus EKS, EC2 versus Fargate, Fargate Spot, and saving money |
| 8 | [EC2 Container Hosts](08-ec2-container-hosts.md) | Amazon ECR, container instances, and the ECS agent |
| 9 | [Configure VPC and Networking](09-configure-vpc-and-networking.md) | The `ECSDemo` VPC built with CloudFormation |
| 9a | [How traffic moves in a VPC](09a-vpc-traffic-flows.md) | Route tables, gateways, security groups, and network ACLs |
| 10 | [Create an ECS Cluster](10-create-an-ecs-cluster.md) | Every setting on the Create cluster page and what it builds |
| 11 | [Launch Web Server as a Task](11-launch-web-server-as-a-task.md) | Task definitions, memory limits, running a task, and desired state |
| 12 | [Modify an ECS Cluster](12-modify-an-ecs-cluster.md) | Scaling to zero, launch template versions, and capacity providers |
| 13 | [ECS Bridge Networks](13-ecs-bridge-networks.md) | Static and dynamic port mapping, and how the load balancer finds tasks |
| 14 | [ECS AWSVPC Networks](14-ecs-awsvpc-networks.md) | One ENI per task, its limits, and how tasks reach the internet |
| 15 | [ECS Tasks and Services](15-ecs-tasks-and-services.md) | Task size, reservations and limits, sidecars, task roles, services, and tags for cost reports |
| 16 | [Demo: Fargate](16-fargate-demo.md) | Four nginx tasks on Fargate behind an ALB, desired state, and who fixes each failure |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 2 summary](README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |
