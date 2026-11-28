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

---

### Revision summary

There are two separate choices. The *orchestrator* decides what runs and how many copies: Amazon ECS or Amazon EKS. The *computers* are where the containers run: EC2 servers that you look after, or AWS Fargate, where AWS looks after them. Either orchestrator can use either kind of computer.

**Why it matters:** With ECS on EC2, your team must choose, update, and add servers. With Fargate, AWS does all of that, and you only say how much CPU and memory each copy of your app needs.

#### ECS versus EKS, and where Fargate fits

ECS and EKS are both *orchestrators*: they start containers, keep the right number running, and replace any that crash. Fargate is not an orchestrator; it is the computing power that ECS or EKS runs the containers on.

| | Amazon ECS | Amazon EKS |
|:---|:---|:---|
| What it is | AWS's own orchestrator | Kubernetes, set up and run by AWS |
| Extra charge | None. You pay only for the computers. | A fee per cluster per hour, plus the computers |
| Use it when | You run only on AWS and want the simplest setup. | Your team already uses Kubernetes, or must run on other clouds too. |

#### EC2 versus Fargate

AWS Fargate runs your ECS tasks on computers that AWS manages, so you never see, patch, or scale a server. A *task* is one running copy of your app: one container, or a few that run together.

| | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Who looks after the servers | You: OS updates, AMI, Auto Scaling group | AWS |
| What you size | The server type and the number of servers | The CPU and memory of each task, from a fixed menu (smallest 0.25 vCPU and 512 MiB) |
| Network | You choose a network mode | Always `awsvpc`: each task gets its own private IP address in your VPC |
| What you pay for | Each server, per second, busy or idle | Each task's CPU and memory, per second, from the start of the image download. Minimum 1 minute (5 for Windows). |
| GPUs, SSH to the server, custom AMIs | Yes | No |
| Use it when | Load is steady and keeps the servers busy, or you need GPUs or server access. | You want no server work, or load goes up and down. |

Each Fargate task also gets 20 GiB of scratch disk (up to 200 GiB for a fee) and never shares a kernel with another task.

#### Ways to pay less

| Option | How much cheaper | The catch | Use it when |
|:---|:---|:---|:---|
| Compute Savings Plan | Up to 50% on Fargate, up to 66% on EC2 (also covers Lambda) | You promise a fixed hourly spend for 1 or 3 years. | The app will run for years. |
| Fargate Spot | Up to 70% on Fargate | AWS can stop your task after a two-minute warning. Linux only. | The task can stop and restart safely. |

**Warning:** With a Savings Plan, you pay the promised hourly amount for the whole term, even if you stop running containers.

#### Fargate Spot interruptions

A Fargate Spot interruption is AWS taking its spare capacity back from your task.

1. ECS sends the container `SIGTERM` (the signal `docker stop` sends) and posts an event to Amazon EventBridge.
2. The app has up to two minutes to save its progress. Set the container's `stopTimeout` to 120 seconds (default 30) to use the full time.
3. ECS then sends `SIGKILL`. An ECS service starts a replacement on Fargate Spot, never on regular Fargate.

Build Spot tasks to save progress as they go (*checkpoints*), to be safe to repeat (*idempotent*), and to keep no data only in memory.

#### Splitting tasks between Fargate and Fargate Spot

A *capacity provider strategy* spreads a service's tasks across the built-in providers `FARGATE` (full price) and `FARGATE_SPOT` (cheaper, can be stopped). `base` is how many tasks go to one provider first; `weight` shares out the rest.

For example, 10 tasks with `base` 2 on `FARGATE` and weight 1 on each become 6 on `FARGATE` and 4 on `FARGATE_SPOT`. One strategy cannot mix Fargate and EC2 providers.

**Warning:** `aws ecs put-cluster-capacity-providers` replaces a cluster's whole list of providers. Any provider you leave out is removed.

#### When to use each option

| Choice | Use it when | Example |
|:---|:---|:---|
| ECS on EC2 | Load is steady and fills the instances, or you need GPUs or host access. | A service that runs 20 copies all day. |
| ECS on Fargate | You want no server work, or load goes up and down. | A web API that runs 3 copies, 9 at lunch, and 2 at night. |
| Fargate Spot | The task can stop and restart without harm. | A nightly report job that saves its progress. |
| Mix `FARGATE` and `FARGATE_SPOT` | A service must stay up, but you want Spot savings on the extra copies. | `base` 2 on `FARGATE`, weight 1 on each. |
| Compute Savings Plan | You will run EC2, Fargate, or Lambda steadily for 1 or 3 years. | A production platform that will run for years. |

