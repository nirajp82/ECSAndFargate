# Lesson 7 — Intro to Fargate

**Course:** [ECS and Fargate](https://www.udemy.com/course/ecsandfargate/) &nbsp;·&nbsp; **Section 2:** ECS &nbsp;·&nbsp; **Completed:** November 27, 2026

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 6: Intro to ECS](06-intro-to-ecs.md) | [Course index](../README.md) | [Lesson 8: EC2 Container Hosts →](08-ec2-container-hosts.md) |

---

**On this page**

| Section | What it covers |
|:---|:---|
| [Revision summary](#revision-summary) | The whole lesson on one screen |
| [Words to know](#words-to-know) | Every term, in plain words |
| [1. What Fargate takes off your plate](#1-what-fargate-takes-off-your-plate) | ECS versus EKS and where Fargate fits, what Fargate removes, a shopping cart task, and sizing a task |
| [2. Fargate or EC2: which costs less](#2-fargate-or-ec2-which-costs-less) | Steady versus spiky workloads, and how Fargate bills |
| [3. Savings Plans](#3-savings-plans) | Paying less in return for a 1- or 3-year commitment |
| [4. Fargate Spot](#4-fargate-spot) | Big discount, but a two-minute warning before a stop |
| [5. Mixing capacity providers](#5-mixing-capacity-providers) | Default provider, base, weight, and what cannot mix |
| [Common mix-ups](#common-mix-ups) | Wrong ideas beginners often have |
| [Test yourself](#test-yourself) | Four quiz questions |
| [Practical notes](#practical-notes) | Limits, cost traps, and pitfalls |
| [My notes / practice](#my-notes--practice) | Hands-on tasks |
| [FAQ](#faq) | Questions and answers |

---

### Revision summary

```mermaid
flowchart LR
    subgraph ORCH["Orchestrator: decides what runs and how many copies"]
        direction TB
        ECS["Amazon ECS<br/>AWS's own orchestrator"]
        EKS["Amazon EKS<br/>Kubernetes, run by AWS"]
    end
    subgraph COMPUTE["Computers: where the containers run"]
        direction TB
        EC2["EC2 servers<br/>you look after them"]
        FG["AWS Fargate<br/>AWS looks after them"]
    end
    ORCH -->|"either orchestrator can use<br/>either kind of computer"| COMPUTE
    classDef grey fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef blue fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class ECS,EKS,EC2 grey
    class FG blue
```

**Why it matters:** With ECS on EC2, your team must choose, update, and add servers. With Fargate, AWS does all of that. You only say how much computing power each copy of your app needs.

#### ECS versus EKS, and where Fargate fits

ECS and EKS are both *orchestrators*. An orchestrator is a manager for containers: it starts them, keeps the right number running, and replaces any that crash.

| | Amazon ECS | Amazon EKS |
|:---|:---|:---|
| What it is | AWS's own orchestrator | Kubernetes, a popular free orchestrator, set up and run by AWS |
| Tools you use | AWS console and AWS CLI | Kubernetes tools such as `kubectl`, which also work outside AWS |
| Extra charge | None. You pay only for the computers. | A fee per cluster per hour, plus the computers |
| Use it when | You run only on AWS and want the simplest setup | Your team already uses Kubernetes, or must run the same setup on other clouds |

**Where Fargate fits:** an orchestrator still needs computers to run the containers on. Both ECS and EKS offer the same two choices: EC2 servers that you look after, or Fargate, where AWS looks after the computers for you. Fargate never replaces ECS or EKS. You use it with one of them, for example "ECS on Fargate".

#### What Fargate is

With Fargate you never see, set up, or update a server. You tell AWS how much CPU and memory each *task* needs. A task is one running copy of your app: one container, or a few containers that run together. AWS finds a computer for the task and starts it. Each task runs alone and never shares a computer's operating system with another task.

Only the server layer goes away. ECS still does the orchestration on Fargate: it keeps the right number of tasks running, decides where each one starts, and replaces any that fail. You set each task's CPU, memory, and network in the task definition, instead of on your own EC2 servers.

#### Sizing a Fargate task

| Setting | What it means |
|:---|:---|
| CPU and memory | You choose from a fixed menu of sizes. The smallest is a quarter of one CPU (0.25 vCPU) with 512 MiB of memory. A common large size is 4 vCPU with 30 GB. Bigger sizes work only for Linux. Windows tasks need at least 1 vCPU. |
| Network | Each task gets its own private IP address in your VPC (your private network on AWS), like a small computer of its own. Fargate always works this way. The setting is called the `awsvpc` network mode. |
| Disk space | Each task gets 20 GiB of scratch disk, which is wiped when the task stops. You can raise it to 200 GiB and pay for the extra. |

#### EC2 versus Fargate

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who looks after the servers | You | AWS. You never see the servers. |
| Updating the operating system | You, by updating the server's starting image (the *AMI*, Amazon Machine Image) | AWS |
| What you choose the size of | The server type and the number of servers | The CPU and memory of each task |
| Adding servers when busy | You set up an Auto Scaling group, an AWS feature that adds and removes servers | Not needed. AWS finds room for each task. |
| What you pay for | Each server, per second, whether it is busy or idle | Each task's CPU and memory, per second, from the moment AWS starts downloading its image. The minimum is 1 minute (5 minutes for Windows). |
| Graphics cards (GPUs), logging in to the server, or full control of the server | Yes | No |
| Use it when | The load stays about the same all day and keeps the servers busy, or you need GPUs or server access. | You do not want server work, or the load goes up and down. |

#### Ways to pay less

| Option | How much cheaper | The catch | Use it when |
|:---|:---|:---|:---|
| Compute Savings Plan | Up to 50% on Fargate, up to 66% on EC2 | You promise to spend a fixed amount every hour for 1 or 3 years. | The app will run for years. |
| Fargate Spot | Up to 70% on Fargate | AWS can stop your task after a two-minute warning. | The task can stop and start again safely, such as a nightly report job. |

A Compute Savings Plan also covers AWS Lambda, in every region. A 3-year term saves more than 1 year, and paying more up front saves more. A different plan, the EC2 Instance Savings Plan, gives up to 72% off. It covers only one family of EC2 servers in one region, and never covers Fargate.

**Warning:** With a Savings Plan, you pay the promised hourly amount for the whole term, even if you stop running containers.

#### What happens when AWS takes a Spot task back

1. AWS needs the computer back. ECS sends your container a "please shut down" signal called `SIGTERM`, the same signal `docker stop` sends. ECS also posts a message to Amazon EventBridge, an AWS service that passes events on to your code.
2. Your app has up to two minutes to finish its current work and save its progress.
3. If the app is still running when time is up, ECS force-stops it with a signal called `SIGKILL`. The container's `stopTimeout` setting sets how long ECS waits: 30 seconds by default and 120 seconds at most. Set it to 120 to use the full two minutes.
4. The stopped task shows the reason `SpotInterruption`. If an ECS service owns the task, the service starts a new copy on Fargate Spot again. If no Spot capacity is free, the service keeps retrying. ECS never moves the task to regular `FARGATE` to fill the gap.

The trade-off: you accept that Spot tasks will sometimes be stopped, so you build each task to survive it.

| Design rule | What it means | Example |
|:---|:---|:---|
| Save progress as you go (*checkpoints*) | Write down how far the job got, so a new task can carry on from there. | A report job records "finished customers 1 to 5,000" after each batch. |
| Make work safe to repeat (*idempotent*) | Doing the same step twice gives the same result as doing it once. | Writing "report for 27 November" overwrites the same file, so a rerun does not create a duplicate. |
| Keep no data only in memory | Store anything important outside the task. | A shopping cart lives in a database, not in the container. |

Fargate Spot runs Linux tasks only, not Windows.

#### Splitting tasks between Fargate and Fargate Spot

Every Fargate cluster has two built-in sources of computing power (*capacity providers*):

| Capacity provider | Price | Risk |
|:---|:---|:---|
| `FARGATE` | Full price | AWS never stops your task to take the capacity back. |
| `FARGATE_SPOT` | Up to 70% cheaper | AWS can stop your task after a two-minute warning. |

A *capacity provider strategy* is the setting ECS uses to spread a service's tasks across one or more capacity providers. It uses two numbers:

| Number | What it means | Example |
|:---|:---|:---|
| `base` | A fixed number of tasks that always go to one provider first. Only one provider can have a base. | `base` 2 on `FARGATE`: the first 2 tasks always run at full price, so they are never interrupted. |
| `weight` | How the tasks after the base are shared out, as a ratio. A provider with weight 0 gets none. | Weight 1 on each provider: the remaining tasks split half and half. |

Worked example: an ECS service keeps 10 tasks running, which means 10 running copies of the app. Each task here holds one container, so that is 10 containers. The strategy sets `base` 2 on `FARGATE` and weight 1 on each provider. The first 2 tasks go to `FARGATE`. The other 8 split 4 and 4. In total, 6 tasks run on `FARGATE` and 4 run on `FARGATE_SPOT`. If AWS takes all the Spot capacity back, 6 tasks keep running.

One strategy can use Fargate providers or EC2 providers, never both. So one service runs on Fargate or on EC2, not on a mix.

**Warning:** `aws ecs put-cluster-capacity-providers` replaces a cluster's whole list of providers. Any provider you leave out of the command is removed.

#### When to use each option

| Choice | Use it when | Example |
|:---|:---|:---|
| ECS on EC2 | Load is steady and fills the instances, or you need GPUs or host access. | A service that runs 20 copies all day. |
| ECS on Fargate | You want no server work, or load goes up and down. | A web API that runs 3 copies, 9 at lunch, and 2 at night. |
| Fargate Spot | The task can stop and restart without harm. | A nightly report job that saves its progress. |
| Mix `FARGATE` and `FARGATE_SPOT` | A service must stay up, but you want Spot savings on the extra copies. | `base` 2 on `FARGATE` and weight 1 on each: 10 tasks become 6 on `FARGATE` and 4 on Spot. |
| Compute Savings Plan | You will run EC2, Fargate, or Lambda steadily for 1 or 3 years. | A production platform that will run for years. |

#### Key takeaways

- **A manager asks whether Fargate is always cheaper than EC2:** No. Fargate costs more for steady load that keeps EC2 instances busy. It wins for spiky load and saves the team server work.
- **A batch job runs nightly and can be retried:** Run it on Fargate Spot for up to 70% off, and make it handle `SIGTERM`.
- **A web service must survive Spot interruptions:** Set a `base` on `FARGATE` equal to the minimum number of copies the service needs. Then give both providers a weight, so the extra copies are shared with the cheaper `FARGATE_SPOT`.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| AWS Fargate | A service where AWS runs your containers on its own servers, so you never manage servers. |
| Provision | To set up a resource so it is ready to use, such as launching and configuring an EC2 instance. On Fargate, AWS provisions the servers for you. |
| Serverless | You use computing power without seeing or managing the servers behind it. AWS Lambda works the same way. |
| Task | ECS's word for one or more containers that run together. A later lesson covers tasks in detail. |
| Task definition | The recipe for a task: which containers it runs, and how much CPU and memory it gets. |
| ECS service | The ECS setting that keeps a chosen number of tasks running and replaces any that stop. |
| Load balancer | An AWS service that shares incoming requests between the running tasks. |
| Sidecar | A small helper container that runs beside the main container in the same task, such as one that ships logs. |
| vCPU | A virtual CPU: one share of a processor. 1 vCPU equals 1024 *CPU units* in ECS. |
| Capacity provider | The ECS setting that says where a task's computing power comes from: EC2, Fargate, or Fargate Spot. |
| Capacity provider strategy | A rule that splits tasks between capacity providers, using base and weight. |
| Base | The minimum number of tasks placed on one capacity provider before any others get tasks. |
| Weight | The share of the remaining tasks that each capacity provider gets. |
| Fargate Spot | Spare Fargate capacity at a big discount. AWS can take it back with a two-minute warning. |
| `SIGTERM` | The signal that asks a program to shut down cleanly. `docker stop` sends the same signal. |
| Savings Plan | A deal where you commit to spend a fixed amount per hour for 1 or 3 years in return for lower prices. |
| Compute Savings Plan | The type of Savings Plan that covers EC2, Fargate, and Lambda. |
| `awsvpc` network mode | The networking setting Fargate requires. Each task gets its own network interface and private IP address. |
| Orchestrator | A service that decides which containers run, where, and how many copies, and restarts them if they fail. ECS and EKS are orchestrators. |
| Kubernetes | A popular open-source orchestrator that runs on any cloud or in your own data centre. |
| Amazon EKS | Amazon Elastic Kubernetes Service, AWS's service for running Kubernetes. It can run its containers on EC2 or on Fargate. |
| Pod | Kubernetes's word for one or more containers that run together, like an ECS task. |
| Fargate profile | An EKS rule that says which pods run on Fargate. |
| Kernel | The core of the operating system that talks to the hardware. See [the OS kernel in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_02_OSKernal.md). |
| Amazon EventBridge | An AWS service that delivers events, such as "this task is about to stop", to other services or your code. |
| Checkpoint | A saved note of how far a job got, so a new task can carry on from there instead of starting again. |
| Idempotent | Safe to repeat: doing the same step twice gives the same result as doing it once. |
| `SIGKILL` | The signal that stops a program at once, with no chance to clean up. |
| `stopTimeout` | A container setting: how many seconds ECS waits after `SIGTERM` before it sends `SIGKILL`. |
| ARM (Graviton) | A processor type that AWS offers alongside x86. Fargate ARM tasks cost less, but the image must be built for ARM. |
| ECS Managed Instances | An ECS option where AWS manages the EC2 instances for you, while you still get EC2 features such as GPUs. |

---

### 1. What Fargate takes off your plate

#### The running example

This lesson follows one made-up project from start to finish. Every example below uses it.

| Part | What it is, in plain words |
|:---|:---|
| The app | MyWebApi, the small .NET web API from your Docker practice. A web API is a program that answers requests from websites and phone apps. |
| The image | You already packed MyWebApi into a Docker image named `my-web-api` ([building an image in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/04_DockerImage/04_03_Docker_CreateImage.md)). |
| Where the image is stored | In Amazon ECR, AWS's online store for Docker images, like Docker Hub but private to your AWS account. |
| Where it all runs | In the AWS region `us-east-1`, which is AWS's group of data centres in North Virginia, USA. |
| Copies of the app | You run several copies of MyWebApi at once, so one busy or broken copy does not stop users. You run 3 copies during a normal day. |
| Busy and quiet times | At lunchtime, three times as many users arrive, so you run 9 copies. At night few users come, so 2 copies are enough. |
| A second program | A report job that runs once each night, builds the day's reports, and then stops. A program that runs, finishes, and stops like this is called a *batch job*. |

The number of copies changes during the day. That matters for cost, which section 2 compares.

#### ECS versus EKS, and where Fargate fits

Running containers on AWS takes two separate decisions. First, which service manages the containers (the *orchestrator*)? Second, which computers do the containers run on? Think of a taxi company. The dispatcher decides which trips go out and how many cars are needed. The cars do the driving. ECS and EKS are two different dispatchers. EC2 and Fargate are two kinds of car.

The first decision is ECS or EKS:

| | Amazon ECS | Amazon EKS |
|:---|:---|:---|
| What it is | AWS's own service for running containers | Amazon Elastic Kubernetes Service: AWS runs the managing part of Kubernetes for you |
| Your unit of work | A *task*, described in a task definition | A *pod*, described in a Kubernetes YAML file |
| Tools you use | AWS console, AWS CLI, CloudFormation | `kubectl`, Helm, and other Kubernetes tools, which also work outside AWS |
| Extra charge | None for ECS itself. You pay only for the computers. | A fee per cluster per hour, plus the computers |
| Use it when | You run only on AWS and want the simplest setup | Your team already knows Kubernetes, or must run the same setup on several clouds |

The second decision is where the containers run, and Fargate is one answer. Both ECS and EKS can run containers on EC2 servers that you look after, or on Fargate, where AWS looks after the computers. You turn Fargate on differently in each:

- **In ECS:** set the capacity provider (or launch type) to `FARGATE`.
- **In EKS:** create a *Fargate profile*, a rule that says which pods run on Fargate.

Either way, Fargate bills per second for the CPU and memory each task or pod reserves. Fargate never replaces ECS or EKS: it has no way to decide what to run on its own.

In the running example, MyWebApi needs no Kubernetes, so the notes use ECS on Fargate. See the [Amazon EKS pricing page](https://aws.amazon.com/eks/pricing/) for the current per-cluster fee.

#### What you stop doing, and what you still do

Compare the two launch types to places to stay. EC2 is renting an apartment: you pay rent whether you are there or not, and you fix the boiler. Fargate is a hotel room: you pay per night for the room size you need, and the hotel fixes the boiler.

| Job | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Keep the right number of tasks running, place them, and replace failed ones | ECS | ECS |
| Install and run Docker and the ECS agent on each server | You (the ECS-optimized AMI does most of it) | AWS |
| Pick an instance type | You | Not needed |
| Patch the operating system and update the AMI | You | AWS |
| Scale the number of servers | You, or ECS managed scaling | Not needed |
| Leave spare room for new copies | You | Not needed |
| Set CPU and memory for each task | Optional | You, required, in the task definition |
| Set network settings for each task | You choose a network mode | Always `awsvpc`: you choose the subnet and security group for each task |
| Keep the image small so tasks start fast | You | You |
| Write the app to start, stop, and log correctly | You | You |

The last two rows matter more on Fargate. Every new task starts on a fresh computer, so AWS must download your image from ECR each time. Billing starts when that download starts. A large image takes longer to download, so the task starts slower and costs more.

#### What a task looks like in a real app

Take an online shop that runs on ECS on Fargate. Its shopping cart is one ECS service. Think of the shop's checkout tills:

| Real shop | ECS | For the shopping cart |
|:---|:---|:---|
| The rule for staffing one till: one cashier and one bagger | *Task definition*: the recipe for one copy of the app | Two containers: `cart-api` (your code that adds, removes, and lists items) and `log-router` (a small helper that sends the logs to CloudWatch) |
| One open till, with its cashier and bagger | *Task*: one running copy of the recipe | One `cart-api` container and one `log-router` container. They start together, stop together, run on the same computer, and share one private IP address. |
| The manager who keeps enough tills open | *ECS service*: keeps a chosen number of tasks running | "Keep 3 cart tasks running, and replace any that stop" |

The two containers in one cart task run **different images**. Each container in a task definition names its own image:

| Container | Image it runs | Who builds the image | Its job |
|:---|:---|:---|:---|
| `cart-api` | `123456789012.dkr.ecr.us-east-1.amazonaws.com/cart-api:1.0`, stored in your own ECR | Your team, from your Dockerfile | Your cart code: add, remove, and list items |
| `log-router` | `public.ecr.aws/aws-observability/aws-for-fluent-bit:stable`, AWS's ready-made log image | AWS | Collects `cart-api`'s logs and sends them to CloudWatch |

A small helper container like `log-router`, which runs beside the main container, is called a *sidecar*. Every cart task holds the same pair, so all 3 tasks run the same two images. To run more copies of `cart-api`, you raise the number of tasks. You never put two `cart-api` containers in one task.

The number of tasks changes with the number of shoppers. Each task holds 2 containers, so the container count is always double:

| When | Cart tasks running | Containers running |
|:---|:---|:---|
| Normal day | 3 | 6 |
| Black Friday | 12 | 24 |
| 3 a.m. | 2 | 4 |

What happens when a shopper clicks "Add to cart":

```mermaid
sequenceDiagram
    participant U as Shopper's browser
    participant LB as Load balancer
    participant T as One cart task<br/>(cart-api container)
    participant DB as Database
    U->>LB: Add "blue shoes" to my cart
    LB->>T: Send the request to one of the 3 cart tasks
    T->>DB: Save "blue shoes" in this shopper's cart
    T-->>U: Your cart now has 1 item
```

A *load balancer* is an AWS service that shares incoming requests between the running tasks. A later lesson covers it.

The cart task saves the cart in a database, not in its own memory. Any task can stop at any time: a crash, a Fargate Spot interruption, or fewer tasks at night. When one cart task stops, the shopper's next click goes to another task. That task reads the same cart from the database, so nothing is lost. Meanwhile the ECS service starts a new task to replace the stopped one.

**Warning:** If `cart-api` kept carts only in its own memory, every stopped task would empty the carts of the shoppers it served.

#### Sizing a task

On Fargate, you pick a CPU and memory pair for each task from a fixed menu. ECS measures CPU in *CPU units*: 1024 units equal one whole virtual CPU (vCPU). Some common pairs:

| Task CPU (CPU units) | vCPU | Memory choices |
|:---|:---|:---|
| 256 | 0.25 | 512 MiB, 1 GB, or 2 GB |
| 512 | 0.5 | 1 GB to 4 GB |
| 1024 | 1 | 2 GB to 8 GB |
| 2048 | 2 | 4 GB to 16 GB, in 1 GB steps |
| 4096 | 4 | 8 GB to 30 GB, in 1 GB steps |

Larger sizes (8 vCPU and up) exist for Linux tasks only. Windows tasks need at least 1 vCPU. See [Fargate task CPU and memory](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-tasks-services.html) for the full list.

For MyWebApi, half a CPU (0.5 vCPU) and 1 GB of memory is a sensible first guess. Later you check how much it really uses in Amazon CloudWatch, AWS's monitoring service, and change the size.

#### What else is different on Fargate

| Topic | On Fargate |
|:---|:---|
| Network | Each task gets its own network card and private IP address inside your VPC (your private network on AWS). This setting is called the `awsvpc` network mode, and Fargate requires it. |
| Disk | Each task gets 20 GiB of scratch disk, which is wiped when the task stops. You can raise it to 200 GiB and pay for the extra. |
| Isolation | Each task runs in its own sealed-off space with its own operating system core (the *kernel*). Tasks never share a kernel, so one task cannot see another. |
| Not supported | Graphics cards (GPUs), containers with full control of the server (*privileged* containers), logging in to the server with SSH, and your own server images (custom AMIs). |

> **Remember this:** On Fargate you size tasks, not servers.

---

### 2. Fargate or EC2: which costs less

#### How each one bills

- **EC2** bills each instance per second while it runs. An instance that is 20% busy costs the same as one that is 100% busy.
- **Fargate** bills each task per second, from the start of its image pull until it stops. The minimum is 1 minute for Linux and 5 minutes for Windows. The bill depends on the task's vCPU, memory, operating system, CPU type (x86 or ARM), and any storage above 20 GiB.

#### Steady load versus spiky load

```mermaid
flowchart TD
    Q1{"Does the load stay<br/>about the same all day?"}
    Q1 -->|"Yes, for example<br/>always 6 copies"| E["EC2 can be cheaper:<br/>size the instances once<br/>and keep them busy"]
    Q1 -->|"No, for example<br/>3, then 9, then 2 copies"| F["Fargate is usually cheaper:<br/>you pay only for the<br/>copies that are running"]
    E --> Q2{"Is the server work<br/>worth the savings?"}
    Q2 -->|"No"| F2["Pick Fargate anyway"]
    Q2 -->|"Yes"| E2["Pick EC2"]
    classDef ec2 fill:#9a6700,stroke:#d29922,color:#ffffff
    classDef fg fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class E,E2 ec2
    class F,F2 fg
```

With MyWebApi on EC2, you must size the instances for the lunchtime peak of 9 copies. At night only 2 copies run, so most of each instance is idle but still billed. With Fargate, the night bill covers only the 2 copies.

Fargate also costs less people-time. Nobody patches servers, plans instance sizes, or tunes Auto Scaling groups. For many teams, that matters more than a small difference in the AWS bill.

> **Remember this:** Steady load can favour EC2. Spiky load favours Fargate. Count the team's time too.

---

### 3. Savings Plans

A Savings Plan is like a phone contract. You promise to spend a fixed amount per hour for 1 or 3 years, and AWS charges you a lower rate for that usage.

| Plan type | Covers | Discount |
|:---|:---|:---|
| Compute Savings Plan | EC2, Fargate, and Lambda, in any region | Up to 66% on EC2. Up to 50% on Fargate. |
| EC2 Instance Savings Plan | One EC2 instance family in one region, never Fargate | Up to 72%, but only for that family and region |

For Fargate, the discount applies to vCPU and memory, not to the Windows license fee.

Your choices decide the exact discount:

| Choice | Options | Bigger discount with |
|:---|:---|:---|
| Term | 1 year or 3 years | 3 years |
| Payment | All Upfront, Partial Upfront (at least half), or No Upfront | All Upfront |

**Warning:** A Savings Plan is a commitment. You pay the agreed hourly amount for the whole term, even if you stop running containers.

Check current rates on the [Compute Savings Plans pricing page](https://aws.amazon.com/savingsplans/compute-pricing/). Rates differ by region, term, and payment option.

---

### 4. Fargate Spot

#### What it is

Fargate Spot runs tasks on spare AWS capacity for up to 70% off the normal Fargate price. The catch: when AWS needs that capacity back, it stops your task after a two-minute warning. It is like a standby airline ticket. It is cheap, but you might be bumped.

#### What happens during an interruption

```mermaid
sequenceDiagram
    participant AWS as AWS Fargate
    participant ECS as Amazon ECS
    participant App as Your container
    participant EB as Amazon EventBridge
    AWS->>ECS: Need this Spot capacity back
    ECS->>EB: Task state change event (two-minute warning)
    ECS->>App: SIGTERM
    App->>App: Finish current work, save progress
    Note over App: Up to 2 minutes
    ECS->>App: SIGKILL if still running after stopTimeout
    ECS-->>ECS: Service retries on Fargate Spot until capacity is free
```

The stopped task shows the stop code `SpotInterruption`. The container's `stopTimeout` setting controls how long ECS waits after `SIGTERM` before it forces the stop with `SIGKILL`. The default is 30 seconds, and the maximum is 120 seconds. Set it to 120 for jobs that need the full two minutes. [How `docker stop` uses SIGTERM in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_08_DockerCommand.md) shows the same signal on one machine.

The replacement task goes back to Fargate Spot. When Spot capacity runs short, ECS keeps retrying and does not swap in regular Fargate ([Fargate Spot termination notices](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-capacity-providers.html)). A service with only one task stays down until Spot capacity returns. That is why a `base` on regular `FARGATE` (section 5) matters for anything that must stay up.

#### Building a task that survives an interruption

Using Spot is a trade-off: a lower bill in return for tasks that sometimes stop. Take the nightly report job. It must survive being stopped halfway, so you build it with three rules:

1. **Save progress as you go (*checkpoints*).** After every 5,000 customers, the job writes "done up to customer 5,000" to a database or an S3 file. A replacement task reads that note and starts at customer 5,001, not at customer 1.
2. **Make every step safe to repeat (*idempotent*).** The job might process customer 5,000 twice: once before the stop and once after. Each step must give the same result if it runs twice, for example by overwriting `reports/2026-11-27.csv` instead of adding rows to it.
3. **Handle `SIGTERM`.** When the signal arrives, the job finishes its current customer, writes its checkpoint, and exits.

#### When to use Fargate Spot

| Workload | Fits Spot? | Why |
|:---|:---|:---|
| Nightly report batch job | Yes | It can restart or continue from saved progress. |
| CI/CD build and test runs | Yes | A stopped build can simply run again. |
| Stateless web API with several copies | Partly | Keep a minimum on regular Fargate, and put extra copies on Spot. |
| Single-copy service that must never stop | No | One interruption takes the service down until capacity returns. |
| Windows containers | No | Fargate Spot runs Linux tasks only. |

> **Remember this:** Spot is cheap capacity that can leave with two minutes' notice. Use it only for work that can stop and restart.

---

### 5. Mixing capacity providers

#### Providers in a cluster

Fargate gives you two ways to pay for the same task. Regular Fargate is full price and never interrupted. Fargate Spot is cheaper but can be stopped. A service can use both at once. Think of a shop that always keeps 2 permanent staff on shift. It fills extra shifts with cheaper temporary staff who may be called away.

A cluster lists the capacity providers it can use. For Fargate, two are built in: `FARGATE` and `FARGATE_SPOT`. A cluster can also list Auto Scaling group providers for EC2 ([Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances)). The cluster's *default capacity provider strategy* decides where a task goes when you do not choose.

#### Base and weight

A strategy uses two numbers per provider:

| Setting | Meaning | Allowed values |
|:---|:---|:---|
| `base` | How many tasks run on this provider first, before weights apply. Only one provider in a strategy can have a base. | 0 to 100,000. Default 0. |
| `weight` | The share of the remaining tasks this provider gets, relative to the others. | 0 to 1,000. A provider with weight 0 gets no tasks. |

Worked example: on a busy day, the MyWebApi ECS service runs 10 tasks. An *ECS service* is the ECS setting that keeps a chosen number of tasks running and replaces any that stop. Each MyWebApi task holds exactly one container, so 10 tasks means 10 MyWebApi containers running at once.

| If each task holds... | 10 tasks means... |
|:---|:---|
| 1 container (MyWebApi on its own) | 10 containers |
| 2 containers (MyWebApi plus a small helper container, such as a log shipper) | 20 containers |

A task is always placed whole, so both containers of one task run on the same provider. The strategy below sets `base` 2 on `FARGATE` and weight 1 on each provider.

```mermaid
flowchart TD
    A["The MyWebApi service<br/>wants 10 tasks running"] --> B["Step 1, base:<br/>the first 2 tasks go to FARGATE"]
    B --> C["Step 2, weight 1 to 1:<br/>the other 8 tasks split evenly"]
    C --> D["FARGATE: 2 + 4 = 6 tasks<br/>full price, never interrupted"]
    C --> E["FARGATE_SPOT: 4 tasks<br/>cheaper, can be stopped"]
    classDef step fill:#3d444d,stroke:#8b949e,color:#ffffff
    classDef result fill:#1f6feb,stroke:#58a6ff,color:#ffffff
    class A,B,C step
    class D,E result
```

The 2 base copies always run on regular Fargate, so a Spot interruption never takes the API down. A higher weight on `FARGATE_SPOT` saves more money but puts more tasks at risk.

#### What cannot mix

A strategy can hold up to 20 providers. But one strategy holds either Fargate providers or Auto Scaling group providers, never both. So one service runs on Fargate (and Fargate Spot) or on EC2, not 50% on each. A single cluster can still run some services on Fargate and other services on EC2.

#### The same setup with the AWS CLI

```powershell
# create-cluster: create a cluster and attach the two built-in Fargate providers (free: no tasks run yet)
# --capacity-providers: the providers this cluster can use (space-separated)
# --default-capacity-provider-strategy: where tasks go when you do not choose
#   FARGATE gets the first 2 tasks (base=2); after that, both providers share tasks 1:1 (weight=1 each)
aws ecs create-cluster --cluster-name demo-fargate --capacity-providers FARGATE FARGATE_SPOT --default-capacity-provider-strategy capacityProvider=FARGATE,base=2,weight=1 capacityProvider=FARGATE_SPOT,weight=1 --region us-east-1
```

To change the providers of an existing cluster, use `aws ecs put-cluster-capacity-providers` with the same two options. It replaces the whole list, so include every provider you want to keep.

> **Remember this:** Base guarantees a minimum on one provider. Weight shares out the rest.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Fargate is a third option instead of ECS or EKS." | Fargate does not decide what runs. It is the compute that ECS or EKS places containers on, so you always use it with one of them. |
| "Fargate is always cheaper because I pay only for what I use." | For steady load that keeps EC2 instances busy, EC2 is often cheaper. Fargate wins for spiky load and saves server work. |
| "Fargate bills for the CPU my app actually burns." | Fargate bills the vCPU and memory you *reserve* for the task, per second, whether the app uses them or not. |
| "A Fargate Spot task stops without warning." | It gets a two-minute warning as a `SIGTERM` signal and an EventBridge event. |
| "One service can run half on EC2 and half on Fargate." | A strategy cannot mix Fargate and EC2 providers. A cluster can hold both, but each service uses one kind. |
| "Weight 1 and weight 1 with a base of 2 means 2 tasks total on Fargate." | The base tasks come first. The weights then split the remaining tasks, so `FARGATE` gets the base plus its share. |

---

### Test yourself

<details>
<summary>1. A service runs a steady 20 copies all day, every day. Which is likely cheaper, EC2 or Fargate, and why?</summary>

EC2 is likely cheaper. The load is steady, so you can size the instances once and keep them busy. Fargate is simpler but usually costs more per unit of CPU and memory.
</details>

<details>
<summary>2. What does a Fargate Spot task receive before AWS stops it, and how long does it have?</summary>

It receives a `SIGTERM` signal, and ECS also sends a task state change event to EventBridge. The task has two minutes. Set `stopTimeout` to 120 seconds to use the full time.
</details>

<details>
<summary>3. A strategy sets FARGATE base 2, weight 1, and FARGATE_SPOT weight 3. You run 10 tasks. Roughly how are they placed?</summary>

The first 2 go to `FARGATE`. The other 8 are split 1:3, so about 2 more go to `FARGATE` and about 6 go to `FARGATE_SPOT`. That is about 4 on Fargate and 6 on Spot.
</details>

<details>
<summary>4. A teammate says, "We should use Fargate instead of ECS." What is wrong with that sentence?</summary>

Fargate and ECS do different jobs, so one cannot replace the other. ECS decides which tasks run and how many. Fargate supplies the machines those tasks run on. The team can use ECS with Fargate together.
</details>

---

### Practical notes

#### Cost

- Right-size each task. You pay for the reserved vCPU and memory, even when the app sits idle.
- Keep images small. Billing starts when the image pull starts, so a large image costs money before the app runs.
- Consider ARM (Graviton) tasks. They cost less than x86 tasks for the same size, if your image is built for ARM.

#### Limits

- No GPUs, privileged containers, custom AMIs, or SSH to the host on Fargate. Use EC2 or ECS Managed Instances for those.
- Fargate Spot does not run Windows containers.
- Windows tasks need at least 1 vCPU and bill for at least 5 minutes.

#### Real-world pitfalls

- An app that ignores `SIGTERM` loses its work on every Spot interruption. Test shutdown handling before using Spot.
- A single-copy service on Fargate Spot goes down at every interruption. Use a base on regular `FARGATE`.
- `put-cluster-capacity-providers` replaces the provider list. Leaving a provider out removes it from the cluster.

---

## My notes / practice

These tasks are free: a cluster with no running tasks costs nothing. They need the AWS CLI configured for your account.

- [ ] **Create a Fargate cluster with a mixed default strategy.**

  ```powershell
  # create-cluster: a cluster that can use FARGATE and FARGATE_SPOT, with base 2 on FARGATE
  aws ecs create-cluster --cluster-name demo-fargate --capacity-providers FARGATE FARGATE_SPOT --default-capacity-provider-strategy capacityProvider=FARGATE,base=2,weight=1 capacityProvider=FARGATE_SPOT,weight=1 --region us-east-1
  ```

- [ ] **Check the strategy was saved.**

  ```powershell
  # describe-clusters: show the cluster details
  # --query: print only the providers and the default strategy
  aws ecs describe-clusters --clusters demo-fargate --region us-east-1 --query "clusters[0].[capacityProviders,defaultCapacityProviderStrategy]"
  ```

  The output lists `FARGATE` and `FARGATE_SPOT`, and shows `base` 2 for `FARGATE`.
- [ ] **Look at it in the console.** Open the ECS console, choose **Clusters**, then `demo-fargate`, then the **Infrastructure** tab. Note the two providers and their base and weight. Do not run a task here.

  **Warning:** Running a task or service on this cluster starts Fargate billing per second, with a 1-minute minimum per task.
- [ ] **Estimate a Savings Plan.** Open the [Compute Savings Plans pricing page](https://aws.amazon.com/savingsplans/compute-pricing/), and choose the Fargate tab. Compare a 1-year No Upfront plan with a 3-year All Upfront plan in your region. This is free and buys nothing.
- [ ] **Clean up.** Delete the cluster:

  ```powershell
  # delete-cluster: delete the empty cluster (it fails if tasks or services still exist)
  aws ecs delete-cluster --cluster demo-fargate --region us-east-1
  ```

  If you started any task, stop it first in the console (**Tasks** tab, select it, **Stop**), or with the CLI:

  ```powershell
  # list-tasks: print the IDs of tasks still running in the cluster
  aws ecs list-tasks --cluster demo-fargate --region us-east-1
  # stop-task: stop one task; --task takes an ID from the list above
  aws ecs stop-task --cluster demo-fargate --task <task-id> --region us-east-1
  ```

  Then run `delete-cluster` again.

---

## FAQ

**Q1. What is "AWS Fargate"?**
AWS Fargate is a serverless compute engine for containers. It runs your ECS or EKS tasks on AWS-managed capacity, so you never provision, patch, or scale servers. You only define what your containers need.

**Q2. What is the difference between ECS, EKS, and Fargate?**
ECS and EKS are orchestrators: they decide which containers run and how many copies. ECS is AWS's own, and EKS runs Kubernetes. Fargate is the compute those containers run on, so you use it with ECS or with EKS, never on its own.

**Q3. What do I still have to decide when I use Fargate?**
You decide the CPU and memory for each task, the image, and the networking settings. You also keep the image small and make the app shut down cleanly.

**Q4. How does Fargate charge for a running task?**
Fargate charges per second for the task's vCPU and memory, from the start of the image pull until the task stops. The minimum is 1 minute for Linux and 5 minutes for Windows.

**Q5. When is EC2 cheaper than Fargate for running containers?**
EC2 is often cheaper when the load is steady and you can keep the instances busy. For spiky or changing load, Fargate is usually cheaper because idle capacity is not billed.

**Q6. What is a "Savings Plan" on AWS?**
A Savings Plan is a 1- or 3-year commitment to spend a fixed amount per hour, in return for lower prices. Compute Savings Plans cover EC2, Fargate, and Lambda, with up to 50% off Fargate.

**Q7. What is "Fargate Spot"?**
Fargate Spot runs tasks on spare AWS capacity for up to 70% off. AWS can stop a Spot task after a two-minute warning when it needs the capacity back.

**Q8. How does a container know that a Fargate Spot interruption is coming?**
ECS sends the container a `SIGTERM` signal and sends a task state change event to EventBridge. The container then has up to two minutes to finish its work.

**Q9. What do "base" and "weight" mean in a capacity provider strategy?**
Base is the number of tasks that run on one provider first. Weight is the share of the remaining tasks each provider gets.

**Q10. Can one ECS service run some tasks on EC2 and some on Fargate?**
No. A capacity provider strategy holds either Fargate providers or Auto Scaling group providers, not both. One cluster can still run Fargate services and EC2 services side by side.

**Q11. (Real world) A manager asks, "Fargate charges only for what we use, so it must be cheaper than EC2, right?" How do you answer?**
Not always. For steady load that keeps EC2 instances busy, EC2 is often cheaper, while Fargate wins for spiky load. Fargate also saves the team the work of running servers, which has its own cost.

**Q12. (Real world) A nightly batch job takes an hour and can be rerun. A teammate asks how to cut its cost. What do you suggest?**
Run it on Fargate Spot for up to 70% off. Make the job save progress and handle `SIGTERM`, so an interruption only delays it.

**Q13. (Real world) A web API must stay up, but the team wants Spot savings. How do you set up the capacity providers?**
Give `FARGATE` a base equal to the minimum copies the API needs. Then give `FARGATE` and `FARGATE_SPOT` weights, so extra copies are split between them.

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 6: Intro to ECS](06-intro-to-ecs.md) | [Course index](../README.md) | [Lesson 8: EC2 Container Hosts →](08-ec2-container-hosts.md) |
