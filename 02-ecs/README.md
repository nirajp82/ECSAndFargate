# Section 2 — ECS: summary

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Covers:** Lessons 6 to 16

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 1 summary](../01-introduction/README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |

This section explains how Amazon Elastic Container Service (ECS) runs your containers on AWS.

We follow one application, `MyWebApi`, from the moment its image sits in Amazon Elastic Container Registry (ECR) until customers use it. At each point we say what you do, what ECS does, and what AWS does. For every setting and number in one place, see the [full Section 2 refresher](refresher.md).

The main idea is simple:

**You tell ECS what to run and how many copies you want. ECS decides where each copy runs and keeps that number running.**

---

## Learning goals

By the end of this section, you should understand:

1. **What Amazon ECS does, and its main pieces.** See [The whole process, step by step](#the-whole-process-step-by-step), [Stage 4](#stage-4-you-write-the-task-definition) and [Stage 5](#stage-5-you-create-a-service-and-ecs-starts-the-tasks).
2. **When to run your containers on EC2, and when on Fargate.** See [Stage 2](#stage-2-you-create-the-cluster-and-choose-ec2-or-fargate).
3. **How the network keeps your EC2 instances hidden, but still lets them reach AWS.** See [Stage 1](#stage-1-you-build-the-network) and [Stage 3](#stage-3-the-ec2-instances-join-the-cluster).
4. **How traffic reaches a container: bridge mode or awsvpc mode.** See [Stage 5](#stage-5-you-create-a-service-and-ecs-starts-the-tasks) and [Stage 6](#stage-6-customers-reach-your-application).
5. **How an ECS service keeps tasks running behind a load balancer.** See [Stage 6](#stage-6-customers-reach-your-application) and [Stage 7](#stage-7-something-goes-wrong-and-ecs-replaces-a-task).
6. **How the cluster gets more EC2 instances when it needs them.** See [Stage 8](#stage-8-more-customers-arrive-and-ecs-adds-capacity).

At the end, you will find [each goal explained in your own words](#the-six-learning-goals--explained-in-your-own-words).

---

## Important words

| Word | What it means in plain English |
|:---|:---|
| Amazon ECS | The AWS service that runs your containers. It decides where each copy runs and keeps the right number running. AWS runs ECS itself for you, at no extra charge. |
| Task definition | The recipe. It says which image to run, how much CPU and memory to give it, and which port it listens on. Nothing runs from it on its own. |
| Task | One running copy of a task definition. A task holds one container, or a few containers that always run together. |
| ECS service | A supervisor that keeps a chosen number of tasks running and replaces any that stop. It is not your application. |
| Desired count | The number of tasks you want an ECS service to keep running. |
| Cluster | A named group in one AWS Region where your tasks and services run. It is a name, not hardware: creating one starts no computers. |
| Container instance | An EC2 instance (a virtual server in AWS) that has joined a cluster and can run tasks. Used only with EC2. |
| ECS agent | A small program on each container instance. It takes orders from ECS and starts and stops containers. |
| AWS Fargate | A way to run tasks where AWS looks after the computers, so you never see or patch an EC2 instance. |
| Auto Scaling group | An EC2 feature that keeps a number of EC2 instances running, between a minimum and a maximum. |
| VPC (Virtual Private Cloud) | Your own isolated virtual network in AWS, in one Region. |
| Subnet | A smaller part of a VPC, in one Availability Zone (a separate group of data centres). A public subnet has a route to the internet; a private subnet does not. |
| NAT gateway | Lets resources in a private subnet call out to the internet, but lets nobody on the internet call in. |
| Security group | A set of rules that acts as a virtual firewall for one resource, such as an EC2 instance or a task. |
| Elastic network interface (ENI) | A virtual network interface in a VPC. It holds a private IP address and security groups. |
| Network mode | The task definition setting that decides how a task's containers get network access, such as `bridge` or `awsvpc`. |
| Application Load Balancer (ALB) | An Elastic Load Balancing (ELB) load balancer that receives customer web requests and passes each one to a healthy task. |
| Target group | The ALB's list of places it may send requests to. The ECS service keeps this list up to date. |

**Remember:** a task definition is the recipe. A task is one dish made from it. An ECS service keeps the right number of dishes on the counter. The cluster is the kitchen they are made in.

---

## The whole process, step by step

Imagine you want three copies of `MyWebApi` running on AWS, so it can handle customer requests. Its image, `my-web-api:1.0`, is already in Amazon ECR (see the [Section 1 summary](../01-introduction/README.md)).

### Part 1: Building the place to run it

**Step 1: Build the network.** You create a VPC with public subnets for the load balancer and private subnets for your tasks. A NAT gateway lets the private subnets call out to AWS.

**Step 2: Create a cluster.** You create a cluster named `ECSDemo`. You choose where its tasks run: on EC2 instances you look after, or on Fargate, where AWS looks after the computers.

**Step 3: EC2 instances join the cluster (EC2 only).** An Auto Scaling group starts EC2 instances in the private subnets. The ECS agent on each one contacts ECS through the NAT gateway and joins `ECSDemo`. With Fargate, this step does not exist.

### Part 2: Getting your application running

**Step 4: Write a task definition.** You write the recipe: run `my-web-api:1.0` with 0.25 vCPU and 512 MiB of memory. The application listens on port 8080, in `awsvpc` mode.

**Step 5: Create an ECS service.** You tell ECS: "keep three tasks of this task definition running in `ECSDemo`, behind this load balancer".

**Step 6: ECS chooses where each task runs.** On EC2, ECS picks a container instance with enough free CPU and memory. On Fargate, AWS supplies a new computer for each task.

**Step 7: The tasks start.** The image is pulled from Amazon ECR and the container starts. In `awsvpc` mode, each task gets its own ENI and private IP address.

### Part 3: Letting customers in

**Step 8: The ECS service registers each task** with the ALB's target group. The ALB checks each task's health.

**Step 9: Customers visit.** Customers open the ALB's web address. The ALB sends each request to a healthy task.

### Part 4: Keeping your application running

**Step 10: ECS replaces lost tasks.** If a task stops, the ECS service sees two tasks instead of three. It starts a new one and adds it to the target group. You do nothing.

### How the pieces work together

ECS, the ECS service, the ECS agent and the ALB each do one job:

1. The **ECS service** decides how many tasks there should be.
2. The **ECS scheduler** decides where each new task runs.
3. The **ECS agent** (on EC2) or **Fargate** starts the containers.
4. The **ALB** sends customer requests to the running tasks.

**Remember:** ECS manages your tasks, but it never handles customer requests. Customer traffic goes from the ALB straight to the tasks.

---

## The whole process at a glance

| Stage | What you do | What happens | Who is responsible? |
|:---:|:---|:---|:---|
| 1 | Build the network | A VPC with public and private subnets and a NAT gateway exists. Nothing runs yet. | You, with AWS CloudFormation |
| 2 | Create a cluster | A named place for tasks exists. With EC2, an Auto Scaling group is created. | Amazon ECS, Amazon EC2 Auto Scaling |
| 3 | Nothing (EC2 only) | EC2 instances start and join the cluster. | The Auto Scaling group starts them; the ECS agent joins |
| 4 | Write a task definition | ECS saves the recipe. Nothing runs yet. | Amazon ECS |
| 5 | Create an ECS service | Three tasks are placed and started. | ECS service, ECS scheduler, ECS agent or Fargate |
| 6 | Nothing | Customers reach the tasks through the ALB. | The ALB |
| 7 | Nothing | A stopped task is replaced. | The ECS service |
| 8 | Ask for more tasks | More tasks start. With EC2, more instances may be added. | ECS service, managed scaling, Auto Scaling group |
| 9 | Release a new version | Old tasks are replaced with new ones a few at a time. | The ECS service |

---

## When does ECS make decisions?

ECS has four parts that matter here.

| Part | What it does |
|:---|:---|
| Amazon ECS | The management part that AWS runs. It receives every request you send, and remembers what you asked for. |
| ECS scheduler | Chooses where each new task runs. |
| ECS service | Keeps checking that the number of running tasks matches the desired count. |
| ECS agent | Runs on each container instance. It starts and stops containers when ECS tells it to. |

### When does the ECS scheduler act?

The ECS scheduler acts only when a **new task** needs a place to run. It does not act when a customer visits your website. The ALB handles that.

| Situation | Does the ECS scheduler choose a place? |
|:---|:---|
| You push an image to Amazon ECR. | No. Pushing starts no tasks. |
| You register a task definition. | No. A recipe starts no tasks. |
| You create an ECS service asking for three tasks. | Yes, for each new task. |
| A customer visits your website. | No. The ALB handles it. |
| You raise the desired count from three to six. | Yes, for the three new tasks. |
| A task stops. | Yes, for its replacement. |
| You release a new version. | Yes, for the new tasks. |

### What about AWS CLI commands?

Ask one question: **does this command start new tasks?** If yes, the ECS scheduler places them.

| AWS CLI command | What it does | Does the ECS scheduler act? |
|:---|:---|:---|
| `aws ecs register-task-definition` | Saves a new revision of a task definition. | No. It only saves the recipe. |
| `aws ecs create-service` | Creates an ECS service with a desired count. | Yes, for each new task. |
| `aws ecs update-service --desired-count 6` | Changes the number of tasks to six. | Yes, for the extra tasks. |
| `aws ecs update-service --task-definition MyWebApi:2` | Moves the service to a new revision. | Yes, for the new tasks. |
| `aws ecs stop-task` | Stops one task. | Yes, if an ECS service starts a replacement. |
| `aws ecs run-task` | Starts a standalone task, with no ECS service watching it. | Yes, for that task. |
| `aws ecs list-tasks`, `aws ecs describe-tasks` | Show your tasks. | No. They only show information. |

**Important:** Once a task is running on a container instance, ECS does not move it.

---

### Stage 1: You build the network

Your tasks need a network to live in. You want customers to reach your application only through a load balancer, and you want your EC2 instances or tasks hidden from the internet. But they still need to call out to Amazon ECS and Amazon ECR.

Think of an office building. The front desk (the load balancer) is in the public lobby. The staff (your tasks) work upstairs, where visitors cannot walk in. Staff can still make outgoing phone calls (the NAT gateway).

#### What happens

1. **You create a VPC** named `ECSDemo` with the address range `10.0.0.0/16`, in one Region such as Oregon (`us-west-2`).
2. **You create four subnets** across two Availability Zones: two public and two private.
3. **You attach an internet gateway** to the VPC. It is the VPC's door to the internet.
4. **You put a NAT gateway in a public subnet.** It lets resources in the private subnets call out, but not be called.
5. **You set the route tables.** Public subnets send internet traffic to the internet gateway. Private subnets send it to the NAT gateway.

AWS CloudFormation can build all of this from one template file, as one *stack*. Deleting the stack removes it all.

#### The layout

| Subnet | Address range | Internet traffic goes to | What runs there |
|:---|:---|:---|:---|
| PublicSubnet1 (AZ 1) | `10.0.0.0/24` | Internet gateway | Load balancer, NAT gateway |
| PublicSubnet2 (AZ 2) | `10.0.1.0/24` | Internet gateway | Load balancer |
| PrivateSubnet1 (AZ 1) | `10.0.2.0/24` | NAT gateway | Container instances or tasks |
| PrivateSubnet2 (AZ 2) | `10.0.3.0/24` | NAT gateway | Container instances or tasks |

#### Important things to remember

- **A route to the internet gateway does not let the internet in by itself.** A resource is reachable only if it also has a public IP address. Its security group must allow the traffic too.
- **Without a NAT gateway or VPC endpoints**, a resource in a private subnet cannot reach Amazon ECS or Amazon ECR. A VPC endpoint is a private link to one AWS service, with no internet path.
- **Warning:** A NAT gateway costs about $0.045 per hour, plus about $0.045 per GB of data, even when nothing uses it. Delete the `ECSDemo` stack when you stop practising.

---

### Stage 2: You create the cluster and choose EC2 or Fargate

Your tasks need computers to run on. A **cluster** is the named place where they run. When you create it, you choose where the computing power comes from.

Think of a car. EC2 is owning one: you choose it, service it, and pay for it even when parked. Fargate is a taxi: you say where to go, and you pay only for the trip.

#### What happens

1. **You create a cluster** named `ECSDemo` in the ECS console, or with `aws ecs create-cluster --cluster-name ECSDemo`.
2. **You tick AWS Fargate, Amazon EC2 instances, or both.**
3. **If you tick EC2**, ECS creates an Auto Scaling group. You choose its instance type (such as `t3.large`) and its minimum and maximum number of instances.
4. **If you tick only Fargate**, nothing else is created. AWS supplies a computer for each task when the task starts.

#### EC2 or Fargate?

| Point | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who looks after the computers | You: updates, sizes, how many | AWS |
| What you pay for | Each EC2 instance, busy or idle | Each task's CPU and memory, while it runs |
| GPUs and logging in to the host | Yes | No |
| Network modes | `bridge`, `awsvpc`, `host`, or `none` | `awsvpc` only |
| Use it when | Load is steady, or you need GPUs or host access | You want no server work, or load goes up and down |

#### Paying less

| Option | How much cheaper | The catch |
|:---|:---|:---|
| Fargate Spot | Up to 70% | AWS can stop your task after a two-minute warning |
| Compute Savings Plan | Up to 50% on Fargate, 66% on EC2 | You promise a fixed spend for 1 or 3 years |

#### Important things to remember

- **A cluster is a name, not hardware.** Creating it starts no EC2 instances by itself, and the cluster itself costs nothing.
- **One cluster can use EC2 and Fargate at the same time**, but one ECS service cannot split its tasks between them.
- **A cluster lives in one Region.** It can span every Availability Zone in that Region.
- **Warning:** With a Savings Plan, you pay the promised amount for the whole term, even if you stop using it.

---

### Stage 3: The EC2 instances join the cluster

This stage happens only with EC2. With Fargate, skip to Stage 4.

The Auto Scaling group starts EC2 instances in the private subnets. Each one must join the cluster before it can run tasks. An EC2 instance that has joined is called a **container instance**.

![Amazon ECS architecture: an image in a registry, and an ECS cluster across two Availability Zones in a VPC, with container instances running the ECS agent and tasks](../images/section2-ecs-architecture.png)

*Source: AWS, Amazon ECS Developer Guide.*

#### What happens

1. **The Auto Scaling group starts an EC2 instance** in a private subnet. It has no public IP address.
2. **The instance starts from the ECS-optimized AMI** (Amazon Machine Image), which already has Docker and the ECS agent installed.
3. **The ECS agent reads the cluster name** from the file `/etc/ecs/ecs.config` (the line `ECS_CLUSTER=ECSDemo`).
4. **The agent calls Amazon ECS.** The private subnet's route table sends the call to the NAT gateway, which sends it out through the internet gateway.
5. **The instance joins `ECSDemo`** and appears in the cluster as a container instance. Later, it pulls images from Amazon ECR the same way.

#### Important things to remember

- **A container instance needs four things to join.** It needs the ECS-optimized AMI, the cluster name in `ecs.config`, the IAM role `ecsInstanceRole`, and a way out to AWS. If any one is missing, the instance starts but never appears in the cluster.
- **If the `ECS_CLUSTER` line is missing**, the agent joins a cluster named `default` instead.
- **An EC2 instance belongs to only one cluster at a time.**
- **Use the Amazon Linux 2023 ECS-optimized AMI.** The Amazon Linux 2 version reached end of life on June 30, 2026.

---

### Stage 4: You write the task definition

A **task definition** tells ECS what to run. It is the recipe:

- Which image to run.
- How much CPU and memory to give it.
- Which port the application listens on.
- Which network mode to use.

#### What the task definition looks like

You write this JSON file, and the AWS CLI sends it to ECS.

```jsonc
// File: C:\ecs-demo\mywebapi-taskdef.json
{
  "family": "MyWebApi",                        // the name; ECS adds a revision number: MyWebApi:1
  "requiresCompatibilities": ["FARGATE"],      // where tasks may run: FARGATE, EC2, or both
  "networkMode": "awsvpc",                     // each task gets its own ENI and IP address
  "cpu": "256",                                // 0.25 vCPU for the whole task (1 vCPU = 1024 units)
  "memory": "512",                             // 512 MiB for the whole task
  "executionRoleArn": "arn:aws:iam::123456789012:role/ecsTaskExecutionRole",  // lets ECS pull from ECR and send logs
  "containerDefinitions": [
    {
      "name": "my-web-api",
      "image": "123456789012.dkr.ecr.us-west-2.amazonaws.com/my-web-api:1.0",  // the image from Section 1
      "essential": true,                       // if this container stops, the whole task stops
      "portMappings": [
        { "containerPort": 8080, "protocol": "tcp" }   // the port the application listens on
      ]
    }
  ]
}
```

The comments are for reading only. Real JSON does not allow comments, so remove them before you save the file.

```powershell
# Save the recipe in ECS in Oregon. ECS replies with the new revision, MyWebApi:1.
aws ecs register-task-definition --region us-west-2 --cli-input-json file://C:/ecs-demo/mywebapi-taskdef.json
```

#### Important things to remember

- **A task definition runs nothing.** It is only saved. Tasks start in Stage 5.
- **You never edit a revision.** Each save makes a new numbered revision, such as `MyWebApi:2`. Running tasks stay on their old revision until they are replaced.
- **The network mode is chosen here**, in the task definition, not on the cluster.
- **Fargate accepts only fixed CPU and memory pairs.** The smallest is 0.25 vCPU with 512 MiB. 256 MiB works on EC2 but not on Fargate.
- **A task can hold more than one container**, such as your application plus a sidecar container that ships its logs. A sidecar container is a helper that runs beside the main container in the same task.

---

### Stage 5: You create a service and ECS starts the tasks

You want three copies of `MyWebApi` running all the time. An **ECS service** does that. You give it the task definition and a desired count of 3, and it keeps that true.

Think of a shift supervisor who must always have three people at the tills. The supervisor does not serve customers, but makes sure three tills are always open.

#### Create the service

```powershell
# --cluster              the cluster to run in
# --service-name         the ECS service's name
# --task-definition      the recipe and revision to run
# --desired-count        how many tasks to keep running
# --launch-type          run the tasks on Fargate
# --network-configuration  the private subnets and security group for each task's ENI; no public IP
# --load-balancers       the ALB target group, and which container and port receive the traffic
aws ecs create-service --region us-west-2 `
  --cluster ECSDemo `
  --service-name my-web-api `
  --task-definition MyWebApi:1 `
  --desired-count 3 `
  --launch-type FARGATE `
  --network-configuration "awsvpcConfiguration={subnets=[subnet-0aaa1111,subnet-0bbb2222],securityGroups=[sg-0ccc3333],assignPublicIp=DISABLED}" `
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-west-2:123456789012:targetgroup/my-web-api/0123456789abcdef,containerName=my-web-api,containerPort=8080"
```

#### What happens

1. **ECS saves the service** and its desired count of 3.
2. **The ECS service sees zero tasks but wants three**, so it asks for three new tasks.
3. **The ECS scheduler chooses where each task runs.** On EC2, it picks a container instance with enough free CPU, memory and ports. On Fargate, AWS supplies a computer for each task. ECS spreads the tasks across both Availability Zones.
4. **Each task gets its network.** In `awsvpc` mode, ECS creates an ENI with a private IP address in one of the private subnets.
5. **The image is pulled and the container starts.** On EC2, the ECS agent pulls the image. On Fargate, the task pulls it through its own ENI.
6. **The task moves through its states**: `PROVISIONING`, then `PENDING`, then `RUNNING`.

#### How traffic finds each task: the network mode

The network mode in the task definition decides how traffic finds each container. It is the difference between sharing one address and having your own.

Think of a block of flats. In `bridge` mode, the building has one street address, and the flat number (the port) gets the letter to the right flat. In `awsvpc` mode, every flat has its own street address.

| Mode | How it works | Use it when |
|:---|:---|:---|
| `bridge`, fixed host port | All containers share the EC2 instance's IP address. Port 80 on the instance goes to one container, so only one copy fits per instance. | A quick test, one copy per instance |
| `bridge`, dynamic host port | Docker picks a free host port for each copy, such as 47760 and 47932. Many copies fit on one instance. | Many small tasks per EC2 instance, behind a load balancer |
| `awsvpc` | Each task gets its own ENI and IP address, so every task can use the same port. Each task can have its own security group. | Tasks need their own security group, or run on Fargate |

![One EC2 instance. The host has its own ENI, and each task has its own ENI and IP address, all on port 80](../images/14-awsvpc-task-enis.png)

In the picture, the EC2 instance keeps its own ENI, and each task gets an ENI of its own. All the tasks listen on port 80 without clashing, because each has its own IP address. `MyWebApi` works the same way on port 8080.

#### Important things to remember

- **Fargate supports only `awsvpc` mode.**
- **On EC2, `awsvpc` mode is limited by ENIs.** Each instance type allows a fixed number of ENIs, and the instance uses one itself. A `t3.medium` allows 3, so it runs only 2 `awsvpc` tasks.
- **If no container instance has room, the task waits** in `PROVISIONING`. Stage 8 explains how more instances are added.
- **A standalone task is not watched.** A task started with `aws ecs run-task`, or **Run new task** in the console, has no ECS service. Nothing replaces it when it stops. Use one only for one-off jobs.

---

### Stage 6: Customers reach your application

Your tasks are running in private subnets, so customers cannot reach them directly. Each task's IP address also changes when the task is replaced. An **Application Load Balancer (ALB)** solves both problems. It sits in the public subnets and has one fixed web address.

#### What happens

1. **When a task starts, the ECS service registers it** in the ALB's target group: its IP address and port 8080.
2. **The ALB health-checks each task.** It sends a test request regularly, and only healthy tasks get traffic.
3. **A customer opens the ALB's web address**, such as `my-web-api-1234567890.us-west-2.elb.amazonaws.com`.
4. **The ALB picks one healthy task** and passes the request to it. By default it takes the tasks in turn.
5. **The task's container answers**, and the reply goes back to the customer through the ALB.

Customers never need to know which task, or which Availability Zone, answered.

#### Important things to remember

- **ECS does not handle customer requests.** Once tasks run, the ALB sends requests straight to them.
- **The target group's target type must match the network mode.** Use `ip` for `awsvpc` mode, and `instance` for `bridge` mode.
- **The tasks' security group must allow the ALB.** Allow port 8080 from the ALB's security group, or every target shows as unhealthy.
- **Set a health check grace period** on the ECS service, such as 30 seconds. It gives a new task time to start before failed health checks count against it.
- **Warning:** An ALB costs about $0.0225 per hour, plus a charge for the traffic it handles, even when nobody visits. Delete it after practice.

---

### Stage 7: Something goes wrong and ECS replaces a task

One task crashes because of a bug. You asked for three tasks, but only two are running.

#### What happens

1. **The ECS service notices** that it has two tasks instead of three.
2. **The ALB stops sending requests** to the failed task, and the ECS service removes it from the target group.
3. **The ECS service asks for a new task.** The ECS scheduler picks a place for it.
4. **The new task starts** and is added to the target group.
5. **You are back to three tasks.** The ALB sends traffic to the new task once it passes its health check.

You did nothing. ECS keeps working to match what you asked for (this is called *desired state*).

#### Who fixes what

| What fails | Who fixes it |
|:---|:---|
| A task crashes | The ECS service starts a new task. |
| An EC2 instance fails | The ECS service starts the lost tasks on other instances. The Auto Scaling group replaces the instance. |
| Fargate's computer fails | The task stops, and the ECS service starts a new one. You never see a host. |

#### Important things to remember

- **Stopping a task does not stop your application.** If you run `aws ecs stop-task`, the ECS service starts a replacement. To stop the application, set the desired count to 0 or delete the ECS service.
- **Only an ECS service replaces tasks.** A standalone task stays stopped.

---

### Stage 8: More customers arrive and ECS adds capacity

Traffic grows, and three tasks are not enough. You want six.

#### What happens

1. **You raise the desired count**, by hand or automatically:

   ```powershell
   # Change the number of tasks the ECS service keeps running from 3 to 6
   aws ecs update-service --region us-west-2 --cluster ECSDemo --service my-web-api --desired-count 6
   ```

2. **The ECS service sees three tasks but wants six**, so it asks for three more.
3. **With Fargate, AWS simply runs them.** Each new task gets its own computer. There is nothing else to do.
4. **With EC2, the new tasks need room.** If the container instances are full, the extra tasks wait in `PROVISIONING`.
5. **Managed scaling raises the Auto Scaling group's desired number.** The group starts new EC2 instances, and their ECS agents join the cluster.
6. **ECS places the waiting tasks** on the new instances. This takes a few minutes.
7. **Customers reach the new tasks**, because the ECS service adds each one to the target group.

#### Two kinds of scaling

| Feature | What it adds | When it acts |
|:---|:---|:---|
| Service Auto Scaling | More tasks | When usage, such as average CPU, goes above a target you set |
| Managed scaling (EC2 only) | More EC2 instances | When tasks are waiting for room |

#### The Auto Scaling group's three numbers

| Number | What it means |
|:---|:---|
| Desired | How many EC2 instances run right now |
| Minimum | The group never goes below this |
| Maximum | The group never goes above this |

#### Important things to remember

- **Managed scaling changes only the desired number.** It never changes the minimum or maximum. To let a quiet cluster go down to zero instances, set the minimum to 0 yourself.
- **A minimum of 0 saves money when idle**, but the first new task waits minutes for an EC2 instance to start.
- **Tasks started with launch type `EC2` never trigger new instances.** Use a capacity provider strategy when ECS should add EC2 instances.
- **Changing the launch template affects only new instances.** Running instances keep their old settings until they are replaced.
- **Warning:** Idle EC2 instances cost money all day. Two `t3.large` instances cost about $4 per day in `us-west-2`.

---

### Stage 9: You release a new version

You are running version 1.0 and want to release 1.1 without stopping your application. By default, the ECS service does a **rolling update**: it replaces old tasks with new ones a few at a time.

#### What happens

1. **You push `my-web-api:1.1`** to Amazon ECR.
2. **You register a new revision**, `MyWebApi:2`, that names the new image.
3. **You point the ECS service at it:**

   ```powershell
   # Move the ECS service to revision 2; it replaces the tasks a few at a time
   aws ecs update-service --region us-west-2 --cluster ECSDemo --service my-web-api --task-definition MyWebApi:2
   ```

4. **The ECS service starts new tasks** from revision 2, and adds them to the target group once they are healthy.
5. **It stops old tasks**, and the ALB finishes their open requests before removing them.
6. **This repeats** until every task runs version 1.1.

If version 1.1 has a problem, run the same command with `--task-definition MyWebApi:1` to go back.

**Important:** A rolling update helps avoid downtime, but does not guarantee it. Health checks and spare capacity both matter. Other ways to switch, such as blue/green, are in the [Section 1 summary](../01-introduction/README.md#stage-6-you-release-a-new-version-safely).

---

## The six learning goals — explained in your own words

**Goal 1: What does Amazon ECS do, and what are its main pieces?**

"Amazon ECS runs my containers. I write a task definition, which is the recipe, and ECS runs tasks from it in a cluster. An ECS service keeps the number of tasks I ask for running, and replaces any that stop. On EC2, the ECS agent on each container instance starts the containers."

**Goal 2: When do I use EC2, and when Fargate?**

"With EC2, I run and look after the EC2 instances my tasks run on. With Fargate, AWS runs the computers, and I pay per task. I choose EC2 for steady load or GPUs, and Fargate when I want no server work. Fargate Spot is much cheaper, for tasks that can be stopped."

**Goal 3: How does the network keep my EC2 instances hidden but connected?**

"My EC2 instances and tasks sit in private subnets, so the internet cannot reach them. A NAT gateway in a public subnet lets them call out to Amazon ECS and Amazon ECR. Customers reach the application only through the load balancer in the public subnets."

**Goal 4: How does traffic reach a container?**

"In bridge mode, containers share the EC2 instance's IP address, so ports tell them apart. A fixed port fits one copy per instance, and dynamic ports fit many. In awsvpc mode, each task gets its own ENI and IP address, and its own security group. Fargate always uses awsvpc."

**Goal 5: How does an ECS service keep my application running?**

"An ECS service keeps my desired count of tasks running and replaces any that stop. It adds every task to the load balancer's target group, and the load balancer sends each request to a healthy task. I use a standalone task only for one-off jobs."

**Goal 6: How does the cluster get more EC2 instances?**

"With EC2, an Auto Scaling group runs my instances. With managed scaling, ECS raises or lowers the group's desired number when tasks need more or less room. Setting the minimum to 0 lets a quiet cluster cost nothing for instances, but new tasks then wait for instances to start. With Fargate, none of this applies."

---

## Common misunderstandings

| Wrong idea | What really happens |
|:---|:---|
| "Registering a task definition starts my application." | A task definition is only the recipe. Tasks start when you create an ECS service or run a task. |
| "A standalone task restarts if it stops." | Only an ECS service replaces stopped tasks. |
| "Creating a cluster starts EC2 instances." | A cluster is only a name. EC2 instances come from an Auto Scaling group. |
| "With ECS, I never look after servers." | Only with Fargate. With EC2, you patch and size the instances. |
| "Fargate is always cheaper than EC2." | EC2 is often cheaper for steady load. Fargate wins for spiky load and saves server work. |
| "ECS handles customer traffic." | The ALB sends customer traffic straight to the tasks. |
| "A route to the internet gateway lets the internet in." | A route only sends traffic out. Coming in also needs a public IP and security group rules. |
| "My EC2 instance is in a private subnet, so it can't reach ECS." | It can, through a NAT gateway or VPC endpoints. Without either, it never joins the cluster. |
| "Two tasks on one EC2 instance can both use host port 80." | Only one can. Use dynamic host ports or `awsvpc` mode. |

---

## Lessons in this section

| Lesson | Topic | What it covers |
|:---:|:---|:---|
| 6 | [Intro to ECS](06-intro-to-ecs.md) | What ECS does, and its pieces on EC2. |
| 7 | [Intro to Fargate](07-intro-to-fargate.md) | ECS versus EKS, EC2 versus Fargate, Fargate Spot, and saving money. |
| 8 | [EC2 Container Hosts](08-ec2-container-hosts.md) | Amazon ECR, container instances, and the ECS agent. |
| 9 | [Configure VPC and Networking](09-configure-vpc-and-networking.md) | The `ECSDemo` VPC built with CloudFormation. |
| 9a | [How traffic moves in a VPC](09a-vpc-traffic-flows.md) | Route tables, gateways, security groups, and network ACLs. |
| 10 | [Create an ECS Cluster](10-create-an-ecs-cluster.md) | Every setting on the Create cluster page and what it builds. |
| 11 | [Launch Web Server as a Task](11-launch-web-server-as-a-task.md) | Task definitions, memory limits, running a task, and desired state. |
| 12 | [Modify an ECS Cluster](12-modify-an-ecs-cluster.md) | Scaling to zero, launch template versions, and capacity providers. |
| 13 | [ECS Bridge Networks](13-ecs-bridge-networks.md) | Static and dynamic port mapping, and how the load balancer finds tasks. |
| 14 | [ECS AWSVPC Networks](14-ecs-awsvpc-networks.md) | One ENI per task, its limits, and how tasks reach the internet. |
| 15 | [ECS Tasks and Services](15-ecs-tasks-and-services.md) | Task size, sidecars, task roles, services, and tags for cost reports. |
| 16 | [Demo: Fargate](16-fargate-demo.md) | Four nginx tasks on Fargate behind an ALB, and who fixes each failure. |

---

| Previous | Course | Lessons |
|:---|:---:|---:|
| [← Section 1 summary](../01-introduction/README.md) | [Course index](../README.md) | [First lesson: Intro to ECS →](06-intro-to-ecs.md) |