#### Key takeaways

- **A manager asks whether Fargate is always cheaper than EC2:** No. EC2 is often cheaper for steady load that keeps instances busy. Fargate wins for spiky load and saves the team server work.
- **A teammate wants to cut the cost of a nightly batch job:** Run it on Fargate Spot for up to 70% off. Make it save progress and handle `SIGTERM`.
- **A web API must stay up, but the team wants Spot savings:** Set a `base` on `FARGATE` equal to the minimum copies needed. Give both providers a weight, so extra copies share the cheaper Spot capacity.

---

### Words to know

| Term | Plain meaning |
|:---|:---|
| AWS Fargate | A service where AWS runs your containers on its own servers, so you never manage servers. |
| Provision | To set up a resource so it is ready to use. On Fargate, AWS provisions the servers for you. |
| Serverless | You use computing power without seeing or managing the servers behind it. |
| Orchestrator | A service that decides which containers run, where, and how many copies, and restarts them if they fail. ECS and EKS are orchestrators. |
| Kubernetes | A popular open-source orchestrator that runs on any cloud or in your own data centre. |
| Amazon EKS | Amazon Elastic Kubernetes Service, AWS's service for running Kubernetes. |
| Pod | Kubernetes's word for one or more containers that run together, like an ECS task. |
| Fargate profile | An EKS rule that says which pods run on Fargate. |
| Task | ECS's word for one or more containers that run together. A later lesson covers tasks in detail. |
| Task definition | The recipe for a task: which containers it runs, and how much CPU and memory it gets. |
| ECS service | The ECS setting that keeps a chosen number of tasks running and replaces any that stop. |
| Sidecar | A small helper container that runs beside the main container in the same task, such as one that ships logs. |
| vCPU | A virtual CPU: one share of a processor. 1 vCPU equals 1024 *CPU units* in ECS. |
| `awsvpc` network mode | The networking setting Fargate requires. Each task gets its own network interface and private IP address. |
| Kernel | The core of the operating system that talks to the hardware. See [the OS kernel in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_02_OSKernal.md). |
| Savings Plan | A deal where you commit to spend a fixed amount per hour for 1 or 3 years in return for lower prices. |
| Fargate Spot | Spare Fargate capacity at a big discount. AWS can take it back with a two-minute warning. |
| `SIGTERM` | The signal that asks a program to shut down cleanly. `docker stop` sends the same signal. |
| `SIGKILL` | The signal that stops a program at once, with no chance to clean up. |
| `stopTimeout` | A container setting: how many seconds ECS waits after `SIGTERM` before it sends `SIGKILL`. |
| Amazon EventBridge | An AWS service that delivers events, such as "this task is about to stop", to other services or your code. |
| Checkpoint | A saved note of how far a job got, so a new task can carry on from there. |
| Idempotent | Safe to repeat: doing the same step twice gives the same result as doing it once. |
| Capacity provider | The ECS setting that says where a task's computing power comes from: EC2, Fargate, or Fargate Spot. |
| Capacity provider strategy | A rule that splits tasks between capacity providers, using base and weight. |
| ARM (Graviton) | A processor type that AWS offers alongside x86. Fargate ARM tasks cost less, but the image must be built for ARM. |
| ECS Managed Instances | An ECS option where AWS manages the EC2 instances for you, while you still get EC2 features such as GPUs. |

---

### 1. What Fargate takes off your plate

AWS Fargate is a serverless way to run containers. AWS supplies and looks after the computers, and you only set each task's CPU and memory. ECS still decides what runs and how many copies.

#### The running example

Imagine you run MyWebApi, the .NET web API from your Docker practice, as the image `my-web-api` in Amazon ECR, in the `us-east-1` region. It runs 3 copies on a normal day, 9 at lunchtime, and 2 at night. A second program, a nightly report job, runs once, finishes, and stops (a *batch job*).

#### ECS versus EKS, and where Fargate fits

Running containers on AWS takes two decisions: which orchestrator manages them (ECS or EKS), and which computers they run on (EC2 or Fargate). Think of a taxi company: the dispatcher decides which trips go out, and the cars do the driving. ECS and EKS are two dispatchers; EC2 and Fargate are two kinds of car.

You turn Fargate on differently in each orchestrator:

- **In ECS:** set the capacity provider (or launch type) to `FARGATE`.
- **In EKS:** create a *Fargate profile* that says which pods run on Fargate. See the [Amazon EKS pricing page](https://aws.amazon.com/eks/pricing/) for the per-cluster fee.

MyWebApi needs no Kubernetes, so these notes use ECS on Fargate.

#### What you stop doing, and what you still do

EC2 is like renting an apartment: you pay rent whether you are there or not, and you fix the boiler. Fargate is like a hotel room: you pay per night for the room size you need, and the hotel fixes the boiler.

| Job | ECS on EC2 | ECS on Fargate |
|:---|:---|:---|
| Keep the right number of tasks running, place them, and replace failed ones | ECS | ECS |
| Install and run Docker and the ECS agent on each server | You (the ECS-optimized AMI does most of it) | AWS |
| Pick an instance type, patch the OS, update the AMI | You | AWS |
| Scale the number of servers and leave spare room | You, or ECS managed scaling | Not needed |
| Set CPU and memory for each task | Optional | You, required, in the task definition |
| Set network settings for each task | You choose a network mode | Always `awsvpc`: you choose the subnet and security group |
| Keep the image small, and write the app to start, stop, and log correctly | You | You |

**Important:** Fargate removes the servers, not the orchestrator. ECS still decides how many tasks run and replaces failed ones, exactly as on EC2.

#### Let's follow what happens when Fargate starts one MyWebApi task

1. **You** (or the ECS service) ask ECS to run one task from the MyWebApi task definition, with 0.5 vCPU and 1 GB.
2. **AWS Fargate** finds a fresh computer of that size in AWS's own fleet. You never see it.
3. **Fargate** connects the task to your subnet with its own elastic network interface (ENI) and private IP address (`awsvpc` mode).
4. **Fargate** pulls `my-web-api` from Amazon ECR. Billing starts now.
5. **Fargate** starts the container, and ECS marks the task `RUNNING`.
6. **When the task stops,** Fargate throws the computer away, together with its scratch disk. Billing stops.

Step 4 is why the last row of the table matters more on Fargate. Every task starts on a fresh computer, so a large image means a slow start, and you pay for the download time.

#### What a task looks like in a real app

A task definition is the recipe for one copy of your app, and it can hold more than one container. Take an online shop's shopping cart, run as an ECS service on Fargate. Each cart task holds two containers, each from its own image:

| Container | Image it runs | Its job |
|:---|:---|:---|
| `cart-api` | `123456789012.dkr.ecr.us-east-1.amazonaws.com/cart-api:1.0`, built by your team and stored in your ECR | Your cart code: add, remove, and list items |
| `log-router` | `public.ecr.aws/aws-observability/aws-for-fluent-bit:stable`, AWS's ready-made log image | Sends `cart-api`'s logs to CloudWatch (a *sidecar*) |

The two containers start together, stop together, run on the same computer, and share one private IP address. The ECS service keeps, say, 3 cart tasks running (6 containers), 12 on Black Friday. To run more copies of `cart-api`, you raise the number of tasks, never the containers in one task.

**Warning:** Keep data such as carts in a database, not in the container's memory. Any task can stop at any time, and a cart kept only in memory would be lost with it.

#### Sizing a task

On Fargate, you pick a CPU and memory pair for each task from a fixed menu. ECS measures CPU in *CPU units*: 1024 units equal one vCPU.

| Task CPU (CPU units) | vCPU | Memory choices |
|:---|:---|:---|
| 256 | 0.25 | 512 MiB, 1 GB, or 2 GB |
| 512 | 0.5 | 1 GB to 4 GB |
| 1024 | 1 | 2 GB to 8 GB |
| 2048 | 2 | 4 GB to 16 GB, in 1 GB steps |
| 4096 | 4 | 8 GB to 30 GB, in 1 GB steps |

Larger sizes (8 vCPU and up) exist for Linux tasks only. Windows tasks need at least 1 vCPU ([Fargate task CPU and memory](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-tasks-services.html)). For MyWebApi, 0.5 vCPU and 1 GB is a sensible first guess; check real use later in Amazon CloudWatch, AWS's monitoring service.

#### What else is different on Fargate

| Topic | On Fargate |
|:---|:---|
| Network | Each task gets its own elastic network interface (ENI) and private IP address in your VPC (`awsvpc` mode, required). |
| Disk | 20 GiB of scratch disk per task, wiped when the task stops. You can raise it to 200 GiB and pay for the extra. |
| Isolation | Each task runs in its own sealed-off space with its own kernel, so one task cannot see another. |
| Not supported | GPUs, *privileged* containers (full control of the server), SSH to the server, and custom AMIs. |

---

### 2. Fargate or EC2: which costs less

Which one costs less depends on how steady your load is. EC2 bills each server while it runs, busy or idle, and Fargate bills each task only while that task runs.

- **EC2** bills each instance per second. An instance that is 20% busy costs the same as one that is 100% busy.
- **Fargate** bills each task per second, from the start of its image pull until it stops, with a 1-minute minimum (5 minutes for Windows). The price depends on vCPU, memory, operating system, CPU type (x86 or ARM), and storage above 20 GiB.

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

On EC2, you must size the instances for MyWebApi's lunchtime peak of 9 copies, so at night most of each instance is idle but billed. On Fargate, the night bill covers only 2 copies. Fargate also saves people-time: nobody patches servers or tunes Auto Scaling groups.

---

### 3. Savings Plans

A Savings Plan is a promise to spend a fixed amount per hour on AWS computing for 1 or 3 years. In return, AWS charges a lower rate. It works like a phone contract.

| Plan type | Covers | Discount |
|:---|:---|:---|
| Compute Savings Plan | EC2, Fargate, and Lambda, in any region | Up to 66% on EC2. Up to 50% on Fargate (on vCPU and memory, not the Windows license fee). |
| EC2 Instance Savings Plan | One EC2 instance family in one region, never Fargate | Up to 72% |

| Choice | Options | Bigger discount with |
|:---|:---|:---|
| Term | 1 year or 3 years | 3 years |
| Payment | All Upfront, Partial Upfront (at least half), or No Upfront | All Upfront |

**Warning:** A Savings Plan is a commitment. You pay the agreed hourly amount for the whole term, even if you stop running containers.

Rates differ by region, term, and payment option. Check the [Compute Savings Plans pricing page](https://aws.amazon.com/savingsplans/compute-pricing/).

---

### 4. Fargate Spot

Fargate Spot runs your tasks on spare AWS capacity for up to 70% off the normal Fargate price. When AWS needs that capacity back, it stops your task after a two-minute warning, like a cheap standby airline ticket that can be bumped.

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

#### Let's follow what happens during an interruption

1. **AWS Fargate** needs the spare capacity back, and tells ECS.
2. **ECS** sends a task state change event to Amazon EventBridge. This is the two-minute warning, and your own tools can react to it.
3. **ECS** sends the signal `SIGTERM` to your container, meaning "please stop".
4. **Your container** finishes its current work and saves its progress.
5. **ECS** waits for the container's `stopTimeout`. If the container is still running after that, ECS sends `SIGKILL`, which ends it at once.
6. **The ECS service** sees one task missing and starts a replacement on Fargate Spot, retrying until capacity is free.

The stopped task shows the stop code `SpotInterruption`. The container's `stopTimeout` decides how long ECS waits after `SIGTERM` before `SIGKILL`: 30 seconds by default, 120 at most. [How `docker stop` uses SIGTERM in my Docker notes](https://github.com/nirajp82/DockerAndKubernetes/blob/main/01_08_DockerCommand.md) shows the same signal on one instance.

The replacement task goes back to Fargate Spot. When Spot capacity runs short, ECS keeps retrying and never swaps in regular Fargate ([Fargate Spot termination notices](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-capacity-providers.html)). A single-task service stays down until capacity returns, which is why a `base` on regular `FARGATE` (section 5) matters.

#### Building a task that survives an interruption

Take the nightly report job. It must survive being stopped halfway, so you build it with three rules:

1. **Save progress as you go (*checkpoints*).** After every 5,000 customers, the job writes "done up to customer 5,000" to a database or S3. A replacement task starts at customer 5,001.
2. **Make every step safe to repeat (*idempotent*).** Customer 5,000 might be processed twice. Overwriting `reports/2026-11-27.csv` instead of adding rows gives the same result either way.
3. **Handle `SIGTERM`.** When the signal arrives, the job finishes its current customer, writes its checkpoint, and exits.

#### When to use Fargate Spot

| Workload | Fits Spot? | Why |
|:---|:---|:---|
| Nightly report batch job | Yes | It can continue from saved progress. |
| CI/CD build and test runs | Yes | A stopped build can simply run again. |
| Stateless web API with several copies | Partly | Keep a minimum on regular Fargate, and put extra copies on Spot. |
| Single-copy service that must never stop | No | One interruption takes it down until capacity returns. |
| Windows containers | No | Fargate Spot runs Linux tasks only. |

---

### 5. Mixing capacity providers

Mixing capacity providers means one ECS service runs some tasks on regular Fargate and the rest on Fargate Spot. It is like a shop with 2 permanent staff on every shift. Cheaper temporary staff, who may be called away, fill the extra shifts.

A cluster lists the providers it can use. For Fargate, `FARGATE` and `FARGATE_SPOT` are built in; a cluster can also list EC2 Auto Scaling group providers ([Lesson 6](06-intro-to-ecs.md#4-scaling-the-ec2-instances)). The cluster's *default capacity provider strategy* decides where a task goes when you do not choose.

#### Base and weight

| Setting | Meaning | Allowed values |
|:---|:---|:---|
| `base` | How many tasks run on this provider first, before weights apply. Only one provider in a strategy can have a base. | 0 to 100,000. Default 0. |
| `weight` | The share of the remaining tasks this provider gets, relative to the others. | 0 to 1,000. Weight 0 gets no tasks. |

The MyWebApi service runs 10 tasks with `base` 2 on `FARGATE` and weight 1 on each provider. A task is always placed whole, so all its containers run on the same provider.

#### Let's follow how ECS places the 10 tasks

1. **ECS** fills the base first: tasks 1 and 2 go to `FARGATE`.
2. **ECS** shares the remaining 8 tasks by weight. The weights are 1 and 1, so each provider gets half.
3. **`FARGATE`** gets 4 more tasks, 6 in total, at full price.
4. **`FARGATE_SPOT`** gets 4 tasks, at the lower price, which may be interrupted.

The 2 base tasks always run on regular Fargate, so a Spot interruption never takes the API down. A higher weight on `FARGATE_SPOT` saves more but puts more tasks at risk.

#### What cannot mix

A strategy can hold up to 20 providers, but only Fargate providers or only Auto Scaling group providers, never both. So one service runs on Fargate or on EC2, not half on each. One cluster can still run some services on Fargate and others on EC2.

#### The same setup with the AWS CLI

```powershell
# create-cluster: create a cluster and attach the two built-in Fargate providers (free: no tasks run yet)
# --capacity-providers: the providers this cluster can use (space-separated)
# --default-capacity-provider-strategy: where tasks go when you do not choose
#   FARGATE gets the first 2 tasks (base=2); after that, both providers share tasks 1:1 (weight=1 each)
aws ecs create-cluster --cluster-name demo-fargate --capacity-providers FARGATE FARGATE_SPOT --default-capacity-provider-strategy capacityProvider=FARGATE,base=2,weight=1 capacityProvider=FARGATE_SPOT,weight=1 --region us-east-1
```

To change an existing cluster, use `aws ecs put-cluster-capacity-providers` with the same two options. It replaces the whole list, so include every provider you want to keep.

---

### Common mix-ups

| Wrong idea | What really happens |
|:---|:---|
| "Fargate is a third option instead of ECS or EKS." | Fargate does not decide what runs. It is the compute that ECS or EKS places containers on. |
| "Fargate is always cheaper because I pay only for what I use." | For steady load that keeps EC2 instances busy, EC2 is often cheaper. |
| "Fargate bills for the CPU my app actually burns." | Fargate bills the vCPU and memory you *reserve* for the task, whether the app uses them or not. |
| "A Fargate Spot task stops without warning." | It gets a two-minute warning as a `SIGTERM` signal and an EventBridge event. |
| "One service can run half on EC2 and half on Fargate." | A strategy cannot mix Fargate and EC2 providers. Each service uses one kind. |
| "Weight 1 and weight 1 with a base of 2 means 2 tasks total on Fargate." | The base tasks come first. `FARGATE` then also gets its weighted share of the rest. |

---

### Test yourself

<details>
<summary>1. A service runs a steady 20 copies all day, every day. Which is likely cheaper, EC2 or Fargate, and why?</summary>

EC2 is likely cheaper. The load is steady, so you can size the instances once and keep them busy. Fargate is simpler but usually costs more per unit of CPU and memory.
</details>

<details>
<summary>2. What does a Fargate Spot task receive before AWS stops it, and how long does it have?</summary>

It receives a `SIGTERM` signal, and ECS sends a task state change event to EventBridge. The task has two minutes. Set `stopTimeout` to 120 seconds to use the full time.
</details>

<details>
<summary>3. A strategy sets FARGATE base 2, weight 1, and FARGATE_SPOT weight 3. You run 10 tasks. Roughly how are they placed?</summary>

The first 2 go to `FARGATE`. The other 8 are split 1:3, so about 2 more go to `FARGATE` and about 6 go to `FARGATE_SPOT`. That is about 4 on Fargate and 6 on Spot.
</details>

<details>
<summary>4. A teammate says, "We should use Fargate instead of ECS." What is wrong with that sentence?</summary>

ECS decides which tasks run and how many. Fargate supplies the compute capacity those tasks run on. The team uses ECS with Fargate, not one instead of the other.
</details>

You should be able to explain these without looking:

1. What Fargate takes over from you, and what ECS still does.
2. What happens, step by step, when a Fargate Spot task is interrupted.
3. How `base` and `weight` split tasks between `FARGATE` and `FARGATE_SPOT`.

---

### Practical notes

#### Cost

- Right-size each task. You pay for the reserved vCPU and memory, even when the app sits idle.
- Keep images small. Billing starts when the image pull starts, so a large image costs money before the app runs.
- Consider ARM (Graviton) tasks. They cost less than x86 tasks of the same size, if your image is built for ARM.

#### Real-world pitfalls

- An app that ignores `SIGTERM` loses its work on every Spot interruption. Test shutdown handling before using Spot.

---

## My notes / practice

These tasks are free: a cluster with no running tasks costs nothing. They need the AWS CLI configured for your account.

- [ ] **Create a Fargate cluster with a mixed default strategy.** Run the `create-cluster` command from [the same setup with the AWS CLI](#the-same-setup-with-the-aws-cli).
- [ ] **Check the strategy was saved.**

  ```powershell
  # describe-clusters: show the cluster details
  # --query: print only the providers and the default strategy
  aws ecs describe-clusters --clusters demo-fargate --region us-east-1 --query "clusters[0].[capacityProviders,defaultCapacityProviderStrategy]"
  ```

  The output lists `FARGATE` and `FARGATE_SPOT`, and shows `base` 2 for `FARGATE`.
- [ ] **Look at it in the console.** Open the ECS console, choose **Clusters**, then `demo-fargate`, then the **Infrastructure** tab. Note the two providers and their base and weight. Do not run a task here.

  **Warning:** Running a task or service on this cluster starts Fargate billing per second, with a 1-minute minimum per task.
- [ ] **Estimate a Savings Plan.** On the [Compute Savings Plans pricing page](https://aws.amazon.com/savingsplans/compute-pricing/), choose the Fargate tab. Compare 1-year No Upfront with 3-year All Upfront in your region. This is free and buys nothing.
- [ ] **Clean up.** If you started any task, stop it first:

  ```powershell
  # list-tasks: print the IDs of tasks still running in the cluster
  aws ecs list-tasks --cluster demo-fargate --region us-east-1
  # stop-task: stop one task; --task takes an ID from the list above
  aws ecs stop-task --cluster demo-fargate --task <task-id> --region us-east-1
  # delete-cluster: delete the empty cluster (it fails if tasks or services still exist)
  aws ecs delete-cluster --cluster demo-fargate --region us-east-1
  ```

---

| Previous | Course | Next |
|:---|:---:|---:|
| [← Lesson 6: Intro to ECS](06-intro-to-ecs.md) | [Course index](../README.md) | [Lesson 8: EC2 Container Hosts →](08-ec2-container-hosts.md) |
